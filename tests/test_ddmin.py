from flakypair.domain.ddmin import ddmin


def counting(pred):
    calls = []

    def f(subset):
        calls.append(tuple(subset))
        return pred(subset)

    return f, calls


def test_single_culprit_in_log_runs():
    items = [f"t{i}" for i in range(128)]
    f, calls = counting(lambda s: "t77" in s)
    assert ddmin(items, f, empty=False) == ["t77"]
    assert len(calls) <= 2 * 7 + 2
    assert len(set(calls)) == len(calls), "cada subconjunto se evalúa una sola vez"


def test_two_culprits_needed_together():
    items = list(range(40))
    assert ddmin(items, lambda s: 3 in s and 31 in s, empty=False) == [3, 31]


def test_keeps_original_order_and_is_one_minimal():
    items = ["a", "b", "c", "d", "e", "f"]
    pred = lambda s: {"e", "b"} <= set(s)  # noqa: E731
    got = ddmin(items, pred)
    assert got == ["b", "e"]
    for i in range(len(got)):
        assert not pred(got[:i] + got[i + 1 :])


def test_empty_and_trivial_cases():
    assert ddmin([], lambda s: True) == []
    assert ddmin(["x", "y"], lambda s: True) == []
    assert ddmin(["x"], lambda s: "x" in s) == ["x"]
    f, calls = counting(lambda s: "x" in s)
    ddmin(["x", "y"], f, empty=False)
    assert () not in calls, "con empty conocido no se evalúa la lista vacía"


def test_duplicate_values_are_distinct_items():
    assert ddmin(["a", "a", "b"], lambda s: s.count("a") == 2, empty=False) == ["a", "a"]
