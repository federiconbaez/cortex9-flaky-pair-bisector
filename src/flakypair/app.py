"""Orquestación: descubrir tests que dependen del orden, clasificarlos y minimizar a sus culpables."""

from __future__ import annotations

from dataclasses import dataclass

from flakypair.domain.ddmin import ddmin
from flakypair.domain.model import Finding, Kind, Run, candidates, reproducing_run
from flakypair.ports import TestRunner


class BudgetExceeded(RuntimeError):
    """Se alcanzó el máximo de corridas."""


@dataclass
class Options:
    seeds: int = 8
    target: str | None = None
    max_runs: int = 300


class _Counted:
    def __init__(self, runner: TestRunner, budget: int) -> None:
        self.runner, self.budget, self.total = runner, budget, 0

    def _tick(self) -> None:
        if self.total >= self.budget:
            raise BudgetExceeded(f"se alcanzó el máximo de {self.budget} corridas")
        self.total += 1

    def run(self, order: list[str]) -> Run:
        self._tick()
        return self.runner.run(order)

    def shuffled(self, seed: int) -> Run:
        self._tick()
        return self.runner.run_shuffled(seed)


def discover(runner: TestRunner, opts: Options, counted: _Counted) -> list[Run]:
    """Orden original y órdenes barajados con semillas 1..seeds."""
    runs = [counted.run(runner.collect())]
    for seed in range(1, opts.seeds + 1):
        runs.append(counted.shuffled(seed))
    return runs


def explain(test: str, runs: list[Run], counted: _Counted) -> Finding:
    """Clasifica un candidato y minimiza a sus culpables."""
    start = counted.total
    alone = test in counted.run([test]).failed
    if not alone:
        kind, rr = Kind.VICTIM, reproducing_run(runs, test, failing=True)
    else:
        kind, rr = Kind.BRITTLE, reproducing_run(runs, test, failing=False)
    if rr is None:
        k = Kind.BROKEN if alone else Kind.VICTIM
        note = "" if alone else "no falló en ninguna corrida registrada"
        return Finding(test=test, kind=k, runs=counted.total - start, note=note)

    def reproduces(prefix: list[str]) -> bool:
        failed = test in counted.run([*prefix, test]).failed
        return failed if kind is Kind.VICTIM else not failed

    prefix = rr.prefix(test)
    if not reproduces(prefix):
        return Finding(
            test=test,
            kind=kind,
            runs=counted.total - start,
            note="el orden que lo mostró no lo reproduce: puede ser inestable por otra causa",
        )
    culprits = ddmin(prefix, reproduces, empty=False)
    confirmed = reproduces(culprits) and (test in counted.run([test]).failed) == alone
    return Finding(
        test=test,
        kind=kind,
        culprits=culprits,
        runs=counted.total - start,
        confirmed=confirmed,
        searched=len(prefix),
    )


def find(runner: TestRunner, opts: Options) -> tuple[list[Finding], int]:
    """Devuelve los hallazgos y el total de corridas."""
    counted = _Counted(runner, opts.max_runs)
    runs = discover(runner, opts, counted)
    targets = [opts.target] if opts.target else candidates(runs)
    findings = [explain(t, runs, counted) for t in targets]
    return findings, counted.total
