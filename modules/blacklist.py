import json
import logging
import sys
import typer
from datetime import datetime
from jsonschema import validate, ValidationError
from pathlib import Path
from time import sleep
from typing import Annotated
from typing import Optional

from api import restapi

BLACKLIST_SCHEMA = """
{
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "properties": {
        "dynamic": {
            "type": "array",
            "items": {
                "anyOf": [
                    {
                        "$ref": "#/$defs/addrEntry"
                    },
                    {
                        "$ref": "#/$defs/rangeEntry"
                    }
                ]
            }
        }
    },
    "required": [
        "dynamic"
    ],
    "additionalProperties": false,
    "$defs": {
        "addrEntry": {
            "type": "object",
            "properties": {
                "ip": {
                    "description": "The IP address to add to the blacklist",
                    "type": "string"
                },
                "duration_s": {
                    "description": "The duration (in seconds) that the entry should remain on the blacklist",
                    "type": "integer"
                }
            },
            "required": [
                "ip",
                "duration_s"
            ],
            "additionalProperties": false
        },
        "rangeEntry": {
            "type": "object",
            "properties": {
                "start_ip": {
                    "description": "The lower bound of the IP range to add to the blacklist",
                    "type": "string"
                },
                "end_ip": {
                    "description": "The upper bound of the IP range to add to the blacklist",
                    "type": "string"
                },
                "duration_s": {
                    "description": "The duration (in seconds) that the entry should remain on the blacklist",
                    "type": "integer"
                }
            },
            "required": [
                "start_ip",
                "end_ip",
                "duration_s"
            ],
            "additionalProperties": false
        }
    },
    "examples": [
        {
            "dynamic": [
                {
                    "ip": "192.0.0.8",
                    "duration_s": 3600
                },
                {
                    "start_ip": "198.51.100.1",
                    "end_ip": "198.51.100.254",
                    "duration_s": 3600
                }
            ]
        }
    ]
}
"""

logger = logging.getLogger(__name__)

app = typer.Typer()


def check_target_fmt(targets: Optional[list[str]]) -> Optional[list[str]]:
    # TODO: Implement client-side validation for IPv4 and IPv6 addresses and
    # ranges (slippery slope).
    if not targets:
        return None
    return targets


def check_date_fmt(date: Optional[str]) -> Optional[str]:
    if not date:
        return None
    try:
        datetime.strptime(date, "%a, %d %b %Y %H:%M:%S %Z")
    except ValueError:
        raise typer.BadParameter(
            f"Invalid date format: {date} (expected ISO: 'Thu, 01 Jan 2026 00:00:00 GMT')"
        )
    return date

def print_blacklist(dynamic: list, static: list):
    print(
        "IP or range".ljust(32)
        + "Duration".ljust(10)
        + "End".ljust(21)
        + "Type".ljust(10)
    )
    if len(dynamic) == 0 and len(static) == 0:
        print("No content")
    for item in dynamic:
        duration = str(item["duration_s"])
        end = item["end"]
        if "ip" in item.keys():
            address = item["ip"]
            print(
                address.ljust(32)
                + duration.ljust(10)
                + end.ljust(21)
                + "dynamic".ljust(10)
            )
        else:
            address_range = item["start_ip"] + "-" + item["end_ip"]
            print(
                address_range.ljust(32)
                + duration.ljust(10)
                + end.ljust(21)
                + "dynamic".ljust(10)
            )
    for item in static:
        duration = str(item["duration_s"])
        end = item["end"]
        if "ip" in item.keys():
            address = item["ip"]
            print(
                address.ljust(32)
                + duration.ljust(10)
                + end.ljust(21)
                + "static".ljust(10)
            )
        else:
            address_range = item["start_ip"] + "-" + item["end_ip"]
            print(
                address_range.ljust(32)
                + duration.ljust(10)
                + end.ljust(21)
                + "static".ljust(10)
            )

@app.command(name="show", help="Show the current blacklist.")
def blacklist_show(
    ctx: typer.Context,
    if_modified_since: Annotated[
        Optional[str],
        typer.Option(
            "--if-modified-since",
            help="Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has been modified since the specified date.",
            metavar="<date>",
            callback=check_date_fmt,
        ),
    ] = None,
):
    logger.debug(f"")
    headers = {}
    if if_modified_since:
        headers["If-Modified-Since"] = if_modified_since
    res = restapi.call(
        ctx,
        method="GET",
        route="/banned-ip-list/addresses",
        headers=headers
    )
    if not res:
        sys.exit(1)
    else:
        logger.debug(json.dumps(res))
    if ctx.obj["json"]:
        print(json.dumps(res))
        sys.exit(0)
    d = res["result"]["value"]["dynamic"]
    s = res["result"]["value"]["static"]
    print_blacklist(dynamic=d, static=s)


@app.command(
    name="search",
    help="Search for IP address(es) or range(s) on the blacklist.",
    no_args_is_help=True,
)
def blacklist_search(
    ctx: typer.Context,
    targets: Annotated[
        list[str],
        typer.Option(
            "--addr",
            help="IP address or range to find on the blacklist (can be used multiple times).",
            metavar="<addr|range>",
            callback=check_target_fmt,
        ),
    ],
    if_modified_since: Annotated[
        Optional[str],
        typer.Option(
            "--if-modified-since",
            help="Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has been modified since the specified date.",
            metavar="<date>",
            callback=check_date_fmt,
        ),
    ] = None,
):
    logger.debug(f"{targets=}")
    headers = {}
    if if_modified_since:
        headers["If-Modified-Since"] = if_modified_since
    hits_dynamic = []
    hits_static = []
    for target in targets:
        res = restapi.call(
            ctx,
            method="GET",
            route=f"/banned-ip-list/addresses/{target}",
            headers=headers,
            _ignore_http_404=True, # the API returns HTTP 404 if there is no result, and restapi.call() logs it as an error
        )
        if not res:
            continue
        else:
            logger.debug(json.dumps(res))
        if ctx.obj["json"]:
            print(json.dumps(res))
        try:
            hits_dynamic.append(res["result"]["value"]["dynamic"][0])
        except (KeyError, IndexError):
            pass
        try:
            hits_static.append(res["result"]["value"]["static"][0])
        except (KeyError, IndexError):
            pass
    if ctx.obj["json"]:
        sys.exit(0)
    if hits_dynamic or hits_static:
        print_blacklist(dynamic=hits_dynamic, static=hits_static)
    else:
        print("No result")


@app.command(
    name="add",
    help="Add IP address(es) or range(s) to the blacklist.",
    no_args_is_help=True,
)
def blacklist_add(
    ctx: typer.Context,
    targets: Annotated[
        list[str],
        typer.Option(
            "--addr",
            help="IP address or range to add to the blacklist (can be used multiple times).",
            metavar="<addr|range>",
            callback=check_target_fmt,
        ),
    ],
    duration: Annotated[
        int,
        typer.Option(
            "--duration",
            help="Duration (in seconds) before the address is removed from the blacklist. This option is applied to all <addr|range>.",
            metavar="<duration>",
        ),
    ],
    if_unmodified_since: Annotated[
        Optional[str],
        typer.Option(
            "--if-unmodified-since",
            help="Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has not been modified since the specified date.",
            metavar="<date>",
            callback=check_date_fmt,
        ),
    ] = None,
):
    logger.debug(f"{targets=} {duration=} {if_unmodified_since=}")
    headers = {}
    if if_unmodified_since:
        headers["If-Unmodified-Since"] = if_unmodified_since
    data = {}
    data["duration_s"] = duration
    for idx, target in enumerate(targets):
        res = restapi.call(
            ctx,
            method="PUT",
            route=f"/banned-ip-list/addresses/{target}",
            headers=headers,
            data=data,
        )
        logger.debug(json.dumps(res))
        if ctx.obj["json"]:
            print(json.dumps(res))
        else:
            print(f"{target} has been added on the blacklist for {duration} seconds")
        if idx < len(targets)-1:
            sleep(0.1) # we need to wait between restapi.call() or else we get http 429 (too many requests)

@app.command(
    name="remove",
    help="Remove IP address(es) or range(s) from the blacklist.",
    no_args_is_help=True,
)
def blacklist_remove(
    ctx: typer.Context,
    targets: Annotated[
        list[str],
        typer.Option(
            "--addr",
            help="IP address or range to remove from the blacklist (can be used multiple times).",
            metavar="<addr|range>",
            callback=check_target_fmt,
        ),
    ],
):
    logger.debug(f"{targets=}")
    err = False
    for idx, target in enumerate(targets):
        res = restapi.call(
            ctx,
            method="DELETE",
            route=f"/banned-ip-list/addresses/{target}",
            _hdr_remove_content_length=True,
        )
        if not isinstance(res, dict):
            # this route will return an empty response on success so we need to
            # check for a None type explicitely
            err = True
            continue
        else:
            logger.debug("http 204 (no content)")
        if ctx.obj["json"]:
            print("http 204 (no content)")
        else:
            print(f"{target} has been removed from the blacklist")
        if idx < len(targets)-1:
            sleep(0.1) # we need to wait between restapi.call() or else we get http 429 (too many requests)
    sys.exit(0) if not err else sys.exit(1)

@app.command(
    name="import",
    help="Import a new blacklist.",
    no_args_is_help=True,
)
def blacklist_import(
    ctx: typer.Context,
    path: Annotated[
        Path,
        typer.Argument(
            help="Path to a JSON file representing the new blacklist (see README.md and schema.json for more information).",
            metavar="<path>",
            exists=True,
            file_okay=True,
            dir_okay=False,
            readable=True,
            resolve_path=True,
        ),
    ],
    if_unmodified_since: Annotated[
        Optional[str],
        typer.Option(
            "--if-unmodified-since",
            help="Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has not been modified since the specified date.",
            metavar="<date>",
            callback=check_date_fmt,
        ),
    ] = None,
    dry_run: Annotated[
        Optional[bool],
        typer.Option(
            "--dry-run",
            help="Run a JSON schema validation instead of calling the API.",
            metavar="",
        ),
    ] = False,
):

    def _sanatize_before_import(data: dict) -> dict:
        # The "static" and "end" keys are present in the response of
        # blacklist_export() but not expected in blacklist_import(), therefore
        # we make sure they are removed before we send data to the API.
        if "static" in data.keys():
            data.pop("static")
        for i, entry in enumerate(data["dynamic"]):
            if "end" in entry.keys():
                data["dynamic"][i].pop("end")
        return data

    logger.debug(f"path='{str(path)}' {if_unmodified_since=} {dry_run=}")

    try:
        with open(path, "r") as f:
            data = json.load(f)
            data = _sanatize_before_import(data)
            validate(instance=data, schema=json.loads(BLACKLIST_SCHEMA))
    except json.JSONDecodeError:
        logger.error(f"Unable to decode {str(path)} (bad JSON format)")
        sys.exit(1)
    except ValidationError:
        logger.error(f"JSON schema validation failed")
        sys.exit(1)

    if dry_run:
        # If the --json option is used, the dry-run returns the data that passed
        # JSON schema validation.
        print(json.dumps(data))
        sys.exit(0) 

    headers = {}
    if if_unmodified_since:
        headers["If-Unmodified-Since"] = if_unmodified_since
    res = restapi.call(
        ctx,
        method="PUT",
        route="/banned-ip-list/addresses",
        headers=headers,
        data=data
    )
    if ctx.obj["json"]:
        print(json.dumps(res))
    else:
        print("OK")

@app.command(
    name="export",
    help="Export the current blacklist.",
    no_args_is_help=True,
)
def blacklist_export(
    ctx: typer.Context,
    path: Annotated[
        Path,
        typer.Argument(
            help="Write data to <path>.",
            metavar="<path>",
            writable=True,
            file_okay=True,
            dir_okay=False,
            readable=True,
            resolve_path=True,
        ),
    ],
    if_modified_since: Annotated[
        Optional[str],
        typer.Option(
            "--if-modified-since",
            help="Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist was modified since the specified date.",
            metavar="<date>",
            callback=check_date_fmt,
        ),
    ] = None,
):
    logger.debug(f"{path=} {if_modified_since=}")
    res = restapi.call(ctx, method="GET", route="/banned-ip-list/addresses")
    if not res:
        sys.exit(1)
    res = res["result"]["value"]
    with open(path, "w") as f:
        f.write(json.dumps(res, indent=4))
    if ctx.obj["json"]:
        print(json.dumps(res))
    else:
        print("OK")
