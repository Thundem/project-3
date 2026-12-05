# AI-Native QA Repository (TechStore / Swag Labs)

Тестовий репозиторій із вбудованою ШІ-системою (Claude Code): контекст, правила, скіли,
команди, субагенти, хуки-запобіжники, MCP та CI. Об'єкти тестування: https://www.saucedemo.com
(UI) і https://jsonplaceholder.typicode.com (API).

## Швидкий старт
```bash
python -m venv venv && venv\Scripts\activate      # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
pytest                      # усі тести (UI headless); -m api | ui | hooks
behave                      # BDD-сценарії
flake8                      # стиль коду
allure serve reports/allure-results   # звіт Allure (потрібні Allure CLI та Java)
```
Для UI-тестів потрібен Google Chrome. `HEADLESS=0 pytest -m ui` — із видимим браузером.
Збірка в Docker: `docker build -t qa-ai . && docker run --rm qa-ai pytest -m "api or hooks"`.

## Архітектура ШІ-системи
| Компонент | Де | Що робить |
|-----------|----|-----------|
| Контекст репозиторію | `CLAUDE.md`, `AGENTS.md` | структура, команди, стек, глобальні обмеження |
| Правила (rules) | `.claude/rules/*.md` | `ui-selenium-pom`, `api-requests`, `reporting-logging`; прив'язані до шляхів через `paths:` |
| Скіли (skills) | `.claude/skills/*/SKILL.md` | `test-design`, `failure-triage`, `bdd-gherkin` |
| Команди | `.claude/commands/*.md` | `/gen-test`, `/review-qa`, `/analyze-fail` |
| Субагенти | `.claude/agents/*.md` | `qa-reviewer` (лише читання), `test-implementer` (запис + pytest) |
| Хуки | `.claude/settings.json`, `.claude/hooks/` | `block_secrets.py` (PreToolUse), `lint_and_check.py` (PostToolUse), `run_affected_tests.sh` (Stop) |
| Git-хуки | `.pre-commit-config.yaml` | ті самі скрипти перед комітом (`pre-commit install`) |
| MCP | `.mcp.json` | Playwright (інспекція DOM) і GitHub; токен лише зі змінної `GITHUB_PERSONAL_ACCESS_TOKEN` |
| CI | `.github/workflows/tests.yml`, `Dockerfile` | flake8, тести хуків, API, UI, BDD, Allure-артефакт |

### Хуки (детерміновані запобіжники)
1. **Pre-edit / security** — `block_secrets.py` блокує запис секретів у файли та небезпечні
   shell-команди (`rm -rf /`, `curl | sh`, `git push --force`); код виходу 2 повертає причину агентові.
2. **Post-edit / quality** — `lint_and_check.py` після зміни `.py` запускає flake8 і шукає
   `time.sleep()`, локатори в тестах, тести без `assert`.
3. **Verification / Stop** — `run_affected_tests.sh` запускає змінені тести (pytest) і перевіряє
   `.feature` (`behave --dry-run`); завершити задачу можна лише після успіху.
   Потрібен `bash` (на Windows — Git Bash). `SKIP_VERIFY=1` вимикає перевірку на один запуск.

Хуки покриті автотестами: `pytest -m hooks`.

## Як користуватися
Відкрийте папку в Claude Code і викличте, наприклад:
```
/gen-test GET /posts/{id}
/review-qa tests/ui
/analyze-fail reports/last-failure.log
```
Докази роботи системи: [AI_WORKFLOW_DEMO.md](AI_WORKFLOW_DEMO.md).
