#!/usr/bin/env python3
"""Validate Spanish localization coverage and interpolation placeholders."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOGS = [
    "Lazyflow/Resources/Localizable.xcstrings",
    "Lazyflow/Resources/AppShortcuts.xcstrings",
    "Lazyflow/Resources/InfoPlist.xcstrings",
    "LazyflowWidget/Localizable.xcstrings",
    "LazyflowWatch/Resources/Localizable.xcstrings",
]
FORMAT = re.compile(r"%(?:(\d+)\$)?(lld|@|%)")
NAMED = re.compile(r"\$\{[^}]+\}")

def signature(value):
    result = []
    next_index = 1
    for index, kind in FORMAT.findall(value):
        if kind == "%":
            result.append((0, kind))
        else:
            result.append((int(index) if index else next_index, kind))
            next_index += 1
    return sorted(result)

errors = []
total = 0
for catalog in CATALOGS:
    data = json.loads((ROOT / catalog).read_text(encoding="utf-8"))
    for key, entry in data["strings"].items():
        if not key or entry.get("shouldTranslate") is False:
            continue
        total += 1
        loc = entry.get("localizations", {}).get("es-MX", {})
        if "stringSet" in loc:
            values = loc["stringSet"].get("values", [])
            if not values or any(sorted(NAMED.findall(v)) != sorted(NAMED.findall(key)) for v in values):
                errors.append(f"{catalog}: invalid shortcut {key}")
        else:
            value = loc.get("stringUnit", {}).get("value")
            if not value or signature(key) != signature(value):
                errors.append(f"{catalog}: missing translation or incompatible placeholder: {key}")
if errors:
    raise SystemExit("\n".join(errors))
print(f"PASS: {total} localized entries validated.")
