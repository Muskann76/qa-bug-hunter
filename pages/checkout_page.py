from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE = (By.ID, "continue")
    FINISH = (By.ID, "finish")
    ERROR = (By.CSS_SELECTOR, "[data-test='error']")
    SUMMARY_TOTAL = (By.CSS_SELECTOR, "[data-test='total-label']")
    COMPLETE_HEADER = (By.CSS_SELECTOR, "[data-test='complete-header']")

    def fill_details(self, first, last, postal):
        self.type(self.FIRST_NAME, first)
        self.type(self.LAST_NAME, last)
        self.type(self.POSTAL_CODE, postal)

    def continue_to_overview(self):
        self.click(self.CONTINUE)

    def finish_order(self):
        self.click(self.FINISH)

    def error_message(self):
        return self.text_of(self.ERROR)

    def confirmation_text(self):
        return self.text_of(self.COMPLETE_HEADER)

    def summary_total(self):
        return self.text_of(self.SUMMARY_TOTAL)
