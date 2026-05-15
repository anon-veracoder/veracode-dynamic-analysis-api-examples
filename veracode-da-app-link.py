import sys
import requests
import getopt
import json
from utils import find_exact_match


def print_help():
    """Prints command line options and exits"""
    print("""veracode-da-app-link.py -a <application_name> -u <target_url> [-d] [-n] [-c "<business_criticality>"] [--api {was|dae}]
        Starts a scan of <target_url> linked to an application identified in the Veracode Platform by <application_name>
""")
    print("Optional arguments: ")
    print(" --criticality(-c): Mandatory if no application profile exists for <application_name>.")
    print("                    Sets the business criticality of the new application profile")
    print(" -n: Flag to tell the scanner to start a scan right away. Disabled by default")
    print(" -d: Verbose/debug output")
    print(" --api: API backend to use - was or dae (default: was)")
    sys.exit()

def create_application(application_name, criticality, verbose, client):
    """Create application using the specified API client. Returns created app or None."""
    if criticality is None:
        print("To create an application, it is necessary to provide a business criticality (--criticality, -c)")
        return None
    print(f"Creating application called: {application_name}")

    payload = {
        "profile": {
            "name": application_name,
            "business_criticality": criticality.upper()
        }
    }

    try:
        result = client.create_resource("application", payload)
        if verbose:
            print(result)
        print("Successfully created application profile.")
        return result
    except Exception as e:
        print(f"Unable to create application profile: {e}")
        return None


def launch_app_linked_scan(application_name, url, verbose, criticality, start_now, client, api_type, query_data=None):
    """Launch application-linked scan using the specified API client."""
    try:
        # Query for application (unless already provided to avoid redundant queries after creation)
        if query_data is None:
            data = client.query_resource("application", {"application_name": application_name})
        else:
            data = query_data

        if verbose and query_data is None:
            print(data)

        print(f"Initializing scan for url: {url} and search query {application_name}")

        apps = data["_embedded"]["platform_applications"]
        if len(apps) > 1:
            print(f"Warning - multiple applications found for {application_name}")
            print("Looking for exact match: ")
            selected_index = find_exact_match(apps, application_name)
            if selected_index < 0:
                print("No exact match found, creating new application.")
                created_app = create_application(application_name, criticality, verbose, client)
                if created_app:
                    new_data = {"_embedded": {"platform_applications": [created_app]}}
                    launch_app_linked_scan(application_name, url, verbose, criticality, start_now, client, api_type, new_data)
                    return
                sys.exit(0)
        elif len(apps) == 0:
            print("No applications defined, creating new application.")
            created_app = create_application(application_name, criticality, verbose, client)
            if created_app:
                new_data = {"_embedded": {"platform_applications": [created_app]}}
                launch_app_linked_scan(application_name, url, verbose, criticality, start_now, client, api_type, new_data)
                return
            sys.exit(0)
        else:
            print("Application found")
            selected_index = 0

        matched_app_name = data["_embedded"]["platform_applications"][selected_index]["name"]
        uuid = data["_embedded"]["platform_applications"][selected_index]["uuid"]

        print(f"Starting Dynamic Analysis for uuid '{uuid}' and application name '{matched_app_name}' for search term '{application_name}'")

        scan_name = f"scan-{matched_app_name}-{url.split('//')[1].split('/')[0]}"
        scan_request = r'''{
              "name": "{scan_name}",
              "scans": [
                {
                  "linked_platform_app_uuid": "{uuid}",
                  "scan_config_request": {
                    "target_url": {
                      "url": "{url}",
                      "http_and_https": true,
                      "directory_restriction_type": "DIRECTORY_AND_SUBDIRECTORY"
                    }
                  }
                }
              ]{schedule}
            }'''
        scan_request = scan_request.replace("{uuid}", uuid, 1)
        scan_request = scan_request.replace("{url}", url, 1)
        scan_request = scan_request.replace("{scan_name}", scan_name, 1)

        if start_now:
            schedule = r''', "schedule": {
                "now": true,
                "duration": {
                  "length": 1,
                  "unit": "DAY"
                }
              }'''
        else:
            schedule = ""
        scan_request = scan_request.replace("{schedule}", schedule)

        if verbose:
            print(scan_request)

        # Create using client
        result = client.create_resource("scan", json.loads(scan_request))

        if verbose:
            print(f"Result: {result}")
        print("Successfully created app-linked scan.")
        if start_now:
            print("Successfully started scanning the application")

    except NotImplementedError as e:
        print(f"Operation not supported with {api_type} API: {e}")
        sys.exit(1)
        
def main(argv):
    """Simple command line support for creating, deleting, and listing DA scanner variables"""
    try:
        application_name = ''
        target_url = ''
        verbose = False
        start_now = False
        criticality=None
        api_type = "was"  # Default to WAS

        opts, _ = getopt.getopt(argv, "hda:u:c:n",
                                   ["help", "application_name=", "target_url=", "criticality=", "api="])
        for opt, arg in opts:
            if opt == '-h':
                print_help()
            if opt == '-d':
                verbose = True
            if opt == '-n':
                start_now = True
            if opt in ('-c', '--criticality'):
                criticality=arg
            if opt in ('-a', '--application_name'):
                application_name = arg
            if opt in ('-u', '--url'):
                target_url = arg
            if opt == '--api':
                api_type = arg


        from veracode_api_client import get_api_client

        client = get_api_client(api_type, verbose=verbose)
        if application_name and target_url:
            launch_app_linked_scan(application_name, target_url, verbose, criticality, start_now, client, api_type)
        else:
            print_help()

    except requests.RequestException as e:
        print("An error occurred!")
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
