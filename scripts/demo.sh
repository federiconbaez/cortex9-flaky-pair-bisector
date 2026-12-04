#!/usr/bin/env bash
# Demo de aceptación: flakypair sobre la suite de ejemplo (debe salir 1 con 4 pares) y tabla de aceptación.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root/examples/suite"
echo "== la suite en orden original: falla, pero cada test que falla pasa solo"
python -m pytest -q -p no:randomly | grep -E '^FAILED|passed|failed' || true
python -m pytest -q -p no:randomly tests/test_config.py::test_default_mode_is_prod | tail -1
echo "== flakypair find"
set +e; flakypair find --seeds 8; rc=$?; set -e
[ "$rc" -eq 1 ] || { echo "se esperaba código 1 y salió $rc"; exit 1; }
echo "== frágil puntual con --target"
set +e; flakypair find --target tests/test_payments.py::test_card_fee >/dev/null; rc=$?; set -e
[ "$rc" -eq 1 ] || { echo "se esperaba código 1 en --target y salió $rc"; exit 1; }
echo "== aceptación"
cd "$root"
python -m pytest -q -s tests/test_acceptance.py | grep -oE '(PAR|RESULTADO|ESCALA) .*|[0-9]+ (passed|failed).*'
