# How to run tests

## Configure the environment

On the firewall :
- Create a new administrator account (admin cannot use the API)
- Create a new Root CA in the PKI (or import your own certificates)
    - Issue a new server certificate for the REST API (hostname and CN must match)
    - Download the CA certificate on your machine
- Enable the REST API
    - Use the server certificate from the previous step
    - Issue an API key for your account

Put your configuration in `config.ini` :
```
[restapi]
hostname=TO_BE_DEFINED
port=443
timeout=3
key=XXXXXXXXXXXXXXXX:XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
cacert=TO_BE_DEFINED
insecure=0
json=1
```

## Run the test suite

In the project directory :
```
$ pytest
```

If you use environment variables :
```
$ SNS_RAPI_CLI_HOSTNAME=TO_BE_DEFINED SNS_RAPI_CLI_KEY=XXXXXXXXXXXXXXXX:XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX SNS_RAPI_CLI_CACERT=TO_BE_DEFINED pytest
```

Pytest configuration is defined in `pyproject.toml` and sets `tests/` as the default test directory.