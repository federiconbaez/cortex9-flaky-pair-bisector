import sys

import pytest

from flakypair.adapters.runner import PytestError, PytestRunner

SUITE = """
STATE = []

def test_a():
    STATE.append("a")

def test_b():
    assert "a" not in STATE

def test_c():
    pass
"""


@pytest.fixture
def suite(tmp_path):
    (tmp_path / "test_s.py").write_text(SUITE)
    return PytestRunner(python=sys.executable, cwd=str(tmp_path))


def test_collect_and_exact_order(suite):
    ids = suite.collect()
    assert ids == ["test_s.py::test_a", "test_s.py::test_b", "test_s.py::test_c"]
    r = suite.run(["test_s.py::test_c", "test_s.py::test_b"])
    assert r.order == ("test_s.py::test_c", "test_s.py::test_b") and not r.failed
    r = suite.run(["test_s.py::test_a", "test_s.py::test_b"])
    assert r.failed == {"test_s.py::test_b"}
    assert suite.calls == 2, "recolectar no cuenta"


def test_shuffle_is_deterministic(suite):
    a, b = suite.run_shuffled(3), suite.run_shuffled(3)
    assert a.order == b.order and sorted(a.order) == sorted(suite.collect())


def test_errors(suite, tmp_path):
    with pytest.raises(PytestError):
        suite.run(["test_s.py::no_existe"])
    (tmp_path / "test_roto.py").write_text("import modulo_que_no_existe\n")
    with pytest.raises(PytestError):
        suite.run_shuffled(1)
