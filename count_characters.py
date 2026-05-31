import json
import os

DECRESS_DIR = os.path.join(os.path.dirname(__file__), "decress_thai")

def count_mod_characters(mod_path):
    en_path = os.path.join(mod_path, "lang", "en_us.json")
    th_path = os.path.join(mod_path, "lang", "th_th.json")

    result = {"en_chars": 0, "en_keys": 0, "th_chars": 0, "th_keys": 0, "untranslated_chars": 0, "untranslated_keys": 0}

    en_data = {}
    th_data = {}

    if os.path.isfile(en_path):
        with open(en_path, "r", encoding="utf-8") as f:
            en_data = json.load(f)
        result["en_chars"] = sum(len(v) for v in en_data.values())
        result["en_keys"] = len(en_data)

    if os.path.isfile(th_path):
        with open(th_path, "r", encoding="utf-8") as f:
            th_data = json.load(f)
        result["th_chars"] = sum(len(v) for v in th_data.values())
        result["th_keys"] = len(th_data)

    if en_data and th_data:
        untranslated = {k: v for k, v in en_data.items() if k not in th_data}
        result["untranslated_chars"] = sum(len(v) for v in untranslated.values())
        result["untranslated_keys"] = len(untranslated)

    return result


def main():
    total_en_chars = 0
    total_en_keys = 0
    total_th_chars = 0
    total_th_keys = 0
    total_untranslated_chars = 0
    total_untranslated_keys = 0
    mod_results = []

    for mod_name in sorted(os.listdir(DECRESS_DIR)):
        mod_path = os.path.join(DECRESS_DIR, mod_name)
        if not os.path.isdir(mod_path):
            continue

        result = count_mod_characters(mod_path)
        total_en_chars += result["en_chars"]
        total_en_keys += result["en_keys"]
        total_th_chars += result["th_chars"]
        total_th_keys += result["th_keys"]
        total_untranslated_chars += result["untranslated_chars"]
        total_untranslated_keys += result["untranslated_keys"]

        mod_results.append((mod_name, result))

    print("=" * 80)
    print("MINECRAFT MOD TRANSLATION CHARACTER COUNT")
    print("=" * 80)
    print()

    print(f"{'Mod':<40} {'EN chars':>10} {'TH chars':>10} {'Untranslated':>12} {'Keys':>6}")
    print("-" * 80)

    for mod_name, r in mod_results:
        name = mod_name[:38]
        print(f"{name:<40} {r['en_chars']:>10,} {r['th_chars']:>10,} {r['untranslated_chars']:>12,} {r['en_keys']:>6,}")

    print("-" * 80)
    print(f"{'TOTAL':<40} {total_en_chars:>10,} {total_th_chars:>10,} {total_untranslated_chars:>12,} {total_en_keys:>6,}")
    print()
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print(f"  Total mods:                {len(mod_results):>10,}")
    print(f"  Total EN characters:       {total_en_chars:>10,}")
    print(f"  Total TH characters:       {total_th_chars:>10,}")
    print(f"  Untranslated characters:   {total_untranslated_chars:>10,}")
    print(f"  Total EN keys:             {total_en_keys:>10,}")
    print(f"  Total TH keys:             {total_th_keys:>10,}")
    print(f"  Untranslated keys:         {total_untranslated_keys:>10,}")
    print(f"  Translation coverage:      {(total_th_keys / total_en_keys * 100) if total_en_keys else 0:>9.1f}%")
    print()

    if total_en_chars > 0:
        print("=" * 80)
        print("API COST ESTIMATES (for untranslated text)")
        print("=" * 80)
        chars = total_untranslated_chars
        print(f"  Characters to translate:   {chars:>10,}")
        print()
        print(f"  DeepL API Free:            500,000 chars/month free")
        print(f"  DeepL API Pro:             $20/month + $25 per 1M chars")
        print(f"    Estimated cost:          ${chars / 1_000_000 * 25:>9.2f}")
        print()
        print(f"  Google Translate API:      500,000 chars/month free")
        print(f"    Then $20 per 1M chars")
        print(f"    Estimated cost:          ${chars / 1_000_000 * 20:>9.2f}")
        print()
        tokens_approx = chars / 4
        print(f"  Claude API (estimate):     ~{tokens_approx:,.0f} input tokens")
        print(f"    Claude Haiku:            ${tokens_approx / 1_000_000 * 1:>9.2f} (input) + output")
        print(f"    Claude Sonnet:           ${tokens_approx / 1_000_000 * 3:>9.2f} (input) + output")


if __name__ == "__main__":
    main()
