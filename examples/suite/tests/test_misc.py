import pytest


@pytest.mark.parametrize("n", [1, 2, 3, 4])
def test_square(n):
    assert n * n == n**2


def test_strings():
    assert "mate".upper() == "MATE"


def test_lists():
    assert sorted([3, 1, 2]) == [1, 2, 3]
