"""Page Object сторінки кошика."""
import allure
from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CartPage(BasePage):
    """Сторінка Your Cart."""

    ITEM_NAMES = (By.CSS_SELECTOR, ".cart_item .inventory_item_name")
    CART_ITEMS = (By.CSS_SELECTOR, ".cart_item")
    CHECKOUT_BUTTON = (By.ID, "checkout")

    @staticmethod
    def _remove_button(product_name):
        return (By.XPATH, f"//div[@class='cart_item'][.//div[text()='{product_name}']]"
                          "//button[text()='Remove']")

    @allure.step("Отримання списку товарів у кошику")
    def get_item_names(self):
        self.wait_for_url_contains("cart.html")
        self.find(self.CHECKOUT_BUTTON)
        if not self.is_visible(self.ITEM_NAMES, timeout=3):
            return []
        return self.get_texts(self.ITEM_NAMES)

    @allure.step('Користувач видаляє товар {product_name} з кошика')
    def remove_item(self, product_name):
        self.click(self._remove_button(product_name))

    @allure.step('Користувач натискає кнопку "Checkout"')
    def click_checkout(self):
        self.click(self.CHECKOUT_BUTTON)
