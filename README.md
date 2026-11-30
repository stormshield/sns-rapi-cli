# Getting started

## Requirements

- SNS version 5.0 or above
- Python version 3.10 or above

## Installation

**Create the virtual environment**

```
python3 -m venv .venv
```

**Enable the virtual environment**

```
source .venv/bin/activate
```

**Install the dependencies**

```
python3 -m pip install -r requirements.txt
```

- jsonschema >= 4.26.0
- requests >= 2.32.5
- typer >= 0.25.1
- urllib3 >= 2.6.3

# Features

- [Get information about the REST API service](#Get-information-about-the-REST-API-service)
- [Monitor and manage the IP blacklist](#Monitor-and-manage-the-IP-blacklist)

# Usage

```
sns-rapi-cli.py [options] ...
```

| Option                        | Required  | Default               | Description                                                       |
|-------------------------------|:---------:|-----------------------|-------------------------------------------------------------------|
| `--host <hostname>`           | Yes       | -                     | Hostname matching the CN or SAN (ALTNAMES) of the certificate     |
| `--port <port>`               | No        | `443`                 | Listening port of the API                                         |
| `--timeout <delay>`           | No        | `3`                   | Timeout delay in seconds                                          |
| `--key <key>`                 | Yes       | -                     | Key used to authenticate to the API                               |
| `--cacert <ca.pem>`           | Yes       | -                     | CA certificate (.pem) used to authenticate the firewall           |
| `--insecure`                  | -         | -                     | Disable server certificate verification (do not use in production)|
| `--json`                      | -         | -                     | Print the raw HTTP response as a JSON-formatted string            |
| `--debug`                     | -         | -                     | Enable debug output                                               |
| `--logfile <path>`            | No        | `sns-rapi-cli.log`    | Write logs to the specified file                                  |
| `--logsize <size>`            | No        | `20`                  | Maximum log file size in megabytes before rotation                |
| `--syslog`                    | -         | -                     | Enable syslog (remote logging)                                    |
| `--syslog-server <hostname>`  | No        | `localhost`           | Syslog server hostname                                            |
| `--syslog-port <port>`        | No        | `514`                 | Syslog server port                                                |
| `--syslog-proto <proto>`      | No        | `2`                   | Syslog protocol (`1` = TCP, `2` = UDP)                            |
| `--version`                   | -         | -                     | Show the version of the command-line tool                         |
| `--help`                      | -         | -                     | Show help for the current command                                 |

**Set configuration using a configuration file**

Copy `config.ini.example` to `config.ini` and edit the configuration :

```ini
[restapi]
hostname=TO_BE_DEFINED # the hostname must match the CN or SAN (ALTNAMES) of the certificate
port=443 # the listening port of the API [default: 443]
timeout=3 # the delay (in seconds) before timing out [default: 3]
key=XXXXXXXXXXXXXXXX:XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX # the key used to authenticate to the API
cacert=TO_BE_DEFINED # the CA certificate (.pem) used to authenticate the firewall
insecure=0 # disable server certificate verification (do not use in production)
json=0 # print the raw HTTP reponse as a JSON-formatted string

[debug]
state=0
logfile=sns-rapi-cli.log
logsize=20 # maximum size (in megabytes) before rotating the log file

[syslog]
state=0
server=localhost
port=514
proto=2 # 1 = TCP, 2 = UDP [default: 2]
```

**Set configuration using environment variables**

Copy `env.sh.example` to `env.sh` and edit the configuration :

```sh
$ cat env.sh
export SNS_RAPI_CLI_HOSTNAME=TO_BE_DEFINED
export SNS_RAPI_CLI_PORT=443
export SNS_RAPI_CLI_TIMEOUT=3
export SNS_RAPI_CLI_KEY=XXXXXXXXXXXXXXXX:XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
export SNS_RAPI_CLI_CACERT=TO_BE_DEFINED
export SNS_RAPI_CLI_INSECURE=0
export SNS_RAPI_CLI_JSON=0
export SNS_RAPI_CLI_DEBUG_STATE=0
export SNS_RAPI_CLI_DEBUG_LOGFILE=sns-rapi-cli.log
export SNS_RAPI_CLI_DEBUG_LOGSIZE=20
export SNS_RAPI_CLI_SYSLOG_STATE=0
export SNS_RAPI_CLI_SYSLOG_SERVER=localhost
export SNS_RAPI_CLI_SYSLOG_PORT=514
export SNS_RAPI_CLI_SYSLOG_PROTO=2
```

```sh
$ source env.sh
```

## Get information about the REST API service

```
sns-rapi-cli.py [options] service health|version ...
```

#### `status`

Get the REST API service health.

**Example**
```
$ sns-rapi-cli.py service status
Service is running.
```

#### `version`

Get the REST API service version.

**Example**
```
$ sns-rapi-cli.py service version
1.0
```

## Monitor and manage the IP blacklist

```
sns-rapi-cli.py [options] blacklist show|search|add|remove|import|export ...
```

#### `show`

Show the IP addresses and ranges in the blacklist.

```
sns-rapi-cli.py [options] blacklist show [--if-modified-since <timestamp>]
```
- `--if-modified-since <timestamp>` : (optional) Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has been modified since the specified date.

**Example**
```
$ sns-rapi-cli.py blacklist show 
IP or range                     Duration  End                  Type      
1.1.1.1                         3600      2026-01-01T00:00:00Z dynamic   
2.2.2.2-3.3.3.3                 3600      2026-01-01T00:00:00Z dynamic   
```

#### `search`

Show all entries that match the given IP address or range.

```
sns-rapi-cli.py [options] blacklist search --addr <addr|range> [--if-modified-since <timestamp>]
```
- `--addr <addr|range>` : IP address or range to find on the blacklist (can be used multiple times).
- `--if-modified-since <timestamp>` : (optional) Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has been modified since the specified date.

**Example**
```
$ sns-rapi-cli.py blacklist search --addr 1.1.1.1
IP or range                     Duration  End                  Type      
1.1.1.1                         3600      2026-01-01T00:00:00Z dynamic   

$ sns-rapi-cli.py blacklist search --addr 2.2.2.2
IP or range                     Duration  End                  Type      
2.2.2.2-3.3.3.3                 3600      2026-01-01T00:00:00Z dynamic   
```

#### `add`

Add an IP address or range to the blacklist.

```
sns-rapi-cli.py [options] blacklist add --addr <addr|range> --duration <time> [--if-unmodified-since <timestamp>]
```
- `--addr <addr|range>` : IP address or range to add to the blacklist (can be used multiple times).
- `--duration <time>` : Duration (in seconds) before the address is removed from the blacklist. This option is applied to all \<addr\|range\>.
- `--if-unmodified-since <timestamp>` : (optional) Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has not been modified since the specified date.

**Example**
```
$ sns-rapi-cli.py blacklist add --addr 1.1.1.1 --duration 3600
1.1.1.1 has been added to the blacklist for a duration of 3600 seconds

$ sns-rapi-cli.py blacklist add --addr 1.1.1.1 --addr 2.2.2.2-3.3.3.3 --duration 3600
1.1.1.1 has been added to the blacklist for a duration of 3600 seconds
2.2.2.2-3.3.3.3 has been added to the blacklist for a duration of 3600 seconds
```

#### `remove`

Remove an IP address or range from the blacklist.

```
sns-rapi-cli.py [options] blacklist remove --addr <addr|range>
```
- `--addr <addr|range>` : IP address or range to remove from the blacklist (can be used multiple times).

**Example**
```
$ sns-rapi-cli.py blacklist remove --addr 1.1.1.1
1.1.1.1 has been removed from the blacklist

$ sns-rapi-cli.py blacklist remove --addr 1.1.1.1 --addr 2.2.2.2-3.3.3.3
1.1.1.1 has been removed from the blacklist
2.2.2.2-3.3.3.3 has been removed from the blacklist
```

#### `import`

Import a new blacklist from a JSON file.

```
sns-rapi-cli.py [options] blacklist import [--if-unmodified-since <timestamp>] <path>
```
- `--if-unmodified-since <timestamp>` : (optional) Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist has not been modified since the specified date.
- `--dry-run` : (optional) Run a JSON schema validation instead of calling the API.
- `<path>` : Path to a JSON file representing the new blacklist.

**Example**
```json
{
    "dynamic": [
        {
            "ip": "1.1.1.1",
            "duration_s": 3600,
            "end": "2026-01-01T00:00:00Z"
        },
        {
            "start_ip": "2.2.2.2",
            "end_ip": "3.3.3.3",
            "duration_s": 3600,
            "end": "2026-01-01T00:00:00Z"
        }
    ],
    "static": []
}
```
```
$ sns-rapi-cli.py blacklist import blacklist.json --dry-run 
{"dynamic": [{"ip": "1.1.1.1", "duration_s": 3600}, {"start_ip": "2.2.2.2", "end_ip": "3.3.3.3", "duration_s": 3600}]}

$ sns-rapi-cli.py blacklist import blacklist.json
OK
```
Note that the "static" and "end" keys are present in the response of the
`export` subcommand but not expected during the `import`, therefore they are
transparently removed before sending data to the API.

#### `export`

Export the current blacklist to a JSON file.

```
sns-rapi-cli.py [options] blacklist export [--if-modified-since <timestamp>] <path>
```
- `--if-modified-since <timestamp>` : (optional) Date in ISO format (e.g. 'Thu, 01 Jan 2026 00:00:00 GMT'). The API call is executed only if the blacklist was modified since the specified date.
- `<path>` : Write data to \<path\>.

# Troubleshooting

**error: unable to authenticate the server certificate: HTTPSConnectionPool(host='api.stormshield.lab', port=443): Max retries exceeded with url: /papi/v1/banned-ip-list/addresses (Caused by SSLError(SSLCertVerificationError(1, '[SSL: CERTIFICATE_VERIFY_FAILED] certificate verify failed: Basic Constraints of CA cert not marked critical (_ssl.c:1029)')))**

This error is due to a missing "critical" attribute in the "Basic Constraints"
extension of the CA certificate. The CA certificate "Basic Constraints"
extension should be marked as "critical" for the certificate validation to
succeed :
```
X509v3 Basic Constraints: critical
    CA:TRUE
```

CA certificates issued by the SNS internal PKI have the "critical" attribute starting from versions 4.8.x, 5.1.x and above.