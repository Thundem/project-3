#!/usr/bin/env bash
# Хук верифікації (Stop / pre-commit): запускає змінені тести або перевіряє .feature.
# Агент не може завершити задачу, доки перевірка не пройде (код виходу 2).
# Вимкнути на один запуск: SKIP_VERIFY=1.

cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
INPUT=""
[ -t 0 ] || INPUT=$(cat)

# Захист від нескінченного циклу: якщо агент уже продовжував через цей хук, дозволяємо зупинку
if echo "$INPUT" | grep -Eq '"stop_hook_active"[[:space:]]*:[[:space:]]*true'; then exit 0; fi
[ "${SKIP_VERIFY:-0}" = "1" ] && exit 0

PY="${PYTHON:-python}"
command -v "$PY" >/dev/null 2>&1 || PY=python3

if ! git rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  echo "Не git-репозиторій: перевірку змінених тестів пропущено." >&2
  exit 0
fi

CHANGED=$( { git diff --name-only HEAD 2>/dev/null; git ls-files --others --exclude-standard; } | sort -u)
TESTS=$(echo "$CHANGED" | grep -E '^tests/(ui|api)/test_.*\.py$' | while read -r f; do [ -f "$f" ] && echo "$f"; done)
FEATURES=$(echo "$CHANGED" | grep -E '^features/.*\.feature$' | while read -r f; do [ -f "$f" ] && echo "$f"; done)
SHARED=$(echo "$CHANGED" | grep -E '^(pages|utils)/.*\.py$|^conftest\.py$')

STATUS=0
OUT=$(mktemp)

if [ -n "$FEATURES" ]; then
  echo "Перевірка синтаксису .feature (behave --dry-run): $FEATURES"
  if ! "$PY" -m behave --dry-run --no-summary $FEATURES >"$OUT" 2>&1; then
    echo "Помилка синтаксису Gherkin:" >&2; tail -n 20 "$OUT" >&2; STATUS=2
  fi
fi

if [ -n "$TESTS" ]; then
  echo "Запуск змінених тестів: $TESTS"
  if ! "$PY" -m pytest $TESTS -q -p no:cacheprovider >"$OUT" 2>&1; then
    echo "Змінені тести не проходять, виправте їх перед завершенням:" >&2
    tail -n 30 "$OUT" >&2; STATUS=2
  fi
elif [ -n "$SHARED" ]; then
  echo "Змінено спільний код ($SHARED): запуск API-тестів як швидкої перевірки"
  if ! "$PY" -m pytest tests/api -q -p no:cacheprovider >"$OUT" 2>&1; then
    echo "API-тести не проходять:" >&2; tail -n 30 "$OUT" >&2; STATUS=2
  fi
fi

rm -f "$OUT"
exit $STATUS
