import pytest
from shopapp import registry


def test_card_fee():
    # Frágil: solo pasa si antes corrió test_register_builtin_payments, que llena el registro.
    assert registry.fee("tarjeta", 1000) == 35.0


def test_unknown_payment_raises():
    with pytest.raises(KeyError):
        registry.fee("trueque", 10)


def test_payments_is_dict():
    assert isinstance(registry.PAYMENTS, dict)
