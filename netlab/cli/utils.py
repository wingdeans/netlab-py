import json
import socket
import sys

import click
from ..async_client import NetlabClient
from ..errors.common import AuthenticationError, InvalidConfig
from tabulate import tabulate


def get_client(system='default', config=None, config_path=None, catch_exceptions=True) -> NetlabClient:
    if not catch_exceptions:
        netlab_client = NetlabClient(system, config, config_path)
        return netlab_client

    try:
        netlab_client = NetlabClient(system, config, config_path)
    except InvalidConfig as e:
        click.secho("{}: {}".format(type(e).__name__, e), fg='red')
        click.secho("Check your config.json file for errors.")
        sys.exit(1)
    except json.JSONDecodeError as e:
        click.secho("{}: {}".format(type(e).__name__, e), fg='red')
        click.secho("Your config.json file has syntax errors and cannot be decoded.")
        sys.exit(1)
    except AuthenticationError as e:
        click.secho("{}: {}".format(type(e).__name__, e), fg='red')
        click.secho("Check your API key for problems. Make sure you are using the correct user, token, and source "
                    "IP address. Make sure your API key is active.")
        sys.exit(1)
    except socket.error as e:
        click.secho("{}: {}".format(type(e).__name__, e), fg='red')
        click.secho("Problem connecting to the Remote API socket. Check that the Remote API is enabled. "
                    "Wait one minute and try again. Also ensure the host setting is correct.")
        sys.exit(1)
    else:
        return netlab_client


def output(data, tablefmt='pipe', headers=(), **kwargs):
    """ Helper function to output data in tables. Accepts tabulate and click.secho options. """
    try:
        click.secho(tabulate(data.items(), tablefmt=tablefmt, headers=headers), **kwargs)
    except AttributeError:
        click.secho(tabulate(data, tablefmt=tablefmt, headers=headers), **kwargs)


def resolve_enum(enum, value, param):
    error = False
    if '.' in value:
        # User used full name.  (ex `AccountType.INSTRUCTOR`)
        try:
            name, value = value.split('.')
        except ValueError:
            click.secho("Enum, {}, in improper format.".format(enum.__name__), fg='red')
            error = True
        if name != enum.__name__:
            click.secho("Enum, {}, does not match the expected enum, {}.".format(name, enum.__name__), fg='red')
            error = True
    try:
        return enum[value]
    except KeyError:
        # Not a key
        pass
    try:
        return enum(value)
    except ValueError:
        # also not a value
        click.secho("Enum, {}, does not have a key or value {}.".format(enum.__name__, value), fg='red')
        error = True
    if error:
        click.secho("Parameter, {}, takes a {} and has the following possible values.".format(param, enum.__name__))
        for member in enum.__members__:
            print('  - ', member)
        sys.exit(1)
