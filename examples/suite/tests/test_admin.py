from shopapp import config


def test_debug_endpoint():
    # Contaminador: activa el modo debug y no lo restaura.
    config.set_mode("debug")
    assert config.log_level() == "DEBUG"


def test_admin_requires_mode():
    assert config.MODE in {"prod", "debug", "staging"}


def test_admin_features_listing():
    assert sorted(config.FEATURES) == ["descuentos"]


def test_admin_noop():
    assert True
