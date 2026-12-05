"""Спільні налаштування фреймворку: адреса сайту та тестові облікові записи."""
import os

BASE_URL = os.getenv("BASE_URL", "https://www.saucedemo.com/")
DEFAULT_TIMEOUT = 10

STANDARD_USER = "standard_user"
LOCKED_USER = "locked_out_user"
PASSWORD = "secret_sauce"

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"

# Публічний тестовий API (токени не потрібні). Адресу можна перевизначити змінною середовища.
API_URL = os.getenv("API_URL", "https://jsonplaceholder.typicode.com")
API_TIMEOUT = 10
