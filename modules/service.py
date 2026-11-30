import json
import logging
import sys
import typer

from api import restapi

logger = logging.getLogger(__name__)

app = typer.Typer()


@app.command(name="status", help="Get the API status.")
def service_status(ctx: typer.Context):
    res = restapi.call(ctx, method="GET", route="/health")
    if not res:
        sys.exit(1)
    else:
        logger.debug(json.dumps(res))
    if ctx.obj["json"]:
        print(json.dumps(res))
    else:
        print(res["result"]["value"])


@app.command(name="version", help="Get the API version.")
def service_version(ctx: typer.Context):
    res = restapi.call(ctx, method="GET", route="/version")
    if not res:
        sys.exit(1)
    else:
        logger.debug(json.dumps(res))
    if ctx.obj["json"]:
        print(json.dumps(res))
    else:
        major = res["result"]["value"]["major"]
        minor = res["result"]["value"]["minor"]
        print(f"{major}.{minor}")
