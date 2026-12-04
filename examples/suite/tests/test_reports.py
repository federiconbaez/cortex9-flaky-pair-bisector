import os

from shopapp import tz


def test_report_in_utc():
    # Contaminador: fija la zona horaria del proceso y no la restaura.
    os.environ["SHOP_TZ"] = "UTC"
    assert tz.current() == "UTC"


def test_report_header():
    assert "Reporte".lower() == "reporte"


def test_report_columns():
    assert len(["fecha", "total", "medio"]) == 3


def test_report_empty_rows():
    assert list(filter(None, [])) == []
