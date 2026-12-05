"""UI-тести сортування каталогу (параметризовано, створено командою /gen-test)."""
import allure
import pytest


@allure.feature("Каталог товарів")
@pytest.mark.ui
@pytest.mark.parametrize("option, reverse, key", [
    ("Name (A to Z)", False, "name"),
    ("Name (Z to A)", True, "name"),
    ("Price (low to high)", False, "price"),
    ("Price (high to low)", True, "price"),
])
@allure.title("Сортування каталогу: {option}")
def test_sorting_options(inventory_page, option, reverse, key):
    inventory_page.sort_by(option)
    values = (inventory_page.get_product_names() if key == "name"
              else inventory_page.get_product_prices())
    with allure.step(f"Перевірка порядку елементів для «{option}»"):
        assert values == sorted(values, reverse=reverse)
