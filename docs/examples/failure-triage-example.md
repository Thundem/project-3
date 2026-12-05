# Результат скіла `failure-triage`: два приклади тріажу

> Логи нижче змодельовані для демонстрації формату (реальні збої на тестовому стенді не
> відтворювалися). Структура логу відповідає виводу pytest.

## Приклад A. Дефект продукту

```
FAILED tests/ui/test_inventory_sort.py::test_sorting_options[Price (low to high)-False-price]
E   AssertionError: assert [29.99, 9.99, 15.99, 49.99, 7.99, 15.99] == [7.99, 9.99, 15.99, 15.99, 29.99, 49.99]
E     At index 0 diff: 29.99 != 7.99
```
Повторний запуск (3 з 3) — падіння стабільне; скриншот показує вибраний пункт
«Price (low to high)», але товари в довільному порядку.

### Тріаж
- Тест: `test_sorting_options[Price (low to high)]`
- Причина: **дефект продукту** (впевненість: High)
- Обґрунтування: `AssertionError` із чітким розходженням, відтворюється стабільно, локатори
  знайдені (немає `NoSuchElement`/`Timeout`), інші варіанти сортування проходять.
- Підтвердження: ручна перевірка на сайті в тому ж браузері.

### Баг-репорт (Jira)
**Summary:** Сортування «Price (low to high)» на сторінці Products не впорядковує товари за ціною
**Environment:** Chrome 141, Windows 11, Swag Labs (користувач standard_user)
**Steps to Reproduce:**
1. Відкрити сторінку входу й увійти як `standard_user` / публічний демо-пароль.
2. На сторінці Products відкрити випадаючий список сортування.
3. Обрати «Price (low to high)».
**Actual Result:** Ціни йдуть у порядку 29.99, 9.99, 15.99, 49.99, 7.99, 15.99.
**Expected Result:** Ціни зростають: 7.99, 9.99, 15.99, 15.99, 29.99, 49.99.
**Severity:** Major (ключова функція каталогу працює некоректно)
**Priority:** Medium
**Attachments:** скриншот Allure, лог `test_sorting_options`

---

## Приклад B. Нестабільне середовище

```
ERROR tests/api/test_posts_api.py::TestPostsApi::test_get_post_by_id[50]
E   requests.exceptions.ConnectTimeout: HTTPSConnectionPool(host='jsonplaceholder.typicode.com',
    port=443): Max retries exceeded (Caused by ConnectTimeoutError)
```
Інші 5 тестів у тому ж запуску пройшли; повторний запуск через хвилину — усі зелені.

### Тріаж
- Причина: **нестабільне середовище** (впевненість: High)
- Обґрунтування: мережевий виняток без відповіді сервера, непослідовне падіння, код тесту не змінювався.
- Рекомендація: баг-репорт не створювати; додати повтор запиту (`urllib3.Retry`) у `ApiClient`
  або запускати з `--reruns 1` для API-маркера.
