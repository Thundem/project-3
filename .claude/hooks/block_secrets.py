#!/usr/bin/env python3
"""Захисний хук (PreToolUse): блокує секрети у файлах і небезпечні shell-команди.

Режими:
  * хук агента: JSON події читається зі stdin; код виходу 2 блокує дію,
    а stderr повертається агентові як пояснення;
  * pre-commit: імена файлів передаються аргументами.
"""
import json
import os
import re
import sys

SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "ключ доступу AWS"),
    (r"gh[pousr]_[A-Za-z0-9]{36,}", "токен GitHub"),
    (r"sk-[A-Za-z0-9]{20,}", "API-ключ (sk-...)"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", "приватний ключ"),
    (r"(?i)bearer\s+[A-Za-z0-9._\-]{20,}", "Bearer-токен"),
    (r"(?i)\b(?:password|passwd|pwd|secret|token|api[_-]?key|x-api-key)\b[\"']?\s*[:=]\s*"
     r"[\"'][^\"'\s]{6,}[\"']", "жорстко прописані облікові дані"),
]

# Рядки з цими фрагментами не вважаються секретами (публічні демо-дані, читання з env).
ALLOWED_FRAGMENTS = ("secret_sauce", "os.getenv", "os.environ", "<your", "example")

DANGEROUS_COMMANDS = [
    (r"\brm\s+-[a-zA-Z]*[rR][a-zA-Z]*\s+(/|~|\$HOME|\*)(\s|$)",
     "рекурсивне видалення кореня/домашньої папки"),
    (r"\b(curl|wget)\b[^|;]*\|\s*(sudo\s+)?(ba)?sh\b",
     "виконання завантаженого скрипта (curl | sh)"),
    (r"\bgit\s+push\b.*(--force\b|\s-f\b)", "примусове надсилання git push --force"),
    (r"\bgit\s+reset\s+--hard\b", "git reset --hard"),
    (r"\bchmod\s+-R\s+777\b", "chmod -R 777"),
    (r"\bmkfs(\.\w+)?\b|\bdd\s+if=", "низькорівнева робота з диском"),
    (r":\(\)\s*\{\s*:\|:&\s*\};:", "fork-бомба"),
]

SCANNED_SUFFIXES = (".py", ".feature", ".json", ".yml", ".yaml", ".ini", ".cfg",
                    ".txt", ".sh", ".toml", ".env")
SKIPPED_DIRS = (".claude/hooks/",)


def find_secrets(text):
    """Повертає список (опис, рядок) для підозрілих рядків тексту."""
    findings = []
    for line in text.splitlines():
        if any(fragment in line for fragment in ALLOWED_FRAGMENTS):
            continue
        for pattern, label in SECRET_PATTERNS:
            if re.search(pattern, line):
                findings.append((label, line.strip()[:80]))
                break
    return findings


def find_dangerous(command):
    return [label for pattern, label in DANGEROUS_COMMANDS if re.search(pattern, command)]


def _new_text(tool_input):
    """Збирає весь новий текст, який агент хоче записати."""
    parts = [tool_input.get("content", ""), tool_input.get("new_string", "")]
    for edit in tool_input.get("edits", []) or []:
        parts.append(edit.get("new_string", ""))
    return "\n".join(p for p in parts if p)


def _norm(path):
    return path.replace("\\", "/")


def check_event(event):
    """Повертає список причин блокування для події хука."""
    tool = event.get("tool_name", "")
    tool_input = event.get("tool_input", {}) or {}
    reasons = []
    if tool == "Bash":
        command = tool_input.get("command", "")
        reasons += [f"небезпечна команда: {label}" for label in find_dangerous(command)]
        reasons += [f"секрет у команді: {label}" for label, _ in find_secrets(command)]
        return reasons
    path = _norm(tool_input.get("file_path", ""))
    name = os.path.basename(path)
    if name == ".env" or name.startswith(".env."):
        return [f"запис у файл зі змінними середовища ({name}) заборонено"]
    if any(d in path for d in SKIPPED_DIRS) or not path.endswith(SCANNED_SUFFIXES):
        return []
    for label, snippet in find_secrets(_new_text(tool_input)):
        reasons.append(f"{label}: «{snippet}»")
    return reasons


def _run_files(files):
    reasons = []
    for path in files:
        norm = _norm(path)
        if any(d in norm for d in SKIPPED_DIRS) or not norm.endswith(SCANNED_SUFFIXES):
            continue
        try:
            with open(path, encoding="utf-8") as handle:
                text = handle.read()
        except (OSError, UnicodeDecodeError):
            continue
        reasons += [f"{path}: {label}: «{snippet}»" for label, snippet in find_secrets(text)]
    return reasons


def main():
    if len(sys.argv) > 1:
        reasons = _run_files(sys.argv[1:])
    else:
        try:
            event = json.load(sys.stdin)
        except json.JSONDecodeError:
            return 0
        reasons = check_event(event)
    if reasons:
        print("ЗАБЛОКОВАНО захисним хуком block_secrets.py:", file=sys.stderr)
        for reason in reasons:
            print(f"  - {reason}", file=sys.stderr)
        print("Використовуйте змінні середовища (os.getenv) замість секретів у коді.",
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
