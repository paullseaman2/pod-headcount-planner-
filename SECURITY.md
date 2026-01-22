# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| latest  | :white_check_mark: |

Only the latest version on the `main` branch is actively maintained.

## Security Principles

This application is designed with security and privacy as primary constraints:

### No Network Calls

- The application makes no outbound network connections during normal operation
- No telemetry, analytics, or usage tracking
- No data is transmitted to any external service
- The app runs entirely locally

### No Data Collection

- No user data is stored by the application
- Files are only created when explicitly requested (PNG/XLSX export)
- All exports are saved locally to the user's machine
- No logs are written to external services

### Dependency Minimalism

- Runtime dependencies are limited to well-known, widely-audited packages
- Dependencies are declared in `pyproject.toml` and `requirements.txt`
- Dependabot is enabled for automated security updates

## Reporting a Vulnerability

If you discover a security vulnerability, please report it by:

1. **Do not** open a public GitHub issue
2. Email the maintainer directly (see GitHub profile)
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

You can expect:

- Acknowledgment within 48 hours
- Status update within 7 days
- Credit in the fix (unless you prefer anonymity)

## Verification

Users can verify the security posture of this application:

```bash
# Confirm no network library imports
grep -rn "import requests\|import urllib\|import httpx\|import socket" --include="*.py" .

# Static security analysis
pip install bandit
bandit -r . -x ./venv

# Dependency vulnerability check
pip install pip-audit
pip-audit

# Compile check (catches syntax errors)
python -m compileall . -q
```

## Scope

This policy covers:

- The Python application code in this repository
- YAML template files
- GitHub Actions workflows

This policy does not cover:

- Third-party dependencies (report to upstream maintainers)
- User-generated exports (PNG/XLSX files)
- Forks or modifications of this repository
