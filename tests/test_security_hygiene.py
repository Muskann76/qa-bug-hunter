"""Passive security-hygiene checks (QA view of OWASP session-management basics).

Run only against sites you are authorised to test. SauceDemo is a public
practice application built for exactly this purpose.
"""
import pytest
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import config
from pages.login_page import LoginPage

pytestmark = pytest.mark.security


def test_http_is_upgraded_to_https(driver):
    try:
        driver.get(config.BASE_URL.replace("https://", "http://"))
    except WebDriverException:
        return  # plain HTTP not served at all: acceptable
    try:
        # Redirects can complete after the first page load, so wait for them
        WebDriverWait(driver, 10).until(lambda d: d.current_url.startswith("https://"))
    except TimeoutException:
        pass
    assert driver.current_url.startswith("https://"), f"Stayed on {driver.current_url}"


def test_password_field_is_masked(login_page):
    assert login_page.find(login_page.PASSWORD).get_attribute("type") == "password"


def test_credentials_are_not_exposed_in_url(login_page):
    inv = login_page.login_as(config.STANDARD, config.PASSWORD)
    assert inv.is_loaded()
    url = login_page.driver.current_url.lower()
    assert config.PASSWORD not in url and config.STANDARD not in url


def test_protected_page_requires_login(driver):
    driver.get(f"{config.BASE_URL}/inventory.html")
    assert LoginPage(driver).is_login_form_displayed()


def test_session_ends_after_logout(driver, login_as):
    inv = login_as(config.STANDARD)
    login = inv.logout()
    # Wait until logout has fully completed before probing the session
    assert login.is_login_form_displayed()
    driver.get(f"{config.BASE_URL}/inventory.html")
    assert LoginPage(driver).is_login_form_displayed()


@pytest.mark.bug(
    id="SEC-001", title="Session cookie is readable by JavaScript (no HttpOnly flag)", severity="Medium",
    steps=["Log in as standard_user", "Inspect cookies in DevTools > Application"],
    expected="Session cookies are flagged HttpOnly (and Secure)",
)
@pytest.mark.xfail(reason="Known weakness SEC-001", strict=False)
def test_session_cookies_are_httponly(login_as, driver):
    login_as(config.STANDARD)
    session_cookies = [c for c in driver.get_cookies() if "session" in c["name"].lower()]
    if not session_cookies:
        pytest.skip("No session cookie found")
    weak = [c["name"] for c in session_cookies if not c.get("httpOnly")]
    assert not weak, f"Cookies without HttpOnly: {weak}"


@pytest.mark.bug(
    id="SEC-002", title="Authentication can be bypassed by hand-crafting a cookie", severity="Critical",
    steps=["Open the login page without logging in", "Add cookie session-username=standard_user in DevTools",
           "Open /inventory.html"],
    expected="Access is denied and the login page is shown",
)
@pytest.mark.xfail(reason="Known weakness SEC-002", strict=False)
def test_forged_session_cookie_is_rejected(driver):
    driver.get(config.BASE_URL)
    driver.add_cookie({"name": "session-username", "value": config.STANDARD})
    driver.get(f"{config.BASE_URL}/inventory.html")
    assert LoginPage(driver).is_login_form_displayed(), "Inventory opened with a forged cookie"
