"""Наскрізний тест повного циклу покупки."""
import allure
import pytest

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from utils.config import BACKPACK
from utils.data_generator import random_shipping_data


@allure.feature("Покупка товару")
@allure.story("Повний цикл від входу до підтвердження замовлення")
@pytest.mark.ui
@pytest.mark.e2e
def test_full_buying_process(driver, inventory_page):
    shipping = random_shipping_data()

    inventory_page.add_to_cart(BACKPACK)
    inventory_page.open_cart()

    cart = CartPage(driver)
    with allure.step(f'Перевірка: товар "{BACKPACK}" є в кошику'):
        assert BACKPACK in cart.get_item_names()
    cart.click_checkout()

    checkout = CheckoutPage(driver)
    checkout.fill_shipping_form(**shipping)
    checkout.click_continue()
    checkout.click_finish()

    with allure.step("Перевірка фінального повідомлення"):
        assert checkout.get_confirmation_text() == "Thank you for your order!"
