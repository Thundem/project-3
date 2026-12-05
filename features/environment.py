"""Хуки behave: драйвер створюється фікстурною логікою conftest."""
from conftest import create_driver


def before_scenario(context, scenario):
    context.driver = create_driver()


def after_scenario(context, scenario):
    context.driver.quit()
