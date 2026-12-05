"""Кроки сценаріїв входу (лише виклики Page Object)."""
from behave import given, then, when

from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@given("I open the Swag Labs login page")
def open_login_page(context):
    context.login_page = LoginPage(context.driver).open()


@when('I enter username "{user}" and password "{pwd}"')
def enter_credentials(context, user, pwd):
    context.login_page.enter_username(user)
    context.login_page.enter_password(pwd)


@when("I click the login button")
def click_login(context):
    context.login_page.click_login()


@then('I should see the result "{result}"')
def verify_result(context, result):
    if result == "Products":
        assert InventoryPage(context.driver).get_title() == result
    else:
        error = context.login_page.get_error_text()
        assert result in error, f"Очікувано '{result}', отримано '{error}'"
