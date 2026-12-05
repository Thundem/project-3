"""Page Object сторінок оформлення замовлення."""
import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Три кроки оформлення: дані доставки, огляд замовлення, підтвердження."""

    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    FINISH_BUTTON = (By.ID, "finish")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    COMPLETE_HEADER = (By.CSS_SELECTOR, ".complete-header")

    @allure.step("Користувач заповнює форму доставки: {first_name} {last_name}, {postal_code}")
    def fill_shipping_form(self, first_name, last_name, postal_code):
        self.type_text(self.FIRST_NAME, first_name)
        self.type_text(self.LAST_NAME, last_name)
        self.type_text(self.POSTAL_CODE, postal_code)

    @allure.step('Користувач натискає кнопку "Continue"')
    def click_continue(self):
        self.click(self.CONTINUE_BUTTON)

    @allure.step('Користувач натискає кнопку "Finish"')
    def click_finish(self):
        self.click(self.FINISH_BUTTON)

    @allure.step("Отримання тексту помилки форми доставки")
    def get_error_text(self):
        return self.get_text(self.ERROR_MESSAGE)

    @allure.step("Отримання фінального повідомлення про замовлення")
    def get_confirmation_text(self):
        return self.get_text(self.COMPLETE_HEADER)
