"""Базовий клас сторінок: обгортки над Selenium з явними очікуваннями."""
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from utils.config import DEFAULT_TIMEOUT


class BasePage:
    """Спільні методи для всіх Page Object класів. Не використовує time.sleep()."""

    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(driver, DEFAULT_TIMEOUT)

    def open_url(self, url):
        """Відкриває вказану адресу."""
        self.driver.get(url)

    def find(self, locator):
        """Шукає елемент і чекає, доки він стане видимим."""
        return self.wait.until(EC.visibility_of_element_located(locator))

    def find_all(self, locator):
        """Повертає список елементів, чекаючи появи хоча б одного."""
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    def click(self, locator):
        """Клікає по елементу після очікування його клікабельності."""
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def type_text(self, locator, text):
        """Очищує поле та вводить текст."""
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def get_text(self, locator):
        """Повертає текст видимого елемента."""
        return self.find(locator).text

    def get_texts(self, locator):
        """Повертає тексти елементів, повторюючи спробу при StaleElementReferenceException."""
        def _read_texts(driver):
            elements = driver.find_elements(*locator)
            if not elements:
                return False
            return [el.text for el in elements]

        return WebDriverWait(
            self.driver,
            DEFAULT_TIMEOUT,
            ignored_exceptions=(StaleElementReferenceException,),
        ).until(_read_texts)

    def is_visible(self, locator, timeout=3):
        """Перевіряє, чи з'являється елемент за короткий час."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def wait_for_url_contains(self, fragment):
        """Чекає, доки адреса сторінки міститиме фрагмент."""
        return self.wait.until(EC.url_contains(fragment))

    def get_current_url(self):
        """Повертає поточну адресу."""
        return self.driver.current_url
