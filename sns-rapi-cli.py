#!/usr/bin/env python3

import configparser
import logging
import logging.handlers
import sys
import typer
import urllib3
from pathlib import Path
from typing import Annotated
from typing import Optional

from modules import blacklist
from modules import service

APP_VERSION = "1.0"
APP_NAME = "sns-rapi-cli"

# -----------------------------------------------
# Default configuration
# -----------------------------------------------

DEFAULT_CONFIG_RESTAPI_HOSTNAME = None
DEFAULT_CONFIG_RESTAPI_PORT = 443
DEFAULT_CONFIG_RESTAPI_TIMEOUT = 3
DEFAULT_CONFIG_RESTAPI_KEY = None
DEFAULT_CONFIG_RESTAPI_CACERT = None
DEFAULT_CONFIG_RESTAPI_INSECURE = False
DEFAULT_CONFIG_RESTAPI_JSON = False
DEFAULT_CONFIG_DEBUG_STATE = False
DEFAULT_CONFIG_DEBUG_LOGFILE = f"{APP_NAME}.log"
DEFAULT_CONFIG_DEBUG_LOGSIZE = 20
DEFAULT_CONFIG_SYSLOG_STATE = "0"
DEFAULT_CONFIG_SYSLOG_SERVER = "localhost"
DEFAULT_CONFIG_SYSLOG_PORT = 514
DEFAULT_CONFIG_SYSLOG_PROTOCOL = 2 # 1 = TCP, 2 = UDP (see socket.SocketKind)

config = configparser.ConfigParser(inline_comment_prefixes="#")
config.read("config.ini")

# -----------------------------------------------
# Logging configuration
# -----------------------------------------------

# The urllib3 logger is disabled to avoid warnings related to security issues,
# such as disabling server certificate validation.
logging.getLogger("urllib3").propagate = False

# The root logger level is first set to INFO. Debugging is enabled (if set) when
# parsing the command-line.
root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)

defaultLoggingFormatter = logging.Formatter(
    fmt="[%(asctime)s] [%(levelname)-7s] %(name)s:%(funcName)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S %z"
)

consoleHandler = logging.StreamHandler(stream=sys.stdout)
consoleHandler.setLevel(logging.DEBUG)
consoleHandler.setFormatter(defaultLoggingFormatter)

root_logger.addHandler(consoleHandler)

rotatingFileHandler = logging.handlers.RotatingFileHandler(
    filename=str(
        config.get("debug", "logfile", fallback=DEFAULT_CONFIG_DEBUG_LOGFILE)
    ),
    maxBytes=int(
        config.get("debug", "logsize", fallback=DEFAULT_CONFIG_DEBUG_LOGSIZE)
    )
    * 1000000,
)
rotatingFileHandler.setLevel(logging.DEBUG)
rotatingFileHandler.setFormatter(defaultLoggingFormatter)

if config.get("debug", "state", fallback=DEFAULT_CONFIG_DEBUG_STATE):
    root_logger.addHandler(rotatingFileHandler)

syslogHandler = logging.handlers.SysLogHandler(
    address=(
        str(config.get("syslog", "server", fallback=DEFAULT_CONFIG_SYSLOG_SERVER)),
        int(config.get("syslog", "port", fallback=DEFAULT_CONFIG_SYSLOG_PORT)),
    ),
    socktype=int(config.get("syslog", "proto", fallback=DEFAULT_CONFIG_SYSLOG_PROTOCOL)),  # type: ignore
)
syslogHandler.append_nul = False
syslogHandler.setLevel(logging.DEBUG)
syslogHandler.setFormatter(defaultLoggingFormatter)

if config.get("syslog", "state", fallback=DEFAULT_CONFIG_SYSLOG_STATE) == "1":
    root_logger.addHandler(syslogHandler)

logger = logging.getLogger(APP_NAME)

# -----------------------------------------------
# Main parser
# -----------------------------------------------

app = typer.Typer(add_completion=False)
app.add_typer(
    service.app,
    name="service",
    help="Get information about the API.",
    no_args_is_help=True,
)
app.add_typer(
    blacklist.app,
    name="blacklist",
    help="Monitor and manage the IP blacklist.",
    no_args_is_help=True,
)


def show_version(flag: Optional[bool]):
    if flag:
        print(APP_VERSION)
        raise typer.Exit(0)


@app.callback(no_args_is_help=True)
def main(
    ctx: typer.Context,
    hostname: Annotated[
        str,
        typer.Option(
            "--hostname",
            help="The hostname must match the CN or SAN (ALTNAMES) of the certificate.",
            default_factory=lambda: config.get(
                "restapi", "hostname", fallback=DEFAULT_CONFIG_RESTAPI_HOSTNAME
            ),
            envvar="SNS_RAPI_CLI_HOSTNAME",
            show_default=False,
            show_envvar=False,
            metavar="<hostname>",
        ),
    ],
    port: Annotated[
        int,
        typer.Option(
            "--port",
            help=f"The listening port of the API. \\[default: {DEFAULT_CONFIG_RESTAPI_PORT}]",
            default_factory=lambda: config.get(
                "restapi", "port", fallback=DEFAULT_CONFIG_RESTAPI_PORT
            ),
            envvar="SNS_RAPI_CLI_PORT",
            show_default=False,
            show_envvar=False,
            metavar="<port>",
        ),
    ],
    timeout: Annotated[
        int,
        typer.Option(
            "--timeout",
            help=f"The delay (in seconds) before timing out. \\[default: {DEFAULT_CONFIG_RESTAPI_TIMEOUT}]",
            default_factory=lambda: config.get(
                "restapi", "timeout", fallback=DEFAULT_CONFIG_RESTAPI_TIMEOUT
            ),
            envvar="SNS_RAPI_CLI_TIMEOUT",
            show_default=False,
            show_envvar=False,
            metavar="<timeout>",
        ),
    ],
    key: Annotated[
        str,
        typer.Option(
            "--key",
            help="The key used to authenticate to the API.",
            default_factory=lambda: config.get(
                "restapi", "key", fallback=DEFAULT_CONFIG_RESTAPI_KEY
            ),
            envvar="SNS_RAPI_CLI_KEY",
            show_default=False,
            show_envvar=False,
            metavar="<key>",
        ),
    ],
    cacert: Annotated[
        str,
        typer.Option(
            "--cacert",
            help="The CA certificate (.pem) used to authenticate the firewall.",
            default_factory=lambda: config.get(
                "restapi", "cacert", fallback=DEFAULT_CONFIG_RESTAPI_CACERT
            ),
            envvar="SNS_RAPI_CLI_CACERT",
            show_default=False,
            show_envvar=False,
            metavar="<cacert>",
        ),
    ],
    insecure: Annotated[
        bool,
        typer.Option(
            "--insecure",
            help="Disable server certificate verification (do not use in production).",
            default_factory=lambda: config.get(
                "restapi", "insecure", fallback=DEFAULT_CONFIG_RESTAPI_INSECURE
            ),
            envvar="SNS_RAPI_CLI_INSECURE",
            show_default=False,
            show_envvar=False,
            metavar="",
        ),
    ],
    json: Annotated[
        bool,
        typer.Option(
            "--json",
            help="Print the raw HTTP reponse as a JSON-formatted string.",
            default_factory=lambda: config.get(
                "restapi", "json", fallback=DEFAULT_CONFIG_RESTAPI_JSON
            ),
            envvar="SNS_RAPI_CLI_JSON",
            show_default=False,
            show_envvar=False,
            metavar="",
        ),
    ],
    debug: Annotated[
        bool,
        typer.Option(
            "--debug",
            help="Enable debug.",
            default_factory=lambda: config.get(
                "debug", "state", fallback=DEFAULT_CONFIG_DEBUG_STATE
            ),
            envvar="SNS_RAPI_CLI_DEBUG_STATE",
            show_default=False,
            show_envvar=False,
        ),
    ],
    logfile: Annotated[
        Path,
        typer.Option(
            "--logfile",
            help=f"Write logs to <logfile>. \\[default: {DEFAULT_CONFIG_DEBUG_LOGFILE}]",
            default_factory=lambda: config.get(
                "debug", "logfile", fallback=DEFAULT_CONFIG_DEBUG_LOGFILE
            ),
            envvar="SNS_RAPI_CLI_DEBUG_LOGFILE",
            show_default=False,
            show_envvar=False,
            metavar="<logfile>",
        ),
    ],
    logsize: Annotated[
        int,
        typer.Option(
            "--logsize",
            help=f"Maximum size (in megabytes) before rotating the log file. \\[default: {DEFAULT_CONFIG_DEBUG_LOGSIZE}]",
            default_factory=lambda: config.get(
                "debug", "logsize", fallback=DEFAULT_CONFIG_DEBUG_LOGSIZE
            ),
            envvar="SNS_RAPI_CLI_DEBUG_LOGSIZE",
            show_default=False,
            show_envvar=False,
            metavar="<logsize>",
        ),
    ],
    syslog: Annotated[
        bool,
        typer.Option(
            "--syslog",
            help="Enable syslog (remote logging).",
            default_factory=lambda: config.get(
                "syslog", "state", fallback=DEFAULT_CONFIG_SYSLOG_STATE
            ),
            envvar="SNS_RAPI_CLI_SYSLOG_STATE",
            show_default=False,
            show_envvar=False,
            metavar="<syslog>",
        ),
    ],
    syslog_server: Annotated[
        str,
        typer.Option(
            "--syslog-server",
            help=f"Set the syslog server. \\[default: {DEFAULT_CONFIG_SYSLOG_SERVER}]",
            default_factory=lambda: config.get(
                "syslog", "server", fallback=DEFAULT_CONFIG_SYSLOG_SERVER
            ),
            envvar="SNS_RAPI_CLI_SYSLOG_SERVER",
            show_default=False,
            show_envvar=False,
            metavar="<server>",
        ),
    ],
    syslog_port: Annotated[
        int,
        typer.Option(
            "--syslog-port",
            help=f"Set the syslog port. \\[default: {DEFAULT_CONFIG_SYSLOG_PORT}]",
            default_factory=lambda: config.get(
                "syslog", "port", fallback=DEFAULT_CONFIG_SYSLOG_PORT
            ),
            envvar="SNS_RAPI_CLI_SYSLOG_PORT",
            show_default=False,
            show_envvar=False,
            metavar="<port>",
        ),
    ],
    syslog_proto: Annotated[
        int,
        typer.Option(
            "--syslog-proto",
            help=f"Set the syslog protocol (1 = TCP, 2 = UDP). \\[default: {DEFAULT_CONFIG_SYSLOG_PROTOCOL}]",
            default_factory=lambda: config.get(
                "syslog", "proto", fallback=DEFAULT_CONFIG_SYSLOG_PROTOCOL
            ),
            envvar="SNS_RAPI_CLI_SYSLOG_PROTO",
            show_default=False,
            show_envvar=False,
            metavar="<proto>",
        ),
    ],
    version: Annotated[
        bool,
        typer.Option(
            "--version",
            help="Show the version of the command-line tool.",
            callback=show_version,
            is_eager=True,
        ),
    ] = False,
):
    if not hostname:
        raise typer.BadParameter("none", param_hint="hostname")
    if not key:
        raise typer.BadParameter("none", param_hint="key")
    if not insecure and not cacert:
        raise typer.BadParameter("none", param_hint="cacert")
    if not insecure and not Path(cacert).is_file():
        raise typer.BadParameter(f"file not found: {cacert}", param_hint="cacert")

    if insecure:
        urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    if debug:
        root_logger.setLevel(logging.DEBUG)
        root_logger.addHandler(rotatingFileHandler)

    if syslog:
        root_logger.addHandler(syslogHandler)

    logger.debug(
        f"{hostname=} {port=} {timeout=} key=**** {cacert=} {insecure=} {json=} {debug=} logfile='{str(logfile)}' {logsize=} {syslog=} {syslog_server=} {syslog_port=} {syslog_proto=}"
    )
    
    # context is propagated to subcommands by Typer
    ctx.ensure_object(dict)
    ctx.obj["hostname"] = hostname
    ctx.obj["port"] = port
    ctx.obj["timeout"] = timeout
    ctx.obj["key"] = key
    ctx.obj["cacert"] = cacert
    ctx.obj["insecure"] = insecure
    ctx.obj["json"] = json
    ctx.obj["debug"] = debug


if __name__ == "__main__":
    app()
