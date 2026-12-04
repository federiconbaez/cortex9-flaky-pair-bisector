"""Modelo: resultados de corridas y hallazgos de dependencia de orden."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum


class Kind(StrEnum):
    """Tipo de dependencia de orden."""

    VICTIM = "víctima"  # pasa solo, falla después de un contaminador
    BRITTLE = "frágil"  # falla solo, pasa después de un preparador
    BROKEN = "roto"  # falla siempre, también solo


@dataclass(frozen=True)
class Run:
    """Una corrida: los tests en orden y cuáles fallaron."""

    order: tuple[str, ...]
    failed: frozenset[str]

    def prefix(self, test: str) -> list[str]:
        """Los tests que corrieron antes de `test`."""
        return list(self.order[: self.order.index(test)])


@dataclass
class Finding:
    """Un test que depende del orden y los tests mínimos que lo explican."""

    test: str
    kind: Kind
    culprits: list[str] = field(default_factory=list)
    runs: int = 0  # corridas usadas para clasificar, minimizar y confirmar este hallazgo
    searched: int = 0  # tests que corrieron antes en el orden que lo reprodujo (el espacio de búsqueda)
    confirmed: bool = False
    note: str = ""


def candidates(runs: list[Run]) -> list[str]:
    """Tests que fallaron en alguna corrida, en orden de aparición."""
    seen: dict[str, None] = {}
    for r in runs:
        for t in r.order:
            if t in r.failed:
                seen.setdefault(t, None)
    return list(seen)


def reproducing_run(runs: list[Run], test: str, *, failing: bool) -> Run | None:
    """La corrida con el prefijo más corto en la que `test` falló (o pasó, si failing es False)."""
    best: Run | None = None
    for r in runs:
        if test not in r.order or (test in r.failed) != failing:
            continue
        if best is None or r.order.index(test) < best.order.index(test):
            best = r
    return best
