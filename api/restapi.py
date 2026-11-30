import logging
import requests
import typer
from typing import Optional

logger = logging.getLogger(__name__)


def get_base_url(ctx: typer.Context) -> str:
    return f"https://{ctx.obj['hostname']}:{ctx.obj['port']}/papi/v1"


def set_authorization_header(
    ctx: typer.Context, headers: Optional[dict[str, str | int]] = None
) -> dict:
    authorization_header = {"Authorization": f"Bearer {ctx.obj['key']}"}
    if not headers:
        return authorization_header
    return authorization_header | headers


def call(
    ctx: typer.Context,
    method: str,
    route: str,
    headers: Optional[dict[str, str | int]] = None,
    data: Optional[dict] = None,
    _hdr_remove_content_length: bool = False,
    _ignore_http_404: bool = False,
) -> Optional[dict]:
    """
    Send an HTTP request to the REST API.

    The following exceptions are caught and logged as errors, returning None:
    - HTTPError: the server returned an unexpected HTTP status code
    - ConnectTimeout: the connection timed out
    - SSLError: the server certificate could not be verified
    - ConnectionError: the server could not be reached
    - Exception: any other unexpected error

    Args:
        ctx: Typer context, used to retrieve connection settings (hostname, port,
            timeout, API key, certificate).
        method: HTTP method to use. Supported values: GET, PUT, DELETE.
        route: API route to call (e.g. /papi/v1/version).
        headers: Optional HTTP headers to include in the request.
        data: Optional JSON body to include in the request.

    Returns:
        The JSON response as a dictionary, or None if the request failed.
    """
    endpoint = get_base_url(ctx) + route
    cacert = False if ctx.obj["insecure"] else ctx.obj["cacert"]
    if not cacert:
        # This is here on purpose. This message must not be ignored, nor
        # circumvented. You should not reconsider warning the user every time
        # the API is called. As painful as it may be. Instead, you should fix
        # the security issue.
        logger.warning(
            "server certificate validation is disabled (this is not recommended)"
        )
    logger.debug(f"{route=} {headers=} verify={cacert}")
    try:
        session = requests.Session()
        request = requests.Request(
            method=method,
            url=endpoint,
            headers=set_authorization_header(ctx, headers),
            json=data,
        )
        request = request.prepare()
        if _hdr_remove_content_length:
            # The DELETE /banned-ip-list/addresses/{address} route does not
            # handle the "Content-Length" header, therefore it must be removed
            # before sending the request. Tracked by SNS-50678.
            request.headers.pop("Content-Length")
        response = session.send(request, verify=cacert, timeout=ctx.obj["timeout"])
        match response.status_code:
            case 200: # OK
                return response.json()
            case 201: # Created
                return response.json()
            case 204: # No Content
                return {} # an empty dict is returned because None is reserved for error handling
            case 304:
                raise requests.HTTPError("http 304 (not modified)")
            case 400:
                raise requests.HTTPError("http 400 (bad request)")
            case 401:
                raise requests.HTTPError("http 401 (invalid key)")
            case 403:
                raise requests.HTTPError("http 403 (not enough privileges)")
            case 404:
                if _ignore_http_404:
                    return None
                raise requests.HTTPError("http 404 (not found)")
            case 409:
                raise requests.HTTPError("http 409 (conflict)")
            case 412:
                raise requests.HTTPError("http 412 (condition not met)")
            case 429:
                raise requests.HTTPError("http 429 (too many requests)")
            case _:
                raise requests.HTTPError(
                    f"http {response.status_code}: {response.json()}"
                )
    except requests.HTTPError as e:
        logger.error(e.args[0])
        return None
    except requests.ConnectTimeout:
        logger.error(f"connection timed out after {ctx.obj['timeout']} seconds")
        return None
    except requests.exceptions.SSLError:
        logger.error(f"unable to authenticate the server certificate")
        return None
    except requests.ConnectionError:
        logger.error(f"unable to connect to {ctx.obj['hostname']}")
        return None
    except Exception:
        logger.error(f"unknown error")
        return None
    else:
        return response

