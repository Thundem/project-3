#!/usr/bin/env python3
"""Хук якості (PostToolUse): після зміни .py запускає flake8 і шукає QA-антипатерни.

Перевіряє:
  * flake8 (PEP8, помилки);
  * time.sleep() у tests/, pages/, features/;
  * локатори Selenium (By., find_element) у тестах і кроках;
  * тестові функції без assert / pytest.raises.
Код виходу 2 повертає зауваження агентові, щоб той їх виправив.
"""
import ast
import json
import os
import re
import subprocess
import sys

SLEEP_DIRS = ("tests/", "pages/", "features/")
NO_LOCATOR_DIRS = ("tests/ui/", "features/steps/")


def _norm(path):
    return path.replace("\\", "/")


def _relative(path):
    root = os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd())
    try:
        return _norm(os.path.relpath(path, root))
    except ValueError:
        return _norm(path)


def check_source(rel_path, source):
    """Повертає список зауважень до вихідного коду (без запуску flake8)."""
    problems = []
    lines = source.splitlines()
    if rel_path.startswith(SLEEP_DIRS):
        for number, line in enumerate(lines, 1):
            if re.search(r"\btime\.sleep\s*\(", line):
                problems.append(f"{rel_path}:{number}: заборонено time.sleep(), "
                                "використайте явне очікування WebDriverWait")
    if rel_path.startswith(NO_LOCATOR_DIRS):
        for number, line in enumerate(lines, 1):
            if re.search(r"\bBy\.|\.find_element", line):
                problems.append(f"{rel_path}:{number}: локатори мають бути в Page Object, "
                                "а не в тестах/кроках")
    if os.path.basename(rel_path).startswith("test_") and rel_path.startswith("tests/"):
        try:
            tree = ast.parse(source)
        except SyntaxError as error:
            return problems + [f"{rel_path}:{error.lineno}: синтаксична помилка"]
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                has_check = any(isinstance(n, ast.Assert) for n in ast.walk(node)) or any(
                    isinstance(n, ast.Attribute) and n.attr in ("raises", "fail")
                    for n in ast.walk(node))
                if not has_check:
                    problems.append(f"{rel_path}:{node.lineno}: тест {node.name} "
                                    "не містить assert")
    return problems


def run_flake8(path):
    """Запускає flake8; повертає список рядків зауважень."""
    try:
        result = subprocess.run([sys.executable, "-m", "flake8", path],
                                capture_output=True, text=True, timeout=60, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return []
    if "No module named flake8" in result.stderr:
        print("flake8 не встановлено: pip install -r requirements.txt", file=sys.stderr)
        return []
    return [line for line in result.stdout.splitlines() if line.strip()]


def check_file(path):
    if not path.endswith(".py") or not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as handle:
        source = handle.read()
    return check_source(_relative(path), source) + run_flake8(path)


def main():
    if len(sys.argv) > 1:
        files = sys.argv[1:]
    else:
        try:
            event = json.load(sys.stdin)
        except json.JSONDecodeError:
            return 0
        path = (event.get("tool_input") or {}).get("file_path", "")
        files = [path] if path else []
    problems = []
    for path in files:
        problems += check_file(path)
    if problems:
        print("Хук lint_and_check.py знайшов проблеми, виправте їх:", file=sys.stderr)
        for problem in problems:
            print(f"  - {problem}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
