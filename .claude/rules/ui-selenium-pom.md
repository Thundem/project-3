---
description: Правила для UI-тестів Selenium і Page Object
paths:
  - "tests/ui/**/*.py"
  - "pages/**/*.py"
  - "features/**"
---

# UI-тести: Page Object Model

- Усі UI-взаємодії виконуються через класи в `pages/`, що успадковують `BasePage`.
- Локатори зберігаються як атрибути класу сторінки (`LOGIN_BUTTON = (By.ID, "login-button")`),
  ніколи в тестах чи кроках behave.
- Пріоритет локаторів: `By.ID` та стабільні атрибути (`data-test`) → CSS Selector → XPath.
  Уникайте абсолютних XPath (`/html/body/div[2]/...`) та індексів елементів.
- **Заборонено `time.sleep()`.** Використовуйте явні очікування: `BasePage.find`, `click`,
  `wait_for_url_contains` (на основі `WebDriverWait`). Неявні очікування не змішуйте з явними.
- Тест не залежить від інших тестів: потрібний стан готуйте фікстурою (`inventory_page`).
- Дані для форм генеруйте через `utils/data_generator.py`, а не копіюйте в тест.
- Кожен тест перевіряє результат через `assert` (видимий текст, URL, лічильник тощо).
- Для варіацій даних застосовуйте `@pytest.mark.parametrize`, а не копіювання тестів.
