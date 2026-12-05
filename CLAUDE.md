# AI-Native QA Repository: контекст для агента

Тестовий репозиторій інтернет-магазину (Swag Labs + публічний API JSONPlaceholder).
Агент має працювати за правилами нижче без повторних пояснень у промптах.

## Стек
Python 3.12+, pytest, Selenium WebDriver (Chrome), behave (Gherkin), requests, Allure, flake8.

## Структура
```
pages/      Page Object класи (BasePage + сторінки); локатори лише тут
tests/ui/   UI-тести (pytest, лише виклики Page Object)
tests/api/  API-тести (requests через utils/api_client.py)
tests/hooks/ тести запобіжників (.claude/hooks)
features/   BDD: *.feature, steps/, environment.py (behave)
utils/      config.py, data_generator.py, api_client.py
reports/    результати Allure (у .gitignore)
docs/       приклади роботи скілів
.claude/    rules/, skills/, commands/, agents/, hooks/, settings.json
```

## Команди
```bash
pip install -r requirements.txt
pytest                                   # усі тести (UI у headless-режимі)
pytest -m api                            # лише API;  -m ui — лише UI;  -m hooks — хуки
HEADLESS=0 pytest -m ui                  # UI з видимим браузером
behave                                   # BDD-сценарії
flake8                                   # стиль коду (PEP8, макс. довжина рядка 100)
allure serve reports/allure-results      # перегляд Allure-звіту
```

## Глобальні обмеження
- Тестові сценарії не містять локаторів: лише виклики методів Page Object.
- Заборонено `time.sleep()`; використовуйте явні очікування (`WebDriverWait`).
- Секрети, токени й паролі не пишуться в код: тільки `os.getenv` (публічний демо-пароль
  `secret_sauce` Swag Labs є винятком).
- Кожен тест має хоча б один `assert`, незалежний від інших тестів і порядку запуску.
- Кроки й назви тестів в Allure пишемо українською (`@allure.step`, `@allure.title`).
- Не змінюйте `.claude/hooks/` без прямого прохання користувача.

## Де що налаштовано
- Правила за типами файлів: `.claude/rules/` (прив'язані через `paths:`).
- Скіли: `.claude/skills/` (test-design, failure-triage, bdd-gherkin).
- Команди: `/gen-test`, `/review-qa`, `/analyze-fail` (`.claude/commands/`).
- Субагенти: `qa-reviewer` (лише читання), `test-implementer` (запис + pytest).
- Хуки: `.claude/settings.json` → `block_secrets.py`, `lint_and_check.py`, `run_affected_tests.sh`.
