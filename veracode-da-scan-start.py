import sys
import requests
import getopt
import json
from veracode_api_signing.plugin_requests import RequestsAuthPluginVeracodeHMAC

from veracode_api_signing.credentials import get_credentials


def print_help(status):
    """Prints command line options and exits"""
    print("""veracode-da-scan-start.py -n <scan_name> -s <when_to_scan> [-d] [-b start_date] [-e end_date] [-t recurrence_type] [-a schedule_end_after] [-i recurrence_interval] [-w day_of_week] [-l length] [-u unit] [--api {was|dae}]
        Starts a scan for a DAST scan named <scan_name>
        -n: scan name (required)
        -s: when the scan should start - now, once, or scheduled (required)
        -b: start date (required for 'once' and 'scheduled'), formatted as 2019-09-27T16:49:00-04:00
        -e: end date (for 'scheduled')
        -t: recurrence type (default: WEEKLY)
        -a: schedule end after occurrences (default: 2)
        -i: recurrence interval (default: 1)
        -w: day of week (default: FRIDAY)
        -l: scan duration length (default: 1)
        -u: scan duration unit (default: DAY)
        -d: verbose/debug output
        --api: API backend to use - was or dae (default: was)
""")
    sys.exit(status)

def find_exact_match(scan_list, scan_name):
    for index in range(len(scan_list)):
        if scan_list[index]["name"] == scan_name:
            return index    
    return -1

def start_scan(scan_name, schedule, verbose, action, client):
    data = client.query_resource("scan", {"name": scan_name})

    if verbose:
        print(data)

    print(f"Starting scan for {scan_name}")

    if len(data["_embedded"]["analyses"]) > 1:
        print(f"Warning - multiple applications found for {scan_name}")
        print("Looking for exact match: ")
        selectedIndex = find_exact_match(data["_embedded"]["analyses"], scan_name)
        if selectedIndex < 0:
            print(f"No scan named {scan_name} found.")
            sys.exit(0)
    elif len(data["_embedded"]["analyses"]) == 0:
        print(f"No scan named {scan_name} found.")
        sys.exit(0)
    else:
        print("Scan found")
        selectedIndex = 0

    matched_scan_name = data["_embedded"]["analyses"][selectedIndex]["name"]
    analysis_id = data["_embedded"]["analyses"][selectedIndex]["analysis_id"]

    print(f"Starting Dynamic Analysis with analysis id '{analysis_id}' and scan name '{matched_scan_name}' for search term '{scan_name}'")

    scan_request = r'''
    {
        "name": "{matched_scan_name}",
        "schedule": {
            {schedule}
        }
    }'''
    scan_request = scan_request.replace("{matched_scan_name}", matched_scan_name, 1)
    scan_request = scan_request.replace("{schedule}", schedule, 2)

    if verbose:
        print(scan_request)

    result = client.update_resource("scan", analysis_id, json.loads(scan_request))

    if verbose:
        print(f"status code {result['code']}")
    if result['code'] == 204:
        print(f"Successfully {action} for {matched_scan_name}.")
    else:
        print(f"Unable to start DAST scan: {result['code']}")
        if 'error' in result:
            print(result['error'])

def get_schedule_parameter_value(schedule, start_date, end_date, recurrence_type, schedule_end_after, recurrence_interval, day_of_week, length, unit):
    schedule_string = ""
    if schedule == "NOW":
        schedule_string = r'''"now": true'''
    elif schedule == "ONCE":
        schedule_string = r'''"start_date": "{start_date}"'''
        schedule_string = schedule_string.replace("{start_date}", start_date, 1)
    elif schedule == "SCHEDULE":
        schedule_string = r'''"start_date": "{start_date}"
        "end_date": "{end_date}",
        "scan_recurrence_schedule": {
            "recurrence_type": "{recurrence_type}",
            "schedule_end_after": {schedule_end_after},
            "recurrence_interval": {recurrence_interval},
            "day_of_week": "{day_of_week}"
        }'''
        schedule_string = schedule_string.replace("{start_date}", start_date, 1)
        schedule_string = schedule_string.replace("{end_date}", end_date, 1)
        schedule_string = schedule_string.replace("{recurrence_type}", recurrence_type, 1)
        schedule_string = schedule_string.replace("{schedule_end_after}", schedule_end_after, 1)
        schedule_string = schedule_string.replace("{recurrence_interval}", recurrence_interval, 1)
        schedule_string = schedule_string.replace("{day_of_week}", day_of_week, 1)
    else:
        print_help(1)
        
    schedule_string = schedule_string + r''',
            "duration": {
                "length": {length},
                "unit": "{unit}"
            }'''
    schedule_string = schedule_string.replace("{length}", str(length), 1)
    schedule_string = schedule_string.replace("{unit}", str(unit), 1)
    return schedule_string

def get_schedule_action(schedule):
    if schedule == "NOW":
        return "started scan"
    elif schedule == "ONCE":
        return "scheduled single scan"
    elif schedule == "SCHEDULE":
        return "set up scan schedule"
    return ""


def main(argv):
    """Simple command line support for creating, deleting, and listing DA scanner variables"""
    try:
        verbose = False
        scan_name = ""
        schedule = ""
        start_date = ""
        end_date = ""
        recurrence_type = "WEEKLY"
        schedule_end_after = 2
        recurrence_interval = 1
        day_of_week = "FRIDAY"
        length = 1
        unit = "DAY"
        api_type = "was"

        opts, args = getopt.getopt(argv, "hdn:s:b:e:t:a:i:w:l:u",
                                   ["name=", "schedule=", "start_date=", "end_date=",
                                   "recurrence_type=", "schedule_end_after=", "recurrence_interval=",
                                   "day_of_week=", "length=", "unit=", "api="])
        for opt, arg in opts:
            if opt == '-h':
                print_help(0)
            if opt == '-d':
                verbose = True
            if opt in ('-n', '--name'):
                scan_name=arg                
            if opt in ('-s', "--schedule"):
                schedule=arg.upper()
            if opt in ('-b', '--start_date'):
                start_date=arg
            if opt in ('-e', '--end_date'):
                end_date=arg
            if opt in ('-t', '--recurrence_type'):
                recurrence_type=arg
            if opt in ('-a', '--schedule_end_after'):
                schedule_end_after=arg
            if opt in ('-i', '--recurrence_interval'):
                recurrence_interval=arg
            if opt in ('-w', '--day_of_week'):
                day_of_week=arg
            if opt in ('-l', '--length'):
                length=arg
            if opt in ('-u', '--unit'):
                unit=arg
            if opt == '--api':
                api_type=arg

        from veracode_api_client import get_api_client
        client = get_api_client(api_type, verbose=verbose)

        if scan_name:
            start_scan(scan_name, get_schedule_parameter_value(schedule,
                start_date, end_date, recurrence_type, schedule_end_after,
                recurrence_interval, day_of_week, length, unit),
                verbose, get_schedule_action(schedule), client)
        else:
            print_help(1)

    except requests.RequestException as e:
        print("An error occurred!")
        print(e)
        sys.exit(1)


if __name__ == "__main__":
    main(sys.argv[1:])
