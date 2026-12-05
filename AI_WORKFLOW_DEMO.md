# AI_WORKFLOW_DEMO: докази роботи ШІ-системи

Файл фіксує, що конфігурація (`CLAUDE.md`, rules, skills, commands, agents, hooks) працює.
Вивід хуків нижче отримано реальним запуском скриптів із тим самим JSON, який агент передає
хуку. Тести запускалися проти локальних макетів сайту й API (без доступу до інтернету), тому
для здачі повторіть прогін на справжніх сервісах і додайте скриншоти Claude Code та Allure.

## 1. Виклик кастомної команди `/gen-test`

**Виклик:** `/gen-test GET /posts/{id}`

**Що зробила команда** (кроки з `.claude/commands/gen-test.md`):
1. Визначила тип — API (ендпоінт із HTTP-методом) → правило `.claude/rules/api-requests.md`.
2. Перевірила наявні `utils/`, `conftest.py` і використала фікстуру `api_client`.
3. Створила `tests/api/test_posts_api.py`: параметризація (`post_id` = 1, 50, 100), негативні
   випадки (404 для 0 і 9999), фільтр `userId`, створення поста зі згенерованими даними,
   `@allure.feature/@allure.title`, перший `assert` — статус-код.
4. Запустила тест:
```
$ pytest tests/api -q
tests/api/test_posts_api.py .......                                      [100%]
7 passed in 0.04s
```

**Друга команда:** `/gen-test сортування каталогу Swag Labs` → `tests/ui/test_inventory_sort.py`
(4 варіанти через `parametrize`, лише виклики Page Object `InventoryPage.sort_by`).

## 2. Спрацювання хуків (реальний вивід)

### 2.1 Захисний хук блокує секрети (`block_secrets.py`, PreToolUse)
Агент намагається записати `tests/api/test_auth.py` з ключем і паролем:
```
ЗАБЛОКОВАНО захисним хуком block_secrets.py:
  - жорстко прописані облікові дані: «API_KEY = "reqres-live-4f8a9c1d2e"»
  - жорстко прописані облікові дані: «PASSWORD = "Qwerty12345"»
Використовуйте змінні середовища (os.getenv) замість секретів у коді.
exit=2
```
Небезпечна команда `git push --force origin main`:
```
ЗАБЛОКОВАНО захисним хуком block_secrets.py:
  - небезпечна команда: примусове надсилання git push --force
exit=2
```

### 2.2 Хук якості виявляє `time.sleep` і тест без assert (`lint_and_check.py`, PostToolUse)
Агент створив `tests/ui/test_bad.py` із `time.sleep(3)` і без перевірки:
```
Хук lint_and_check.py знайшов проблеми, виправте їх:
  - tests/ui/test_bad.py:5: заборонено time.sleep(), використайте явне очікування WebDriverWait
  - tests/ui/test_bad.py:4: тест test_cart_badge не містить assert
exit=2
```
Агент отримує це повідомлення й виправляє файл (замість `sleep` — `BasePage.find`, додає `assert`).

### 2.3 Хук верифікації не дає завершити задачу (`run_affected_tests.sh`, Stop)
Змінений тест падає:
```
Запуск змінених тестів: tests/api/test_new.py
Змінені тести не проходять, виправте їх перед завершенням:
...
E       AssertionError: assert 200 == 404
FAILED tests/api/test_new.py::test_always_fails - AssertionError: assert 200 ...
exit=2
```
Помилка синтаксису Gherkin у новому `.feature`:
```
Помилка синтаксису Gherkin:
ParserError: Failed to parse "features/broken.feature":
Parser failure in state=steps at line 4: "Whn I click the login button"
exit=2
```
Коли все гаразд, хук завершується з кодом 0, і агент може закінчити роботу.

### 2.4 Автотести хуків
```
$ pytest -m hooks -q
13 passed
```
(`tests/hooks/test_guardrails.py`: блокування секретів, `.env`, небезпечних команд,
`time.sleep`, відсутнього `assert`, локаторів у тестах; дозволені `os.getenv` і безпечні команди.)

## 3. Результати скілів
- **test-design** → [docs/examples/test-design-password-field.md](docs/examples/test-design-password-field.md):
  EP + BVA + таблиця рішень, 12 тест-кейсів із пріоритетами.
- **failure-triage** → [docs/examples/failure-triage-example.md](docs/examples/failure-triage-example.md):
  тріаж «дефект продукту» з баг-репортом Jira (Summary, Steps, Actual/Expected, Severity, Priority)
  і тріаж «нестабільне середовище» (приклади логів змодельовано).
- **bdd-gherkin** → `features/login.feature` (`Scenario Outline` на 3 набори даних) і
  `features/steps/login_steps.py`; перевірка `behave --dry-run`.

## 4. Приклад `/review-qa tests/ui/test_bad.py`
| Файл:рядок | Категорія | Серйозність | Проблема | Виправлення |
|------------|-----------|-------------|----------|-------------|
| test_bad.py:5 | Нестабільність | High | `time.sleep(3)` | `BasePage.find`/`wait_for_url_contains` |
| test_bad.py:4 | Відсутній assert | High | тест нічого не перевіряє | `assert inventory_page.get_cart_count() == 1` |
| test_bad.py | Негативні сценарії | Medium | немає випадку з порожнім кошиком | `parametrize` або окремий тест |

Висновок: **Потребує доопрацювання**.

## 5. Робочі автотести
| Набір | Файл | Кількість |
|-------|------|-----------|
| API | `tests/api/test_posts_api.py` | 7 |
| UI | `tests/ui/test_buying_process.py`, `test_login.py`, `test_inventory_sort.py` | 9 |
| BDD | `features/login.feature` | 3 сценарії |
| Хуки | `tests/hooks/test_guardrails.py` | 13 |

Повний прогін на локальних макетах: `29 passed` (pytest) та `3 scenarios passed` (behave); `flake8` без зауважень.
