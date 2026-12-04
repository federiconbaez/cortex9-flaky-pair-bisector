from shopapp import clock


def test_freeze_time_for_invoice():
    # Contaminador: congela el reloj asignando el atributo a mano, sin monkeypatch.
    clock.now = lambda: 0.0
    assert clock.elapsed(0.0) == 0.0


def test_invoice_number_format():
    assert f"{42:08d}" == "00000042"


def test_invoice_lines():
    assert sum([1, 2, 3]) == 6


def test_invoice_currency():
    assert "ARS".isupper()
