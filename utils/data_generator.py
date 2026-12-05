"""Допоміжні функції для генерації випадкових тестових даних."""
import random
import string


def random_string(length=8):
    """Повертає випадковий рядок із малих латинських літер."""
    return "".join(random.choices(string.ascii_lowercase, k=length))


def random_email(domain="example.com"):
    """Повертає випадкову електронну адресу, наприклад ``kqzmpwta@example.com``."""
    return f"{random_string()}@{domain}"


def random_postal_code():
    """Повертає випадковий п'ятицифровий поштовий індекс."""
    return "".join(random.choices(string.digits, k=5))


def random_shipping_data():
    """Повертає словник із даними для форми доставки."""
    return {
        "first_name": random_string(6).capitalize(),
        "last_name": random_string(8).capitalize(),
        "postal_code": random_postal_code(),
    }
