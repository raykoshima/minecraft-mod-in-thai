"""
Append the English name to translated item and block names, so players can
still search by English name in JEI / the creative menu:

    "item.minecraft.iron_sword": "ดาบเหล็ก"  ->  "ดาบเหล็ก (Iron Sword)"

Only name keys are touched: item.<mod>.<id> and block.<mod>.<id> (no further
dots, so tooltips and descriptions stay as they are). Running it twice changes
nothing.

Usage:
    python add_english_names.py DeceasedCraft_qwen [--dry-run]
"""

import json
import re
import sys
from pathlib import Path

NAME_KEY = re.compile(r"^(item|block)\.[^.]+\.[^.]+$")
FORMAT_CODE = re.compile(r"[§&][0-9a-fk-or]")


def is_thai(text: str) -> bool:
    return any("฀" <= c <= "๿" for c in text)


def with_english(thai: str, english: str) -> str | None:
    plain = FORMAT_CODE.sub("", english).strip()
    if not plain or not is_thai(thai) or "%" in plain or f"({plain})" in thai:
        return None
    # keep a trailing reset code at the very end
    if thai.endswith(("§r", "&r")):
        return f"{thai[:-2]} ({plain}){thai[-2:]}"
    return f"{thai} ({plain})"


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry_run = "--dry-run" in sys.argv
    if len(args) != 1 or not Path(args[0]).is_dir():
        sys.exit("usage: python add_english_names.py <folder> [--dry-run]")

    total = 0
    for th_path in sorted(Path(args[0]).rglob("th_th.json")):
        en_path = th_path.with_name("en_us.json")
        if not en_path.is_file():
            continue
        en = json.load(open(en_path, encoding="utf-8"))
        th = json.load(open(th_path, encoding="utf-8"))
        changed = 0
        for key, value in th.items():
            if NAME_KEY.match(key) and isinstance(en.get(key), str):
                new = with_english(value, en[key])
                if new:
                    th[key] = new
                    changed += 1
        if changed and not dry_run:
            th_path.write_text(json.dumps(th, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        total += changed
    print(f"{'Would update' if dry_run else 'Updated'} {total} item/block names")


if __name__ == "__main__":
    main()
