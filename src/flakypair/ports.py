"""Puertos: correr tests de pytest en un orden exacto e informar hallazgos."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from flakypair.domain.model import Finding, Run


class TestRunner(Protocol):
    """Corre tests de pytest."""

    def collect(self) -> list[str]:
        """Los ids de los tests, en el orden de recolección."""
        ...

    def run(self, order: Sequence[str]) -> Run:
        """Corre exactamente estos tests, en este orden."""
        ...

    def run_shuffled(self, seed: int) -> Run:
        """Corre la suite completa en un orden barajado con la semilla."""
        ...


class Report(Protocol):
    """Escribe los hallazgos."""

    def write(self, findings: Sequence[Finding], runs: int) -> str: ...
