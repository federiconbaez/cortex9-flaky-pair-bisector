import json
import os
from pathlib import Path

from flakypair.cli import main

SUITE = Path(__file__).resolve().parent.parent / "examples" / "suite"


def test_find_json_on_example(capsys, monkeypatch):
    monkeypatch.chdir(SUITE)
    code = main(["find", "--json", "--seeds", "4"])
    out = json.loads(capsys.readouterr().out)
    assert code == 1
    kinds = {f["test"].split("::")[1]: f["kind"] for f in out["findings"]}
    assert kinds.get("test_default_mode_is_prod") == "victim"
    assert out["runs"] > 0


def test_target_text_and_errors(capsys, monkeypatch, tmp_path):
    monkeypatch.chdir(SUITE)
    code = main(["find", "--seeds", "0", "--target", "tests/test_payments.py::test_card_fee"])
    out = capsys.readouterr().out
    assert (
        code == 1
        and "FRÁGIL" in out
        and "lo prepara: tests/test_bootstrap.py::test_register_builtin_payments" in out
    )
    assert main(["find", "--max-runs", "2"]) == 2
    assert main(["nada"]) == 2
    assert main(["--help"]) == 0
    monkeypatch.chdir(tmp_path)
    (tmp_path / "test_ok.py").write_text("def test_x():\n    pass\n")
    assert main(["find", "--seeds", "2"]) == 0
    assert "0 dependencias de orden en 3 corridas" in capsys.readouterr().out
    assert os.getcwd() == str(tmp_path)


def test_pytest_args_are_forwarded(capsys, monkeypatch):
    monkeypatch.chdir(SUITE)
    assert main(["find", "--seeds", "2", "--", "tests/test_misc.py"]) == 0
