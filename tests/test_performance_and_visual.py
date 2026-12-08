"""Response-time and UI-consistency checks."""
import time

import pytest

import config


@pytest.mark.performance
def test_baseline_standard_user_login_is_fast(login_page):
    start = time.perf_counter()
    inv = login_page.login_as(config.STANDARD, config.PASSWORD)
    assert inv.is_loaded()
    elapsed = time.perf_counter() - start
    assert elapsed < config.LOGIN_SLA_SECONDS, f"Login took {elapsed:.1f}s"


@pytest.mark.performance
@pytest.mark.bug(
    id="BUG-007", title="Login is very slow for performance_glitch_user", severity="Medium",
    steps=["Open the login page", "Log in as performance_glitch_user", "Measure time until Products page loads"],
    expected=f"Login completes in under {config.LOGIN_SLA_SECONDS} seconds",
)
@pytest.mark.xfail(reason="Known defect BUG-007", strict=False)
def test_glitch_user_login_meets_sla(login_page):
    start = time.perf_counter()
    inv = login_page.login_as(config.PERFORMANCE, config.PASSWORD)
    assert inv.is_loaded()
    elapsed = time.perf_counter() - start
    assert elapsed < config.LOGIN_SLA_SECONDS, f"Login took {elapsed:.1f}s (SLA {config.LOGIN_SLA_SECONDS}s)"


@pytest.mark.visual
@pytest.mark.bug(
    id="BUG-008", title="Product prices differ for visual_user", severity="Critical",
    steps=["Record product prices as standard_user", "Log out", "Log in as visual_user",
           "Compare product prices"],
    expected="Prices are identical for every user",
)
@pytest.mark.xfail(reason="Known defect BUG-008", strict=False)
def test_prices_are_consistent_across_users(login_as):
    standard = login_as(config.STANDARD)
    baseline = standard.product_prices()
    login = standard.logout()
    visual = login.login_as(config.VISUAL, config.PASSWORD)
    assert visual.product_prices() == baseline, f"Prices {visual.product_prices()} != baseline {baseline}"
