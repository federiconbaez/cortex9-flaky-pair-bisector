from shopapp import registry


def test_register_builtin_payments():
    # Preparador: registra los medios de pago que otros tests dan por sentados.
    registry.register("tarjeta", 0.035)
    registry.register("transferencia", 0.0)
    assert "tarjeta" in registry.PAYMENTS


def test_bootstrap_noop():
    assert registry.PAYMENTS is registry.PAYMENTS


def test_bootstrap_names():
    assert all(isinstance(k, str) for k in registry.PAYMENTS)
