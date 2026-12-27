# UWE 1.1.1 RC195 — Фактический слепок баланса (Этап 0)

- **Версия слепка:** `stage0-rc195-v1.0` (2026-12-25T17:34:04Z)
- **Статус:** Только факты из живого VFS и поставки. Рекомендации по балансу намеренно исключены.
- **Полные машиночитаемые данные:** `00_LIVE_BALANCE_SNAPSHOT.json`
- **Сверка RC195 / D: / E::** `00_RELEASE_DIFF.md`
- **Общая сетка сценариев:** `00_SCENARIOS.json`
- **Контрольные суммы:** `00_SNAPSHOT_CHECKSUMS.json`

## 1. Общие счётчики VFS и прототипов (Цель A: RC195 vs Цель B: D:)

- **Слоёв в `mods_order.txt`:** RC195 = `43`, D: = `45` (отличие — только 2 локализационных архива `loc_voice_1c.dat` и `loc_text_1c.dat`).
- **Уникальных файлов в VFS:** RC195 = `51349`, D: = `51399`.
- **Типы Item PRO (фактический пересчёт по `items.lst`, без подгонки под 129):** `{'ammo': 33, 'armor': 23, 'container': 124, 'drug': 34, 'key': 11, 'misc': 299, 'weapon': 129}`.
- **Классификация оружия (`type=weapon`, всего 129):** `{'accessible_player': 119, 'npc_only_or_natural': 7, 'special_or_unique': 3}`.
- **Critter PRO:** всего `553`, ключевых образцов в JSON: `63`.
- **VAULT13.GAM GVAR count:** `791`.
- **Worldmap (`data/worldmap.txt`):** победитель `ecco_top_compat.dat`, `[Data]` = `{'forced': '100%', 'frequent': '7%', 'common': '5%', 'uncommon': '3%', 'rare': '2%', 'none': '0%', 'terrain_types': 'Desert:1, Mountain:2, City:1, Ocean:1', 'terrain_short_names': 'DES, MNT, CTY, OCN'}`, таблиц встреч = `77`.
- **AI (`data/ai.txt`):** победитель `ecco_top_compat.dat`, пакетов = `202`, партийных = `95`.

## 2. Независимая выборочная сверка 10 PID (сырое бинарное чтение `.pro`)

| PID | Название (EN / RU) | Победитель VFS | Тип | Цена | Вес | Ключевые поля | SHA-256 (12) |
|---:|---|---|---|---:|---:|---|---|
| 8 | 10mm Pistol / Пистолет 10 мм | `rpu_y_ecco.dat` | 3 | 250 | 3 | `{'dmg': [5, 10], 'range': [18, 0], 'min_st': 3, 'ap': [4, 0], 'ammo_pid': 29, 'mag_size': 10}` | `0a86ceffe6d5` |
| 10 | Hunting Rifle / Охотничье ружье | `ecco_top_compat.dat` | 3 | 1000 | 8 | `{'dmg': [12, 20], 'range': [40, 0], 'min_st': 5, 'ap': [5, 0], 'ammo_pid': 34, 'mag_size': 10}` | `bf8ba12c39ee` |
| 242 | Combat Shotgun / Боевой дробовик | `combat_ballistics.dat` | 3 | 1750 | 10 | `{'dmg': [14, 26], 'range': [26, 18], 'min_st': 5, 'ap': [5, 6], 'ammo_pid': 95, 'mag_size': 9}` | `7780cd53cd1c` |
| 350 | Bozar / Бозар | `combat_ballistics.dat` | 3 | 6000 | 20 | `{'dmg': [55, 90], 'range': [40, 0], 'min_st': 7, 'ap': [6, 0], 'ammo_pid': 610, 'mag_size': 5}` | `b9d557c35a81` |
| 95 | 12 ga. Buckshot / 12 кал. картечь | `combat_ballistics.dat` | 4 | 115 | 1 | `{'pack_size': 10, 'ac_mod': -20, 'dr_mod': 20, 'dmg_mult': 5, 'dmg_div': 4}` | `6f2d2ad7dbb8` |
| 34 | .223 FMJ / 5,56х45 мм об. | `rpu_y_ecco.dat` | 4 | 150 | 1 | `{'pack_size': 30, 'ac_mod': 0, 'dr_mod': -10, 'dmg_mult': 1, 'dmg_div': 1}` | `11639f01bf9f` |
| 1 | Leather Armor / Кожаная броня | `rpu_y_ecco.dat` | 0 | 700 | 8 | `{'ac': 15, 'dr_normal': 20, 'dt_normal': 2}` | `a0ef81132275` |
| 3 | Power Armor / Силовая броня | `rpu_y_ecco.dat` | 0 | 10500 | 85 | `{'ac': 10, 'dr_normal': 40, 'dt_normal': 12}` | `a99ee401344a` |
| 40 | Stimpak / Стимулятор | `rpu_y_ecco.dat` | 2 | 150 | 0 | `{'stats': [-2, 35, 37], 'immediate': [12, 18, 0]}` | `af917449c621` |
| 144 | Super Stimpak / Суперстимулятор | `rpu_y_ecco.dat` | 2 | 350 | 1 | `{'stats': [35, -1, 37], 'immediate': [75, 0, 0]}` | `3b60c64e56d2` |

## 3. Активные глобальные скрипты (`gl_*.int`) и карта хуков `HOOK_*`

> **Ограничение статики:** sFall executes global scripts in internal registration order; mods_order.txt determines VFS file winning only, NOT runtime hook invocation order. Exact call order requires live sFall debug/trace logging.

Всего активных `gl_*.int` в VFS: **105**.

### Карта зарегистрированных хуков (по локальным `.ssl` исходникам)

| Хук (`HOOK_*`) | Владелец (`.int` / `.dat`) | Регистрация | Процедура | Соответствие INT↔SSL |
|---|---|---|---|---|
| `56` | `scripts\gl_combat_ballistics.int` (`combat_ballistics.dat`) | `register_hook_proc` | `c189_roll` | OK (twin SHA) |
| `CB_ATTACK_PHASE` | `scripts\gl_combat_ballistics.int` (`combat_ballistics.dat`) | `register_hook_proc` | `cb_attack_phase` | OK (twin SHA) |
| `FIX186_ATTACK` | `scripts\gl_pbs_critical_table.int` (`combat_ballistics.dat`) | `register_hook_proc` | `f186_attack` | OK (twin SHA) |
| `FIX186_FINALROLL` | `scripts\gl_pbs_critical_table.int` (`combat_ballistics.dat`) | `register_hook_proc` | `f186_final` | OK (twin SHA) |
| `HOOK_AFTERHITROLL` | `scripts\gl_molotov.int` (`ecco_top_compat.dat`) | `register_hook_proc` | `afterhitroll_handler` | OK (twin SHA) |
| `HOOK_BARTERPRICE` | `scripts\gl_pbs_barter.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `barterprice_handler` | NO_TWIN_INT |
| `HOOK_BESTWEAPON` | `scripts\gl_party_equip.int` (`party_equip.dat`) | `register_hook_proc_spec` | `bestweapon_lock_handler` | OK (twin SHA) |
| `HOOK_BESTWEAPON` | `scripts\gl_pbs_ai.int` (`combat_ballistics.dat`) | `register_hook_proc` | `bestweapon_handler` | OK (twin SHA) |
| `HOOK_CALCAPCOST` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `apcost_handler` | NO_TWIN_INT |
| `HOOK_CANUSEWEAPON` | `scripts\gl_party_equip.int` (`party_equip.dat`) | `register_hook_proc_spec` | `canuseweapon_lock_handler` | OK (twin SHA) |
| `HOOK_COMBATDAMAGE` | `scripts\gl_combat_ballistics.int` (`combat_ballistics.dat`) | `register_hook_proc_spec` | `combatdamage_falloff_handler` | OK (twin SHA) |
| `HOOK_COMBATDAMAGE` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc_spec` | `combatdamage_hook` | OK (twin SHA) |
| `HOOK_COMBATDAMAGE` | `scripts\gl_pbs_critical_table.int` (`combat_ballistics.dat`) | `register_hook_proc` | `combatdamage_handler` | OK (twin SHA) |
| `HOOK_COMBATDAMAGE` | `scripts\gl_pbs_critical_table.int` (`combat_ballistics.dat`) | `register_hook_proc` | `combatdamage_handler` | OK (twin SHA) |
| `HOOK_COMBATDAMAGE` | `scripts\gl_rpg26.int` (`ecco_top_compat.dat`) | `register_hook_proc_spec` | `combatdamage_handler` | OK (twin SHA) |
| `HOOK_COMBATDAMAGE` | `scripts\gl_wv_core.int` (`wasteland_voices.dat`) | `register_hook_proc` | `combatdamage_handler` | OK (twin SHA) |
| `HOOK_COMBATTURN` | `scripts\gl_combat_ballistics.int` (`combat_ballistics.dat`) | `register_hook_proc` | `combatturn_handler` | OK (twin SHA) |
| `HOOK_COMBATTURN` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `combatturn_hook` | OK (twin SHA) |
| `HOOK_COMBATTURN` | `scripts\gl_highlighting.int` (`qa_phase4_input.dat`) | `register_hook_proc` | `RefreshAfterTurn` | OK (twin SHA) |
| `HOOK_COMBATTURN` | `scripts\gl_laststand.int` (`rpu_russian_uncensored.dat`) | `register_hook_proc` | `combatturn_handler` | OK (twin SHA) |
| `HOOK_COMBATTURN` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `combatturn_handler` | NO_TWIN_INT |
| `HOOK_COMBATTURN` | `scripts\gl_temple_hints.int` (`rpu_russian_uncensored.dat`) | `register_hook_proc` | `combatturn_handler` | OK (twin SHA) |
| `HOOK_DESCRIPTIONOBJ` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc_spec` | `v3_description` | OK (twin SHA) |
| `HOOK_DESCRIPTIONOBJ` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `description_obj_handler` | OK (twin SHA) |
| `HOOK_DESCRIPTIONOBJ` | `scripts\gl_pbs_healing_skills.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `descriptionobj_hook` | NO_TWIN_INT |
| `HOOK_DRUGSEFFECT` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `med_effect_handler` | NO_TWIN_INT |
| `HOOK_ENCOUNTER` | `scripts\gl_tactical_encounters.int` (`tactical_encounters.dat`) | `register_hook_proc` | `encounter_hook` | OK (twin SHA) |
| `HOOK_FINDTARGET` | `scripts\gl_combat_ballistics.int` (`combat_ballistics.dat`) | `register_hook_proc_spec` | `f191_find` | OK (twin SHA) |
| `HOOK_FINDTARGET` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `findtarget_hook` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_combat_ballistics.int` (`combat_ballistics.dat`) | `register_hook_proc` | `c189_mode_hook` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `mode_hook` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `game_mode_change_handler` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_g_auto_reload.int` (`fo2tweaks.dat`) | `register_hook_proc` | `auto_reload` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_highlighting.int` (`qa_phase4_input.dat`) | `register_hook_proc` | `GameModeChangeHandler` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_map_blur_fx.int` (`DB_MapBlurFX.dat`) | `register_hook_proc` | `gamemode_handler` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `med_mode_handler` | NO_TWIN_INT |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_pbs_steal.int` (`ecco_top_compat.dat`) | `register_hook_proc` | `gamemodechange_hook` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_qol_interface.int` (`qa_phase4_input.dat`) | `register_hook_proc` | `reset_loot_state` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_smooth_arrow.int` (`smooth_arrow.dat`) | `register_hook_proc` | `gamemodechange_handler` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_survival_rest.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `mode_changed` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_uwe_travel_recovery.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `travel_mode` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_wv_core.int` (`wasteland_voices.dat`) | `register_hook_proc` | `gamemodechange_handler` | OK (twin SHA) |
| `HOOK_GAMEMODECHANGE` | `scripts\gl_wv_extended.int` (`wasteland_voices.dat`) | `register_hook_proc` | `ext_gamemodechange_handler` | OK (twin SHA) |
| `HOOK_INVENTORYMOVE` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `inventory_move_handler` | OK (twin SHA) |
| `HOOK_INVENTORYMOVE` | `scripts\gl_glasses.int` (`rpu_russian_uncensored.dat`) | `register_hook_proc` | `invenmove_handler` | OK (twin SHA) |
| `HOOK_INVENTORYMOVE` | `scripts\gl_highlighting.int` (`qa_phase4_input.dat`) | `register_hook_proc` | `InventoryMoveHandler` | OK (twin SHA) |
| `HOOK_INVENTORYMOVE` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `inventorymove_handler` | NO_TWIN_INT |
| `HOOK_INVENTORYMOVE` | `scripts\gl_pbs_healing_skills.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `inventorymove_hook` | NO_TWIN_INT |
| `HOOK_KEYPRESS` | `scripts\gl_highlighting.int` (`qa_phase4_input.dat`) | `register_hook_proc` | `KeyPressHandler` | OK (twin SHA) |
| `HOOK_KEYPRESS` | `scripts\gl_party_equip.int` (`party_equip.dat`) | `register_hook_proc` | `keypress_handler` | OK (twin SHA) |
| `HOOK_KEYPRESS` | `scripts\gl_qol_interface.int` (`qa_phase4_input.dat`) | `register_hook_proc` | `keypress_handler` | OK (twin SHA) |
| `HOOK_MOUSECLICK` | `scripts\gl_qol_interface.int` (`qa_phase4_input.dat`) | `register_hook_proc` | `mouseclick_handler` | OK (twin SHA) |
| `HOOK_MOUSECLICK` | `scripts\gl_smooth_arrow.int` (`smooth_arrow.dat`) | `register_hook_proc` | `mouseclick_handler` | OK (twin SHA) |
| `HOOK_ONDEATH` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `death_hook` | OK (twin SHA) |
| `HOOK_ONDEATH` | `scripts\gl_pariah_fix.int` (`rpu_russian_uncensored.dat`) | `register_hook_proc` | `death_handler` | OK (twin SHA) |
| `HOOK_REMOVEINVENOBJ` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `remove_inven_obj_handler` | OK (twin SHA) |
| `HOOK_REMOVEINVENOBJ` | `scripts\gl_glasses.int` (`rpu_russian_uncensored.dat`) | `register_hook_proc` | `removeinven_handler` | OK (twin SHA) |
| `HOOK_REMOVEINVENOBJ` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `med_remove_handler` | NO_TWIN_INT |
| `HOOK_RESTTIMER` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `before_rest` | OK (twin SHA) |
| `HOOK_RESTTIMER` | `scripts\gl_survival_rest.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `resttimer_hook` | OK (twin SHA) |
| `HOOK_ROLLCHECK` | `scripts\gl_pbs_steal.int` (`ecco_top_compat.dat`) | `register_hook_proc` | `rollcheck_hook` | OK (twin SHA) |
| `HOOK_STDPROCEDURE` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `stdprocedure_hook` | OK (twin SHA) |
| `HOOK_STDPROCEDURE` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `std_proc_handler` | OK (twin SHA) |
| `HOOK_STDPROCEDURE` | `scripts\gl_pbs_steal.int` (`ecco_top_compat.dat`) | `register_hook_proc` | `stdprocedure_hook` | OK (twin SHA) |
| `HOOK_STDPROCEDURE` | `scripts\gl_wv_core.int` (`wasteland_voices.dat`) | `register_hook_proc` | `stdprocedure_handler` | OK (twin SHA) |
| `HOOK_STDPROCEDURE` | `scripts\gl_wv_extended.int` (`wasteland_voices.dat`) | `register_hook_proc` | `ext_stdprocedure_handler` | OK (twin SHA) |
| `HOOK_STDPROCEDURE_END` | `scripts\gl_wv_core.int` (`wasteland_voices.dat`) | `register_hook_proc` | `stdprocedure_handler` | OK (twin SHA) |
| `HOOK_STDPROCEDURE_END` | `scripts\gl_wv_extended.int` (`wasteland_voices.dat`) | `register_hook_proc` | `ext_stdprocedure_handler` | OK (twin SHA) |
| `HOOK_STEAL` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `steal_proc_handler` | OK (twin SHA) |
| `HOOK_STEAL` | `scripts\gl_pbs_steal.int` (`ecco_top_compat.dat`) | `register_hook_proc_spec` | `steal_hook` | OK (twin SHA) |
| `HOOK_TOHIT` | `scripts\gl_combat_ballistics.int` (`combat_ballistics.dat`) | `register_hook_proc_spec` | `tohit_cover_handler` | OK (twin SHA) |
| `HOOK_TOHIT` | `scripts\gl_rpg26.int` (`ecco_top_compat.dat`) | `register_hook_proc` | `tohit_handler` | OK (twin SHA) |
| `HOOK_USEOBJ` | `scripts\gl_glasses.int` (`rpu_russian_uncensored.dat`) | `register_hook_proc` | `useobj_handler` | OK (twin SHA) |
| `HOOK_USEOBJ` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `useobj_handler` | NO_TWIN_INT |
| `HOOK_USEOBJ` | `scripts\gl_rpg26.int` (`ecco_top_compat.dat`) | `register_hook_proc` | `useobj_handler` | OK (twin SHA) |
| `HOOK_USEOBJON` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc_spec` | `useobjon_hook` | OK (twin SHA) |
| `HOOK_USEOBJON` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `use_obj_on_handler` | OK (twin SHA) |
| `HOOK_USEOBJON` | `scripts\gl_glasses.int` (`rpu_russian_uncensored.dat`) | `register_hook_proc` | `useobjon_handler` | OK (twin SHA) |
| `HOOK_USEOBJON` | `scripts\gl_pbs_apcost.int` (`qa_ecCo_apcost_fix.dat`) | `register_hook_proc` | `useobjon_handler` | NO_TWIN_INT |
| `HOOK_USEOBJON` | `scripts\gl_pbs_healing_skills.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `useobjon_hook` | NO_TWIN_INT |
| `HOOK_USESKILL` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc_spec` | `useskill_hook` | OK (twin SHA) |
| `HOOK_USESKILL` | `scripts\gl_pbs_healing_skills.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `useskill_hook` | NO_TWIN_INT |
| `HOOK_USESKILLON` | `scripts\gl_dynamic_theft.int` (`dynamic_theft.dat`) | `register_hook_proc` | `use_skill_on_handler` | OK (twin SHA) |
| `HOOK_USESKILLON` | `scripts\gl_pbs_healing_skills.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `useskillon_hook` | NO_TWIN_INT |
| `HOOK_USESKILLON` | `scripts\gl_pbs_steal.int` (`ecco_top_compat.dat`) | `register_hook_proc` | `useskillon_hook` | OK (twin SHA) |
| `KO_ATTACK_HOOK` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `attack_phase` | OK (twin SHA) |
| `KO_REST_SELECTION_HOOK` | `scripts\gl_companion_revive.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `before_wait` | OK (twin SHA) |
| `M4_DRUGSEFFECT` | `scripts\gl_survival_rest.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `food_effect` | OK (twin SHA) |
| `M4_SETRESTTIMER` | `scripts\gl_survival_rest.int` (`qa_medicine_nagor_revive.dat`) | `register_hook_proc` | `timer_selection` | OK (twin SHA) |

### Скрипты без локального `.ssl` в мастер-репозитории (внешние `.dat`)

- `scripts\gl_ammocost_mod.int` (`rpu_y_ecco.dat`, 1012 B, SHA `ba13e666f538`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_car_charge_amount_fix.int` (`rpu_y_ecco.dat`, 676 B, SHA `ee9bdd86dcde`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_critter_armor_stamp.int` (`rpu_y_ecco.dat`, 2076 B, SHA `854fd23c3efc`) — INI-ссылки в бинарнике: `['config\\critter_armor.ini']`
- `scripts\gl_expforkill_mod.int` (`rpu_y_ecco.dat`, 4618 B, SHA `f01eaa92fb1a`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_g_ammobox.int` (`fo2tweaks.dat`, 3286 B, SHA `be969b971dde`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_ap_rollover.int` (`fo2tweaks.dat`, 1866 B, SHA `ef21f179b92f`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_auto_cursor.int` (`fo2tweaks.dat`, 2636 B, SHA `753b16a0af8e`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_autodoors.int` (`fo2tweaks.dat`, 2910 B, SHA `215307c0b0f3`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_carry_weight.int` (`fo2tweaks.dat`, 620 B, SHA `8e554236776c`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_damage_mod.int` (`fo2tweaks.dat`, 18146 B, SHA `17842eda8fac`) — INI-ссылки в бинарнике: `['FO2tweaks: damage formula setting in ddraw.ini was incorrect, damage mod failed to load. The setting is fixed now. EXIT AND RE-LAUNCH THE GAME now.', 'ddraw.ini|Misc|DamageFormula', 'mods\\fo2tweaks.ini']`
- `scripts\gl_g_gigolo.int` (`fo2tweaks.dat`, 4054 B, SHA `404945a446db`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_grenades_anywhere.int` (`turn07_gameplay_fixes.dat`, 6010 B, SHA `ebfb2b778989`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_grenades_tohit.int` (`fo2tweaks.dat`, 3114 B, SHA `87d1aeef7a77`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_healing_revision.int` (`fo2tweaks.dat`, 10634 B, SHA `ea357998bbf2`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_highlighting.int` (`fo2tweaks.dat`, 9632 B, SHA `f745a85fe2b9`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_hp_over_head.int` (`fo2tweaks.dat`, 8314 B, SHA `81b29f7fbfac`) — INI-ссылки в бинарнике: `['f2_res.ini|MAPS|FOG_OF_WAR', 'mods\\fo2tweaks.ini']`
- `scripts\gl_g_keymap.int` (`fo2tweaks.dat`, 5204 B, SHA `c3cef30a3834`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_knockback.int` (`fo2tweaks.dat`, 1012 B, SHA `3cb999fec387`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_level5.int` (`fo2tweaks.dat`, 704 B, SHA `7dc5df72448b`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_light_level.int` (`fo2tweaks.dat`, 4470 B, SHA `13701b3edf38`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_map_hotkey.int` (`fo2tweaks.dat`, 6068 B, SHA `baca2b1f41c8`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_modoc_brahmin.int` (`fo2tweaks.dat`, 1032 B, SHA `19d48659178a`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_molotov.int` (`fo2tweaks.dat`, 2458 B, SHA `e94646dba7bf`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_no_drop_items_on_death.int` (`fo2tweaks.dat`, 1890 B, SHA `6f8afca35354`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_no_scope_penalty.int` (`fo2tweaks.dat`, 2666 B, SHA `775d6ed4e637`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_party_level_match.int` (`fo2tweaks.dat`, 3810 B, SHA `9098d522c248`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_run_speed.int` (`fo2tweaks.dat`, 3042 B, SHA `266288895889`) — INI-ссылки в бинарнике: `['&ddraw.ini|Misc|UseFileSystemOverride', 'mods\\fo2tweaks.ini']`
- `scripts\gl_g_speedup.int` (`fo2tweaks.dat`, 1516 B, SHA `ebb257fe3b08`) — INI-ссылки в бинарнике: `['"ddraw.ini|Graphics|FadeMultiplier', '"ddraw.ini|Speed|SpeedMultiInitial', ',f2_res.ini|OTHER_SETTINGS|SPLASH_SCRN_TIME', '.f2_res.ini|OTHER_SETTINGS|FADE_TIME_MODIFIER', 'ddraw.ini|Misc|', 'mods\\fo2tweaks.ini']`
- `scripts\gl_g_trunk_space.int` (`fo2tweaks.dat`, 1184 B, SHA `a27964e0f347`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_g_unlimited_party.int` (`fo2tweaks.dat`, 5502 B, SHA `da4bf602a631`) — INI-ссылки в бинарнике: `['mods\\fo2tweaks.ini']`
- `scripts\gl_invenfilter.int` (`turn07_gameplay_fixes.dat`, 38856 B, SHA `946f4a180f2b`) — INI-ссылки в бинарнике: `['*mods\\InventoryFilter.dat\\InvenFilter.ini', '@mods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|Enable', 'Bmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|ShowCaps', 'Dmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|ShowWeight', 'Dmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|SwapParty', 'Dmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|TextColor', 'Dmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|language|', 'Fmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|OldPosition', 'Fmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|PercentSize', 'Fmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|SmartBarter', 'Fmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|UseBackImage', 'Hmods\\InventoryFilter.dat\\InvenFilter.ini|InventoryFilter|DropAllButton']`
- `scripts\gl_k_alcohl.int` (`rpu.dat`, 2130 B, SHA `22cfdb2c7de8`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_boxer.int` (`rpu.dat`, 1146 B, SHA `d6c4014c2ced`) — INI-ссылки в бинарнике: `['(ddraw.ini|Misc|EnableHeroAppearanceMod', 'mods\\rpu.ini']`
- `scripts\gl_k_car.int` (`rpu.dat`, 2814 B, SHA `cd60ff6872c0`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_crippl.int` (`rpu.dat`, 774 B, SHA `616d0a994df0`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_dogmeat_fix.int` (`rpu.dat`, 1250 B, SHA `e1eb4088289b`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_easter.int` (`rpu.dat`, 328 B, SHA `b6ade84eded5`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_fipswd.int` (`rpu.dat`, 1706 B, SHA `a827d493f920`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_gcencl.int` (`rpu.dat`, 296 B, SHA `cfca3debe686`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_goris_derobing.int` (`rpu.dat`, 1718 B, SHA `91a1f85eecee`) — INI-ссылки в бинарнике: `['&ddraw.ini|Misc|UseFileSystemOverride', 'mods\\upu.ini']`
- `scripts\gl_k_lenny_look.int` (`rpu.dat`, 1510 B, SHA `37ec62f915f8`) — INI-ссылки в бинарнике: `['mods\\rpu.ini']`
- `scripts\gl_k_modini.int` (`rpu.dat`, 1016 B, SHA `0147a7921304`) — INI-ссылки в бинарнике: `['&ddraw.ini|Misc|BoostScriptDialogLimit', "'BoostScriptDialogLimit=1' in ddraw.ini.", "'WorldMapSlots=21' in ddraw.ini.", "2RP SETTINGS - 'WorldMapSlots' != 21 in ddraw.ini!", ":RP SETTINGS - 'BoostScriptDialogLimit' != 1 in ddraw.ini!", 'ddraw.ini|Misc|WorldMapSlots']`
- `scripts\gl_k_poprck.int` (`rpu.dat`, 852 B, SHA `1db266d41de6`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_smoking.int` (`rpu.dat`, 642 B, SHA `fba1208924c3`) — INI-ссылки в бинарнике: `['mods\\rpu.ini']`
- `scripts\gl_k_tragic.int` (`rpu.dat`, 830 B, SHA `bc1bf32d2f77`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_virgin.int` (`rpu.dat`, 298 B, SHA `13cc868c2e4d`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_k_walking_speed.int` (`rpu_russian_uncensored.dat`, 3022 B, SHA `b375c6d2203a`) — INI-ссылки в бинарнике: `['&ddraw.ini|Misc|UseFileSystemOverride', 'mods\\upu.ini']`
- `scripts\gl_k_wpnchk.int` (`rpu.dat`, 820 B, SHA `f56738136f28`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_keyshelp.int` (`turn07_gameplay_fixes.dat`, 1614 B, SHA `7469f1b82bee`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_map_objs_proto_mismatch_fix.int` (`rpu_y_ecco.dat`, 2964 B, SHA `e5d6d8179320`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_melee_gore_unlock.int` (`rpu_y_ecco.dat`, 3292 B, SHA `8f38ac24cb3e`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_npcarmor.int` (`turn07_gameplay_fixes.dat`, 7992 B, SHA `4e6fa4e147fd`) — INI-ссылки в бинарнике: `['npcarmor.ini']`
- `scripts\gl_p_party_orders.int` (`party_orders.dat`, 20162 B, SHA `347e446c1f1a`) — INI-ссылки в бинарнике: `['mods\\party_orders.ini', 'mods\\party_orders.ini|']`
- `scripts\gl_party_armor_stats_fix.int` (`rpu_y_ecco.dat`, 2594 B, SHA `2e96e20cd19e`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_pbs_bonus_move.int` (`rpu_y_ecco.dat`, 3610 B, SHA `d1ad15dbb8d1`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_pbs_car_rebalance.int` (`rpu_y_ecco.dat`, 1736 B, SHA `62d698235a48`) — INI-ссылки в бинарнике: `['ecco_config\\misc.ini']`
- `scripts\gl_pbs_craft.int` (`qa_balance_phase3.dat`, 40868 B, SHA `89bee931e012`) — INI-ссылки в бинарнике: `['config\\pbs_craft.ini']`
- `scripts\gl_pbs_critter_loot.int` (`rpu_y_ecco.dat`, 10824 B, SHA `70ace03fa083`) — INI-ссылки в бинарнике: `['ecco_config\\loot.ini']`
- `scripts\gl_pbs_damage_mod.int` (`qa_balance_phase3.dat`, 16410 B, SHA `c041d5a91408`) — INI-ссылки в бинарнике: `['DamageFormula in ddraw.ini was incorrect, damage mod failed to load.', 'ddraw.ini', 'ecco_config\\combat.ini']`
- `scripts\gl_pbs_description_ext.int` (`rpu_y_ecco.dat`, 5906 B, SHA `16228925e40b`) — INI-ссылки в бинарнике: `['ecco_config\\misc.ini']`
- `scripts\gl_pbs_healing_drugs.int` (`rpu_y_ecco.dat`, 4392 B, SHA `134fc2aa1a55`) — INI-ссылки в бинарнике: `['ecco_config\\misc.ini']`
- `scripts\gl_pbs_hitchance_mod.int` (`rpu_y_ecco.dat`, 4840 B, SHA `65e9235356fa`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_pbs_item_tweaks.int` (`rpu_y_ecco.dat`, 892 B, SHA `a78e7c99a825`) — INI-ссылки в бинарнике: `['ecco_config\\misc.ini']`
- `scripts\gl_pbs_map_tweaker.int` (`rpu_y_ecco.dat`, 8584 B, SHA `d0d54340167e`) — INI-ссылки в бинарнике: `['config\\pbs_map_tweaks.ini']`
- `scripts\gl_pbs_map_tweaks_loot.int` (`rpu_y_ecco.dat`, 5070 B, SHA `3026ce52ff16`) — INI-ссылки в бинарнике: `['ecco_config\\loot.ini']`
- `scripts\gl_pbs_monster_parts.int` (`rpu_y_ecco.dat`, 1870 B, SHA `265fa904e3bb`) — INI-ссылки в бинарнике: `['ecco_config\\loot.ini']`
- `scripts\gl_pbs_radiation.int` (`rpu_y_ecco.dat`, 1950 B, SHA `6321ee8d9c02`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_pbs_random_encounters.int` (`rpu_y_ecco.dat`, 4646 B, SHA `f4f23d13a044`) — INI-ссылки в бинарнике: `['ecco_config\\misc.ini']`
- `scripts\gl_pbs_sneak_attack.int` (`rpu_y_ecco.dat`, 2788 B, SHA `e1f4dc91312e`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_pbs_sneak_knockout.int` (`rpu_y_ecco.dat`, 1354 B, SHA `814d4c1d9288`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_pbs_traps.int` (`rpu_y_ecco.dat`, 12522 B, SHA `515da5f8fc99`) — INI-ссылки в бинарнике: `['config\\traps.ini']`
- `scripts\gl_pbs_useobjon_sneak.int` (`ecco_top_compat.dat`, 4460 B, SHA `c068cd8d4d52`) — INI-ссылки в бинарнике: `['ecco_config\\misc.ini']`
- `scripts\gl_pbs_watcher.int` (`rpu_y_ecco.dat`, 346 B, SHA `7f4982ebcf5d`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_pbs_weapons.int` (`rpu_y_ecco.dat`, 5398 B, SHA `aeadcdda5c45`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_pipboytimer.int` (`fo2_pip_timers.dat`, 2360 B, SHA `f7bf60340c92`) — INI-ссылки в бинарнике: `[]`
- `scripts\gl_spray_settings.int` (`rpu_y_ecco.dat`, 4028 B, SHA `809849d06d39`) — INI-ссылки в бинарнике: `['config\\weapon_spray.ini']`
- `scripts\gl_throwing_bonus.int` (`rpu_y_ecco.dat`, 5936 B, SHA `15d83afbe054`) — INI-ссылки в бинарнике: `['ecco_config\\combat.ini']`
- `scripts\gl_weapon_sfx_variation.int` (`turn07_gameplay_fixes.dat`, 3678 B, SHA `82620e637cc7`) — INI-ссылки в бинарнике: `[',Failed to load config config\\sfx_weapon.ini', 'config\\sfx_weapon.ini']`

## 4. Ключевые активные INI-конфиги (Цель B / совпадают с RC195)

- `mods/combat_ballistics.ini` (SHA `76651fc61081`): секций `9` (`['shotgunfalloff', 'cover', 'initiative', 'lineoffire', 'aimedshots', 'incominglimbs', 'lineoffirev3', 'aimednormalbonus', 'cqbpenalty']`)
- `mods/companion_revive.ini` (SHA `3ce3684a5393`): секций `5` (`['general', 'bleedout', 'revive', 'combat', 'bleedoutv3']`)
- `mods/survival_rest.ini` (SHA `91ab292c7fc3`): секций `5` (`['general', 'rest', 'food', 'stimpaks', 'travelrecovery']`)
- `mods/dynamic_theft.ini` (SHA `1c685ec85d50`): секций `5` (`['general', 'detection', 'equipmentandnoise', 'roleplay', 'immunity']`)
- `mods/tactical_encounters.ini` (SHA `3d694e95291b`): секций `1` (`['general']`)
- `mods/rpg_balance_2026.ini` (SHA `cda971d7f7c6`): секций `4` (`['general', 'charismaleadership', 'enduranceresilience', 'bookslimit']`)
- `ecco_config/combat.ini` (SHA `17ccb14089ed`): секций `15` (`['ai', 'damage', 'attack_modes', 'damage_type', 'criticals', 'explosives', 'throwing', 'exp_for_kill', 'bonus_move', 'stealth', 'apcost', 'ammocost', 'effects', 'deathanim', 'tohit']`)
- `ecco_config/barter.ini` (SHA `cb049771398e`): секций `6` (`['general', 'sell', 'price_per_type', 'buy', 'towndemand', 'misc_item_charges_cost_fraction']`)
- `ecco_config/loot.ini` (SHA `1764ef7006bd`): секций `4` (`['critter_loot', 'monster_parts', 'map_loot', 'map_loot_ammo_qty']`)
- `ecco_config/misc.ini` (SHA `141a16a8fbdc`): секций `10` (`['steal', 'useobjon_sneak', 'item_tweaks', 'healing_drugs', 'healing_skills', 'healing_rest', 'car_travel', 'encounters', 'description_ext', 'town_rep']`)
- `sfall/perks.ini` (SHA `c59770f80580`): секций `7` (`['perkstweak', 'perks', '3', '5', '23', '101', 'traits']`)
- `sfall/skills.ini` (SHA `5a15e40e1fa3`): секций `1` (`['skills']`)
- `sfall/stats.ini` (SHA `04315ba9222c`): секций `11` (`['main', '7', '8', '9', '11', '12', '13', '14', '15', '31', '32']`)
- `sfall/books.ini` (SHA `957ae6fa750e`): секций `4` (`['main', '1', '2', '3']`)
- `sfall/drugs.ini` (SHA `8dcf043fa1d5`): секций `9` (`['main', '1', '2', '3', '4', '5', '6', '7', '8']`)

## 5. Границы применимости инструментов и открытые неизвестные

- `tools/engine_full_audit.py` (`build_profile_vfs`): подтверждает статический VFS для sFall 5.1.5.1, но не трассирует фактический порядок вызовов хуков в памяти.
- `tools/deep_balance_audit.py`: проверяет только 7 образцов оружия, 3 брони, багажник и наличие INI; не покрывает полную матрицу оружия, перки, экономику и наложение штрафов.
- Для скриптов без локального `.ssl` (`rpu_y_ecco.dat`, `fo2tweaks.dat`, `party_orders.dat`, `InventoryFilter.dat`) точная логика хуков внутри `.int` требует либо декомпиляции/исходников EcCo, либо живой трассы.
