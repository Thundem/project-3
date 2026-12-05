---
name: bdd-gherkin
description: Перетворює вимоги на BDD-сценарії Gherkin для behave (Feature, Scenario, Scenario Outline) і створює кроки на Page Object. Активуй при запитах "напиши BDD", "Gherkin", "behave", "сценарій Given/When/Then".
---

# Skill: BDD / Gherkin для behave

## Умови активації
Вимога або user story, яку потрібно описати сценаріями, або запит згенерувати `.feature`.

## Вхідні дані
User story / вимога, сторінка або ендпоінт, список прикладів даних (необов'язково).

## Послідовність дій
1. Сформулюй `Feature` (роль → бажання → користь).
2. Для кожного правила напиши `Scenario`; для варіацій даних — `Scenario Outline` + `Examples`.
3. Дотримуйся шаблону: `Given` — стан, `When` — дія, `Then` — перевірка (один результат).
   Мова кроків — англійська (єдина з наявними кроками); параметри — у лапках.
4. Повторно використовуй наявні кроки з `features/steps/`, нові додавай у ті ж файли.
5. Кроки реалізуй через Page Object (без локаторів). Перевірки — `assert` у кроках `Then`.
6. Перевір синтаксис: `behave --dry-run features/<файл>.feature`.

## Шаблон результату
```gherkin
Feature: <назва>
  As a <роль>
  I want <дія>
  So that <користь>

  Scenario Outline: <назва>
    Given ...
    When I enter username "<user>" and password "<pwd>"
    Then I should see the result "<result>"

    Examples:
      | user | pwd | result |
```
Плюс: перелік доданих кроків і результат `behave --dry-run`.
