from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    ITEMS = (By.CSS_SELECTOR, "[data-test='inventory-item']")
    ITEM_NAMES = (By.CSS_SELECTOR, "[data-test='inventory-item-name']")
    REMOVE_BUTTONS = (By.CSS_SELECTOR, "button[data-test^='remove']")
    CHECKOUT_BUTTON = (By.CSS_SELECTOR, "[data-test='checkout']")
    CONTINUE_SHOPPING = (By.CSS_SELECTOR, "[data-test='continue-shopping']")

    def item_names(self):
        return [el.text for el in self.driver.find_elements(*self.ITEM_NAMES)]

    def item_count(self):
        return len(self.driver.find_elements(*self.ITEMS))

    def remove_first_item(self):
        self.find_all(self.REMOVE_BUTTONS)[0].click()

    def checkout(self):
        from pages.checkout_page import CheckoutPage
        self.click(self.CHECKOUT_BUTTON)
        return CheckoutPage(self.driver)
