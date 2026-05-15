import sys
import requests
import getopt
import json
from veracode_api_signing.plugin_requests import RequestsAuthPluginVeracodeHMAC


def print_help():
    """Prints command line options and exits"""
    print("""veracode-da-scanner-vars.py [-x variable_name] [-k <variable_name> -v <variable_value>] [-l] [--api {was|dae}]
        -l          List all variables defined at account level.
        -d          Debug mode, prints out requests / response JSON.
        -k          Variable key to add, can be referenced in selenium scripts with ${variable_name}
        -v          Value of variable
        -x          Variable id to delete (id can be obtained from -l)
        --api       API backend to use - was or dae (default: was)
""")
    sys.exit()


def list_scanner_variables(verbose, client):
    """List account-scoped scanner variables."""
    print("Account-scoped scanner variables:")

    try:
        variables = client.list_variables()

        if verbose:
            print(variables)

        if len(variables) == 0:
            print("No variables defined.")

        for variable in variables:
            print(f"{variable['reference_key']} = {variable['value']} [id = {variable['scanner_variable_id']}]")
    except Exception as e:
        print(f"Error listing variables: {e}")
        sys.exit(1)
                                             
def set_scanner_variable(verbose, key, value, client):
    """Create a new scanner variable."""
    if not value:
        value = "correct horse battery staple"
    if not key:
        key = "PASSWORD"
    print(f"Setting scanner variable {key}")

    try:
        if verbose:
            print(f"Setting: {key}={value}")

        result = client.set_variable(key, value)

        if verbose:
            print(result)
    except Exception as e:
        print(f"Error setting scanner variable: {e}")
        sys.exit(1)


def delete_scanner_variable(verbose, scanner_variable_id, client):
    """Delete the specified scanner variable by id."""
    print(f"Deleting scanner variable {scanner_variable_id}")

    try:
        client.delete_variable(scanner_variable_id)

        if verbose:
            print(f"Successfully deleted {scanner_variable_id}")
    except Exception as e:
        print(f"Error deleting scanner variable: {e}")
        sys.exit(1)


def main(argv):
    """Simple command line support for creating, deleting, and listing DA scanner variables"""
    try:
        variable_name = ''
        variable_value = ''
        verbose = False
        show_vars = False
        delete_key = ''
        api_type = "was"

        opts, args = getopt.getopt(argv, "hdlk:v:x:a:",
                                   ["key=", "value=", "delete_key=", "api="])
        for opt, arg in opts:
            if opt == '-h':
                print_help()
            if opt == '-d':
                verbose = True
            if opt == '-l':
                show_vars = True
            if opt in ('-k', '--key'):
                variable_name = arg
            if opt in ('-v', '--value'):
                variable_value = arg
            if opt in ('-x', '--delete_key'):
                delete_key = arg
            if opt in ('-a', '--api'):
                api_type = arg

        from veracode_api_client import get_api_client

        client = get_api_client(api_type, verbose=verbose)

        if variable_name or variable_value:
            set_scanner_variable(verbose, variable_name, variable_value, client)
        if delete_key:
            delete_scanner_variable(verbose, delete_key, client)
        if show_vars:
            list_scanner_variables(verbose, client)
    except requests.RequestException as e:
        print("An error occurred!")
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
