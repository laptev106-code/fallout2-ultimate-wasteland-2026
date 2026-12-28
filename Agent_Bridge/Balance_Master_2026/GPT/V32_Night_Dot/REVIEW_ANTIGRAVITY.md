# Независимое ревью Antigravity: `FIX-198-R2` + `FIX-198-NIGHT` и готовность `1.1.3`

Дата: `2026-12-28`  
Режим: чтение и независимая верификация тремя изолированными проверяющими (поток A: движок/ABI/VFS/исключения; поток B: SSL/R2/хуки/контрпримеры; поток C: состав `1.1.3`/DAT/бэкапы/синхронизация) + прямая перепроверка критичных фактов и сборка отдельного P2-кандидата без внедрения.  
Рабочие файлы `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay`, `Fallout2_HD`, сейвы, `candidate\`, `overlay\`, `release_stage\`, `EXE`, `ZIP` и `RELEASE_HOLD=YES` не изменялись. Игра, лаунчер и `verify_engine_launch.py` не запускались.  
Во время аудита в `main` / `origin/main` поступил параллельный коммит `e7a27e2ec17801e586c7ea71b1862b0e6a9601dc` (`2026-12-28 12:34:08 -0500`, журналы и переносимые доказательства).

---

## 1. Итоговый вердикт по пунктам

| Область | Вердикт | Основание |
|---|---|---|
| `FIX-198-R2` (сохранность математики и процедур) | **PASS (офлайн, ждёт живого теста)** | Все 14 процедур `v32_*`/`r2_*` и диспетчер героя (`:1884`) побайтово неизменны; `verify.cjs` (`16 074/16 074`) PASS. |
| `FIX-198-NIGHT` (нативный контракт `fallout2.exe` / `sFall 5.1.5.1`) | **PASS (офлайн)** | SHA-256 `fallout2.exe` и `ddraw.dll` совпадают; смещения, пороги, `0x59E994`, `0x48AD04`, `0x47A908`, `perk_get_array` (`0x49678C`) и `OBJ_DATA_SCRIPT_INDEX` (`0x80`, 0-based) подтверждены по байтам EXE и исходникам CE/sFall. |
| `FIX-198-NIGHT` (компиляция, DAT2, INI, квитанция транзакции) | **PASS** | Воспроизводимая компиляция даёт идентичный INT `ea90c925449f...`; DAT2 `359e63b29ff2...` совпадает 17/17 (16/17 без изменений, включая сжатые байты); INI `6fd292e8a45c...` = точный префикс R2 + `[NightFairness]`; квитанция `APPLIED_TESTING` (`36e7a87c688d...`) подтверждает `16/16` бэкапов и `11/16` бинарных/INI-файлов (`5/16` doc-сдвигов объяснены `FINAL_POSTCHECK.json` и коммитом `e7a27e2`). |
| `FIX-198-NIGHT` (взаимодействие хуков `HOOK_TOHIT` в живом VFS) | **FAIL (P2, условно на порядке `db_get_file_list`)** | Конфликт `fo2tweaks.dat:gl_g_grenades_tohit.int` и `rpu_y_ecco.dat:gl_pbs_hitchance_mod.int` на `PID 13 (ammo 14)/270/630/634` при `d<=1`: штраф темноты молча пропускается при `raw+AC < 115`, а при `raw+AC >= 115` применяется фантомный `-20`. Подготовлен отдельный кандидат `candidate_antigravity_p2\`. |
| `FIX-198-NIGHT` (негативные границы `arg0`/`ret0`, исключения видов) | **PASS с замечаниями P3** | Два P3-нюанса по отрицательным шансам (без риска ложного попадания) + скрытые следствия `kt=13`/`kt=7` (`PID 195` курица, `PID 106` Брейн, кротокрысы) и отсутствие `& 0xFFFFFF` в `OBJ_DATA_SCRIPT_INDEX` (сейчас 0 попаданий). |
| Счётчик `10 751 512` (`independent_model.py`) | **PASS как матмодель, НЕ доказательство SSL/рантайма** | Сумма воспроизводится точно, но все 4 ночных теста проверяют Python-оракул против самого себя. Ни одна новая строка `night_*` в SSL не исполняется. |
| Выпуск накопительного `1.1.3` (`stage`/`EXE`/`ZIP`/метаданные) | **BLOCKED (HOLD сохранять)** | `check_patch_board.py --stage` и `--release` падают (`RC=1`, 5 расхождений); 4 копии `Fallout2_NextGen_Launcher.exe` разъехались на R1/R2 (ни одна не содержит NIGHT); `Patch_UWE_v1.1.3_Manual.zip` устарел (R1); `setup_script.iss` = `1.1.1`; `CHANGELOG_2026.txt` / `mods_data.js` / `Sign_And_Publish_v1_1_3.cmd` без R2 и NIGHT; `publish_update.py` без гейта `--release`; 3 DAT и 4 INI в `repo\mods\` устарели. |

**Общая рекомендация:** `RELEASE_HOLD=YES` **сохранить**. Код `FIX-198-R2 + FIX-198-NIGHT` пригоден к игровому тестированию на `E:`, но до выпуска `1.1.3` нужно закрыть P2-конфликт (либо в upstream `gl_g_grenades_tohit`, либо через перепроверенный `candidate_antigravity_p2`), решить вопрос с классификацией `PID 195` (курица), пройти живой тест на отдельном сохранении и пересобрать **весь** комплект доставки из одного `stage` одним назначенным сборщиком.

---

## 2. Подтверждённые артефакты и квитанция

| Артефакт | SHA-256 (проверено на диске) | Размер / статус |
|---|---|---|
| `fallout2.exe` | `b3b100fd6fe447bd187604ebb516edfbde767340c3695d22327227d33cac80ae` | PE32 base `0x400000`, совпал с `candidate_pins.json` |
| `ddraw.dll` (`5.1.5.1`) | `6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22` | совпал с `candidate_pins.json` |
| R2 SSL (бэкап) | `b67eddb7f74d29f39926fac650c1396be95b40e8410851f43f3edc316545fb6d` | `127 848` Б, 2 653 строки |
| R2 DAT (бэкап) | `9a226f3fbd790f9d1dd920598ad1fc8372da92fe9940bc279564636b507ef416` | `105 196` Б, 17 файлов |
| R2 INI (бэкап) | `4b9a016f39cfa7370a270e0f38dd41453fa81f32419af227f7f211e35548aec0` | `4 447` Б |
| NIGHT SSL (кандидат = `standalone_mods\`) | `7c34cac4cba65d2266a12a6c97c653c2fa92f95905fa898be98c92f330b0578c` | `135 161` Б, 2 779 строк |
| NIGHT INT (кандидат = повторная компиляция) | `ea90c925449f4c4923a8ccdfa0879709ebe563058ac499032bbf2ecf604475b8` | `119 750` Б, `compile.exe RC=0` |
| NIGHT DAT (5 копий: live/cand/overlay/mods/dist) | `359e63b29ff2cd0c43a39a4446f8005a1b21031ba572372caecb66d6dbe0e7ab` | `106 395` Б, 17/17 записей |
| NIGHT INI (6 копий: live/cand/overlay/mods/sa/rd) | `6fd292e8a45ceec54652c0b3d75da857d022d554000d370eabbc2c139780609d` | `4 544` Б (+97 Б `[NightFairness]`) |
| `checksums.json` (оба внешних файла) | `821e33565052a6d87a24758849fcbf3084cc4426ea5ea18d59272128b3827456` | 135 ключей, 0 расхождений с живым `E:` |
| `transaction_result.json` | `36e7a87c688d2f8cc8e943efc572637f575eab3c114e90aa6149a89e70e000c9` | `APPLIED_TESTING`, `runtime=NOT_RUN`, `published=false` |
| P2-кандидат SSL (`candidate_antigravity_p2\`) | `5fd4986c6186842eb42e214b059fae5f5aba06062144a163356bf1377e498908` | не внедрён |
| P2-кандидат INT (`candidate_antigravity_p2\`) | `9371cb432128bca5711b6a8590214a4efe23135ca190db88387b77d913ef25f9` | `121 290` Б, `compile.exe RC=0` |

Проверка `Backups\pre_FIX198_NIGHT_20261228\`:
- `16/16` бэкапов совпадают с `before`.
- `11/16` живых файлов (код/DAT/INI/`checksums.json`) совпадают с `after`.
- `5/16` текстовых файлов разошлись после транзакции: `PATCHES_REGISTRY.md` (`01d773554e5f`), `MASTER_CHANGELOG.md` (`33dee4f35538`) и `Docs/PATCH_INPUTS.json` (`30b1cd993eb9`) точно совпадают с `FINAL_POSTCHECK.json`; `NEXT_PATCH.md` (`cb43561f22fa`) и `Fallout.md` (`e8af9359851d`) обновлены позже перед/в коммите `e7a27e2`.
- `pre_FIX198_NIGHT_20261228_attempt1_rolled_back`: корректный откат (`rollback_errors=[]`) из-за `UnicodeEncodeError` на символе `⚠` в stdout уже прошедшего `engine_full_audit`.
- `pre_FIX198_R2_20261228`: 4 файла R1 (`checksums.json 3009f939913d`, `DAT 9ebc7075e1b7`, `INT 04193c5a8c64`, `SSL 03f3cb67ec51`).

Проверка DAT2:
- `tree_size=761`, `dir_consumed=761`, порядок 17 записей и `flags=1` сохранены.
- `16/17` записей (9 `.pro`, `gl_pbs_ai.int`, `gl_pbs_critical_table.int`, 5 `.msg`) побайтово равны R2 как в распакованном, так и в сжатом виде.
- Изменена только `[09] scripts\gl_combat_ballistics.int` (`30796598528f` -> `ea90c925449f`).

---

## 3. Проверка движка, перков, Slag/видов и `gl_combat_ballistics.ssl`

1. **Дизассемблер `fallout2.exe` (PE `0x400000`, `.bss` `0x530000..0x6B4200`):**
   - `0x4246CF..0x424720` (`determine_to_hit_func_`): `cmp edi, [0x6610b8]` (`gDude`) -> NPC пропускают нативный штраф. Игрок вызывает `0x48AD04`, проверяет `weaponGetPerk` (`0x478D58`) на `0x42` (`66`, `PERK_weapon_night_sight`), затем вычитает `40/25/10` при `<= 26214/39321/52428` (не зависит от `useDistance`, поэтому ветка `not use_dist` в SSL `:1740` согласована с поведением для героя).
   - `0x47A9C4..0x47A9EA`: сигнатуры `0x1F7CC085`, `0xFA81167C`, `0x9490848B` совпадают; проверяются знаковые границы `0<=elev<3`, `0<=tile<40000`; чтение `0x59E994 + 4*(elev*40000+tile)` укладывается в `.bss`.
   - `0x47A908`: прибавляет `13107 * perkGetRank(gDude, 9)`, зажимает `[16384, 65536]`, пишет в `[0x51923C]`. В `sfall\perks.ini` переопределения Night Vision нет; в таблице перков EXE `maxRank=1, PE>=6`.
   - `0x48AD04`: вычитает `[obj+0x70]` (`OBJ_DATA_LIGHT_INTENSITY`) только для `obj == gDude`, затем `max(ambient, lit)` и `clamp <= 65536`. Удерживаемая зажжённая ракета (`PID 205`) копируется в `critter->lightIntensity`, поэтому для героя-цели собственный свет вычитается, а соседние NPC освещаются им штатно. Для не-героев `max(amb, min(tile, 65536)) == min(max(amb, tile), 65536)` выполняется при `amb <= 65536`.
   - `0x49678C` (`perkGetLevelData`): ищет PID в `0x519DA0` (`party.txt`, 29 PID идентичны в `rpu.dat` и `DB_Enchanced_Miria.dat`); **при отсутствии PID возвращает массив перков `dude_obj`**. Ограничение вызова `has_trait(TRAIT_PERK, attacker, PERK_night_vision)` веткой `lof3_party(attacker)` (`:1438-1440`) критически необходимо.
   - `AllowUnsafeScripting=2` в `ddraw.ini:1746`. В локальном исходнике sFall `read_int` (`0x158`) не ограничен `unsafeEnabled`; даже при возврате `0` `night_init` закрывается безопасно (`night_on := 0`).
   - Ограничение исходников sFall: локальный репо `E:\Projects\Fallout2_DevKit\repos\sfall` на коммите `85d07ff` старше живого `ddraw.dll` `5.1.5.1` (наличие `is_party_member`, `tile_light`, `get_object_data` подтверждено строками в живом DLL).

2. **`scripts.lst`, Слаги и VFS-прототипы (553 криттера, 129 видов оружия):**
   - Победитель `scripts.lst`: `mods/turn07_gameplay_fixes.dat` (`1558` строк, отличие от `rpu.dat` только в `0-based[416] ncAlgern.int`).
   - `OBJ_DATA_SCRIPT_INDEX` (`0x80`) — **0-based** (подтверждено по `0x49AB5C` в EXE и `gl_npc_variety.ssl`).
   - Все 6 индексов Слагов совпадают в `master.dat`, `rpu.dat` и победителе: `106 mcProtec` (`gstcav1` x9, `gstfarm` x5), `108 mcVegeir` (`gstcav1` x1), `584 mcSlag` (`gstcav1` x17, `gstfarm` x10), `586 mcChild` (**только `gstcav2` x6**, на поверхности Модока отсутствует), `817 mcSlgExt` (`gstcav1` x1), `818 mcSlgGrd` (`gstcav1` x2). `102 mcJonny` (`gstcav2` x1, `modmain` x1) не исключён.
   - `gst*` карты в `mods/rpu.dat` не имеют более высоких оверрайдов; кроме listed Слагов и `mcMolRat` (`kt=7`), других NPC Слагов на этих картах нет. Старшие биты `sid` на `gst*` пустые (`high_bits=set()`). Отдельный парсинг поля `TEAM_SLAG=29` в блоках объектов `.map` не выполнялся.
   - Оружие с `PERK_weapon_night_sight=66`: только **`PID 391` (`H&K G11E`, `rpu_y_ecco.dat`)** и **`PID 403` (`FN FAL (Night Sight)`)**. С `PERK_weapon_scope_range=64`: `PID 143` (Sniper Rifle), `PID 287` (Scoped Hunting Rifle), `PID 350` (Bozar в `combat_ballistics.dat`) — все остаются под действием штрафа темноты.
   - Единственное оружие с `light_int > 0`: `PID 421` (`Holy Hand Grenade`, `light_dist=2, light_int=65535`).
   - `kt=10` (роботы): 20 криттеров, `PID 499` (`Mr. Handy Robot`) имеет `bt=0, kt=10` — исключается благодаря `or` (`:1409`).
   - **Проверка `gl_rpg26.int`** (`ecco_top_compat.dat`, `f1415f2f...`): корректно обновляет `arg0` и `arg7` (`raw_chance > 0`, пропускает `near_mod` при `use_dist == 0`), совместим с `night_contract` в обоих порядках регистрации.
   - **Проверка `gl_pbs_ai.int` и `gl_spray_settings.int`**: первый хукает только `HOOK_BESTWEAPON`, второй вызывает только `set_spray_settings` и не меняет `arg0`/`arg7`.
   - **Проверка `cb_ai_remember` / `cb_attack_phase` (`:660, 669, 1170`)**: `night_quote_pen` сохраняется и перепроверяется атомарно — при смене освещения между preview и phase 0 quote сбрасывается.
   - **Проверка лимитов sFall 5.1.5.1 в новом коде `night_*`**: 0 `set_sfall_global`, 0 утечек массивов, 0 `self_obj`, 0 делений `/`, 4 `read_int` (3 проверки сигнатур + 1 ограниченное чтение `0x59E994`).
   - **Проверка `f196_prone` (`:2034`)**: `f196_floor` применяется только к `lof3_party(attacker)` и уменьшается на `night_pen` с нижней границей `0`.

---

## 4. Найденные дефекты и неточности (по приоритету)

### P2 — Конфликт `gl_g_grenades_tohit` и `gl_pbs_hitchance_mod` на `d <= 1`
- **Где:** `candidate\gl_combat_ballistics.ssl:1456-1471, 1790-1811` во взаимодействии с `fo2tweaks.dat:scripts/gl_g_grenades_tohit.int` (`fo2tweaks.ini: improved_grenades=1`, `weapons=...,630,634`, `ammo=14`) и `rpu_y_ecco.dat:scripts/gl_pbs_hitchance_mod.int` (`ecco_config\combat.ini: melee_range_mod_npc=-20, melee_range_anim_codes=0x07,0x08,0x09,0x0A,0x0D, melee_range_exclude_pids=385,11,400`).
- **Затронутые предметы (проверено через `items.lst` -> `.pro`):**
  - `PID 13` (`00000007.pro`, Rocket Launcher, `anim=0x0A`, `ammo=14` Explosive Rocket — `ammo=37` Rocket AP не подпадает под `improved_grenades`)
  - `PID 270` (`00000270.pro`, Robo Rocket Launcher, `anim=0x0A`, `ammo=14`)
  - `PID 630` (`00000630.pro`, Grenade Launcher M79, `anim=0x07`, `dt=6`, `ammo=631/632`)
  - `PID 634` (`00000634.pro`, MGL, `anim=0x08`, `dt=6`, `ammo=631/632`)
- **Условие:** `gl_g_grenades_tohit` (`fo2tweaks.dat`, `mods_order.txt:26`) идёт раньше `gl_pbs_hitchance_mod` (`rpu_y_ecco.dat`, `mods_order.txt:29`) и по порядку архивов, и по алфавиту. При `register_hook_proc` (обратный порядок выполнения) сначала `gl_pbs_hitchance_mod` ставит `arg0 = clamp(raw - 20, -100, 95)` и оставляет `arg7 = raw`, затем `gl_g_grenades_tohit` читает `arg7`, прибавляет `STAT_ac` и записывает `arg0 = min(raw + ac, 95)` и `arg7 = raw + ac`, стирая `-20`. (Фактический порядок `db_get_file_list` в рантайме без запуска игры не подтверждён; в существующем `sfall-log.txt` списка глобальных скриптов нет.)
- **Контрпример 1 (`raw + ac < 115`):** `raw = 60, ac = 20, d = 1, night_pen = 40` -> на входе в `gl_combat_ballistics` `arg0 = 80, arg7 = 80`; `night_near = -20`; `night_contract(80, 80, -20)` = `FALSE` (`80 != 60`). **Наблюдается:** тихий пропуск темноты (`ret0 = 80` вместо `40`).
- **Контрпример 2 (`raw + ac >= 115`):** `raw = 130, d = 1, night_pen = 40` -> `arg0 = 95, arg7 = 130`; `night_contract(95, 130, -20)` случайно даёт `TRUE` (`95 == clamp(110, -100, 95)`). **Наблюдается:** фантомный вычет `-20` (`ret0 = 70` вместо `90`).
- **Минимальное решение (отдельный не-внедрённый кандидат):** [candidate_antigravity_p2](candidate_antigravity_p2/README_P2_CANDIDATE.md) (`p2_fix.patch`, SSL `5fd4986c6186...`, INT `9371cb432128...`, `compile RC=0`, `independent_model RC=0`, `10/10` модельных кейсов). Контрпример 1 закрывается без правки `fo2tweaks.dat` и `combat.ini` (и без поломки `PID 13 + ammo 37`). Контрпример 2 (`raw + ac >= 115`) принципиально неразличим постфактум в `combat_ballistics` и требует системной правки в upstream (`gl_g_grenades_tohit` / `gl_pbs_hitchance_mod`).

### P3 — Отрицательные не-прицельные шансы поднимаются до `0` при `night_pen > 0`
- **Где:** `candidate\gl_combat_ballistics.ssl:2040-2044, 2052` (`cv2_algo==2`) и `:2060-2063` (`cv2_algo==1`).
- **Контрпример:** `raw = -10, near = 0, cover = 0, active_aim = 0, arm_mod = 0, f196_active = 0`: при `night_pen = 0` возвращается `-10` (early return), при `night_pen = 10` `cb_clip(B, 0, 95)` даёт `0` (`arg7 = -20`). Воспроизведено 104 кейса для `cv2_algo==2` и 26 для `cv2_algo==1` (0 при `raw + near >= 0`). Ложное попадание невозможно (`<= 0` всегда промах, `AI_CAP_MIN_TO_HIT >= 1`), но нарушается монотонность сырого целого `arg0`.
- **Минимальная правка (по желанию):** при `new_hit <= 0 and capped_hit < 0` на не-прицельной ветке без укрытия/`f196` оставлять `v32_min(uncapped, cap)`.

### P3 — Ограничение `sFall` `ret0` в `[-99, 999]` против `arg0`/`arg7`
- **Где:** `candidate\gl_combat_ballistics.ssl:1747` (`use_dist==0`) и `:1794, 1808` (`unclassified`).
- **Наблюдение:** по `tools\hookscripts.md:111` `ret0` зажимается в `[-99, 999]`, тогда как `arg0`/`arg7` могут принимать `-100`, `-160`, `-180` (36 кейсов `< -99`). Игрового вреда нет, расхождение только между `ret0` и `arg0`.

### P3 — Особенности классификации видов (`ARCHITECTURE_DOT.md` vs реальные `.pro`)
- `kt=13` (`KILL_TYPE_deathclaw_kills`, 18 криттеров) включает **`PID 195` (`Chicken` / «Курица»)** — куры наследуют ночное зрение когтей смерти (также `289` яйцо когтя смерти).
- `kt=7` (`KILL_TYPE_rat_kills`, 17 криттеров) включает не только крыс, но и **кротокрысов** (`110, 111, 117, 153-158`), **свинокрысов** (`112, 113, 118`), **Брейна (`PID 106`)**, Vorpal Rat (`266`), Rat King (`309`).
- `kt=11` (`dog_kills`, 23 криттера) включает **киберпсов** (`136, 334-337, 476`) и **K-9** (`471-475`).
- `OBJ_DATA_SCRIPT_INDEX` (`:1411`) читается без `& 0xFFFFFF`. Сейчас на картах `gst*` старшие биты пусты (латентный риск для будущих карт/скриптов).
- `EnableDirectBurst=0` сейчас выключен; на будущей ветке `:2056` `arg7 = uncapped` (с `near_mod`), а `:1783` `arg7 = raw_hit - night_pen` (без `near_mod`).
- Кастомный напарник вне `party.txt` (`0x519DA0`), но проходящий `lof3_party`, теоретически попадёт в fallback `perkGetLevelData` на перки героя.

---

## 5. Аудит счётчика `10 751 512` (`independent_model.py`)

Повторный запуск `py -3.13 -B Agent_Bridge\Balance_Master_2026\GPT\V32_Night_Dot\independent_model.py --candidate ...\candidate\gl_combat_ballistics.ssl` -> **`RC=0`**.
Разбивка подтверждена арифметически:
- `light+vision`: `7 964 488` = `100 001` + `49 153 * 2 * 2 * 10 * 4` (`7 864 480`) + `7`
- `exceptions`: `8 798` = `22 * 6 * 11 * 6` (`8 712`) + `12 * 7` (`84`) + `2`
- `pipeline`: `2 691 616` = `134 400 * 4 * 5` (`2 688 000`) + `7` + `1` + `451 * 4 * 2` (`3 608`)
- `unclassified`: `86 610` = `6` + `12` + `451 * 3 * 4 * 2 * 2 * 4` (`86 592`)
- **Итого:** `10 751 512`

Что это доказывает, а что нет:
- **Реальное доказательство:** `16 074/16 074` исторических точек R2 (через `V32_Rev2\verify.cjs` в памяти) + побайтные SHA-256 14 R2-процедур.
- **Только самосогласованность Python-оракула:** все 4 ночных блока сверяют Python-функции с инлайн-повторением той же спецификации. **Ноль** строк `night_init`, `night_exempt`, `night_penalty`, `night_near`, `night_contract`, `use_dist==0`, `f193_cqb`, `cb_ai_remember`, `f196_floor` и `tohit_cover_handler` не парсятся и не исполняются этим скриптом.
- **Слепые зоны:** конфликт `gl_g_grenades_tohit` (P2), отрицательный `arg0`->`0` (P3), классифицированное legacy-укрытие `cv2_algo==1`, clamp `ret0` `[-99, 999]` и реальное поведение движка.

---

## 6. Накопительный состав `1.1.3`, расхождения и конфликты

Прогоны:
- `py -3.13 -B tools\check_patch_board.py`: **`RC=0`** (`1.1.3 tasks 6 inputs 67 blockers ['DELIVERY', 'FIX-197', 'FIX-198-NIGHT', 'FIX-198-R2', 'HOLD', 'RELEASE_OWNER']`).
- `py -3.13 -B tools\check_patch_board.py --stage`: **`RC=1`**, **5 расхождений**: `combat_ballistics.dat` (pin NIGHT `359e63b29ff2` vs stage R2 `9a226f3fbd79`), `combat_ballistics.ini` (NIGHT `6fd292e8a45c` vs R1/R2 `4b9a016f39cf`), `Fallout2_NextGen_Launcher.exe` (pin R1 `25c0c187196f` vs stage R2 `04d1d221b76b`), `MASTER_CHANGELOG.md` (`33dee4f35538` vs `a4a9c8257857`), `checksums.json` (NIGHT `821e33565052` vs R2 `4cd1783dc15d`).
- `py -3.13 -B tools\check_patch_board.py --release`: **`RC=1`** (те же 5 расхождений).
- `py -3.13 -B tools\engine_full_audit.py --profile E:\Games\Fallout2_Ultimate\Fallout2_Gameplay`: **`RC=0`**, `44` PASS, `7` прежних WARN (`L3`/`L4`).
- `py -3.13 -B tools\deep_balance_audit.py --profile E:\Games\Fallout2_Ultimate\Fallout2_Gameplay`: **`RC=0`**, PASS.

Полный перечень блокеров сборки `1.1.3`:
1. **Разъехались 4 копии `Fallout2_NextGen_Launcher.exe` (проверено через `CArchiveReader`):** `dist\` и `E:\Games\Fallout2_Ultimate\` = `04d1d221b76b` (внутри R2 `checksums.json 4cd1783dc15d`, R1/R2 `combat_ballistics.ini 4b9a016f39cf`); `launcher_nextgen\dist\`, корень репо и `Patch_UWE_v1.1.3_Manual.zip` = `25c0c187196f` (внутри R1 `checksums.json 3009f939913d`, R1/R2 `combat_ballistics.ini`). **Ни один EXE не содержит NIGHT.**
2. **`E:\Projects\Fallout2_Dist\Patch_UWE_v1.1.3_Manual.zip`** (`196 395 383` Б, `c279cdb3297d`): **устаревший R1** (`DAT 9ebc7075e1b7`, `INI 4b9a016f39cf`, `checksums 3009f939913d`, `EXE 25c0c187196f`).
3. **Два разных `release_baseline.json`:** корень (`1.1.0`, `2893` файла, читает `check_patch_board.py`) против `installer/release_stage/release_baseline.json` (`1.1.1`, `2899` файлов, 29 отличий).
4. **Устаревшие метаданные и скрипты доставки:** `installer/setup_script.iss` всё ещё `v1.1.1` (`1.1.1.195`); `CHANGELOG_2026.txt`, `mods_data.js`, `NEXT_PATCH.md §5–§6` и `Sign_And_Publish_v1_1_3.cmd` не включают R2 и NIGHT (`[NightFairness]` отсутствует в `NEXT_PATCH.md §5`); `NEXT_PATCH.md:69` ошибочно заявляет об идентичности 3 EXE (`25c0c187196f`); `version.json` содержит `updated_at: "2026-12-28 14:15:00"`; `tools/publish_update.py` и `Sign_And_Publish_v1_1_3.cmd` не вызывают `check_patch_board.py --release`; `PATCHES_REGISTRY.md`/`MASTER_CHANGELOG.md` используют `[TESTING]` вместо `[ТЕСТИРУЕТСЯ]` для R2 и NIGHT; опечатка `#Read` в `AGENTS.md:15`.
5. **Пропуски в `checksums.json`:** `Fallout2_Gameplay/mods/npc_variety.ini` и `Fallout2_NextGen_Launcher.exe` не отслеживаются.
6. **Устаревшие копии в `repo\mods\`:** `ecco_top_compat.dat` (`3d1f37b88171` vs live `2f0440523b2e`), `party_equip.dat` (`daba93fbb0c3` vs `96b5fb5f991f`), `qa_medicine_nagor_revive.dat` (`2d45959e7026` vs `9ed82557a259`), лишний `qa_dyn_blk.dat`, `turn07_hd_common_fixes.dat` (HD-профиль), 4 `*.ini.bak` и 4 разошедшихся INI (`gl_highlighting.ini`, `gl_laststand.ini`, `upu.ini`, `wasteland_voices.ini`). (В `installer/release_defaults/` актуальные `combat_ballistics.ini` и `npc_variety.ini` совпадают с live.)
7. **Неучтённый DAT вне `mods_order.txt` и `manifest.json`:** `Fallout2_Gameplay\mods\uwe_voice_1c_override.dat` (`105 834 920` Б, `2026-12-25`).
8. **Изоляция `Fallout2_HD`:** не затронут ни R2, ни NIGHT (`ddraw.ini e5a0de9bd46f`, свежайший файл в `HD\mods\` от `2026-12-26`; `DATA/scripts` и `data/text` пусты в обоих профилях).

---

## 7. Оставшиеся игровые тесты (выполняет владелец на отдельном тестовом сохранении)

1. Дневной / сумеречный / ночной бой на одинаковой паре актёр-оружие-дистанция-AC: игрок, обычный человек NPC, напарник (проверка **относительной** разницы при порогах `<= 26214 / 39321 / 52428`).
2. Герой ночью без света, рядом с внешним фонарём и с **брошенной** против **удерживаемой** ракетой (проверка вычитания `OBJ_DATA_LIGHT_INTENSITY` у героя-цели).
3. Герой с `Night Vision` и без: обычный враг не получает бонус героя; напарник с собственным перком учитывается отдельно.
4. Исключения: Слаги (`mcSlag`/`mcProtec`/`mcVegeir`/`mcChild`) против Джонни и обычных шахтёров/гостей Модока; роботы, крысы/собаки/радскорпионы/когти смерти против гулей/супермутантов/гекко/браминов; `FN FAL (Night Sight)` / `G11E` против обычной оптики (`143`/`287`).
5. **Точечный тест P2:** выстрел NPC в упор (`d = 1`) ночью из `M79 (630)` / `MGL (634)` / `Rocket Launcher (13, ammo 14)` / `Robo Rocket (270)` и проверка фактического порядка регистрации скриптов в `sfall-log.txt` (при `[Debugging] Enable=1` или логировании).
6. Слепота (`DAM_BLIND`), укрытия (`CoverV2`), `KD/KO` и сбитый с ног противник, одиночный/очередь/ближний/метание, смена освещения между preview и выстрелом ИИ, откат `NightFairness Enabled=0` и `AimedV32 Enabled=0`.
7. Отдельно для `FIX-197`: города и гули в Гекко (проверка `NPC Variety v2.0`).
8. Отдельно для `FIX-198-R2`: снайперская винтовка `143` на `16/24/30/40/50` гексах, оба `G11`, `Bozar`, робот, стена, пустой магазин, старый сейв.
