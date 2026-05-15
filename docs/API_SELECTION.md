# API Backend Selection Guide

This project supports both the legacy WAS and newer DAE APIs for Veracode Dynamic Analysis.

## Quick Reference

| Task | API | Command |
|------|-----|---------|
| List variables | Either | `python veracode-da-scanner-vars.py -l` (WAS) or `-l -api dae` (DAE) |
| Start scan | WAS only | `python veracode-da-scan-start.py -s now -n "My Scan"` |
| Create app-linked scan | WAS | `python veracode-da-app-link.py -a MyApp -u https://target.com` |

## Operation Support Matrix

See `docs/superpowers/specs/2026-05-15-multi-api-abstraction-design.md` for full matrix.

### WAS API (Default)
- ✓ List, query, create, update, delete scans
- ✓ List, create, query, link applications
- ✓ Full variable management

### DAE API (-api dae)
- ✓ Full variable management
- ✗ Scan queries (use targets endpoint instead)
- ✗ Direct application management (use targets)
- Partial support for scan operations

## Error Handling

If you see "Operation not supported with dae API", the requested operation cannot be performed with DAE. Either:
1. Use WAS API (default, no `-api` flag)
2. Use alternative DAE operations for your use case
