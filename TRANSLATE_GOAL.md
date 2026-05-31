# Translation Goal: Translate all th_th.json files in decress_thai/

## Objective
Translate all remaining English values in every `th_th.json` file under `decress_thai/*/lang/th_th.json` into Thai.

## Context
- Files are copies of `en_us.json` with **some values already translated to Thai**
- Values that are already in Thai → **leave them untouched**
- Values still in English (Latin characters) → **translate to Thai**
- Keys are never translated, only values

## Translation Style
- **Natural Thai** with a **military/formal tone** (ใช้ภาษาทหาร เช่น "ดำเนินการ", "ปฏิบัติการ", "ติดตั้ง", "ตรวจสอบ")
- **Keep official Minecraft Thai terminology**, examples:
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

## Formatting Codes — NEVER TRANSLATE
Minecraft uses formatting codes embedded in strings. **Do not translate or remove these — leave them exactly as-is:**
- `§0` to `§9`, `§a` to `§f` — color codes
- `§k`, `§l`, `§m`, `§n`, `§o` — style codes (obfuscated, bold, strikethrough, underline, italic)
- `§r` — reset code
- `&0` to `&9`, `&a` to `&f`, `&r`, etc. — alternate format codes (same rules)
- `%s`, `%d`, `%1$s`, `%2$s`, etc. — string/number placeholders (keep exactly as-is)
- `\n` — newline (keep as-is)
- `{0}`, `{1}`, `{player}`, `{item}`, etc. — template variables (keep as-is)

**Example:**
```
BEFORE: "§6IMPORTANT NOTES WHEN STARTING:§r"
AFTER:  "§6หมายเหตุสำคัญเมื่อเริ่มต้น:§r"
```

## How to Identify Untranslated Values
A value is **untranslated** if it consists primarily of Latin/ASCII characters (English text).
A value is **already translated** if it contains Thai characters (Unicode range U+0E00–U+0E7F).

> Exception: values that are purely formatting codes, numbers, placeholders (`%s`, `{0}`), or mod-internal identifiers (e.g. `"none"`, `"true"`, `"false"`, `"default"`) — leave those unchanged.

## Mod List (all folders under decress_thai/)
Translate `th_th.json` in every folder listed below:

acceleratedrendering, animal_pen, another_furniture, apocalypsenow, apoc_patches,
artifacts, atlaslib, attributeslib, baguettelib, bakery, balm, bcc,
betteradvancements, bettercombat, bigreactors, binocularsmod, biomebeats,
biomesoplenty, bloomingnature, bocchium, bookshelf, buildersdelight,
cable_facades, carryon, catalogue, cfm, cfm_wap, chalk, chloride, cleanview,
clean_tooltips, cloth-config2, cmdcam, cnpcgeckoaddon, colorwheel, comforts,
compressedengineering, configured, controllable, controlling, corpse,
cosmeticarmorreworked, cosmeticcorpsecompat, craftpresence, craft_config,
create, createaddition, createbigcannons, createdeco, createdieselgenerators,
create_central_kitchen, create_hypertube, create_radar, create_sa,
creativecore, crittersandcompanions, curios, curios_for_ammo_box, customnpcs,
darkpaintings, dcfixes, deaceased, deceasedcraft, deceased_expansion,
defaultoptions, diet, displaydelight, doapi, drippyloadingscreen, dummmmmmy,
durabilitytooltip, e4mc_minecraft, eatinganimation, eg_particle_interactions,
embeddium, embellishcraft, enchdesc, engineered_schematics, enhancedai,
enhancedblockentities, entityculling, entityjs, entity_model_features,
entity_texture_features, equipmentcompare, example_mod, explosionoverhaul,
exposure, ezvcsurvival, fancymenu, fancytrinkets, farmersdelight, fastbench,
fastload, fastpaintings, fastspawner, fragmentum, framework, ftblibrary,
ftbquests, ftbteams, ftbxmodcompat, fzzy_config, gamediscs, geckolib, gnetum,
gundb, hazardous, holdmyitems, hordes, horde_hoard, horror_element_mod,
immersiveengineering, immersivelanterns, immersive_aircraft, immersive_ballistic,
interiors, inventoryhud, iris, itemfilters, item_scrapper, jei, jeimultiblocks,
justoutdoorstuffs, legendarysurvivaladdon, legendarysurvivaloverhaul, legendarytabs,
libtooltips, lootr, loot_journal, lostcities, lostradar, lostworlds, lrtactical,
mapperbase, mcjtylib, meed, moa_decor_art, moa_decor_bath, moa_decor_science,
mobsunscreen, modernfix, moonlight, moreculling, mts, nameless_trinkets,
naturalist, naturescompass, observable, opacbonusclaims, openpartiesandclaims,
parcool, particlerain, particle_core, particular, patchouli, patpat_forge_port,
physicsmod, pingwheel, pipez, placebo, plushie_buddies, polymorph,
presencefootsteps, puffish_attributes, puffish_skills, quark, questsadditions,
redeco, refinedstorage, refinedstorageaddons, refueled, refurbished_furniture,
rocks, rsrequestify, scholar, screenshot_viewer, searchables, securitycraft,
sentrymechanicalarm, sereneseasons, shield_overhaul, shouldersurfing,
simpleenemymod, simpleshops, simplylight, slotmachinemod, smoothboot,
sodiumdynamiclights, solcarrot, sophisticatedbackpacks, sophisticatedcore,
soundofrain, sounds, sound_physics_remastered, spacecatasb, spore,
statuseffectbars, storagedrawers, structurify, stylisheffects,
supermartijn642corelib, tacz, taczammoquery, tacztweaks, tacz_eo,
taxfreelevels, tectonic, terrablender, texelspaintings, texturelocaleredirector,
theoneprobe, thulium, tmted, trashcans, trashslot, travelerstitles,
undead_revamp2, vanillamusicdiscs, vinery, visual_keybinder, voicechat,
v_slab_compat, wakes, waterdripsound, weaponthrow, wormhole,
xaerobetterpvp, xaeroworldmap, xpbook, yet_another_config_lib_v3,
zerocore, zeta, zombieawareness, zombie_extreme

## Suggested Approach
1. Process one mod folder at a time
2. Read the `th_th.json` file
3. For each key-value pair: if value contains Thai → skip; else → translate to Thai
4. Write the updated file back
5. Move to the next mod folder
6. Commit in batches (e.g. every 10-20 mods)
