from shopapp import config


def test_default_mode_is_prod():
    # Víctima: falla si antes corrió test_debug_endpoint, que deja MODE en "debug".
    assert config.MODE == "prod"


def test_log_level_follows_mode(monkeypatch):
    monkeypatch.setattr(config, "MODE", "debug")
    assert config.log_level() == "DEBUG"


def test_features_have_descuentos():
    assert "descuentos" in config.FEATURES


def test_set_mode_roundtrip():
    old = config.MODE
    try:
        config.set_mode("staging")
        assert config.MODE == "staging"
    finally:
        config.set_mode(old)
