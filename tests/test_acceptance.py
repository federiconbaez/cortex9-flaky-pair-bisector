"""Criterio de aceptación: 4 de 4 pares sembrados, cada uno en menos de 60 corridas, sin culpar inocentes."""

import os
import random
import sys
from pathlib import Path

from flakypair.adapters.runner import PytestRunner
from flakypair.app import Options, find
from flakypair.domain.model import Kind

SUITE = Path(__file__).resolve().parent.parent / "examples" / "suite"

SEEDED = {
    "tests/test_config.py::test_default_mode_is_prod": (
        Kind.VICTIM,
        ["tests/test_admin.py::test_debug_endpoint"],
    ),
    "tests/test_tz.py::test_default_timezone_is_local": (
        Kind.VICTIM,
        ["tests/test_reports.py::test_report_in_utc"],
    ),
    "tests/test_clock.py::test_now_is_recent": (
        Kind.VICTIM,
        ["tests/test_invoice.py::test_freeze_time_for_invoice"],
    ),
    "tests/test_payments.py::test_card_fee": (
        Kind.BRITTLE,
        ["tests/test_bootstrap.py::test_register_builtin_payments"],
    ),
}


def test_four_seeded_pairs():
    runner = PytestRunner(python=sys.executable, cwd=str(SUITE))
    findings, total = find(runner, Options(seeds=8))
    by = {f.test: f for f in findings}
    for test, (kind, culprits) in SEEDED.items():
        f = by[test]
        print(
            f"PAR {f.kind.value:<8} {test.split('::')[1]:<32} culpable {f.culprits[0].split('::')[1]:<34} "
            f"{f.runs:2d} corridas entre {f.searched:2d} previos"
        )
        assert f.kind is kind and f.culprits == culprits and f.confirmed
        assert f.runs < 60
    assert set(by) == set(SEEDED), "ningún test inocente aparece como dependiente del orden"
    print(f"RESULTADO pares encontrados {len(SEEDED)} de 4, corridas totales {total} (descubrimiento 9)")


def test_scales_logarithmically_on_a_large_suite(tmp_path):
    """300 tests en 30 módulos, un contaminador y una víctima en posiciones al azar (semilla fija)."""
    rnd = random.Random(7)
    names = [f"m{m:02d}::test_{t:02d}" for m in range(30) for t in range(10)]
    polluter, victim = rnd.sample(names, 2)
    for m in range(30):
        body = ["import os\n"]
        for t in range(10):
            name = f"m{m:02d}::test_{t:02d}"
            fn = f"test_{t:02d}"
            if name == polluter:
                body.append(f"def {fn}():\n    os.environ['FLAKYPAIR_SUCIO'] = '1'\n")
            elif name == victim:
                body.append(f"def {fn}():\n    assert 'FLAKYPAIR_SUCIO' not in os.environ\n")
            else:
                body.append(f"def {fn}():\n    assert True\n")
        (tmp_path / f"test_m{m:02d}.py").write_text("\n".join(body))
    os.environ.pop("FLAKYPAIR_SUCIO", None)
    runner = PytestRunner(python=sys.executable, cwd=str(tmp_path))
    findings, total = find(runner, Options(seeds=4))
    pm, pt = polluter.split("::")
    (f,) = findings
    assert f.kind is Kind.VICTIM and f.culprits == [f"test_{pm}.py::{pt}"]
    print(f"ESCALA 300 tests: {f.runs} corridas para minimizar entre {f.searched} previos (total {total})")
    assert f.runs < 30
