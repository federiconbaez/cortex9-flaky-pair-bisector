from shopapp import cart, config


def test_total():
    assert cart.total([1.5, 2.25]) == 3.75


def test_total_empty():
    assert cart.total([]) == 0


def test_discount():
    assert cart.discounted([100], 10) == 90


def test_discount_zero():
    assert cart.discounted([50, 50], 0) == 100


def test_discount_disabled_restores(monkeypatch):
    # Inocente: toca el mismo estado que otros tests, pero con monkeypatch se restaura.
    monkeypatch.setitem(config.FEATURES, "descuentos", False)
    assert cart.discounted([100], 10) == 100


def test_rounding():
    assert cart.total([0.1, 0.2]) == 0.3
