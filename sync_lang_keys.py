import os
import json
import argparse


def sync_lang_keys(folder: str) -> None:
    if not os.path.isdir(folder):
        print(f"Invalid folder path: {folder}")
        return

    total_added = 0
    mods_synced = 0
    mods_skipped = 0

    for mod_name in sorted(os.listdir(folder)):
        lang_dir = os.path.join(folder, mod_name, "lang")
        en_path = os.path.join(lang_dir, "en_us.json")
        th_path = os.path.join(lang_dir, "th_th.json")

        if not os.path.isfile(en_path):
            continue

        try:
            with open(en_path, "r", encoding="utf-8") as f:
                en_data: dict[str, str] = json.load(f)
        except json.JSONDecodeError as e:
            print(f"[{mod_name}] Skipped (bad en_us.json: {e})")
            continue

        if os.path.isfile(th_path):
            try:
                with open(th_path, "r", encoding="utf-8") as f:
                    th_data: dict[str, str] = json.load(f)
            except json.JSONDecodeError as e:
                print(f"[{mod_name}] Skipped (bad th_th.json: {e})")
                continue
        else:
            th_data = {}

        missing_keys = [k for k in en_data if k not in th_data]

        if not missing_keys:
            mods_skipped += 1
            continue

        for key in missing_keys:
            th_data[key] = en_data[key]

        ordered = {k: th_data[k] for k in en_data if k in th_data}
        for k in th_data:
            if k not in ordered:
                ordered[k] = th_data[k]

        with open(th_path, "w", encoding="utf-8") as f:
            json.dump(ordered, f, ensure_ascii=False, indent=2)
            f.write("\n")

        created = not os.path.isfile(th_path) if not missing_keys else len(th_data) == len(missing_keys)
        label = "Created" if len(th_data) == len(missing_keys) else "Added"
        print(f"[{mod_name}] {label} {len(missing_keys)} keys")
        total_added += len(missing_keys)
        mods_synced += 1

    print(f"\nDone: {mods_synced} mods synced, {mods_skipped} already complete, {total_added} keys added total")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Sync missing keys from en_us.json into th_th.json using English values."
    )
    parser.add_argument("folder", help="Root folder containing mod subfolders (e.g. decress_thai)")
    args = parser.parse_args()

    sync_lang_keys(args.folder)
