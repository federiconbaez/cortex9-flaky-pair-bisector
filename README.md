# cortex9-flaky-pair-bisector (`flakypair`)

Encuentra **qué test rompe a qué otro test** según el orden en que corren, en suites de pytest. Descubre los
tests que dependen del orden, los clasifica y reduce los cientos de tests anteriores al **par mínimo** con delta
debugging (ddmin de Zeller), con un comando para reproducirlo.

## El problema
Un test pasa solo y falla en CI, o solo pasa si antes corrió otro. Algún test anterior dejó estado sucio
(global de módulo, variable de entorno, atributo parchado sin restaurar, caché) o preparó algo del que otro
depende sin declararlo. Buscar el culpable entre 300 tests anteriores a mano es una tarde perdida.

## Cómo funciona
1. **Descubrimiento:** la suite corre en el orden original y en N órdenes barajados con semilla fija (plugin
   de pytest que reordena). Todo test que falla en algún orden es candidato.
2. **Clasificación:** el candidato corre solo. Si pasa solo es **víctima** (algo anterior lo contamina); si
   falla solo pero pasó en algún orden es **frágil** (algo anterior lo prepara); si falla siempre está **roto**
   y no se reporta como problema de orden.
3. **Minimización:** sobre los tests que corrieron antes del candidato en el orden que lo reproduce, ddmin
   busca el subconjunto 1-minimal que, delante del candidato, sigue reproduciendo el resultado (falla la
   víctima, pasa el frágil). Cada evaluación es una corrida de pytest con el orden exacto; las corridas se
   cachean y hay un tope (`--max-runs`).
4. **Confirmación:** el par se corre otra vez en los dos sentidos.

## Arquitectura
```
                 ┌──────────── domain (puro) ────────────┐
 ports.TestRunner │ model: corridas, víctima/frágil/roto  │ ports.Report
 adapters/runner ─▶ ddmin: subconjunto 1-minimal          ├──▶ adapters/report (texto, JSON)
 adapters/pytest_plugin (orden exacto, barajado, registro) └──────────────────────────────────────┘
 app.py: descubrir → clasificar → minimizar → confirmar     cli.py: find, --json, códigos 0/1/2
```
`scripts/check-hexagonal.sh` verifica en CI las capas con import-linter y que el dominio no importe E/S.

## Instalación y uso
```
pipx install git+https://github.com/federiconbaez/cortex9-flaky-pair-bisector
cd mi-proyecto
flakypair find                       # descubrir y minimizar
flakypair find --target tests/test_x.py::test_y   # explicar un test puntual
flakypair find --json -- tests/unit -k "not slow" # lo que va después de -- es para pytest
```
flakypair corre pytest con el Python del proyecto (`--python`, por defecto el `python` del PATH) y le agrega su
plugin con `-p`, así funciona aunque esté instalado con pipx en otro entorno. El plugin también se usa solo:
`pytest -p flakypair.adapters.pytest_plugin --flakypair-shuffle 3`.

Códigos de salida: 0 sin dependencias de orden, 1 se encontraron, 2 error de uso o de pytest.

Salida real sobre `examples/suite` (41 tests):
```
VÍCTIMA   tests/test_config.py::test_default_mode_is_prod  (8 corridas entre 16 previos, confirmado)
          lo contamina: tests/test_admin.py::test_debug_endpoint
          reproducir: pytest -p no:randomly tests/test_admin.py::test_debug_endpoint tests/test_config.py::test_default_mode_is_prod
...
FRÁGIL    tests/test_payments.py::test_card_fee  (8 corridas entre 7 previos, confirmado)
          lo prepara: tests/test_bootstrap.py::test_register_builtin_payments
4 dependencias de orden en 46 corridas de pytest
```

## Resultados medidos
Suite de ejemplo con 4 pares sembrados por mecanismos distintos (global de módulo, variable de entorno, atributo
parchado sin restaurar, frágil que depende de un preparador) y tests inocentes que tocan el mismo estado pero lo
restauran:

| candidato | tipo | culpable | corridas | tests previos |
|---|---|---|---|---|
| test_default_mode_is_prod | víctima | test_debug_endpoint | 8 | 16 |
| test_default_timezone_is_local | víctima | test_report_in_utc | 12 | 31 |
| test_now_is_recent | víctima | test_freeze_time_for_invoice | 9 | 19 |
| test_card_fee | frágil | test_register_builtin_payments | 8 | 7 |

**4 de 4 pares, cada uno en menos de 60 corridas (máximo 12), 46 corridas en total incluyendo 9 de
descubrimiento, ningún inocente culpado.** En una suite generada de 300 tests con un contaminador al azar,
la minimización entre 210 tests previos tomó 14 corridas (19 en total), lo esperable de ddmin con un solo
culpable (≈2·log₂ n).

`make demo` reproduce todo; la aceptación corre en CI en Python 3.11 y 3.13.

## Límites honestos
- El descubrimiento es probabilístico: si ninguno de los N órdenes barajados pone al culpable antes de la
  víctima, no hay candidato. Más semillas (`--seeds`) o `--target` lo resuelven.
- ddmin garantiza un conjunto 1-minimal, no el mínimo global; si la falla necesita dos tests juntos, reporta
  los dos. Con interacciones de muchos tests el número de corridas crece hacia lo cuadrático.
- Asume que cada test es determinista dado el orden. Un test flaky por tiempo o red se ve como "roto" o
  confunde la minimización; la confirmación final lo detecta y lo marca sin confirmar.
- Corre la suite en un proceso de pytest por evaluación: en suites con arranque caro, cada corrida cuesta eso.
