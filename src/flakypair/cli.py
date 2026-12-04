"""CLI de flakypair."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

from flakypair.adapters.report import JsonReport, TextReport
from flakypair.adapters.runner import PytestError, PytestRunner
from flakypair.app import BudgetExceeded, Options, find
from flakypair.domain.model import Kind

EPILOG = """códigos de salida: 0 no hay dependencias de orden, 1 se encontraron, 2 error de uso o de pytest.
Todo lo que va después de -- se le pasa a pytest (rutas, -k, -m, opciones del proyecto)."""


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="flakypair",
        description="Encuentra el par mínimo de tests de pytest que se "
        "contaminan según el orden, con delta debugging.",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser(
        "find",
        help="descubrir, clasificar y minimizar",
        epilog=EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    f.add_argument("--seeds", type=int, default=8, help="órdenes barajados para descubrir (por defecto 8)")
    f.add_argument("--target", help="explicar solo este test (id de pytest) en vez de descubrir")
    f.add_argument("--max-runs", type=int, default=300, help="máximo de corridas de pytest (por defecto 300)")
    f.add_argument("--python", help="intérprete del proyecto (por defecto, el python del PATH)")
    f.add_argument("--json", action="store_true", help="salida JSON")
    f.add_argument("pytest_args", nargs=argparse.REMAINDER, help="argumentos para pytest, después de --")
    return p


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = parser().parse_args(argv)
    except SystemExit as e:
        return 0 if e.code == 0 else 2
    extra = [a for a in args.pytest_args if a != "--"] if args.pytest_args else []
    runner = PytestRunner(extra, python=args.python)
    try:
        findings, runs = find(runner, Options(seeds=args.seeds, target=args.target, max_runs=args.max_runs))
    except (PytestError, BudgetExceeded) as e:
        print(f"flakypair: {e}", file=sys.stderr)
        return 2
    out = JsonReport() if args.json else TextReport()
    sys.stdout.write(out.write(findings, runs))
    return 1 if any(f.kind is not Kind.BROKEN and f.culprits for f in findings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
