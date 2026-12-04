"""Corre pytest en un subproceso con el plugin de orden, usando el Python del proyecto."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
from collections.abc import Sequence
from pathlib import Path

import flakypair
from flakypair.domain.model import Run

PLUGIN = "flakypair.adapters.pytest_plugin"


class PytestError(RuntimeError):
    """pytest no pudo correr (error de uso, de recolección o interno)."""


class PytestRunner:
    """Implementa ports.TestRunner con subprocesos de pytest."""

    def __init__(self, args: Sequence[str] = (), python: str | None = None, cwd: str | None = None) -> None:
        self.args = list(args)
        self.python = python or shutil.which("python") or shutil.which("python3") or "python3"
        self.cwd = cwd
        self.calls = 0

    def _env(self) -> dict[str, str]:
        env = dict(os.environ)
        root = str(Path(flakypair.__file__).resolve().parent.parent)
        env["PYTHONPATH"] = root + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
        env.setdefault("PYTHONDONTWRITEBYTECODE", "1")
        return env

    def _pytest(self, extra: list[str]) -> subprocess.CompletedProcess[str]:
        cmd = [
            self.python,
            "-m",
            "pytest",
            "-p",
            PLUGIN,
            "-p",
            "no:cacheprovider",
            "-p",
            "no:randomly",
            "-q",
            *extra,
            *self.args,
        ]
        self.calls += 1
        return subprocess.run(cmd, cwd=self.cwd, env=self._env(), capture_output=True, text=True, check=False)

    def collect(self) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            out = Path(d, "ids")
            p = self._pytest(["--collect-only", f"--flakypair-collect={out}"])
            if p.returncode not in (0, 5) or not out.exists():
                raise PytestError(
                    f"falló la recolección (código {p.returncode}):\n{p.stdout[-2000:]}{p.stderr[-2000:]}"
                )
            self.calls -= 1  # recolectar no cuenta como corrida
            return [line for line in out.read_text().splitlines() if line]

    def _run(self, extra: list[str]) -> Run:
        with tempfile.TemporaryDirectory() as d:
            report = Path(d, "report.json")
            p = self._pytest([*extra, f"--flakypair-report={report}"])
            if p.returncode not in (0, 1) or not report.exists():
                raise PytestError(
                    f"pytest terminó con código {p.returncode}:\n{p.stdout[-2000:]}{p.stderr[-2000:]}"
                )
            data = json.loads(report.read_text())
            return Run(order=tuple(data["order"]), failed=frozenset(data["failed"]))

    def run(self, order: Sequence[str]) -> Run:
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "order")
            f.write_text("".join(t + "\n" for t in order))
            return self._run([f"--flakypair-order={f}"])

    def run_shuffled(self, seed: int) -> Run:
        return self._run([f"--flakypair-shuffle={seed}"])
