#!/usr/bin/env python3
"""Fail when a font-size is not one of the type tokens in type.css."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOKENS = {
    "var(--fs-meta)",
    "var(--fs-small)",
    "var(--fs-body)",
    "var(--fs-title-3)",
    "var(--fs-title-2)",
    "var(--fs-title-1)",
    "var(--fs-display)",
    "var(--fs-strap)",
}
ALIASES = {
    "var(--fs-xs)",
    "var(--fs-sm)",
    "var(--fs-base)",
    "var(--fs-md)",
    "var(--fs-lg)",
    "var(--fs-xl)",
    "var(--fs-2xl)",
    "var(--fs-3xl)",
    "var(--fs-h1)",
    "var(--fs-h2)",
    "var(--fs-h3)",
    "var(--fs-h4)",
    "var(--t-s)",
    "var(--t-m)",
    "var(--t-b)",
    "var(--t-r)",
    "var(--t-1)",
    "var(--t-2)",
    "var(--t-3)",
    "var(--t-4)",
}
ALLOWED = TOKENS | ALIASES | {"inherit", "initial", "unset", "revert", "1em", "100%", "0"}
SKIP_DIRS = {".git", "node_modules", "link-check"}
FONT_SIZE = re.compile(r"font-size\s*:\s*([^;{}]+?)(?=\s*[;}\"'`]|$)", re.I)
FONT_SHORTHAND = re.compile(r"(?<![\w-])font\s*:\s*([^;{}]+?)(?=\s*[;}\"'`]|$)", re.I)
SIZE_IN_SHORTHAND = re.compile(
    r"(?:^|[\s/])((?:clamp\([^)]*\)|max\([^)]*\)|min\([^)]*\)|[\d.]+(?:px|r?em|vw|vh|cqw|cqi|ch)|var\(--[^)]+\)))",
    re.I,
)


def allowed(value: str) -> bool:
    value = re.sub(r"\s*!important\s*$", "", value.strip(), flags=re.I)
    value = re.sub(r"\s+", "", value)
    return value in {re.sub(r"\s+", "", item) for item in ALLOWED}


def check_text(path: Path, text: str) -> list[str]:
    problems = []
    for match in FONT_SIZE.finditer(text):
        raw = match.group(1).strip()
        if not allowed(raw):
            line = text.count("\n", 0, match.start()) + 1
            problems.append(f"{path.relative_to(ROOT)}:{line}: font-size is not a token: {raw}")
    for match in FONT_SHORTHAND.finditer(text):
        raw = match.group(1).strip()
        if raw.lower() in {"inherit", "initial", "unset"}:
            continue
        sizes = SIZE_IN_SHORTHAND.findall(raw)
        for size in sizes:
            if size.startswith("var(--font-") or re.fullmatch(r"[\d.]+", size):
                # Font families and bare weights or line-heights are not sizes.
                continue
            if size.startswith("var(") and not allowed(size):
                line = text.count("\n", 0, match.start()) + 1
                problems.append(f"{path.relative_to(ROOT)}:{line}: font shorthand size is not a token: {size}")
                continue
            if not size.startswith("var(") and not allowed(size):
                line = text.count("\n", 0, match.start()) + 1
                problems.append(f"{path.relative_to(ROOT)}:{line}: font shorthand size is not a token: {size}")
    return problems


def iter_files():
    for path in ROOT.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if path.suffix.lower() in {".css", ".html"} and path.name != "type.css":
            yield path


def main() -> int:
    problems = []
    type_css = (ROOT / "type.css").read_text(encoding="utf-8")
    for token in ("--fs-meta", "--fs-small", "--fs-body", "--fs-title-3", "--fs-title-2", "--fs-title-1", "--fs-display"):
        if token not in type_css:
            problems.append(f"type.css: missing {token}")
    for path in iter_files():
        if path.name in {"lint_typography.py", "editorial.css"}:
            # editorial.css is Kunal's prototype stylesheet, copied verbatim.
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        problems.extend(check_text(path, text))
    if problems:
        print(f"Typography lint failed: {len(problems)} one-off font sizes")
        for item in problems[:80]:
            print(item)
        if len(problems) > 80:
            print(f"... {len(problems) - 80} more")
        return 1
    print("Typography lint passed: every font-size uses a token.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
