# Secure Coding Review: Flask Web Application

Task 3: audit a Python/Flask app, find vulnerabilities, and fix them.

WARNING: app.py is intentionally vulnerable and exists for educational purposes only. Never deploy or expose it.

## Contents
- app.py: vulnerable application (before)
- app_fixed.py: remediated application (after)
- bandit_report.txt: Bandit scan of app.py (4 High, 4 Medium, 2 Low)
- bandit_report_fixed.txt: Bandit scan of app_fixed.py (only informational findings left)
- screenshots/: evidence of the scans

## Method
- Static analysis with Bandit 1.9.4
- Manual code review (found SSTI, IDOR, and missing CSRF/rate limiting, which Bandit does not detect)
- References: OWASP Top 10 and CWE

## Findings summary
SQL injection, OS command injection, insecure deserialization (pickle), weak MD5 hashing, hardcoded secret key, Flask debug mode, binding to all interfaces, server-side template injection, broken access control (IDOR), and missing CSRF/rate-limiting protections.

## Run the scans
    pip install bandit
    bandit app.py
    bandit app_fixed.py
Task 3 of my cybersecurity internship: audit a Python/Flask app, find vulnerabilities, and fix them.

> **Warning:** `app.py` is intentionally vulnerable and exists for educational purposes only. Never deploy or expose it.

## Contents
| File | Description |
|---|---|
| `app.py` | Vulnerable application (before) |
| `app_fixed.py` | Remediated application (after) |
| `bandit_report.txt` | Bandit scan of `app.py`: 4 High, 4 Medium, 2 Low |
| `bandit_report_fixed.txt` | Bandit scan of `app_fixed.py`: only informational findings left |
| `screenshots/` | Evidence of the scans |

## Method
- Static analysis with Bandit 1.9.4
- Manual code review (found SSTI, IDOR, and missing CSRF/rate limiting, which Bandit does not detect)
- Reference: OWASP Top 10 and CWE

## Findings summary
SQL injection, OS command injection, insecure deserialization (pickle), weak MD5 hashing, hardcoded secret key, Flask debug mode, binding to all interfaces, server-side template injection, broken access control (IDOR), and missing CSRF/rate-limiting protections.

## Run the scan
```bash
pip install bandit
bandit app.py
bandit app_fixed.py
```
