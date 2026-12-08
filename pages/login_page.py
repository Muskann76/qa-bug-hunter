from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from pages.inventory_page import InventoryPage


class LoginPage(BasePage):
    USERNAME = (By.ID, "user-name")
    PASSWORD = (By.ID, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR = (By.CSS_SELECTOR, "[data-test='error']")

    def open(self):
        self.open_url("/")
        return self

    def login(self, username, password):
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click(self.LOGIN_BUTTON)

    def login_as(self, username, password):
        """Log in and return the inventory page (use for successful logins)."""
        self.login(username, password)
        return InventoryPage(self.driver)

    def error_message(self):
        return self.text_of(self.ERROR)

    def is_login_form_displayed(self):
        return self.is_visible(self.LOGIN_BUTTON)
