"""Тести авторизації."""
import allure
import pytest

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from utils.config import LOCKED_USER, PASSWORD, STANDARD_USER


@allure.feature("Авторизація")
@pytest.mark.ui
@pytest.mark.login
class TestLogin:

    @allure.title("Успішний вхід стандартного користувача")
    def test_successful_login(self, driver):
        LoginPage(driver).open().login(STANDARD_USER, PASSWORD)
        inventory = InventoryPage(driver)
        with allure.step("Перевірка: відкрито каталог Products"):
            assert inventory.get_title() == "Products"

    @allure.title("Вхід із неправильним паролем")
    def test_wrong_password(self, driver):
        page = LoginPage(driver).open()
        page.login(STANDARD_USER, "wrong_password")
        with allure.step("Перевірка повідомлення про помилку"):
            assert "do not match" in page.get_error_text()

    @allure.title("Вхід заблокованого користувача")
    def test_locked_out_user(self, driver):
        page = LoginPage(driver).open()
        page.login(LOCKED_USER, PASSWORD)
        with allure.step("Перевірка повідомлення про блокування"):
            assert "locked out" in page.get_error_text()

    @allure.title("Вхід без логіна")
    def test_empty_username(self, driver):
        page = LoginPage(driver).open()
        page.login("", PASSWORD)
        with allure.step("Перевірка вимоги ввести логін"):
            assert "Username is required" in page.get_error_text()
