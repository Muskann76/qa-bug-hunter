"""Fixtures + an automatic bug-report generator.

Tests that expose a known defect are marked  @pytest.mark.bug(...)  and
@pytest.mark.xfail(...). When such a test reproduces the defect, this file
captures a screenshot and appends a ready-to-file bug report to
reports/BUG_REPORTS.md (the format you would paste into Jira).
"""
import os
from datetime import datetime

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

import config
from pages.login_page import LoginPage

BUGS = []


def _build_driver():
    if config.BROWSER == "firefox":
        opts = FirefoxOptions()
        if config.HEADLESS:
            opts.add_argument("-headless")
        return webdriver.Firefox(options=opts)

    opts = ChromeOptions()
    if config.HEADLESS:
        opts.add_argument("--headless=new")
    opts.add_argument("--window-size=1400,900")
    opts.add_argument("--no-sandbox")
    opts.add_argument("--disable-dev-shm-usage")
    opts.add_experimental_option(
        "prefs",
        {"credentials_enable_service": False, "profile.password_manager_enabled": False},
    )
    opts.add_experimental_option("excludeSwitches", ["enable-automation"])
    return webdriver.Chrome(options=opts)


@pytest.fixture
def driver(request):
    drv = _build_driver()
    request.node.driver = drv
    yield drv
    drv.quit()


@pytest.fixture
def login_page(driver):
    return LoginPage(driver).open()


@pytest.fixture
def login_as(login_page):
    """Factory: login_as('problem_user') -> InventoryPage"""
    def _login(username):
        return login_page.login_as(username, config.PASSWORD)
    return _login


def dismiss_alert(driver, timeout=2):
    """If a JS alert is showing, accept it and return its text; otherwise None."""
    try:
        alert = WebDriverWait(driver, timeout).until(EC.alert_is_present())
        text = alert.text
        alert.accept()
        return text
    except TimeoutException:
        return None


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when != "call":
        return

    xfailed = hasattr(report, "wasxfail") and report.skipped
    drv = getattr(item, "driver", None)
    shot = None
    if drv and (report.failed or xfailed):
        os.makedirs("screenshots", exist_ok=True)
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        shot = f"screenshots/{item.name}_{stamp}.png"
        try:
            drv.save_screenshot(shot)
        except Exception:
            shot = None

    marker = item.get_closest_marker("bug")
    if marker and xfailed:
        actual = ""
        if call.excinfo:
            actual = str(call.excinfo.value).strip().splitlines()[0][:300]
        BUGS.append({**marker.kwargs, "test": item.nodeid, "actual": actual, "shot": shot})


def pytest_sessionfinish(session, exitstatus):
    if not BUGS:
        return
    os.makedirs("reports", exist_ok=True)
    lines = [
        "# Auto-generated bug reports",
        f"_Generated {datetime.now():%Y-%m-%d %H:%M} by the Selenium suite_",
        "",
    ]
    for b in sorted(BUGS, key=lambda x: x.get("id", "")):
        lines += [
            f"## {b.get('id', 'BUG')}: {b.get('title', '')}",
            f"- **Severity:** {b.get('severity', 'Medium')}",
            f"- **Automated test:** `{b['test']}`",
            "- **Steps to reproduce:**",
        ]
        lines += [f"  {i}. {s}" for i, s in enumerate(b.get("steps", []), 1)]
        lines += [
            f"- **Expected result:** {b.get('expected', '')}",
            f"- **Actual result:** {b['actual'] or 'See test output'}",
            f"- **Screenshot:** {b['shot'] or 'n/a'}",
            "",
        ]
    with open("reports/BUG_REPORTS.md", "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
