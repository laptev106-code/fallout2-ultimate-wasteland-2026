# НЕЗАВИСИМЫЙ АУДИТ СБОРКИ — Fallout 2: Ultimate Wasteland Edition (2026)

> **Роль:** независимый Red Team / QA (технический + геймдизайнерский аудит).
> **Дата:** 2026-12-02.
> **Профиль аудита:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay` (пресет `rework_2026`, sFall `5.1.5.1`).
> **Мастер-репозиторий:** `E:\FALLOUT Ult pjt`.
> **Изолированный профиль:** `E:\Games\Fallout2_Ultimate\Fallout2_HD` (только чтение, не изменялся).
> **Режим:** строго read-only. Ни один файл сборки, скрипт, INI или профиль не изменялся. Создан только этот отчёт.
> **Метод:** сверка `PRODUCT.md` / `PROJECT_MAP.md` / `FALLOUT_LORE_CANON.md` / секции 0 `Fallout.md` с фактическим кодом (`.ssl`), INI, MSG, содержимым `.dat` (через штатный `tools/engine_full_audit.read_dat2_directory`), живым `sfall-log.txt` и двумя read-only аудитами.

---

## 1. Краткое резюме

**Общая оценка: сборка живая и технически связная, но не готова к релизу в текущем виде — 2 критических дефекта целостности/поведения, 7 средних и 8 низких.**

Что реально подтверждено фактами, а не документами:

* VFS собирается и грузится: `sfall-log.txt` (строки 112–141) перечисляет **29 источников**, включая `ecco_top_compat.dat`, `KeysHelp.dat`, `wasteland_voices.dat`, `dynamic_theft.dat` — со статусом `Done`. Индекс профиля строится: **29 820 файлов, 29 слоёв**, `scripts.lst` — 1558 скриптов.
* Оба штатных аудита зелёные: `engine_full_audit.py --profile …Gameplay` → **100% GREEN**, `deep_balance_audit.py` → **100% PASS** (включая изоляцию HD). `audit_gvar_strict.py` → **0 подтверждённых OOB** (`vault13.gam`, 791 GVAR, 1595 скриптов).
* Заявленные механики FIX-95…FIX-101 физически присутствуют в артефактах: `gl_pbs_steal.int` (17 800 Б) и `gl_rpg26.int` (6 604 Б) внутри `ecco_top_compat.dat`, `rpg26.msg` ровно `{100..105}` в RU (CP1251) и EN (ANSI), `perk.msg` — 240 записей, набор ID **идентичен** `master.dat`, обновлённые описания `{1134}/{1138}/{1149}/{1182}/{1192}/{1200}/{1202}/{1206}` на месте.
* `wasteland_voices` не имеет «дыр» по MSG: все **457** ID из `gl_wv_core.ssl` и **249** ID из `gl_wv_extended.ssl` существуют и в RU, и в EN `custom.msg`; `dynamic_theft.msg` — 94 записи RU=EN, все 90 используемых кодом ID (7000…7551) присутствуют.
* Проверка «на эксплойт» возврата `set_sfall_return(2)` в `HOOK_STEAL` **не подтвердилась**: по канону sFall (`tools/hookscripts.md:467`) `2` = «force fail without closing window». Гейты «слишком тяжёлое оружие» и «низкий навык» работают как задумано.
* Координация `DYN_BLK` между `gl_pbs_steal` (`_spec`) и `gl_dynamic_theft` (`register_hook_proc`) **корректна**: по канону (`tools/hookscripts.md:56–66`) `_spec`-процедуры исполняются после обычных, т.е. флаг ставится и снимается в одном событии и не «залипает» навсегда.

Что при этом ломает релиз:

* **Мастер-репозиторий не содержит `mods/ecco_top_compat.dat` вообще** и его `mods/mods_order.txt` устарел — сборка из «единственного источника правды» физически не воспроизводит боевой профиль (теряется весь compat-слой: perk.msg, skill.msg, gl_pbs_steal.int, gl_rpg26.int, dynamic_theft, KeysHelp).
* `gl_laststand.ssl` оставляет **невидимых сбежавших криттеров** в сейве и посылает в `HOOK_COMBATTURN` значение `-1` там, где канон требует `1`.
* Лаунчер при каждом «Сохранить» **перекодирует `mods/dynamic_theft.ini` из CP1251 в UTF-8** и стирает всю кириллицу (`errors="ignore"`) — ровно та порча кодировки, которую чинил FIX-100.
* Wasteland Voices гасит `talk_proc` (`set_sfall_return(-1)`), из-за чего типовые горожане во всех крупных городах перестают открывать диалог.
* В живом логе 9× `Error: Message string #107/108/109 not found` — атрибуцию без `DebugMode=1` сделать нельзя, но факт дефекта MSG подтверждён.

---

## 2. Подтверждённые проблемы и риски

### [CRITICAL]

#### C-1. Мастер-репозиторий не воспроизводит сборку: нет `mods/ecco_top_compat.dat`, `mods_order.txt` устарел

**Файлы:**
* `E:\FALLOUT Ult pjt\mods\` — файла `ecco_top_compat.dat` **нет** (проверка `ls` и прямое открытие → `FileNotFoundError`);
* `E:\FALLOUT Ult pjt\mods\mods_order.txt` — 37 строк, **не содержит** `ecco_top_compat.dat`, `dynamic_theft.dat`, `KeysHelp.dat`, при этом **содержит** `resurrection_interface.dat` (в Gameplay он закомментирован) и не содержит `DB_MapBlurFX.dat` (в Gameplay он активен, строка 15);
* `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\mods\mods_order.txt` — 41 строка, порядок актуальный (`ecco_top_compat.dat` #38, `KeysHelp.dat` #39, `wasteland_voices.dat` #40, `dynamic_theft.dat` #41).

**Механизм:** `PRODUCT.md` §3 объявляет мастер-репо источником правды, но 38-файловый compat-слой (в нём `scripts\gl_pbs_steal.int` 17 800 Б, `scripts\gl_rpg26.int` 6 604 Б, `text\russian\game\perk.msg`, `text\*\game\skill.msg`, `text\*\game\rpg26.msg`, 6 диалогов `vcdrtroy`) в репозитории отсутствует. Любая пересборка/установка из репо даёт профиль **без** описаний перков, без формул навыков в `skill.msg`, без кражи FIX-96/100/101 и без `gl_rpg26`. При этом `engine_full_audit.py` этого не увидит: он читает `mods_order.txt` профиля, а не репозитория.

**Дополнительно (рассинхрон артефактов):**

| файл | мастер-репо | Gameplay | вывод |
|---|---|---|---|
| `mods/wasteland_voices.dat` | 134 023 Б (`435a2981…`) | 135 111 Б (`3a8df04b…`) | в репо старая сборка |
| `mods/dynamic_theft.dat` | 12 265 Б (`4ffeb7a7…`) | 12 418 Б (`d0d3c722…`) | в репо старая сборка |
| `mods/dynamic_theft.ini` | CP1251, 1 839 Б | CP1251, 1 780 Б (`ca999da9…`) | разошлись |

Совпадают (`SAME`): `ecco_config/{barter,loot,combat,misc}.ini`, `mods/rpg_balance_2026.ini`, `mods/gl_qol_interface.ini`, `sfall/{perks,drugs}.ini`.

---

#### C-2. `gl_laststand.ssl`: невидимые сбежавшие враги остаются в сейве; `ret0 = -1` на старте хода вместо документированного `1`

**Файл:** `E:\FALLOUT Ult pjt\tools\gl_laststand.ssl` (в игре — `rpu_russian_uncensored.dat\scripts\gl_laststand.int`, 11 652 Б, 02.12 05:01).

**Места:**
* `trigger_map_escape` — строки 262–278: `set_obj_visibility(cr, 1);` (строка 277) и **нигде не снимается обратно**;
* `combatturn_handler` — строка 316 (`set_sfall_return(-1)` для уже сбежавших) и строка 364 (`set_sfall_return(-1)` после `trigger_map_escape`);
* очистка списков при завершении боя — строки 285–308 (только `free_array`, видимость не восстанавливается).

**Механизм (воспроизведение):**
1. Случайная встреча (`is_random_encounter_map`, строка 214–219, включает `AREA_CARAVAN_ENCOUNTER`), раненый гуманоид с `critter_is_fleeing == 1` убегает, `dist >= cfg_escape_dist (14)` и он у края карты (`tx/ty` в пределах 16 от границы, строка 360).
2. `trigger_map_escape` выдаёт 50% XP, ставит `AI_COWARD`, `critter_set_flee_state(cr,1)` и **прячет объект** `set_obj_visibility(cr,1)`.
3. `HOOK_COMBATTURN` при `event_type == 1` (начало хода) отдаёт `set_sfall_return(-1)`. По канону (`tools/hookscripts.md:589–600`): *«ret0 — Pass 1 at the start of turn to skip the turn, pass -1 at the end of turn to force end of combat»*. То есть значение `-1` на старте хода не является документированным «пропуском хода»: движок либо обрывает бой (`force end of combat`), либо игнорирует возврат и невидимый криттер продолжает получать ходы.
4. Скриттер остаётся на карте **невидимым**; при сохранении посреди встречи невидимость пишется в сейв. `escaped_list` очищается при `event_type < 0`, но объект не «возвращается» и не удаляется — в отличие от FIX-101, где `destroy_object` убрали ради защиты от Load Game, объект просто остался висеть.

**Итог:** «сбежавший» враг не исчезает из мира, бой может завершаться принудительно в момент чужого хода (в т.ч. на караванных встречах), а после `QuickSave/Load` в сейве остаётся невидимый неубиваемый криттер. Это класс «порча сейва + софтлок квеста/лута».

---

### [MEDIUM]

#### M-1. Лаунчер перекодирует `mods/dynamic_theft.ini` из CP1251 в UTF-8 и стирает кириллицу

**Файлы:** `E:\FALLOUT Ult pjt\launcher_nextgen\main.py`
* чтение: строки 714–720 — `open(theft_cfg, "r", encoding="utf-8", errors="ignore")`;
* запись: строки 1088–1092 — `_safe_write_ini_key(theft_path, {"Enabled": …}, encoding="utf-8")`;
* сам писатель: строки 752–820 — читает `encoding=encoding, errors="ignore"`, затем `os.replace(tmp_path, file_path)` пишет **весь файл** в том же `encoding`.

**Механизм:** `mods/dynamic_theft.ini` — CP1251 (59 байт ≥ 0x80, проверено). При чтении как UTF-8 с `errors="ignore"` все кириллические байты **молча выбрасываются**; файл перезаписывается как UTF-8. После первого «Сохранить» в лаунчере русские комментарии/шапка `[ТЕСТИРУЕТСЯ]` исчезают, кодировка файла меняется на UTF-8 — то есть FIX-100 («восстановлена CP1251-кодировка в `mods/dynamic_theft.ini`») откатывается каждым запуском. Функционально страдают только комментарии (значения — цифры), но инвариант «русский текст строго CP1251» нарушается автоматически и незаметно.

Та же схема применена к `wasteland_voices.ini` (строки 1073–1078) и `gl_laststand.ini` (1080–1087) — там файлы уже UTF-8/ASCII, поэтому ущерба нет. Для `f2_res.ini`/`ddraw.ini` кодировка задана правильно (`cp1251`, строки 933–978).

---

#### M-2. Wasteland Voices гасит `talk_proc` — типовые горожане перестают открывать диалог

**Файл:** `E:\FALLOUT Ult pjt\standalone_mods\wasteland_voices\scripts\gl_wv_core.ssl`, `procedure stdprocedure_handler` (строка ~330) и `gl_wv_extended.ssl` `ext_stdprocedure_handler` (строка ~245).

**Механизм:** `proc_id == 11` — это `talk_proc` (подтверждено `tools/headers/define.h:43: #define talk_proc (11)`). Для любого «типового» горожанина (`is_generic_citizen`, AI_PEASANT / AI_LONER_CITIZEN / AI_SLAVE / AI_ADDICT и т.д.) скрипт выдаёт `float_msg` и `set_sfall_return(-1)`, что по канону `HOOK_STDPROCEDURE` (`tools/hookscripts.md:816`: *«ret0 — Pass -1 to cancel the execution of the handler»*) **отменяет** обработчик разговора. Так как `get_small_talk_line`/`get_quest_line` возвращают ненулевой ID практически для всех городов (`AREA_KLAMATH … AREA_THE_ENCLAVE`, строки 176–260), окно диалога у типовых NPC в городах не открывается вообще — вместо разговора игрок получает только всплывающую строку. Это ломает доступ к «болтовне»/справкам у горожан и поведенчески отличается от заявленного «фоновые реплики жителей».

---

#### M-3. `has_active_stealth_boy` проверяет наличие предмета в рюкзаке, а не его активацию

**Файл:** `E:\FALLOUT Ult pjt\standalone_mods\dynamic_theft\scripts\gl_dynamic_theft.ssl`, строки 299–302:

```
if (obj_is_carrying_obj_pid(dude_obj, 210) > 0) then return 1;
```

**Механизм:** достаточно **носить** неиспользованный Stealth Boy (PID 210) в инвентаре — и `check_witnesses` (строка 408–411) добавляет `+40` к `sneak_skill`, то есть снижает `detection_val` на 28 пунктов (строка 451: `-(sneak_skill * 7 / 10)`), плюс выдаёт сообщение «стелс-бой» (строка 494–495) и меняет тексты провала. Это постоянный бонус к скрытности от кражи «за просто так», без расхода заряда и без проверки, что устройство включено. Прямой эксплойт Кражи/взлома.

---

#### M-4. `get_track_key` для криттеров склеивает разных NPC с одинаковым PID

**Файл:** `gl_dynamic_theft.ssl`, строки 221–227:

```
if (obj_type(obj) == OBJ_TYPE_CRITTER) then
   return (900000000 + (cur_map_index * 100000) + obj_pid(obj));
```

**Механизм:** ключ = карта + PID. Два разных охранника с одинаковым прототипом (типовые патрули НКР/Анклава/гули) делят одну запись в `theft_phase_map`/`theft_time_map`/`witness_map`. Обкрадывание одного эскалирует фазу у всех его «клонов» на карте: первый NPC получает предупреждение (phase 1), второй — уже phase 2 (оружие в руки), третий — phase 3 (`attack_setup`). Симметрично: `witness_map` подменяет свидетеля на другого криттера с тем же PID.

---

#### M-5. Любая кража «на глазах» блокируется на 100 % уже на phase 1 — фича FIX-96 неработоспособна в людных местах

**Файлы:** `gl_dynamic_theft.ssl`, строки 701–720; `gl_pbs_steal.ssl`, строки 333–336.

**Механизм:** если `check_witnesses` вернул хоть одного свидетеля, `steal_proc_handler` ставит `DYN_BLK=1` и отдаёт `set_sfall_return(2)` = «force fail without closing window» (`tools/hookscripts.md:467`). Фаза 1 задумана как предупреждение, но фактически это запрет кражи: шанс успеха = 0 независимо от навыка. Память о «подозрительном» контейнере/NPC живёт `MemoryDurationMinutes=5`, поэтому повторные попытки в том же месте тоже блокируются, а на phase 3 — уже `0` (провал + закрытие окна) и `attack_setup`.

Практический итог: заявленная в FIX-96 «реалистичная кража оружия/патронов у охраны» не работает там, где стоит хотя бы один бодрствующий гуманоид в радиусе 10 гексов и в LOS — то есть почти во всех городах; работает только в безлюдных местах и по лежачим, рядом с которыми никого нет. Это не краш, но прямое расхождение с «недушным реализмом» из `PRODUCT.md` §2.

---

#### M-6. `gl_rpg26.combatdamage_handler` переписывает возвраты урона из аргументов (риск затирания формулы EcCo)

**Файл:** `E:\FALLOUT Ult pjt\tools\gl_rpg26.ssl`, строки 146–189 (регистрация — строка 286: `register_hook_proc_spec(HOOK_COMBATDAMAGE, combatdamage_handler)`).

**Механизм:** при успешном спас-броске Выносливости скрипт делает `set_sfall_return(dmg_target)`, `(dmg_attacker)`, `(new_flags)`, `(flags_attacker)`, `(knockback)` (строки 180–184), где `dmg_target` прочитан из `arg2` в начале обработчика (строка 155). По канону (`tools/hookscripts.md:189–235`) аргументы обновляются только если предыдущий хук вызвал `set_sfall_arg`. `_spec`-процедуры исполняются **последними** (`tools/hookscripts.md:56–66`), т.е. после `gl_pbs_damage_mod.int` / EcCo `[DAMAGE] enabled=1`. Если EcCo-хук урона возвращает значения только через `set_sfall_return` (не дублируя их в `set_sfall_arg`), то `gl_rpg26` на каждом срабатывании сопротивления (EN ≥ 7 → 10…40 %) отдаёт **исходный, до-EcCo** урон — бронепробитие/DT-DR пересчёт на игроке откатывается. Исходники EcCo в репозитории отсутствуют (только `gl_pbs_steal.ssl`), поэтому статически это не подтверждается — но механизм ровно такой, и он объясняет, почему эффект «незаметен» в коротких тестах.

Проверка в игре: `ddraw.ini [Debug]`/`sfall-log` с логом хуков и один удар по игроку с EN 7+ при `combat.ini [DAMAGE] enabled=1` — сравнить урон до и после срабатывания «Выносливость помогла вам устоять на ногах».

---

#### M-7. В живом логе 9× `Error: Message string #107/108/109 not found`

**Файл:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\sfall-log.txt`, строки 162–164 (`intface_init`), 642–644, 1022–1024 (сразу после сохранения `SLOT20`).

**Что исключено проверкой:** `perk.msg` во всех слоях (`master.dat`, `rpu.dat`, `rpu_russian_uncensored.dat`, `ecco_top_compat.dat`) содержит одинаковый набор 240 ID, и `{107}{108}{109}` в нём **есть**; `custom.msg` (мастер/rpu/uncensored/WV) содержит ванильные `{0..104}` без потерь; `rpg26.msg` — ровно `{100..105}`. Значит дефект не в перках и не в `custom.msg`, а в другом потребителе `mstr_*` (или в MSG, добавленном модом поверх базового).

**Почему это MEDIUM:** ошибка повторяется в трёх разных точках жизненного цикла (старт → карта → сохранение) и означает, что игрок увидит «Error» в окне сообщений. Точную атрибуцию без `DebugMode=1` (`ddraw.ini:1696 DebugMode=0`) и включённого лога MSG сделать нельзя — это зафиксировано как открытый дефект, а не как «всё хорошо».

---

### [LOW]

#### L-1. Документация расходится с артефактами (размеры)

`Fallout.md`, секция 0, FIX-101: «пересобран `ecco_top_compat.dat` (`168810` Б)» — фактически **168 835 Б** (и в `mods/`, и в `balance_presets/rework_2026/`). FIX-100: «`ecco_top_compat.dat` (`168750` Б)»; FIX-96: «`gl_pbs_steal.int` `16902` Б» — фактически **17 800 Б** (`tools\gl_pbs_steal.int` и `scripts\gl_pbs_steal.int` в архиве). Совпадает только `gl_laststand.int` (11 652 Б) и `dynamic_theft.dat` (12 418 Б).

#### L-2. Смешанные кодировки INI при декларированном «строго CP1251»

Проверено побайтово: **UTF-8** — `ecco_config/{barter,combat,loot,misc}.ini`, `sfall/{books,perks}.ini`, `mods/rpg_balance_2026.ini`, `mods/wasteland_voices.ini`, `mods/gl_qol_interface.ini`; **CP1251** — `mods/dynamic_theft.ini`, `sfall/drugs.ini`, `mods/foxx_rebuild_tribute.ini`. Значения — цифры, поэтому игра не ломается, но инвариант из `PRODUCT.md` §3 нарушен, а любой инструмент, читающий «строго CP1251», покажет мусор (и именно на этом спотыкается лаунчер, см. M-1).

#### L-3. `ecco_config/barter.ini`: комментарии противоречат значениям

Строка 43: `; Strictly higher than SELL MaxPriceCoef (0.55)` — при `MaxPriceCoef=0.60` (строка 17). Строка 2 говорит «Stage 1 (FIX-96)», хотя файл правился в FIX-100 (`Bias=0.35`, `MaxPriceCoef=0.60`).

#### L-4. `[TOWNDEMAND] 13=494*5.0|420*5.0` — единственный множитель > 1.3, на валютных PID

`ecco_config/barter.ini:65`. Сейчас арбитраж невозможен только потому, что `[SELL] MaxPriceCoef=0.60` жёстко ниже `[BUY] MinPriceCoef=0.65` (строки 17 и 44). Любое поднятие капа (или его отключение в моде) немедленно превращает «реддингские расписки/монеты» в печатный станок: купил в любом городе по 1.0 — продал в Реддинге по 5.0. Множитель `5.0` не встречается больше нигде и выглядит опечаткой (`1.5`?).

#### L-5. `sfall/perks.ini`: Bonus Rate of Fire полностью выключен, но остаётся в базе

Строки 49–50: `[5] Level=999`. Перк недостижим (это осознанное решение «защитить AP-баланс»), однако `perk.msg` продолжает его описывать, а `ecco_config/combat.ini` даёт `reload_cost=3` без компенсации «Быстрой перезарядкой» для непрокачанных билдов. Это «мёртвый перк» в терминах аудита: формально есть, фактически недоступен.

#### L-6. `gl_highlighting.ssl`: залипание Shift при потере фокуса

Строки 296–303 снимают `shift_hold_active` только по событию `pressed == 0`. Если игрок отпускает Shift уже после Alt-Tab/потери фокуса, событие отпускания не приходит, `shift_hold_active` остаётся `1`, и повторный тик (строки 84–95, `set_global_script_repeat(20)`) продолжает пересчитывать `ApplyOutlines` (LOS-обход до 4 шагов на каждый объект) на каждой смене гекса. `GameModeChangeHandler` (335–344) флаг не сбрасывает.

#### L-7. `gl_qol_interface.ssl`: состояние `loot_had_items_*` не сбрасывается в `start`

Переменные объявлены на строках 29–30, сбрасываются только по факту клика (121, 132, 191, 196), но не в `start` (68–75). После `Load Game`, сделанного с открытым окном лута, первый отпуск ЛКМ в окне пустого контейнера может закрыть его «по наследству». Плюс ветка `'A'` (185–200) не вызывает `set_sfall_return`, т.е. клавиша всё равно уходит в движок — двойная обработка не исключена.

#### L-8. `fallout_data.db` пуста, хотя объявлена источником прототипов

`E:\FALLOUT Ult pjt\fallout_data.db` — SQLite, единственная таблица `meta` с 0 строк. При этом `Fallout.md` §0 (запись от 2026-12-01 00:20) описывает её как источник прототипов для MCP-сервера `sqlite`. Инструмент фактически мёртв.

---

### Дополнительно зафиксировано (без оценки критичности)

* **Незакоммиченное состояние:** `git log` последний коммит — `c4068e4 FIX-99`; `FIX-100`/`FIX-101` и все правки баланса лежат в рабочем дереве (`git status`: `M ecco_config/*`, `M balance_presets/rework_2026/*`, `M launcher_nextgen/main.py`, `M *.md`). Тестируемая сборка не имеет снимка в VCS.
* **Краш перед аудитом:** `sfall-log_crash_12022026_043636.dmp` (23 878 Б, 02.12 04:36) — ровно в окно FIX-100; лог обрывается на `WM: The D3D9 device is lost.` Причину по дампу без символов не установить, но факт падения в последней тестовой сессии есть.
* **Порядок хуков на краже** проверен и корректен, но держится на одном флаге `DYN_BLK`: если `dynamic_theft` когда-нибудь перейдёт на `register_hook_proc_spec`, координация инвертируется и `gl_pbs_steal` начнёт затирать вердикт свидетелей. Это хрупкое место без комментария в коде.

---

## 3. Что проверено и работает корректно

**VFS / целостность (факты, не декларации):**
1. `sfall-log.txt:112–141` — все 29 записей `mods_order.txt` смонтированы (`Done`), в т.ч. `ecco_top_compat.dat`, `wasteland_voices.dat`, `dynamic_theft.dat`.
2. Индекс профиля: 29 820 файлов / 29 слоёв; `mods/rpu_russian_uncensored.dat` — папка-мод (941 файл), липсинк-патч грузится после `rpu_russian.dat` — порядок из `engine_full_audit` подтверждён.
3. `ecco_top_compat.dat` (168 835 Б): 38 файлов, в т.ч. `scripts\gl_pbs_steal.int` (17 800), `scripts\gl_rpg26.int` (6 604), `text\{russian,english}\game\{perk,skill,rpg26}.msg`, 3 `vcdrtroy.msg` — совпадает с описанием FIX-89…FIX-101 по составу.
4. `wasteland_voices.dat` (135 111 Б): 6 файлов (2 `.int` + 4 `.msg`); `dynamic_theft.dat` (12 418 Б): `.int` + 2 `.msg`.
5. Формат `.dat` (zlib-контейнер с каталогом в конце, без `DAT2`-магии) — **не дефект**: в этом же формате лежат `master.dat` (23 138 файлов) и `rpu.dat` (13 365 файлов), и sFall их монтирует. Штатный ридер `engine_full_audit.read_dat2_directory` соответствует формату (строки 38–63), поэтому его цифры валидны.

**Кража (FIX-96/100/101):**
6. `set_sfall_return(2)` в `gl_pbs_steal.ssl:353/362` — корректный «force fail without closing window» по `hookscripts.md:467`; гейты `rawSize > equip_max_size_awake (5)` и `30 + size*15` работают, эксплойта «сообщение есть, а кража прошла» нет.
7. `DYN_BLK`: `_spec`-хук исполняется после обычных, поэтому `set_sfall_global("DYN_BLK",1)` из `gl_dynamic_theft.ssl:714` снимается в том же событии в `gl_pbs_steal.ssl:333–336`; «залипания в 1 навсегда» нет. Дополнительно `map_enter_p_proc` (114) и `start` (527–545) обнуляют состояние, `set_sfall_return` не вызывается — вердикт свидетеля не затирается.
8. `restore_stashed_target` (167–243) корректно: восстанавливает `min(loose_now, stashed_mag_cnt)` патронов (204–225), возвращает оружие в руки (`wield_obj_critter`), имеет защиту `LOADGAME` (171–182), а `gamemodechange_hook` (507–509) восстанавливает стойку при выходе из `INTFACELOOT`/`COUNTERWIN` (Esc, Done, закрытие окна).
9. `is_target_prone` (81–85) учитывает и `is_critter_prone`, и `DAM_KNOCKED_OUT|DAM_KNOCKED_DOWN`; `useskillon_hook` (245–309) строго ограничен лежачими/нокаутированными, вне боя, не напарниками.
10. Проверка «в лицо/со спины» через `rotation_to_tile` (72–79) без двойного штрафа: при `isEquippedWpn` общий `chance_facing_mod` не применяется (382).

**Бой / ИИ:**
11. `gl_laststand.ssl`: сдача ограничена случайными встречами, Кага (`AI_KAGA`, `PID 489..493`, строки 205–212) исключён; при `event_type < 0` массивы только освобождаются, `destroy_object` нет (285–308) — краш FIX-101 по Load Game закрыт.
12. Порядок в `trigger_surrender` (240–260): указатели `RIGHT_HAND`/`LEFT_HAND` снимаются **до** `inven_unwield`, оружие реально падает на землю.
13. `HOOK_COMBATDAMAGE` в `gl_wv_core.ssl` читает аргументы по канону (arg4 = `flags_target`, arg5 = `flags_attacker`), фильтрует `DAM_HIT` по `flags_src` и сверяет `combat_data` — ложных криков на расчётах ИИ нет.
14. `HOOK_TOHIT` в `gl_rpg26.ssl` (107–144) соответствует канону: `arg7` = raw chance, `ret0` = новая вероятность; запись `set_sfall_arg(0)` и `set_sfall_arg(7)` не конфликтует с `gl_g_grenades_tohit`.
15. GVAR: `audit_gvar_strict.py` — 0 подтверждённых OOB на 1595 скриптах (нестрогий `audit_gvar_bounds.py` даёт 15 547 ложных срабатываний — это шум инструмента, а не дефект сборки).

**Тексты / локализация:**
16. `custom.msg`: 733 записи, ванильные `{0..104}` сохранены, `{200..205}`, `{300..305}`, `{400..402}` на месте — меню боевого управления напарниками не сломано.
17. Все MSG-ID, к которым обращаются `gl_wv_core` (457) и `gl_wv_extended` (249), присутствуют и в RU, и в EN — «Error» из озвучки не будет; RU/EN паритет по количеству записей (751/751 в `custom.msg`, 708/708 в `wv_dialog.msg`).
18. `dynamic_theft.msg`: 94 записи RU=EN, покрывают 7000–7004, 7010, 7020–7022, 7030–7033, 7041–7042 и все 60 ID лестницы 7100–7551 — провалов в `theft_str` нет.
19. `rpg26.msg` в архиве: RU — валидный CP1251 (не UTF-8), EN — ANSI; `perk.msg` RU/EN пересобраны, `{1138}` содержит оговорку про бессознательного бойца, `{1149}` — про 1 ОД вместо 2.
20. Кодировки дата-файлов на диске: `gl_laststand.ssl`, `gl_highlighting.ssl`, `gl_wv_*.ssl` — CP1251 (русские строковые литералы компилируются корректно), `gl_pbs_steal.ssl` — UTF-8, но кириллица только в комментариях.

**Конфиги / баланс:**
21. `loot.ini`: `destroy_weapon_percent=0`, `reduce_ammo_to_zero_chance=0`, `reduce_ammo_percent=0,0` — оружие и патроны не «испаряются»; `weapon_drop_chance=30`, `weapon_drop_dist=2`.
22. `barter.ini`: `[SELL] MaxPriceCoef=0.60` < `[BUY] MinPriceCoef=0.65` — 1:1 арбитраж закрыт; `[PRICE_PER_TYPE]` задаёт оружию 0.48, броне 0.55, патронам 0.90.
23. `combat.ini`: `[DAMAGE] enabled=1` при `ddraw.ini DamageFormula=0`; `reload_cost=3`, `carry_unspent_ap=2`, `inventory_cost_per_action=1` — значения совпадают с FIX-87/98.
24. `stats.ini`: Max HP `15+ST+2*EN`, Max AP `5+AG/2`, Melee `2*(ST-5)`, Rad `3*EN`, Poison `(EN-1)*6` — формулы соответствуют комментариям и FIX-86.
25. `skills.ini`: Small Guns `4*AG`, Speech `6*CH`, Barter `5*CH+IN`, Outdoorsman `5+3*EN+2*IN` — совпадает с формулами `{305..317}` в `skill.msg`.
26. `books.ini`: `count=3`, `overrideVanilla=0`, PID 635/636/539 — совпадает с жёстким списком `gl_rpg26.ssl:23–30`.
27. `drugs.ini`: `Count=8`, `JetWithdrawal=0`, стаканье доз запрещено `NumEffects=2` (Mentats/Buffout/Psycho/Jet/Hercules/Dragon Skin).
28. `perks.ini`: `MasterThiefBonus=25`, `NegotiatorBonus=15`, `[101] Type=1 Skill2=5 Skill2Mag=75` — пироман доступен и «стрелкам».
29. HD-профиль изолирован: `deep_balance_audit` — 0 `gl_pbs_*` скриптов и 0 rework-INI в VFS HD.
30. Лаунчер: `f2_res.ini` и `ddraw.ini` пишутся в CP1251 (`main.py:933–978`), `LimitFPS=0`, `[System] ProcessorIdle=1` — FIX-90 не откатился.

---

## 4. Рекомендованные точечные правки (минимальные патчи)

> Все патчи — без переписывания архитектуры: правка одной функции/строки + пересборка соответствующего `.dat` и `checksums.json`.

**C-1 (мастер-репо):**
1. `cp "E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\mods\ecco_top_compat.dat" "E:\FALLOUT Ult pjt\mods\"` (файла нет вообще).
2. Перегенерировать `E:\FALLOUT Ult pjt\mods\mods_order.txt` из боевого профиля (41 строка) либо, надёжнее, добавить в `tools/build_run3_balance.py::sync_inis_and_mirror()` копирование `mods_order.txt`, `ecco_top_compat.dat`, `wasteland_voices.dat`, `dynamic_theft.dat` в мастер-репо — чтобы рассинхрон не возникал снова.
3. Добавить в `engine_full_audit.py` проверку «каждый активный слой `mods_order.txt` существует и в `PROJ/mods`, и в профиле» — сейчас такой проверки нет.

**C-2 (`gl_laststand.ssl`):**
1. Строки 316 и 364: `set_sfall_return(-1)` → `set_sfall_return(1)` (документированный «skip turn» на старте хода).
2. В ветке `event_type < 0` (строки 286–307) перед `free_array(escaped_list)` пройти список и вернуть видимость:
   ```
   foreach (variable e in escaped_list) begin
      if (e != 0 and obj_type(e) == OBJ_TYPE_CRITTER) then set_obj_visibility(e, 0);
   end
   ```
   (и аналогично в `map_exit_p_proc`, если он появится) — иначе невидимый криттер уезжает в сейв.
3. Альтернатива без `set_obj_visibility` вовсе: заменить скрытие на `move_to(cr, -1, 0)`/`set_obj_visibility` только на время хода и снимать его в `trigger_map_escape` через `call`-таймер — но минимум достаточно п. 1–2.

**M-1 (лаунчер):**
В `main.py:1089–1092` заменить `encoding="utf-8"` на `encoding="cp1251"` (файл CP1251) — либо, если решено перевести модульные INI на UTF-8, сделать это один раз сборочным скриптом и убрать `errors="ignore"` (он и есть источник молчаливой потери байтов). Дополнительно в строках 714–720 читать `theft_cfg` с `encoding="cp1251"`.

**M-2 (Wasteland Voices):**
Убрать `set_sfall_return(-1)` из `stdprocedure_handler`/`ext_stdprocedure_handler` (или заменить на `1`, если нужен только «пропуск» обработчика без отмены). Если цель — именно фоновые реплики, перенести триггер с `talk_proc (11)` на `critter_proc (12)`/`spatial_proc (2)` с проверкой дистанции — тогда диалог останется доступным.

**M-3 (Stealth Boy):** заменить `obj_is_carrying_obj_pid(dude_obj, 210) > 0` на проверку активного эффекта (например, `critter_state(dude_obj) bwand DAM_…` для невидимости или флаг из `get_object_data` используемого предмета). Минимум — требовать `critter_is_invisible`-подобную проверку; «носит в рюкзаке» бонуса давать не должно.

**M-4 (`get_track_key`):** для криттеров включить в ключ позицию:
```
return (900000000 + (cur_map_index * 100000) + (tile_num(obj) * 10) + (obj_pid(obj) bwand 0xF));
```
или использовать `obj_pid` + `tile_num` + `elevation`. Это разводит одинаковых охранников и не ломает формат (`< 2^31`).

**M-5 (эскалация):** на phase 1 возвращать не `2` (force fail), а `-1` (движковый обработчик) — предупреждение без запрета; `2` оставить для phase 2, `0` — для phase 3. Одна строка в `gl_dynamic_theft.ssl:716–720`.

**M-6 (`gl_rpg26`):** перед `set_sfall_return(...)` в ветке сопротивления продублировать значения в аргументы — `set_sfall_arg(2, dmg_target)`, `set_sfall_arg(4, new_flags)`, `set_sfall_arg(10, knockback)` — чтобы цепочка хуков была идемпотентной независимо от того, писал ли EcCo в аргументы. Это безопаснее, чем убирать возвраты (позиции `ret0..ret4` обязательны).

**M-7 (MSG #107-109):** включить `ddraw.ini DebugMode=1` (или `[Debug] LogLevel`) на один запуск, воспроизвести сохранение и снять точное имя MSG из лога; затем добавить отсутствующие строки в соответствующий `.msg` (если файл перекрыт модом) либо заменить вызов `mstr_*` на существующий ID. До атрибуции правку не делать — иначе есть риск «починить» не тот файл.

**L-1…L-8:**
* синхронизировать числа в `Fallout.md` (168 835 / 17 800) — или, лучше, убрать размеры из ченджлога и оставить хеши;
* привести `ecco_config/*.ini` и `sfall/{books,perks}.ini` к CP1251 (или официально объявить UTF-8 для `ecco_config` и обновить `PRODUCT.md` §3);
* поправить комментарий `barter.ini:43` (`0.55` → `0.60`);
* `barter.ini:65` — `494*5.0|420*5.0` заменить на `*1.5` (или `*1.2`), чтобы множитель не был единственным выбросом;
* `perks.ini` — либо вернуть `[5]` в игру с `Level=12`, либо скрыть описание перка из `perk.msg`, чтобы не было «мёртвого» пункта;
* `gl_highlighting` — добавить в `GameModeChangeHandler` сброс `shift_hold_active := 0` при входе в `ESCMENU/OPTIONS/SAVEGAME/LOADGAME`;
* `gl_qol_interface` — добавить `loot_had_items_mouse := 0; loot_had_items_key := 0;` в `start` (после `game_loaded`);
* `fallout_data.db` — либо наполнить (`meta` пуста), либо убрать упоминание из `Fallout.md` §0.

---

## 5. Итоговая матрица

| ID | Область | Severity | Статус |
|---|---|---|---|
| C-1 | Мастер-репо / VFS | CRITICAL | подтверждено (файла нет, `mods_order.txt` устарел) |
| C-2 | `gl_laststand` / сейвы | CRITICAL | подтверждено (код + канон хука) |
| M-1 | Лаунчер / кодировка | MEDIUM | подтверждено (код + байты файла) |
| M-2 | WV / диалоги | MEDIUM | подтверждено (`talk_proc = 11`, `ret0=-1` = cancel) |
| M-3 | Кража / эксплойт | MEDIUM | подтверждено (код) |
| M-4 | Кража / ключи | MEDIUM | подтверждено (код) |
| M-5 | Кража / баланс | MEDIUM | подтверждено (код + канон `ret0=2`) |
| M-6 | Бой / хуки | MEDIUM | риск (нужен лог урона; исходники EcCo отсутствуют) |
| M-7 | MSG / UI | MEDIUM | симптом в `sfall-log` подтверждён, файл не атрибутирован |
| L-1…L-8 | Доки, кодировки, мелочи | LOW | подтверждено |

**Вердикт:** техническое ядро (VFS, порядок слоёв, `.dat`, MSG-покрытие, GVAR, изоляция HD) — в хорошем состоянии и подтверждено инструментально. Блокеры релиза — не «красные» аудиты, а **воспроизводимость сборки из мастер-репо (C-1)** и **жизненный цикл сбежавших криттеров (C-2)**; следом идут кодировка конфигов в лаунчере и подавление диалога в WV. После закрытия C-1/C-2 и M-1/M-2 сборку можно считать готовой к Open Beta при условии живой проверки M-6 и атрибуции M-7.
