import pytest

from flakypair.app import BudgetExceeded, Options, find
from flakypair.domain.model import Kind

from .fakes import FakeRunner


def test_finds_victim_brittle_and_broken():
    tests = [f"t{i:03d}" for i in range(200)]
    r = FakeRunner(tests, polluters={"t150": {"t020"}}, setters={"t010": "t180"}, broken={"t199"})
    findings, runs = find(r, Options(seeds=6))
    by = {f.test: f for f in findings}
    assert by["t150"].kind is Kind.VICTIM and by["t150"].culprits == ["t020"] and by["t150"].confirmed
    assert by["t010"].kind is Kind.BRITTLE and by["t010"].culprits == ["t180"] and by["t010"].confirmed
    assert by["t199"].kind is Kind.BROKEN and by["t199"].culprits == []
    assert by["t150"].runs < 30 and by["t010"].runs < 30
    assert runs == r.calls


def test_two_alternative_polluters_reports_one():
    tests = [f"t{i}" for i in range(30)]
    r = FakeRunner(tests, polluters={"t0": {"t5", "t9"}})
    findings, _ = find(r, Options(seeds=4))
    (f,) = findings
    assert len(f.culprits) == 1 and f.culprits[0] in {"t5", "t9"}


def test_target_and_budget():
    tests = [f"t{i}" for i in range(50)]
    r = FakeRunner(tests, polluters={"t1": {"t40"}})
    findings, _ = find(r, Options(seeds=0, target="t1"))
    assert findings[0].kind is Kind.VICTIM and findings[0].note  # el orden original no lo hizo fallar
    with pytest.raises(BudgetExceeded):
        find(r, Options(seeds=10, max_runs=3))


def test_no_order_dependence():
    findings, runs = find(FakeRunner([f"t{i}" for i in range(20)]), Options(seeds=3))
    assert findings == [] and runs == 4
