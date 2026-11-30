import importlib
import json
from time import sleep
from typer.testing import CliRunner

sns_rapi_cli = importlib.import_module("sns-rapi-cli")
cli = sns_rapi_cli.app

runner = CliRunner()

def test_service_status():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "service", "status"])
    assert res.exit_code == 0
    api_response = json.loads(res.output) # type: ignore
    assert api_response["success"] == True
    assert api_response["result"]["code"] == "ESUCCESS"
    assert api_response["result"]["value"] == "Service is running."

def test_service_version():
    sleep(0.1)
    res = runner.invoke(cli, ["--json", "service", "version"])
    assert res.exit_code == 0
    api_response = json.loads(res.output) # type: ignore
    assert api_response["success"] == True
    assert api_response["result"]["code"] == "ESUCCESS"
    assert api_response["result"]["value"] == {'major': 1, 'minor': 0}