"""Page Object сторінки каталогу товарів."""
import allure
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from pages.base_page import BasePage


class InventoryPage(BasePage):
    """Сторінка Products: додавання в кошик, сортування, перехід до кошика."""

    TITLE = (By.CSS_SELECTOR, ".title")
    ITEM_NAMES = (By.CSS_SELECTOR, ".inventory_item_name")
    ITEM_PRICES = (By.CSS_SELECTOR, ".inventory_item_price")
    SORT_SELECT = (By.CSS_SELECTOR, ".product_sort_container")
    CART_LINK = (By.CSS_SELECTOR, ".shopping_cart_link")
    CART_BADGE = (By.CSS_SELECTOR, ".shopping_cart_badge")

    @staticmethod
    def _add_button(product_name):
        """Локатор кнопки «Add to cart» для товару за його назвою."""
        return (By.XPATH, f"//div[@class='inventory_item'][.//div[text()='{product_name}']]"
                          "//button[text()='Add to cart']")

    @allure.step("Отримання заголовка сторінки каталогу")
    def get_title(self):
        return self.get_text(self.TITLE)

    @allure.step('Користувач додає товар {product_name} до кошика')
    def add_to_cart(self, product_name):
        self.click(self._add_button(product_name))

    @allure.step("Користувач переходить до кошика")
    def open_cart(self):
        self.click(self.CART_LINK)

    @allure.step('Користувач обирає сортування {option_text}')
    def sort_by(self, option_text):
        Select(self.find(self.SORT_SELECT)).select_by_visible_text(option_text)

    @allure.step("Отримання списку назв товарів")
    def get_product_names(self):
        return [el.text for el in self.find_all(self.ITEM_NAMES)]

    @allure.step("Отримання списку цін товарів")
    def get_product_prices(self):
        return [float(el.text.replace("$", "")) for el in self.find_all(self.ITEM_PRICES)]

    @allure.step("Отримання лічильника кошика")
    def get_cart_count(self):
        if not self.is_visible(self.CART_BADGE, timeout=3):
            return 0
        return int(self.get_text(self.CART_BADGE))
