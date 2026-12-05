"""Тонкий клієнт для REST API з кроками Allure та логуванням."""
import logging

import allure
import requests

from utils.config import API_TIMEOUT, API_URL

logger = logging.getLogger(__name__)


class ApiClient:
    """Обгортка над requests.Session: єдине місце для адреси, таймауту й заголовків."""

    def __init__(self, base_url=API_URL, session=None):
        self.base_url = base_url.rstrip("/")
        self.session = session or requests.Session()
        self.session.headers.update({"Accept": "application/json"})

    def _request(self, method, path, **kwargs):
        url = f"{self.base_url}{path}"
        logger.info("%s %s", method, url)
        response = self.session.request(method, url, timeout=API_TIMEOUT, **kwargs)
        logger.info("-> %s", response.status_code)
        return response

    @allure.step("GET {path}")
    def get(self, path, **kwargs):
        return self._request("GET", path, **kwargs)

    @allure.step("POST {path}")
    def post(self, path, **kwargs):
        return self._request("POST", path, **kwargs)

    @allure.step("DELETE {path}")
    def delete(self, path, **kwargs):
        return self._request("DELETE", path, **kwargs)

    def close(self):
        self.session.close()
