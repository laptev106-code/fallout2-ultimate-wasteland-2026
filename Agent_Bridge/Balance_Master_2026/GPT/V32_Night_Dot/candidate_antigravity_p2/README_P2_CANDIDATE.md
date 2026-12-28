# Изолированный P2-кандидат (`candidate_antigravity_p2`)

Статус: **не внедрён**. Рабочие файлы `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay`, `candidate\`, `overlay\`, `standalone_mods\`, `mods\`, `checksums.json`, `release_stage\` и `Fallout2_HD` не менялись.

## Проблема
В живом VFS `Fallout2_Gameplay` два хука `HOOK_TOHIT` (`register_hook_proc`) конфликтуют на `d <= 1` для `PID 13` (Rocket Launcher, ammo `14`), `PID 270` (Robo Rocket Launcher, ammo `14`), `PID 630` (M79 Grenade Launcher) и `PID 634` (MGL):
- `rpu_y_ecco.dat\scripts\gl_pbs_hitchance_mod.int` ставит `arg0 = clamp(arg7 - 20, -100, 95)` и оставляет `arg7`.
- `fo2tweaks.dat\scripts\gl_g_grenades_tohit.int` (`improved_grenades=1`) читает `arg7`, прибавляет `STAT_ac` и перезаписывает `arg0 = min(arg7 + ac, 95)` и `arg7 = arg7 + ac`, стирая штраф `-20`, когда исполняется после `gl_pbs_hitchance_mod` (порядок `mods_order.txt` #26 против #29 и алфавитный порядок дают именно такую последовательность, но фактический порядок `db_get_file_list` в рантайме не проверялся без запуска игры).
- При `raw + ac < 115` `night_contract(capped_hit, raw_hit, -20)` в `candidate\gl_combat_ballistics.ssl:1792` возвращает `0`, и штраф темноты (`40/25/10`) молча пропускается.
- При `raw + ac >= 115` `capped_hit == 95 == clamp(raw - 20, -100, 95)`, поэтому старый код не различает ветки и применяет фантомный `-20` (пример: `raw=130, night_pen=40 -> 70` вместо `90`).

## Минимальный патч (`p2_fix.patch`)
- Загружает один раз в `night_init` флаг `mods\fo2tweaks.ini|main|improved_grenades` и списки `weapons` / `ammo` (с `free_array` перед перезаписью и `fix_array`).
- В `unclassified` (`gl_combat_ballistics.ssl:1791`) при провале `night_contract(capped_hit, raw_hit, night_n)` для `night_n != 0` допускает `night_n := 0` только если оружие или патрон входит в активный список `improved_grenades` и `night_contract(capped_hit, raw_hit, 0)` (включая `prior return`) верен.
- `PID 13` с патроном `37` (`Rocket AP`) не затрагивается, сторонние неизвестные хуки по-прежнему пропускаются.
- **Ограничение:** неоднозначность `raw + ac >= 115` (когда `arg0 == 95` не позволяет отличить `gl_pbs_hitchance_mod` от `gl_g_grenades_tohit` постфактум) решается только правкой upstream-хука (`gl_g_grenades_tohit` / `gl_pbs_hitchance_mod`).

## Артефакты и проверки
- База: `candidate\gl_combat_ballistics.ssl` SHA-256 `7c34cac4cba65d2266a12a6c97c653c2fa92f95905fa898be98c92f330b0578c`
- Патч: `p2_fix.patch` (68 строк unified diff)
- `gl_combat_ballistics.ssl`: SHA-256 `5fd4986c6186842eb42e214b059fae5f5aba06062144a163356bf1377e498908`
- `gl_combat_ballistics.int`: SHA-256 `9371cb432128bca5711b6a8590214a4efe23135ca190db88387b77d913ef25f9` (`121 290` Б, `compile.exe -p -q -s -Itools/headers -O2`, `exit=0`, лог `compile.log`)
- `independent_model.py --candidate candidate_antigravity_p2\gl_combat_ballistics.ssl`: `exit=0`, `16 074/16 074` R2, все 14 R2-процедур побайтово неизменны, `10 751 512` модельных проверок (не исполнение INT).
- Модельный прогон ветки (`scratch\test_p2_cases.py`): `10/10 PASS` (включая фиксацию ограничения `raw=130 -> 70`).
- **Не проверено в рантайме:** игра и лаунчер не запускались; `DAT` не пересобирался.
