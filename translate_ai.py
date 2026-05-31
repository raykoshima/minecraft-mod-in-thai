"""
Translate all untranslated English values in th_th.json files using Claude Haiku API.
Skips keys that already have Thai text.
Preserves all §/& formatting codes exactly.

Usage:
    pip install anthropic
    set ANTHROPIC_API_KEY=your_key_here
    python translate_ai.py

Optional flags:
    --dry-run   Show stats without calling the API
    --mod NAME  Only translate a specific mod folder (e.g. --mod spore)
"""

import json
import os
import re
import sys
import time
from pathlib import Path

import anthropic

DECRESS_DIR = Path(__file__).parent / "decress_thai"
BATCH_SIZE = 60  # keys per API call
MODEL = "claude-haiku-4-5-20251001"

SYSTEM_PROMPT = """You are a Minecraft mod translator. Translate English item/block names and descriptions to Thai.

## Tone
Use natural Thai with a military/formal tone. Prefer formal vocabulary such as:
ดำเนินการ, ปฏิบัติการ, ติดตั้ง, ตรวจสอบ, ระบบ, หน่วย, ปฏิบัติ

## Standard Minecraft Terminology (always use these)
- Armor → ชุดเกราะ
- Sword → ดาบ
- Shield → โล่
- Inventory → กระเป๋า / อินเวนทอรี่
- Crafting → การคราฟต์
- Enchantment → การเสก
- Potion → ยา / โพชั่น
- Bow → ธนู
- Chest → หีบ
- Furnace → เตาหลอม
- Health → พลังชีวิต
- Mana → มานา
- Block → บล็อก
- Mob → มอบ
- Spawn → สปอน
- Biome → ไบโอม
- Dimension → มิติ
- Nether → เนเธอร์
- End → ดินแดนสุดท้าย
- Overworld → โลกหลัก
- Quest → ภารกิจ
- Skill → ทักษะ
- Level → ระดับ
- Damage → ความเสียหาย
- Boss → บอส

## Formatting Codes — NEVER translate or remove
Preserve ALL of these exactly as-is in the output:
- §0–§9, §a–§f — color codes
- §k §l §m §n §o — style codes
- §r — reset
- &0–&9, &a–&f, &r — alternate format codes
- %s %d %1$s %2$s etc. — placeholders
- \\n — newline
- {0} {1} {player} {item} etc. — template variables

Example:
  Input:  "§6IMPORTANT NOTES WHEN STARTING:§r"
  Output: "§6หมายเหตุสำคัญเมื่อเริ่มต้น:§r"

## Do NOT translate
- Mod names and brand names (keep in English)
- Values that are purely: formatting codes, numbers, "none", "true", "false", "default", or mod-internal identifiers

## Output format
Return ONLY a JSON object mapping each input key to its Thai translation.
No explanations, no markdown fences, just the raw JSON object."""

def is_thai(text: str) -> bool:
    return any('฀' <= c <= '๿' for c in text)

def has_english_words(text: str) -> bool:
    # Has English letters (not just symbols/numbers)
    return bool(re.search(r'[A-Za-z]', text))

# Values that are purely internal identifiers — skip even if they contain letters
_SKIP_EXACT = {"none", "true", "false", "default", "null", "yes", "no"}
_SKIP_PATTERN = re.compile(
    r'^('
    r'[\s\d§&%{}\\n,.:;!\-_=+*/()\'\"]*'  # only symbols/numbers/codes
    r'|[§&][0-9a-fk-or].*'                 # starts with a formatting code only
    r'|%\w+(\$\w+)?'                        # pure placeholder like %s %1$s
    r'|\{[^}]+\}'                           # pure template variable like {0}
    r')$'
)

def needs_translation(value: str) -> bool:
    if is_thai(value):
        return False
    if not has_english_words(value):
        return False
    if value.strip().lower() in _SKIP_EXACT:
        return False
    if _SKIP_PATTERN.match(value.strip()):
        return False
    return True

def extract_format_codes(text: str) -> list[str]:
    return re.findall(r'§[0-9a-fk-or]|&[0-9a-fk-or]|%[sd]|\{[^}]+\}', text)

def translate_batch(client: anthropic.Anthropic, batch: dict[str, str]) -> dict[str, str]:
    payload = json.dumps(batch, ensure_ascii=False, indent=2)
    prompt = f"Translate these Minecraft values to Thai:\n\n{payload}"

    response = client.messages.create(
        model=MODEL,
        max_tokens=4096,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )

    raw = response.content[0].text.strip()

    # Strip markdown code fences if present
    raw = re.sub(r'^```(?:json)?\s*', '', raw)
    raw = re.sub(r'\s*```$', '', raw)

    try:
        result = json.loads(raw)
    except json.JSONDecodeError:
        # Try to extract JSON object from response
        m = re.search(r'\{[\s\S]+\}', raw)
        if m:
            result = json.loads(m.group(0))
        else:
            print(f"  [WARN] Could not parse response, skipping batch")
            return {}

    return result

def validate_translation(original: str, translated: str) -> bool:
    orig_codes = set(extract_format_codes(original))
    trans_codes = set(extract_format_codes(translated))
    return orig_codes == trans_codes

def process_file(client: anthropic.Anthropic | None, json_path: Path, dry_run: bool) -> dict:
    with open(json_path, encoding="utf-8") as f:
        data: dict[str, str] = json.load(f)

    to_translate = {k: v for k, v in data.items() if needs_translation(v)}
    already_done = len(data) - len(to_translate)

    stats = {
        "total": len(data),
        "already_thai": already_done,
        "to_translate": len(to_translate),
        "translated": 0,
        "failed": 0,
    }

    if dry_run or not to_translate:
        return stats

    result = dict(data)  # copy

    keys = list(to_translate.keys())
    for i in range(0, len(keys), BATCH_SIZE):
        chunk_keys = keys[i:i + BATCH_SIZE]
        chunk = {k: to_translate[k] for k in chunk_keys}

        try:
            translations = translate_batch(client, chunk)
        except Exception as e:
            print(f"  [ERROR] API error: {e}")
            stats["failed"] += len(chunk_keys)
            time.sleep(2)
            continue

        for k in chunk_keys:
            original = to_translate[k]
            translated = translations.get(k) or translations.get(original)

            if not translated:
                stats["failed"] += 1
                continue

            if not validate_translation(original, translated):
                print(f"  [WARN] Format code mismatch for key '{k}', keeping original")
                stats["failed"] += 1
                continue

            result[k] = translated
            stats["translated"] += 1

        # Small delay to avoid rate limiting
        if i + BATCH_SIZE < len(keys):
            time.sleep(0.3)

    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    return stats

def main():
    dry_run = "--dry-run" in sys.argv
    mod_filter = None
    if "--mod" in sys.argv:
        idx = sys.argv.index("--mod")
        if idx + 1 < len(sys.argv):
            mod_filter = sys.argv[idx + 1]

    if dry_run:
        print("DRY RUN — no API calls will be made\n")
        client = None
    else:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            print("ERROR: Set ANTHROPIC_API_KEY environment variable")
            sys.exit(1)
        client = anthropic.Anthropic(api_key=api_key)

    json_files = sorted(DECRESS_DIR.rglob("th_th.json"))
    if mod_filter:
        json_files = [f for f in json_files if mod_filter.lower() in str(f).lower()]

    if not json_files:
        print(f"No th_th.json files found under {DECRESS_DIR}")
        sys.exit(1)

    total_stats = {"total": 0, "already_thai": 0, "to_translate": 0, "translated": 0, "failed": 0}

    for i, json_path in enumerate(json_files, 1):
        mod_name = json_path.parent.parent.name
        print(f"[{i}/{len(json_files)}] {mod_name} ... ", end="", flush=True)

        stats = process_file(client, json_path, dry_run)

        for k in total_stats:
            total_stats[k] += stats[k]

        if dry_run:
            print(f"{stats['to_translate']} need translation (of {stats['total']})")
        else:
            print(f"translated={stats['translated']} failed={stats['failed']} skipped(already thai)={stats['already_thai']}")

    print(f"\n{'='*50}")
    print(f"TOTAL: {total_stats['total']} keys across {len(json_files)} files")
    print(f"  Already Thai : {total_stats['already_thai']}")
    print(f"  Translated   : {total_stats['translated']}")
    print(f"  Failed       : {total_stats['failed']}")
    if total_stats['to_translate'] > 0:
        pct = total_stats['translated'] / total_stats['to_translate'] * 100
        print(f"  Success rate : {pct:.1f}%")

if __name__ == "__main__":
    main()
