from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    TITLE = (By.CSS_SELECTOR, "[data-test='title']")
    ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    ITEM_PRICES = (By.CSS_SELECTOR, "[data-test='inventory-item-price']")
    ADD_BUTTONS = (By.CSS_SELECTOR, "button[data-test^='add-to-cart']")
    SORT_DROPDOWN = (By.CSS_SELECTOR, "[data-test='product-sort-container']")
    CART_LINK = (By.CSS_SELECTOR, "[data-test='shopping-cart-link']")
    CART_BADGE = (By.CSS_SELECTOR, "[data-test='shopping-cart-badge']")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")

    def is_loaded(self):
        self.wait_for_url_contains("inventory.html")
        return self.text_of(self.TITLE) == "Products"

    def product_count(self):
        return len(self.find_all(self.ITEMS))

    def product_names(self):
        return [el.text for el in self.find_all(self.ITEM_NAMES)]

    def product_prices(self):
        return [float(el.text.replace("$", "")) for el in self.find_all(self.ITEM_PRICES)]

    def sort_by(self, value):
        """value: az | za | lohi | hilo"""
        Select(self.find(self.SORT_DROPDOWN)).select_by_value(value)

    def add_to_cart_by_index(self, index=0):
        self.find_all(self.ADD_BUTTONS)[index].click()

    def add_first_n_to_cart(self, n):
        # Each click turns that button into "Remove", so the next "Add" is always index 0
        for _ in range(n):
            self.find_all(self.ADD_BUTTONS)[0].click()

    def cart_count(self):
        if not self.driver.find_elements(*self.CART_BADGE):
            return 0
        return int(self.text_of(self.CART_BADGE))

    def go_to_cart(self):
        from pages.cart_page import CartPage
        self.click(self.CART_LINK)
        return CartPage(self.driver)

    def logout(self):
        from pages.login_page import LoginPage
        self.click(self.MENU_BUTTON)
        link = self.find(self.LOGOUT_LINK)
        # The side menu slides in with an animation; a JS click is immune to that
        self.driver.execute_script("arguments[0].click();", link)
        self.wait.until(lambda d: "inventory" not in d.current_url)
        return LoginPage(self.driver)

    IMAGES = (By.CSS_SELECTOR, "img.inventory_item_img")

    def image_sources(self):
        return [el.get_attribute("src") for el in self.find_all(self.IMAGES)]

    def add_all_to_cart(self):
        """Click every 'Add to cart' button once; returns how many items were clicked."""
        keys = [b.get_attribute("data-test") for b in self.find_all(self.ADD_BUTTONS)]
        for key in keys:
            self.click((By.CSS_SELECTOR, f"[data-test='{key}']"))
        return len(keys)
