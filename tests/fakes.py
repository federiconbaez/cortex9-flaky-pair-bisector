"""Un corredor simulado: reglas de contaminación sobre una lista de tests, sin pytest."""

from __future__ import annotations

import random
from collections.abc import Sequence

from flakypair.domain.model import Run


class FakeRunner:
    def __init__(self, tests, polluters=None, setters=None, broken=()):
        self.tests = list(tests)
        self.polluters = polluters or {}  # víctima -> conjunto de contaminadores (basta uno)
        self.setters = setters or {}  # frágil -> preparador necesario
        self.broken = set(broken)
        self.calls = 0

    def collect(self) -> list[str]:
        return list(self.tests)

    def _exec(self, order: Sequence[str]) -> Run:
        self.calls += 1
        failed, seen = set(), set()
        for t in order:
            if t in self.broken:
                failed.add(t)
            if t in self.polluters and seen & self.polluters[t]:
                failed.add(t)
            if t in self.setters and self.setters[t] not in seen:
                failed.add(t)
            seen.add(t)
        return Run(order=tuple(order), failed=frozenset(failed))

    def run(self, order: Sequence[str]) -> Run:
        return self._exec(order)

    def run_shuffled(self, seed: int) -> Run:
        order = list(self.tests)
        random.Random(seed).shuffle(order)
        return self._exec(order)
