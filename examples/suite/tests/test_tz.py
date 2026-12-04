import os

from shopapp import tz


def test_default_timezone_is_local():
    # Víctima: falla si antes corrió test_report_in_utc, que deja SHOP_TZ=UTC en el entorno.
    assert tz.is_local()


def test_tz_override_with_monkeypatch(monkeypatch):
    monkeypatch.setenv("SHOP_TZ", "Europe/Madrid")
    assert tz.current() == "Europe/Madrid"


def test_tz_name_not_empty():
    assert tz.current()


def test_tz_restored_manually():
    old = os.environ.get("SHOP_TZ")
    os.environ["SHOP_TZ"] = "Asia/Tokyo"
    try:
        assert not tz.is_local()
    finally:
        if old is None:
            del os.environ["SHOP_TZ"]
        else:
            os.environ["SHOP_TZ"] = old
