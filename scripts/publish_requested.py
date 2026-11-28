#!/usr/bin/env python3
"""Write static pages for data/requested-prompts.json. Used by the daily build."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def publish(root=None):
    root = Path(root) if root else ROOT
    path = root / "api" / "render_prompt.py"
    spec = importlib.util.spec_from_file_location("render_prompt", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.write_all(root)


if __name__ == "__main__":
    pages = publish()
    print("requested pages", len(pages))
