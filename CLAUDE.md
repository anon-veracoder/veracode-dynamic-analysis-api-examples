# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This repository contains Python command-line utilities that demonstrate the Veracode Dynamic Analysis (DAST) REST API. The project provides three main tools for automating DAST scanning tasks:

- **veracode-da-scan-start.py** — Start or schedule DAST scans for existing analyses
- **veracode-da-app-link.py** — Create DAST scans linked to Veracode application profiles
- **veracode-da-scanner-vars.py** — Manage account-level scanner variables for Selenium scripts

## Architecture & Key Concepts

### Authentication & Credentials

All scripts use HMAC-based API authentication via the `veracode_api_signing` library:

- Credentials are loaded from `~/.veracode/credentials` (preferred) or environment variables (`VERACODE_API_KEY_ID` and `VERACODE_API_KEY_SECRET`)
- The `RequestsAuthPluginVeracodeHMAC()` from `veracode_api_signing.plugin_requests` automatically signs all API requests
- API endpoints differ by region: `.com` for US/default, `.eu` for EU customers. The scripts auto-detect region from the API key prefix (`vera01` = EU)

### API Patterns

All scripts follow a common pattern:

1. Parse command-line arguments with `getopt`
2. Call Veracode API endpoints (base URL: `https://api.veracode.{instance}/`)
3. Handle response JSON and match results (e.g., finding exact scan/app name matches when multiple results exist)
4. Perform CRUD operations (GET queries, POST creation, PUT/PATCH updates, DELETE removal)

### Naming & Matching Logic

When searching for scans or applications by name:
- Scripts look for exact name matches (line 30-34 in scan-start, line 61-65 in app-link)
- If multiple results exist, they warn and attempt exact match
- If no exact match is found, they either create a new resource or exit with guidance

## Development Workflow

### Setup

```bash
# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Running Scripts

```bash
# Scan start with immediate execution
python3 veracode-da-scan-start.py -s "My Scan" -w now -l 1 -u DAY

# App-linked scan creation
python3 veracode-da-app-link.py -a "MyApp" -u "https://target.com" -c "HIGH" -n

# Scanner variables management
python3 veracode-da-scanner-vars.py -l                    # List all
python3 veracode-da-scanner-vars.py -k myvar -v myvalue  # Create
python3 veracode-da-scanner-vars.py -x 5868c121...       # Delete
```

### Debug Mode

All scripts support `-d` flag for verbose output (prints request/response JSON):

```bash
python3 veracode-da-scan-start.py -s "My Scan" -w now -d
```

## Common Issues & Patterns

**URL/Path Construction**: The `api_base` URL ends with `/` (line 9). When building paths, do NOT add a leading `/` to path components—this creates double slashes (`//`) that break HMAC signature validation. Example: `f"{api_base}was/configservice/v1/analyses"` (correct) vs `f"{api_base}/was/configservice/v1/analyses"` (breaks HMAC).

**Region Detection**: The `update_api_base()` function replaces `{instance}` in the base URL based on API key prefix (`vera01` = EU, otherwise = COM). Ensure the placeholder spelling is correct and the `global api_base` declaration is present.

**String Templating**: Scripts use raw string templates with `.replace()` for JSON construction rather than proper JSON builders. This works but is fragile—be careful when modifying JSON request bodies.

**Exit Behavior**: Scripts exit with status 0 even when no resource is found (e.g., `scan_name` has no match). For automation, check stdout/stderr for "No scan found" rather than relying on exit codes. Alternatively, modify scripts to exit(1) when resource not found.

## Troubleshooting

**HMAC Signature Validation Fails (401 Unauthorized)**
- Root cause is usually incorrect path construction (see "URL/Path Construction" above)
- Double-check: `api_base` ends with `/`, path components don't start with `/`
- Verify region detection: run with `-d` flag and check the constructed URL in debug output
- Ensure credentials are correct: `~/.veracode/credentials` or environment variables `VERACODE_API_KEY_ID`/`VERACODE_API_KEY_SECRET`

## Code Style Notes

- Functions use descriptive names with clear intent (e.g., `find_exact_match`, `get_schedule_parameter_value`)
- Global variables for API base URL and headers are set once at module load
- Each script is standalone with no shared utilities module
- Error handling focuses on HTTP status codes and JSON response inspection
