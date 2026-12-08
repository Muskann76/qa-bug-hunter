# QA Bug Hunter: Selenium + Python Defect-Hunting Suite

Most Selenium demos only prove that happy paths work. This project does what a QA engineer is actually paid for: **finding bugs and reporting them well.**

It targets [saucedemo.com](https://www.saucedemo.com), a public practice shop whose test users (`problem_user`, `error_user`, `performance_glitch_user`, `visual_user`) are deliberately broken. Each defect is captured as an automated test, and every time one is reproduced the framework **writes a ready-to-file bug report with a screenshot**.

## What makes it different

| Feature | Detail |
|---------|--------|
| **Auto-generated bug reports** | Reproduced defects are written to `reports/BUG_REPORTS.md` (ID, severity, steps, expected vs actual, screenshot) |
| **Control tests** | A baseline check on `standard_user` proves each failure is a real defect, not a bad test |
| **Defect categories** | Functional, performance (login SLA), visual consistency (price mismatch), security hygiene |
| **Security mindset** | Passive OWASP-style checks: HTTPS upgrade, masked password, credentials in URL, session after logout, HttpOnly cookies, forged-cookie authentication bypass |
| **Known bugs don't break CI** | Defects are marked `xfail(strict=False)`: documented, tracked, and CI stays green until behaviour changes |

## Defects covered

| ID | Defect | User | Severity |
|----|--------|------|----------|
| BUG-001 | All products show the same image | problem_user | Medium |
| BUG-002 | Z to A sort does not reorder | problem_user | High |
| BUG-003 | Some products cannot be added to cart | problem_user | Critical |
| BUG-004 | Last name not kept at checkout | problem_user | High |
| BUG-005 | JS error alert when sorting | error_user | High |
| BUG-006 | Finish button does not complete order | error_user | Critical |
| BUG-007 | Login far slower than the 2 s SLA | performance_glitch_user | Medium |
| BUG-008 | Prices differ from other users | visual_user | Critical |
| SEC-001 | Session cookie without HttpOnly flag | standard_user | Medium |
| SEC-002 | Authentication bypass via forged cookie | none | Critical |

> The defect list reflects SauceDemo's documented behaviour at the time of writing. Because the site can change, tests use non-strict `xfail`: a fixed defect shows as **XPASS** rather than breaking the run.

## Structure

```
qa-bug-hunter/
├── pages/            # Page Objects (login, inventory, cart, checkout)
├── tests/
│   ├── test_problem_user.py
│   ├── test_error_user.py
│   ├── test_performance_and_visual.py
│   └── test_security_hygiene.py
├── conftest.py       # fixtures, screenshots, bug-report generator
├── config.py         # users, URLs, login SLA, browser settings
└── .github/workflows # CI (headless, uploads report + screenshots)
```

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

pytest                     # everything
pytest -m security         # security hygiene only
pytest -m "functional"     # functional defects only
HEADLESS=true pytest       # no browser window
```

Outputs: `reports/report.html` (test report), `reports/BUG_REPORTS.md` (bug reports), `screenshots/` (evidence).

## Sample generated bug report

```
## BUG-002: Sorting Z to A does not reorder products
- Severity: High
- Steps to reproduce:
  1. Log in as problem_user
  2. Choose 'Name (Z to A)' in the sort dropdown
- Expected result: Products are listed in reverse alphabetical order
- Actual result: Order after sort: [...]
- Screenshot: screenshots/test_sort_z_to_a_works_<timestamp>.png
```

## Ethics

Only run security checks against applications you are authorised to test. SauceDemo is a public sandbox built for practice.

## Author

Muskan Upadhaya, Software QA Engineer, Kathmandu, Nepal
