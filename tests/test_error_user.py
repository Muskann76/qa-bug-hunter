"""Hunting defects with SauceDemo's 'error_user'."""
import pytest

import config
from conftest import dismiss_alert

pytestmark = pytest.mark.functional


@pytest.mark.bug(
    id="BUG-005", title="JavaScript error alert appears when sorting", severity="High",
    steps=["Log in as error_user", "Change the sort option"],
    expected="Products are re-sorted with no error pop-up",
)
@pytest.mark.xfail(reason="Known defect BUG-005", strict=False)
def test_sorting_shows_no_error_alert(driver, login_as):
    inv = login_as(config.ERROR)
    inv.sort_by("za")
    alert_text = dismiss_alert(driver)
    assert alert_text is None, f"Unexpected alert: {alert_text}"


@pytest.mark.bug(
    id="BUG-006", title="Order cannot be completed (Finish button does nothing)", severity="Critical",
    steps=["Log in as error_user", "Add a product", "Checkout and enter valid details",
           "Click Continue, then Finish"],
    expected="'Thank you for your order!' confirmation is displayed",
)
@pytest.mark.xfail(reason="Known defect BUG-006", strict=False)
def test_order_can_be_completed(login_as):
    inv = login_as(config.ERROR)
    inv.add_to_cart_by_index(0)
    checkout = inv.go_to_cart().checkout()
    checkout.fill_details("Muskan", "Upadhaya", "44600")
    checkout.continue_to_overview()
    checkout.finish_order()
    assert checkout.confirmation_text() == "Thank you for your order!"
