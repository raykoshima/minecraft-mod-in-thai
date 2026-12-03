"""
Translate all untranslated English values in th_th.json files with an LLM:
any OpenAI-compatible API (default) or the Claude API.
Skips keys that already have Thai text.
Preserves all §/& formatting codes exactly.

Usage:
    pip install openai        (or anthropic, for LLM_PROVIDER=anthropic)
    copy .env.example .env    (then put your key in it)
    python translate_ai.py

Settings come from .env (or real environment variables, which win):
    LLM_PROVIDER=openai     OPENAI_BASE_URL, OPENAI_API_KEY, OPENAI_MODEL
    LLM_PROVIDER=anthropic  ANTHROPIC_API_KEY, ANTHROPIC_MODEL, TRANSLATE_EFFORT
    TRANSLATE_DIR

Optional flags:
    --dry-run   Show stats without calling the API
    --mod NAME  Only translate a specific mod folder (e.g. --mod spore)
    --dir PATH  Override TRANSLATE_DIR (e.g. --dir decress_thai)
"""

import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

ROOT = Path(__file__).parent


def load_dotenv(path: Path) -> None:
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_dotenv(ROOT / ".env")

TARGET_DIR = ROOT / os.environ.get("TRANSLATE_DIR", "DeceasedCraft")
BATCH_SIZE = 60  # keys per API call
PROVIDER = os.environ.get("LLM_PROVIDER", "openai").lower()
if PROVIDER == "anthropic":
    MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-5")
else:
    MODEL = os.environ.get("OPENAI_MODEL", "qwen3.8-flash-next-uncen")
EFFORT = os.environ.get("TRANSLATE_EFFORT", "low")
CONCURRENCY = int(os.environ.get("TRANSLATE_CONCURRENCY", "8"))  # API calls at once

SYSTEM_PROMPT = """You are a Minecraft mod translator. Translate English item/block names and descriptions to Thai.

## Setting and tone
This modpack is a zombie apocalypse survival game: the world has fallen to an
infection, and the player scavenges, crafts and fights to stay alive.
Write natural Thai that fits that world: tense, gritty and survival-focused, like
a Thai zombie survival game or film. Item names stay short and clear; descriptions
and quest text may carry the mood of danger and scarcity. Keep the military flavor
for weapons, gear and radio messages (ปฏิบัติการ, ยุทโธปกรณ์, หน่วย), but do not
make everyday items sound like formal paperwork.

## Apocalypse terminology (always use these)
- Zombie / Undead → ซอมบี้
- Infected → ผู้ติดเชื้อ
- Infection → การติดเชื้อ
- Horde → ฝูงซอมบี้
- Outbreak → การระบาด
- Survivor → ผู้รอดชีวิต
- Supplies / Loot → เสบียง
- Scavenge → ค้นหาเสบียง
- Bandit / Raider → โจร
- Safe zone → เขตปลอดภัย
- Radiation → กัมมันตรังสี
- Bite → รอยกัด
- Cure → ยารักษา
- Wasteland → ดินแดนรกร้าง
- Portal → ประตูมิติ
- Reactor → เตาปฏิกรณ์
- Control Rod → แท่งควบคุม
- Fire Control (turrets) → ระบบควบคุมการยิง

## Other fixed terms
- Mangrove → ไม้โกงกาง
- Crimson / Warped (Nether wood types) → ไม้คริมสัน / ไม้วอร์ป (not a colour)
- Sofa → โซฟา
- Write every Thai word fully in Thai script; never mix Latin letters into the
  middle of a Thai word (wrong: "โซfa", right: "โซฟา").
- Guidebook and quest journal entries are written by the player in first
  person: "I" → ฉัน (never ผม).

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
    r'|(?:[§&][0-9a-fk-or]|\s)+'           # nothing but formatting codes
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
    return re.findall(r'§[0-9a-fk-or]|&[0-9a-fk-or]|%%|%(?:\d+\$)?[sdf]|\{[^}]+\}|\n', text)

def make_client():
    if PROVIDER == "anthropic":
        import anthropic
        key = os.environ.get("ANTHROPIC_API_KEY")
        if not key:
            sys.exit("ERROR: Put your key in ANTHROPIC_API_KEY in .env (see .env.example)")
        return anthropic.Anthropic(api_key=key)
    import openai
    key, base_url = os.environ.get("OPENAI_API_KEY"), os.environ.get("OPENAI_BASE_URL")
    if not key or not base_url:
        sys.exit("ERROR: Put OPENAI_API_KEY and OPENAI_BASE_URL in .env (see .env.example)")
    return openai.OpenAI(api_key=key, base_url=base_url, timeout=600)


def call_openai(client, prompt: str) -> str:
    # Qwen3-style servers accept enable_thinking; thinking roughly doubles the time per batch
    extra = None
    if os.environ.get("TRANSLATE_THINKING", "off").lower() == "off":
        extra = {"chat_template_kwargs": {"enable_thinking": False}}
    response = client.chat.completions.create(
        model=MODEL,
        extra_body=extra,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
    )
    choice = response.choices[0]
    if choice.finish_reason == "length":
        print("  [WARN] Response hit the length limit, output may be truncated")
    return choice.message.content or ""


def call_anthropic(client, prompt: str) -> str:
    # Streaming avoids HTTP timeouts with a large max_tokens. Thinking is
    # on by default, so the reply can contain thinking blocks before the text.
    # fallbacks="default" retries on another model if a safety classifier declines.
    with client.beta.messages.stream(
        model=MODEL,
        max_tokens=64000,
        system=SYSTEM_PROMPT,
        output_config={"effort": EFFORT},
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
        messages=[{"role": "user", "content": prompt}],
    ) as stream:
        response = stream.get_final_message()

    if response.stop_reason == "refusal":
        print("  [WARN] Model declined this batch, skipping")
        return ""
    if response.stop_reason == "max_tokens":
        print("  [WARN] Response hit max_tokens, output may be truncated")
    return "".join(b.text for b in response.content if b.type == "text")


def translate_batch(client, batch: dict[str, str]) -> dict[str, str]:
    payload = json.dumps(batch, ensure_ascii=False, indent=2)
    prompt = f"Translate these Minecraft values to Thai:\n\n{payload}"

    call = call_anthropic if PROVIDER == "anthropic" else call_openai
    raw = call(client, prompt)

    # Reasoning models (e.g. Qwen3) may put their thinking in <think> tags
    raw = re.sub(r"<think>[\s\S]*?</think>", "", raw).strip()

    # Strip markdown code fences if present
    raw = re.sub(r'^```(?:json)?\s*', '', raw)
    raw = re.sub(r'\s*```$', '', raw)

    # Decode the first JSON object and ignore anything after it
    # (the model sometimes appends a note or a second object).
    start = raw.find("{")
    try:
        result, _ = json.JSONDecoder().raw_decode(raw, start if start >= 0 else 0)
    except json.JSONDecodeError:
        print(f"  [WARN] Could not parse response, skipping batch")
        return {}

    return result if isinstance(result, dict) else {}

CJK = re.compile(r"[぀-ヿ㐀-鿿가-힯]")
BROKEN_CODE = re.compile(r"[§&](?![0-9a-fk-or])")  # e.g. "§า"
# Cyrillic, Arabic, Devanagari, Lao, Myanmar: never expected in Thai output
OTHER_SCRIPT = re.compile(r"[Ѐ-ӿ؀-ۿऀ-ॿ຀-໿က-႟]")


def fix_newlines(original: str, translated: str) -> str:
    """Models sometimes write a literal backslash-n instead of a line break."""
    if "\n" in original and "\\n" not in original:
        return translated.replace("\\n", "\n")
    return translated


def validate_translation(original: str, translated: str) -> bool:
    # Some models (Qwen) leak Chinese words into Thai output
    if CJK.search(translated) and not CJK.search(original):
        return False
    if OTHER_SCRIPT.search(translated) and not OTHER_SCRIPT.search(original):
        return False
    if len(BROKEN_CODE.findall(translated)) > len(BROKEN_CODE.findall(original)):
        return False
    # same codes, placeholders and line breaks, the same number of times each
    return sorted(extract_format_codes(original)) == sorted(extract_format_codes(translated))

def translate_chunk(client, chunk: dict[str, str], label: str) -> tuple[dict[str, str], int]:
    """Translate one batch. Returns (accepted translations, failed count)."""
    try:
        translations = translate_batch(client, chunk)
    except Exception as e:
        print(f"  [ERROR] {label}: API error: {e}", flush=True)
        return {}, len(chunk)

    accepted, failed = {}, 0
    for k, original in chunk.items():
        translated = translations.get(k) or translations.get(original)
        if isinstance(translated, str):
            translated = fix_newlines(original, translated)
        if not translated:
            failed += 1
        elif not validate_translation(original, translated):
            print(f"  [WARN] {label}: rejected translation for key '{k}', keeping original", flush=True)
            failed += 1
        else:
            accepted[k] = translated
    return accepted, failed


def process_file(client, pool: ThreadPoolExecutor | None, json_path: Path, dry_run: bool) -> dict:
    with open(json_path, encoding="utf-8") as f:
        data: dict[str, str] = json.load(f)

    to_translate = {k: v for k, v in data.items() if needs_translation(v)}
    stats = {
        "total": len(data),
        "already_thai": len(data) - len(to_translate),
        "to_translate": len(to_translate),
        "translated": 0,
        "failed": 0,
    }
    if dry_run or not to_translate:
        return stats

    # Split the file into batches and hand them all to the shared pool at once
    label = json_path.parent.parent.name
    keys = list(to_translate)
    futures = [
        pool.submit(translate_chunk, client, {k: to_translate[k] for k in keys[i:i + BATCH_SIZE]}, label)
        for i in range(0, len(keys), BATCH_SIZE)
    ]
    result = dict(data)
    for future in futures:
        accepted, failed = future.result()
        result.update(accepted)
        stats["translated"] += len(accepted)
        stats["failed"] += failed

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

    target_dir = TARGET_DIR
    if "--dir" in sys.argv:
        idx = sys.argv.index("--dir")
        if idx + 1 < len(sys.argv):
            target_dir = ROOT / sys.argv[idx + 1]

    print(f"Model: {MODEL} (effort={EFFORT}, concurrency={CONCURRENCY})  Folder: {target_dir}")

    if dry_run:
        print("DRY RUN — no API calls will be made\n")
        client = None
    else:
        client = make_client()

    json_files = sorted(target_dir.rglob("th_th.json"))
    if mod_filter:
        json_files = [f for f in json_files if mod_filter.lower() in str(f).lower()]

    if not json_files:
        print(f"No th_th.json files found under {target_dir}")
        sys.exit(1)

    total_stats = {"total": 0, "already_thai": 0, "to_translate": 0, "translated": 0, "failed": 0}

    # Batches from every file share one pool, so up to CONCURRENCY requests run
    # at once. Files get their own pool so a big file doesn't hold up the rest.
    batch_pool = None if dry_run else ThreadPoolExecutor(CONCURRENCY)
    with ThreadPoolExecutor(1 if dry_run else CONCURRENCY) as file_pool:
        futures = {file_pool.submit(process_file, client, batch_pool, p, dry_run): p for p in json_files}
        for done, future in enumerate(as_completed(futures), 1):
            mod_name = futures[future].parent.parent.name
            stats = future.result()
            for k in total_stats:
                total_stats[k] += stats[k]
            if dry_run:
                result = f"{stats['to_translate']} need translation (of {stats['total']})"
            else:
                result = f"translated={stats['translated']} failed={stats['failed']} skipped(already thai)={stats['already_thai']}"
            print(f"[{done}/{len(json_files)}] {mod_name} ... {result}", flush=True)
    if batch_pool:
        batch_pool.shutdown()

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
