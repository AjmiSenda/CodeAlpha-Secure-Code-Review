# CodeAlpha-Secure-Code-Review
# Secure Code Review: Flask Web Application

**CodeAlpha Cybersecurity Internship, Task 3: Secure Coding Review**

This project audits a small Python/Flask web application, identifies its security vulnerabilities with static analysis and manual inspection, and provides a remediated version of the code.

> **Warning:** `app.py` is **intentionally vulnerable** and exists for educational purposes only. Never deploy it or expose it to a network. Run only the analysis tools on it.

---

## Objectives

- Select a programming language and an application to audit (Python / Flask)
- Perform a code review to identify security vulnerabilities
- Use a static analyzer (Bandit) and manual inspection
- Provide recommendations and secure coding best practices
- Document the findings and the remediation steps

## Repository contents

| File | Description |
|---|---|
| `app.py` | Vulnerable application (before) |
| `app_fixed.py` | Remediated application (after) |
| `bandit_report.txt` | Bandit scan of `app.py`: 4 High, 4 Medium, 2 Low |
| `bandit_report_fixed.txt` | Bandit scan of `app_fixed.py`: only low-severity informational findings left |
| `screenshots/` | Screenshots of the scans |
| `README.md` | This file |

## Methodology

1. **Static analysis** with [Bandit](https://bandit.readthedocs.io/) 1.9.4 on `app.py`.
2. **Manual code review** to find logic flaws that static tools do not detect.
3. **Remediation**: rewrite of the vulnerable code in `app_fixed.py`.
4. **Verification**: re-scan with Bandit and compare the results.

References: OWASP Top 10, CWE (Common Weakness Enumeration).

> Semgrep was also planned as a second analyzer, but it could not be installed because of network limitations during the lab. Bandit and manual review were used instead.

## Findings

### Detected by Bandit

| # | Vulnerability | Bandit ID | CWE | Bandit severity | Line |
|---|---|---|---|---|---|
| 1 | Hardcoded secret key | B105 | CWE-259 | Low | 5 |
| 2 | Weak MD5 password hashing | B324 | CWE-327 | High | 12, 18 |
| 3 | SQL injection (string-built queries) | B608 | CWE-89 | Medium | 13, 18 |
| 4 | OS command injection (`shell=True`) | B602 | CWE-78 | High | 31 |
| 5 | Insecure deserialization (`pickle`) | B301 / B403 | CWE-502 | Medium / Low | 39, 1 |
| 6 | Flask debug mode enabled | B201 | CWE-94 | High | 42 |
| 7 | Binding to all network interfaces | B104 | CWE-605 | Medium | 42 |

### Found by manual review (not detected by Bandit)

| # | Vulnerability | Location | CWE | Why a tool misses it |
|---|---|---|---|---|
| 8 | Server-Side Template Injection (SSTI) | `/hello` | CWE-1336 | No rule covers this pattern |
| 9 | Broken access control (IDOR) | `/profile/<uid>` | CWE-639 | Logic flaw, no code pattern to match |
| 10 | No CSRF protection, rate limiting, or secure cookie flags | whole app | CWE-352, CWE-307 | Missing protections cannot be flagged |

> Bandit rated some issues lower than their real risk. For example, SQL injection is rated Medium, but it allows authentication bypass, and the hardcoded secret is rated Low, but it allows session forgery. In practice, issues 3, 4, 5, and 8 should be treated as **Critical**.

## Remediation

| Issue | Fix applied in `app_fixed.py` |
|---|---|
| Hardcoded secret | Read from the `SECRET_KEY` environment variable (random fallback for lab use) |
| MD5 hashing | `generate_password_hash` / `check_password_hash` (salted, slow hash) |
| SQL injection | Parameterized queries (`?` placeholders) |
| Command injection | `subprocess.run` with an argument list, no shell, input validated with `ipaddress`, timeout |
| Insecure deserialization | `json.loads` instead of `pickle` |
| Debug mode and open binding | `app.run()` with defaults (no debug, localhost only) |
| SSTI | Template with `{{ n }}` so user input is auto-escaped, never concatenated |
| IDOR | Object-level authorization check (`session["uid"] == uid`) and limited fields returned |
| Session cookies | `HttpOnly`, `Secure`, `SameSite=Lax` flags, `session.clear()` on login |

## Results

| | `app.py` (vulnerable) | `app_fixed.py` (secure) |
|---|---|---|
| High | 4 | 0 |
| Medium | 4 | 0 |
| Low | 2 | informational only (reviewed) |

The remaining Bandit notices on `app_fixed.py` relate to the use of the `subprocess` module. They are mitigated: input is validated as an IP address, no shell is used, arguments are passed as a list, the full path `/bin/ping` is used, and a timeout is set.

## How to reproduce

```bash
# Install the analyzer
pip install bandit

# Scan the vulnerable version
bandit app.py -f txt -o bandit_report.txt

# Scan the fixed version
bandit app_fixed.py -f txt -o bandit_report_fixed.txt
```

Do **not** run `app.py` itself. It contains a command injection flaw and runs in debug mode.

## Secure coding best practices

- **Validate input, encode output.** Treat all external data as untrusted and prefer allowlists.
- **Never build queries or commands by string concatenation.** Use parameterized queries and avoid `eval`, `exec`, `pickle`, and `shell=True`.
- **Protect credentials.** Use strong salted hashing (scrypt, bcrypt, Argon2), keep secrets out of source code, and scan for leaks (for example gitleaks).
- **Apply least privilege** to the database user, the OS user, and API tokens.
- **Use secure defaults.** Disable debug mode, return generic error messages, and log security events without logging secrets.
- **Enforce authorization on every resource**, not only authentication.
- **Manage dependencies.** Pin versions and scan with `pip-audit` or Dependabot.
- **Automate checks in CI/CD.** Run static analysis and secret scanning on every pull request, and require peer review.

## Limitations and further hardening

- `app_fixed.py` does not implement CSRF tokens or rate limiting. Recommended additions: Flask-WTF and Flask-Limiter.
- `SESSION_COOKIE_SECURE=True` requires HTTPS; sessions will not persist over plain `http://`.
- A production deployment should use a WSGI server (for example gunicorn) behind a TLS reverse proxy, with security headers (for example Flask-Talisman).
- A dynamic scan (for example OWASP ZAP) and a second static analyzer (Semgrep) would complement this review.

## Author

**Senda Ajmi**, CodeAlpha Cybersecurity Internship
