"""Hunting defects with SauceDemo's 'problem_user'."""
import pytest

import config

pytestmark = pytest.mark.functional


def test_baseline_standard_user_has_unique_product_images(login_as):
    """Control test: the same check passes for the standard user."""
    inv = login_as(config.STANDARD)
    images = inv.image_sources()
    assert len(set(images)) == len(images)


@pytest.mark.bug(
    id="BUG-001", title="All products display the same image", severity="Medium",
    steps=["Log in as problem_user", "Open the Products page"],
    expected="Each product shows its own image",
)
@pytest.mark.xfail(reason="Known defect BUG-001", strict=False)
def test_products_show_unique_images(login_as):
    inv = login_as(config.PROBLEM)
    images = inv.image_sources()
    assert len(set(images)) == len(images), f"Only {len(set(images))} unique image(s) for {len(images)} products"


@pytest.mark.bug(
    id="BUG-002", title="Sorting Z to A does not reorder products", severity="High",
    steps=["Log in as problem_user", "Choose 'Name (Z to A)' in the sort dropdown"],
    expected="Products are listed in reverse alphabetical order",
)
@pytest.mark.xfail(reason="Known defect BUG-002", strict=False)
def test_sort_z_to_a_works(login_as):
    inv = login_as(config.PROBLEM)
    inv.sort_by("za")
    names = inv.product_names()
    assert names == sorted(names, reverse=True), f"Order after sort: {names}"


@pytest.mark.bug(
    id="BUG-003", title="Some products cannot be added to the cart", severity="Critical",
    steps=["Log in as problem_user", "Click 'Add to cart' on every product"],
    expected="Cart badge shows 6",
)
@pytest.mark.xfail(reason="Known defect BUG-003", strict=False)
def test_all_products_can_be_added_to_cart(login_as):
    inv = login_as(config.PROBLEM)
    clicked = inv.add_all_to_cart()
    assert inv.cart_count() == clicked, f"Clicked {clicked} buttons but cart badge shows {inv.cart_count()}"


@pytest.mark.bug(
    id="BUG-004", title="Last name field does not keep the entered value at checkout", severity="High",
    steps=["Log in as problem_user", "Add the first product to the cart", "Go to Checkout",
           "Enter first name, last name and postal code", "Click Continue"],
    expected="User reaches the order overview page",
)
@pytest.mark.xfail(reason="Known defect BUG-004", strict=False)
def test_checkout_accepts_all_three_fields(login_as):
    inv = login_as(config.PROBLEM)
    inv.add_to_cart_by_index(0)
    checkout = inv.go_to_cart().checkout()
    checkout.fill_details("Muskan", "Upadhaya", "44600")
    checkout.continue_to_overview()
    checkout.wait_for_url_contains("checkout-step-two")
