from flakypair.domain.model import Run, candidates, reproducing_run


def test_candidates_and_reproducing_run():
    r1 = Run(order=("a", "b", "v", "c"), failed=frozenset({"v"}))
    r2 = Run(order=("v", "a", "b", "c"), failed=frozenset())
    r3 = Run(order=("b", "v", "c", "a"), failed=frozenset({"v", "a"}))
    assert candidates([r1, r2, r3]) == ["v", "a"]
    assert reproducing_run([r1, r2, r3], "v", failing=True) is r3  # prefijo más corto
    assert reproducing_run([r1, r2, r3], "v", failing=False) is r2
    assert reproducing_run([r1], "v", failing=False) is None
    assert r1.prefix("v") == ["a", "b"]
