import importlib
from time import sleep
from typer.testing import CliRunner

sns_rapi_cli = importlib.import_module("sns-rapi-cli")
cli = sns_rapi_cli.app

runner = CliRunner()

def test_blacklist_add():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "blacklist", "add", "--addr", "1.1.1.1", "--addr", "2.2.2.2-3.3.3.3", "--duration", "3600"])
    assert res.exit_code == 0

def test_blacklist_export():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "blacklist", "export", "blacklist.json"])
    assert res.exit_code == 0

def test_blacklist_remove():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "blacklist", "remove", "--addr", "1.1.1.1", "--addr", "2.2.2.2-3.3.3.3"])
    assert res.exit_code == 0

def test_blacklist_import():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "blacklist", "import", "blacklist.json"])
    assert res.exit_code == 0

def test_blacklist_show():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "blacklist", "show"])
    assert res.exit_code == 0

def test_blacklist_search():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "blacklist", "search", "--addr", "1.1.1.1"])
    assert res.exit_code == 0
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "blacklist", "search", "--addr", "2.2.2.2"])
    assert res.exit_code == 0