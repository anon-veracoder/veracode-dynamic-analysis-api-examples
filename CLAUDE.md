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

### API Abstraction Layer

The scripts use a backend-agnostic abstraction layer to support both WAS and DAE APIs:

- **`veracode_api_client.py`** — Base `APIClient` abstract class and factory function `get_api_client(api_type, region, verbose)`
- **`was_client.py`** — `WASClient` implementation for legacy WAS API (`was/configservice/v1/`)
- **`dae_client.py`** — `DAEClient` implementation for newer DAE API (`dae/api/tcs-api/api/v1/`)
- **`api_models.py`** — Normalized dataclasses (`ScanResource`, `ApplicationResource`, `VariableResource`) for consistent responses across backends
- **`utils.py`** — Shared utility functions (e.g., `find_exact_match()` for resource name matching)

All scripts call client methods (`query_resource()`, `create_resource()`, `update_resource()`, `delete_resource()`, `list_variables()`, `set_variable()`, `delete_variable()`) rather than using `requests` directly. This allows switching between APIs with just the `-api` flag.

### Shared Utilities

- **`utils.py`** — Common functions extracted for reuse across scripts:
  - `find_exact_match(name, results)` — Matches resource by exact name when multiple results returned; used by scan-start and app-link scripts

This module prevents code duplication and ensures consistent behavior across scripts.

### API Patterns

All scripts follow a common pattern:

1. Parse command-line arguments with `getopt` (including new `-api {was|dae}` flag)
2. Initialize API client via factory: `client = get_api_client(api_type, verbose=verbose)`
3. Call client methods for CRUD operations (abstraction handles actual HTTP requests)
4. Handle response JSON and match results (e.g., finding exact scan/app name matches when multiple results exist)
5. Perform operations via client methods (GET queries, POST creation, PUT/PATCH updates, DELETE removal)

### Error Handling & Unsupported Operations

- **DAE API Limitations:** Some operations (e.g., listing applications) are not yet supported on DAE API
- **Handling:** Scripts catch `NotImplementedError` raised by DAE client and report which backend is required
- **Example:** `veracode-da-app-link.py` requires WAS API for application queries; DAE supports scan creation only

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

All scripts support `-api {was|dae}` flag to select API backend (default: `was`).

```bash
# Scan start with immediate execution (WAS API)
python3 veracode-da-scan-start.py -n "My Scan" -s now -api was

# Same operation with DAE API
python3 veracode-da-scan-start.py -n "My Scan" -s now -api dae

# App-linked scan creation (WAS API)
python3 veracode-da-app-link.py -a "MyApp" -u "https://target.com" -c "HIGH" -n

# Scanner variables management (works with both APIs)
python3 veracode-da-scanner-vars.py -l                    # List all
python3 veracode-da-scanner-vars.py -k myvar -v myvalue  # Create
python3 veracode-da-scanner-vars.py -x 5868c121...       # Delete
python3 veracode-da-scanner-vars.py -l -api dae           # List with DAE API
```

### Debug Mode

All scripts support `-d` flag for verbose output (prints request/response JSON):

```bash
python3 veracode-da-scan-start.py -n "My Scan" -s now -d
```

### Testing

Run all tests:

```bash
python3 -m pytest -v
```

Run specific test module:

```bash
python3 -m pytest tests/test_integration_scan_start.py -v
```

The project includes:
- **Unit tests**: API client factory, models, client implementations
- **Integration tests**: Full end-to-end tests for each script with both WAS and DAE APIs (requires valid Veracode credentials in `~/.veracode/credentials`)

**Test Categories:**
- **Unit tests** (`test_api_models.py`, `test_veracode_api_client.py`, etc.) — Test individual components in isolation
- **Integration tests** (`test_integration_*.py`) — Full end-to-end tests with both WAS and DAE APIs; require valid Veracode credentials

## Code Quality Standards

Recent refactoring established these patterns; maintain them:

- **PEP 8 Naming**: Use snake_case for variables (`selected_index`, not `selectedIndex`)
- **Variable Initialization**: Initialize all variables before use in conditional blocks (e.g., `target_url = ''` before getopt loop in `veracode-da-app-link.py`)
- **Required Parameters**: Avoid hardcoded dummy defaults; make parameters required and exit with clear error messages if missing
- **Unused Code Removal**: Remove unused imports (`RequestsAuthPluginVeracodeHMAC`, `get_credentials`) and unused getopt arguments (use `opts, _ = getopt.getopt()`)
- **DRY Principle**: Extract duplicate functions to `utils.py` (e.g., `find_exact_match()` was previously defined in two scripts)
- **Exit Logic**: Use `return` after successful operations, not `sys.exit()`, to allow proper control flow (especially in recursive functions)
- **Client Layer Method Extraction**: Variable management methods (`list_variables()`, `set_variable()`, `delete_variable()`) are nearly identical across WAS and DAE clients except for error message prefixes. Future updates should move these to base `APIClient` class with backend-aware error messages to eliminate duplication.
- **JSON String Templating**: Avoid `.replace()` for JSON construction (fragile, error-prone). Prefer: `payload = {"key": value}; json.dumps(payload)` instead of string template manipulation.

## Common Issues & Patterns

**URL/Path Construction**: Client implementations auto-construct API paths. The base URL ends with `/`; path components should not start with `/`. Example: `{api_base}was/configservice/v1/analyses` (correct) vs `{api_base}/was/configservice/v1/analyses` (breaks HMAC). This is handled by the client classes, so scripts don't construct paths directly.

**Region Detection**: Moved from script-level to client initialization. Each client detects region from credentials via `get_region_from_credentials()` in `veracode_api_client.py`. API key prefix `vera01` = EU, otherwise = COM.

**String Templating**: Scripts still use raw string templates with `.replace()` for JSON construction in some operations (e.g., `veracode-da-scan-start.py`). This works but is fragile—be careful when modifying JSON request bodies.

**Future refactoring**: Consider replacing `.replace()` patterns with dict-based construction + `json.dumps()` for robustness. Example:
```python
# Current (fragile):
payload_str = '{"name": "{scan_name}", ...}'.replace("{scan_name}", scan_name, 1)

# Recommended (safer):
payload = {"name": scan_name, ...}
payload_str = json.dumps(payload)
```

**Exit Behavior**: Scripts exit with status 0 even when no resource is found (e.g., `scan_name` has no match). For automation, check stdout/stderr for "No ... found" rather than relying on exit codes.

**Unsupported DAE Operations**: The DAE client raises `NotImplementedError` for operations not yet supported on DAE API (e.g., list applications). Scripts catch these and report clearly which operations require WAS API.

**Recursive Resource Creation Anti-Pattern**: After creating a resource, avoid re-querying it immediately. Instead, pass the created resource to recursive calls (e.g., `launch_app_linked_scan()`) to eliminate redundant API calls. Example: return created app from `create_application()` and pass via `query_data` parameter.

**getopt Flag Mismatch Bug**: When adding long-form flags like `--api`, ensure the check in the option handler matches. Example: if declaring `"api="` in long options, use `if opt == '--api'`, not `if opt in ('-a', '--api')` with mismatched short form.

## Troubleshooting

**HMAC Signature Validation Fails (401 Unauthorized)**
- Root cause is usually incorrect path construction (see "URL/Path Construction" above)
- Double-check: `api_base` ends with `/`, path components don't start with `/`
- Verify region detection: run with `-d` flag and check the constructed URL in debug output
- Ensure credentials are correct: `~/.veracode/credentials` or environment variables `VERACODE_API_KEY_ID`/`VERACODE_API_KEY_SECRET`

## Code Style Notes

- Functions use descriptive names with clear intent (e.g., `find_exact_match`, `get_schedule_parameter_value`)
- API configuration moved from script globals to client classes (`was_client.py`, `dae_client.py`)
- Scripts instantiate client once per run via factory function: `client = get_api_client(api_type, verbose=verbose)`
- All HTTP calls delegated to client methods; scripts never call `requests` directly
- Error handling: scripts catch `NotImplementedError` for unsupported DAE operations and report clearly
- Each script is standalone; all shared logic lives in `veracode_api_client.py`, `was_client.py`, `dae_client.py`, `api_models.py`
