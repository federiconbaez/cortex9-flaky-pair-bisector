# CONTRATO — cortex9-flaky-pair-bisector (`flakypair`)

## Dolor
Un test pasa solo y falla en CI, o al revés: depende del **orden**. Otro test deja estado sucio (una variable
global, una variable de entorno, un mock sin deshacer, una caché, el directorio actual) y el que corre después se
rompe; o un test solo pasa si antes corrió otro que preparó algo. Encontrar *cuál* de los 300 tests anteriores es
el culpable a mano es una tarde perdida.

## Mecanismo
1. **Descubrimiento:** corre la suite en el orden original y en órdenes barajados con semillas fijas (plugin de
   pytest que reordena). Todo test que falla en algún orden es candidato.
2. **Clasificación:** cada candidato se corre solo. Si pasa solo, es **víctima** (algo anterior lo contamina);
   si falla solo pero pasó en algún orden, es **frágil** (algo anterior lo prepara); si falla siempre, está roto
   y no es un problema de orden.
3. **Minimización (delta debugging, ddmin de Zeller):** sobre los tests que corrieron antes del candidato en el
   orden que lo reproduce, se busca el subconjunto mínimo (1-minimal) que, corrido delante del candidato, sigue
   reproduciendo el resultado: falla para una víctima, pasa para un frágil. Cada evaluación es una corrida de
   pytest; las corridas se cachean.
4. **Confirmación:** el par mínimo se corre otra vez en los dos órdenes (culpable → candidato y candidato solo).

## Puertos
- `TestRunner`: recolectar ids y correr una lista exacta de tests en ese orden (y barajar con semilla).
- `Bisector`: el dominio (ddmin con predicado inyectado).
- `Report`: texto legible y JSON.

## Invariantes
- Cada evaluación corre exactamente la lista de tests pedida, en ese orden, en un proceso de pytest nuevo; nada
  del estado de una corrida llega a la siguiente.
- El conjunto culpable es 1-minimal: sacar cualquiera de sus tests deja de reproducir el resultado.
- Un hallazgo solo se marca confirmado si el par se reproduce de nuevo en los dos sentidos.
- Nunca se superan `--max-runs` corridas; las corridas repetidas salen de la caché.

## Errores
- pytest no puede recolectar o un id pedido no existe: código 2 con el mensaje de pytest.
- Se agota el presupuesto de corridas: código 2, sin reportes parciales engañosos.
- Un test que falla siempre se reporta como roto y no se minimiza.

## CLI
```
flakypair find [--seeds 8] [--target NODEID] [--max-runs 300] [--python PY] [--json] [-- ARGS DE PYTEST]
```
Códigos: 0 no hay dependencias de orden; 1 se encontraron pares; 2 error de uso o de pytest.
También como plugin: `pytest -p flakypair.adapters.pytest_plugin --flakypair-shuffle SEED` corre la suite
barajada. La CLI corre pytest con el Python del proyecto (`--python`, por defecto el `python` del PATH) y le
agrega el plugin, así funciona aunque flakypair esté instalado con pipx en otro entorno.

## Aceptación
Suite de ejemplo con 41 tests y **4 pares sembrados** con mecanismos distintos (global de módulo, variable de
entorno, atributo parchado sin restaurar y un frágil que depende de un preparador), más tests inocentes que tocan
el mismo estado pero lo restauran: **4 de 4 pares encontrados, cada uno en menos de 60 corridas** de pytest
(clasificación + minimización + confirmación), sin culpar a ningún inocente.
