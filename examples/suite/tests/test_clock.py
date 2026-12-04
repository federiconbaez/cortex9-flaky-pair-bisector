from shopapp import clock


def test_now_is_recent():
    # Víctima: falla si antes corrió test_freeze_time_for_invoice, que reemplazó clock.now sin restaurarlo.
    assert clock.now() > 1_600_000_000


def test_elapsed_non_negative():
    start = clock.now()
    assert clock.elapsed(start) >= 0


def test_elapsed_with_monkeypatch(monkeypatch):
    monkeypatch.setattr(clock, "now", lambda: 100.0)
    assert clock.elapsed(40.0) == 60.0
