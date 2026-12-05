# НЕЗАВИСИМЫЙ АУДИТ БАГОВ И СТАБИЛЬНОСТИ — Fallout 2: Ultimate Wasteland Edition (2026)
### Проход 3: QA / Reverse-Engineer / Red Team (sFall 5.1.5.1, RPU v28, EcCo, Dual-Engine)
**Аудитор:** Buffy (Principal QA / RE). **Дата:** 2026-12-02. **Режим:** строго read-only; игра не запускалась (пользователь мог играть), ни один файл сборки не изменён. Единственный записанный файл — этот отчёт.

---

## 1. Исполнительное резюме (Verdict & Readiness Gate)

**Вердикт: НЕ ГОТОВО к релизу по критерию стабильности и целостности.** Причина — не «мелкие шероховатости», а два архитектурных дефекта, которые уже сейчас меняют игру у игрока и которые невозможно «залатать» балансом:

1. **Трансляционный оверлей `rpu_russian_uncensored.dat` перекрывает боевые таблицы `data\ai.txt` поверх EcCo.** Верхний `ai.txt` — не EcCo-версия: **198 различающихся строк**, у 50 пакетов из 164 вырезан `crippled` из `hurt_too_much` (127 → 77 блоков `crippled, blind`; 15 блоков остались вообще без условия), плюс чужой блок на **135 строк** с `body_type=Miria`. EcCo-тюнинг ИИ молча отменён.
2. **«Чистый» `Fallout2_HD` не изолирован.** В нём физически лежит `mods/wasteland_voices.dat` (и он **требуется** манифестом контрольных сумм), а `mods/mods_order.txt` грузит `KeysHelp.dat` и `rpu_russian_uncensored.dat`, внутри которого наши глобальные скрипты `gl_qol_interface.int` (Spacebar включает боевой режим, клик вне окна закрывает инвентарь), `gl_highlighting.int`, `gl_glasses.int`, `gl_temple_hints.int` и авторские правки городов. Заявленная «каноничная изоляция» не выполняется на уровне содержимого `.dat`.

Дополнительно: третий блокирующий дефект — **сбежавшие враги остаются невидимыми после Load Game** (софтлок/неубиваемые противники), а «фикс» FIX-102 закрывает только штатный конец боя.

**Что реально проверено (слои и инструменты):**
* Собственный read-only анализатор DAT2 (`%TEMP%\vfs_audit.py`): построен **эффективный VFS** `Fallout2_Gameplay` по `mods/mods_order.txt` — **51 796 уникальных путей**; для каждого файла восстановлена история перекрытий по слоям (`master.dat` → `mods/*` → `DATA/`), посчитаны SHA-1 и наборы ID `.msg`.
* Сканеры `%TEMP%\scan_msgs.py`, `msg_loss.py`, `scan_txt.py`, `scan_int.py`, `scan_lst.py`, `enc_scan.py`, `verify_sums.py`, `dump_ai.py`.
* Прочитаны исходники: `gl_laststand.ssl`, `gl_pbs_steal.ssl`, `gl_dynamic_theft.ssl`, `gl_wv_core.ssl`, `gl_rpg26.ssl`, `gl_qol_interface.ssl`, `gl_highlighting.ssl`, `launcher_nextgen/main.py` (ключевые функции), `tools/hookscripts.md`, `ddraw.ini`, `ddraw_vanilla.ini`, `ecco_config/*.ini`, `mods/*.ini`, оба `mods_order.txt`, `sfall-log.txt` обоих профилей.
* Запускались read-only аудиторы: `tools/audit_gvar_bounds.py`; проверка `checksums.json` (28 записей, выборочно + все мелкие файлы).
* Не проверялось живой игрой: поведение HOOK_* в рантайме, EMP/JetWithdrawal, реальный урон после хуков, NVAPI-запись драйвера. Всё, что не подтверждено кодом/данными, вынесено в §3.

---

## 2. Подтверждённые дефекты

### CRITICAL

#### C-1. `rpu_russian_uncensored.dat` подменяет боевой `data\ai.txt` EcCo чужим AI-пакетом
**Координаты:** `Fallout2_Gameplay/mods/mods_order.txt` (строки 24–26: `foxx_rebuild_tribute.dat` → `rpu_russian_uncensored.dat` → `ecco_top_compat.dat`); эффективный `data\ai.txt` = слой `rpu_russian_uncensored.dat`, 172 867 Б, SHA-1 `edab728d7f`. Ниже него: `rpu_y_ecco.dat` 173 430 Б `7828dfb554`; `DB_Enchanced_Miria.dat` 173 437 Б; `rpu.dat` 173 417 Б.

**Доказательство (послойный дамп + diff):**
```
## data\ai.txt TOP: rpu_russian_uncensored.dat/
    master.dat 158509 d37056a773
    rpu.dat 173417 cc273ff4da
    DB_Enchanced_Miria.dat 173437 7a132d9e9c
    rpu_y_ecco.dat 173430 7828dfb554
    rpu_russian_uncensored.dat/ 172867 edab728d7f   <-- побеждает
```
Построчное сравнение (файлы выровнены, по 9007 строк в каждом): **198 различающихся строк** в 164 AI-пакетах; **135 строк есть только в верхней версии** (целиком новый блок с `body_type=Miria`, `general_type=Miria`, `attack_start=42940` и т.д.), **1 строка есть только в EcCo**. Распределение `hurt_too_much` (по 164 пакетам):
| файл | `crippled, blind` | `blind` | пусто |
|---|---|---|---|
| EcCo (`rpu_y_ecco.dat`) | **127** | 13 | 20 |
| `rpu_russian_uncensored.dat` | **77** | 49 | 35 |
То есть у **50 пакетов** удалён `crippled`, ещё 15 из них потеряли условие полностью. Остальные ~97 различающихся строк — правки `attack_*`, `hit_*`, `called_freq`, `chance` и новый блок Miria.

**Сценарий у игрока:** рандомная встреча → очередью ломаем ногу рейдеру. В EcCo он получает `hurt_too_much=crippled` и переходит к отступлению/лечению; в сборке у 50 пакетов условие `crippled` отсутствует, поэтому калека продолжает бой как здоровый. Ломается и тактика «подстрелить ноги и добить», и поведение напарников/врагов, завязанное на `hurt_too_much`; заодно в игру попадает AI-пакет из стороннего мода Miria.

**Рекомендуемый фикс (минимальный):** убрать `data\ai.txt`, `data\party.txt`, `data\aibdymsg.txt`, `data\aigenmsg.txt` из `rpu_russian_uncensored.dat` (трансляционный `.dat` должен содержать только `text\*`), либо пересобрать его `data\ai.txt` из слоя `rpu_y_ecco.dat`. Проверка после фикса: `sha1` эффективного `ai.txt` == `7828dfb554…`, diff = 0.

---

#### C-2. `Fallout2_HD` не изолирован: WV-мод, авторские скрипты и активный QoL-хук Spacebar
**Координаты:**
* `Fallout2_HD/mods/wasteland_voices.dat` — **134 472 Б**, существует физически; `Fallout2_Ultimate/checksums.json` содержит запись `"Fallout2_HD/mods/wasteland_voices.dat": {"size": 134472}` — то есть манифест **требует** наличия игрового мода в «чистом» профиле.
* `Fallout2_HD/mods/mods_order.txt`: активны `rpu_russian_uncensored.dat` и `KeysHelp.dat` (строки после `foxx_rebuild_tribute.dat`), закомментированы только `wasteland_voices.dat`/`dynamic_theft.dat`.
* `Fallout2_HD/mods/rpu_russian_uncensored.dat/scripts/`: `gl_qol_interface.int`, `gl_highlighting.int`, `gl_laststand.int`, `gl_glasses.int`, `gl_temple_hints.int`, `gl_k_walking_speed.int`, `kcyellow.int`, `kcdunton.int`, `dcsmitty.int`, `dcjoey.int`, `eckaga1..4.int` и др. (21 файл в каталоге).

**Доказательство:** `gl_qol_interface.ssl` не имеет мастер-переключателя и регистрирует хуки безусловно:
```
75: register_hook_proc(HOOK_MOUSECLICK, mouseclick_handler);
76: register_hook_proc(HOOK_KEYPRESS, keypress_handler);
210: if (scancode == 57) then begin          // Space
220:    tap_key(30);                          // -> 'A' = вход в боевой режим
```
То есть в HD (даже при `dynamic_theft=0`, `wasteland_voices=0`) **пробел в мирное время включает пошаговый бой**, а клик мимо окна закрывает инвентарь/лут. Это геймплейное изменение канона 1998, а не «QoL-косметика».

**Сценарий:** запуск HD через `Play_Dustlight.bat` (минуя лаунчер) → в Арройо нажать Space → включается боевой режим; в диалоге/инвентаре CapsLock подсвечивает предметы. Игрок получает модифицированную игру в профиле, который заявлен как эталон.

**Рекомендуемый фикс:** собрать отдельный HD-only `rpu_russian_uncensored.dat` без `scripts\gl_*` и без авторских городских `.int` (оставить только `text\*` + `gl_glasses` при необходимости); удалить `wasteland_voices.dat`/`KeysHelp.dat` из HD или оставить только `KeysHelp` с честным `Enabled`; пересобрать `checksums.json` без HD-записи WV; в `mods_order.txt` HD не подключать `rpu_russian_uncensored.dat`, если он содержит скрипты.

---

#### C-3. Сбежавшие враги остаются невидимыми после Load Game (неубиваемые противники / зависший бой)
**Координаты:** `tools/gl_laststand.ssl`:
```
100:      escaped_list := 0;                                  // start (game_loaded)
277:   set_obj_visibility(cr, 1);                             // trigger_map_escape
290:   if (event_type == -2 and is_load == 0 and (get_game_mode bwand LOADGAME) == 0) then begin
292:      if (who != 0 and obj_type(who) == OBJ_TYPE_CRITTER) then set_obj_visibility(who, 0);
296:      escaped_list := 0;
```
**Механизм:** при escape в случайной встрече криттер скрывается (`set_obj_visibility(cr,1)`), попадает в `escaped_list` и каждый свой ход получает `set_sfall_return(1)` (skip turn, строка 336). Видимость возвращается **только** в ветке штатного конца боя `event_type == -2 && is_load == 0`. При `QuickLoad`/загрузке сейва, сделанного в бою, `start` обнуляет `escaped_list`, а объект остаётся с флагом скрытия в сейве: список потерян, `set_obj_visibility(...,0)` больше никогда не вызовется.

**Сценарий:** рандомная встреча → ранить врага у края карты (дистанция ≥14, край ≤16) → он «сбегает» и исчезает → F5, затем F9 в бою → невидимый враг снова в бою, стреляет, но не выбирается целью и не отображается; бой не завершается штатно, помогают только выход с карты/загрузка более раннего сейва.

**Рекомендуемый фикс:** хранить ID сбежавших в `save_array`/sFall-global и в `start` при `game_loaded` проходить по `LIST_CRITTERS`, возвращая видимость всем, у кого стоит флаг скрытия и кто hostile; либо не использовать `set_obj_visibility`, а сразу `destroy_object`/перемещение за край с начислением XP (потеря лута — осознанная плата).

---

### HIGH

#### H-1. Wasteland Voices гасит `talk_proc`: у части NPC с диалогом не открывается разговор (M-2 не закрыт)
**Координаты:** `standalone_mods/wasteland_voices/scripts/gl_wv_core.ssl`:
```
319: if (proc_id != 11 or is_end != 0) then return;      // 11 = talk_p_proc
330: float_msg(self, mstr_custom(line_id), FLOAT_MSG_NORMAL);
331: set_sfall_return(-1);
```
`tools/hookscripts.md:816`: `ret0 - Pass -1 to cancel the execution of the handler`. То есть после показа случайной реплики **стандартный обработчик разговора отменяется**.

**Доказательство охвата:** `is_generic_citizen()` (строки 116–143) считает «горожанином» `AI_PEASANT`, `AI_WIMPY_PEASANT`, `AI_TOUGH_CITIZEN`, `AI_SLAVE`, `AI_ADDICT`, `AI_REDDING_MINER` и т.д.; исключены только 20 конкретных PID (Сьюлик, Вик, Мирия, Маркус, Китсуне…). Любой сюжетный/побочный NPC с AI-пакетом из списка, но не входящий в чёрный список PID, теряет диалог.

**Сценарий:** клик «Поговорить» по NPC с AI_PEASANT (например, житель с квестом в Модоке/Кламате) → вместо окна диалога всплывает «случайная» фраза из `custom.msg`, окно не открывается; квест недоступен, пока NPC не сменит AI-пакет.

**Рекомендуемый фикс:** не отменять `talk_proc`; либо возвращать `-1` только если у NPC реально нет диалога (`has_trait(TRAIT_OBJECT, self, OBJECT_SCRIPT)` без `talk_p_proc` не проверить — практически: сверять PID с белым списком «болтунов»), либо показывать реплику через `HOOK_DESCRIPTIONOBJ`/`critter_p_proc`, а не через `talk_proc`. Минимум — убрать строку 331.

---

#### H-2. `gl_pbs_steal`: ветка «кража у бодрствующего» недостижима — FIX-96 отменён FIX-101, а конфиг и сообщения остались
**Координаты:** `tools/gl_pbs_steal.ssl`:
```
258:   if (not is_target_prone(target)) then return;        // только лежачие/нокаутированные
348:   isStandingWeapon := (... and obj_item_subtype(item) == item_type_weapon and not(isProne));
350:   if (isStandingWeapon) then begin
351:      if (rawSize > ini_equip_max_size_awake) then begin
...
561:   load_num_from_ini(equip_max_size_awake, 5, 0, 20);
562:   load_num_from_ini(equip_min_skill_base, 30, 0, 300);
563:   load_num_from_ini(equip_min_skill_per_size, 15, 0, 100);
```
`isStandingWeapon` требует `экипировано И не лежит`, но хук `useskillon_hook` до этого уже отсекает всех, кто не лежит (строка 258). Ветка 350–366 и ключи `equip_*` (а также сообщения `rpg26.msg {104}/{105}`) **мертвы**.

**Сценарий:** игрок читает в `perk.msg {1138}`/`misc.ini`, что тяжёлое оружие можно вытащить только у нокаутированного, а порог навыка зависит от размера; фактически любой лежащий NPC отдаёт Бозар без проверки размера/навыка (только общий бросок кражи), а бодрствующий — не отдаёт вообще.

**Рекомендуемый фикс:** либо удалить мёртвые ключи и привести текст перка/сообщения к реальному поведению, либо снять ранний `return` и разрешить `isStandingWeapon` (тогда заработают пороги 30+15×size и штрафы −35/−15).

---

#### H-3. `dynamic_theft`: любая кража при свидетеле блокируется на 100 % уже на фазе 1 (M-5 не закрыт)
**Координаты:** `standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl`:
```
719:   if (phase == 3) then begin
720:      set_sfall_return(0);        // force fail
722:      set_sfall_return(2);        // force fail WITHOUT closing window
```
`steal_proc_handler` при `phase == 1|2` возвращает `ret0 = 2` (`hookscripts.md:483`). Фаза 1 возникает при **первом же** подозрении (любой свидетель в радиусе 10 с LOS/сектором), независимо от навыка и броска.

**Сценарий:** кража у торговца в Дыре/Рино, где в радиусе 10 гексов есть хоть один прохожий, невозможна с первого раза: окно кражи не закрывается, но предмет не берётся, пока свидетеля не уведут/не убить. Это не «реализм», а полный запрет механики в городах; FIX-96 (кража оружия/патронов) в людных местах не работает.

**Рекомендуемый фикс:** на фазе 1 не форсить провал, а давать штраф к шансу (например, `ret0 = -1` + `set_sfall_arg`/собственный бросок), оставив `2` только для фазы 2–3; либо сузить `cfg_scan_radius` до 4–5 и учитывать только свидетелей в конусе взгляда.

---

#### H-4. Лаунчер на каждом старте перезаписывает `ddraw.ini`/`f2_res.ini`/`fallout2.cfg` **обоих** профилей, включая HD
**Координаты:** `launcher_nextgen/main.py`:
```
38-56:  __init__ -> enforce_hardware_thermal_guards(self.gameplay_dir); ... (self.hd_dir)
342-412: enforce_hardware_thermal_guards -> _normalize_ddraw_sections + _safe_write_ini_key({
         LimitFPS:0, SingleCore:0, ProcessorIdle:0|1, OverrideArtCacheSize:1,
         AnimationsAtOnceLimit:120, TimeLimit:-3, AllowUnsafeScripting:2, ...})
935:    target_dirs = [self.gameplay_dir]
936-937: if exists(hd_dir): target_dirs.append(hd_dir)
```
**Доказательство:** в `save_config` те же ключи пишутся в цикле `for target_dir in target_dirs` (в т.ч. `AllowUnsafeScripting=2`, строка 969), а `enforce_hardware_thermal_guards` вызывается ещё и из `__init__`, то есть **при любом открытии лаунчера**, без нажатия «Сохранить».

**Сценарий:** пользователь вручную ставит в HD `ProcessorIdle=1`, `LimitFPS=1`, `AllowUnsafeScripting=0` (канон/безопасность) → открывает лаунчер → настройки молча перезаписываются на `0/0/2`; под `dustlight.exe`/`fallout2-ce.exe` `AllowUnsafeScripting=2` снимает проверку адресов памяти, что превращает любую ошибку скрипта с `write_*` в краш вместо мягкого отказа.

**Рекомендуемый фикс:** применять «термозащиту» только к профилю, который реально запускается (`launch_profile`), а не в `__init__` для обоих; для HD не писать `AllowUnsafeScripting`, `TimeLimit`, `ExpandInventory`, `ProcessorIdle` (или вынести отдельный набор «canon-safe» значений); записывать ключи только при реальном изменении (сейчас `_safe_write_ini_key` всегда делает `.bak` и перезапись).

---

#### H-5. `gl_rpg26.combatdamage_handler` возвращает урон, прочитанный **до** EcCo: риск отката DT/DR (M-6 не закрыт)
**Координаты:** `tools/gl_rpg26.ssl`, `combatdamage_handler`:
```
155: dmg_target := get_sfall_arg;      // 3-й аргумент ДО обработки EcCo
180: set_sfall_return(dmg_target);
181: set_sfall_return(dmg_attacker);
182: set_sfall_return(new_flags);
184: set_sfall_return(knockback);
187: register_hook_proc_spec(HOOK_COMBATDAMAGE, combatdamage_handler);   // _spec = последний
```
**Механизм:** `_spec`-процедуры исполняются последними (`hookscripts.md:56–66`). EcCo `gl_pbs_damage_mod` считает `DT_eff/DR` и меняет урон; если он передаёт результат только через `set_sfall_return`, а не дублирует в `set_sfall_arg`, то `gl_rpg26` при срабатывании сопротивления (EN ≥ 6 → 6…30 %) отдаёт **исходный** `dmg_target` и обнуляет бронепробитие/модификаторы.

**Сценарий:** игрок с EN 6+ получает очередь в силовой броне; срабатывает «Выносливость помогла вам устоять» — урон внезапно считается по «голым» DT/DR, а не по EcCo-формуле; на разных типах патронов эффект скачет.

**Рекомендуемый фикс:** не возвращать `dmg_target/dmg_attacker`, если они не менялись: заменить на `set_sfall_arg(4, new_flags)` (это уже есть) и убрать `set_sfall_return(0..4)`; либо читать урон из `get_sfall_arg` **после** `set_sfall_arg` предыдущего хука и возвращать только `new_flags`. Живая проверка обязательна (DebugMode + лог хуков).

---

#### H-6. `checksums.json` не покрывает то, что лаунчер меняет, и «легализует» запрещённый HD-мод
**Координаты:** `Fallout2_Ultimate/checksums.json` (идентичен `launcher_nextgen/checksums.json` и копии в репо; MD5 всех трёх `f4ece90c…`), 28 записей, из них 10 — HD. В манифесте **нет**: `ddraw.ini`, `f2_res.ini`, `fallout2.cfg`, `mods/mods_order.txt`, `ecco_config/*.ini`, `sfall/*.ini`, `gl_pbs_steal.int`, `gl_rpg26.int`, `gl_wv_core.int`, `dynamic_theft.dat`, `ecco_top_compat.dat` (последний есть, но только Gameplay).

**Доказательство:** выборочная проверка всех мелких записей — совпадения (28/28 доступных), но в манифесте **есть** `"Fallout2_HD/mods/wasteland_voices.dat"` (134 472 Б) — файл, которого в каноничном профиле быть не должно.

**Сценарий:** игрок/тестер удаляет WV из HD (правильное действие) → «Проверка целостности» показывает `missing`; при этом полностью сломанный `mods_order.txt` или `barter.ini` проверка покажет «ОК», потому что их нет в манифесте.

**Рекомендуемый фикс:** пересобрать манифест по фактическому релизному составу (минимум: `mods_order.txt`, `ddraw.ini`, `ecco_config/*.ini`, `sfall/*.ini`, все `scripts\gl_*.int`), убрать HD-WV, добавить проверку **дублей** и **порядка** `mods_order.txt`, а не только хэшей.

---

### MEDIUM

#### M-1. `gl_pbs_steal`: восстановление патронов удаляет и заново создаёт **все** стаки патронов цели
**Координаты:** `tools/gl_pbs_steal.ssl:107–157` (`count_ammo_rounds` → `(qty-1)*pack + last_cnt`), `150: remove_all_items_pid(cr, ammo_pid)` → `add_ammo_rounds(...)`.
**Риск:** при нестандартном `last_cnt` (полная коробка/стак) формула может недосчитать или пересчитать раунды; `remove_all_items_pid` уничтожает предметы-контейнеры патронов и создаёт новые (`create_object_sid`), что меняет `OBJ_DATA_ID`, ломает «заряженность» коробок и может дать дубль при повторном входе в окно кражи.
**Сценарий:** у охраны 3 стака 10-мм патронов; игрок крадёт 1 патрон, выходит — в инвентаре охраны оказывается другое число патронов, чем было (проверять в игре).
**Фикс:** не удалять все стаки; изымать/добавлять раунды точечно через `set_weapon_ammo_count` у существующих объектов, а `count_ammo_rounds` заменить на `obj_is_carrying_obj_pid(cr,pid)*pack + get_weapon_ammo_count(last)` с проверкой `last_cnt <= pack`.

#### M-2. `gl_laststand`: 50 % XP за «сбежавшего» + всплывающие обратно враги в конце боя
`tools/gl_laststand.ssl:268` (`give_exp_points(xp)`), `277` (`set_obj_visibility(cr,1)`), `290–292` (возврат видимости). Игрок получает опыт за врага, которого не убивал, и лут остаётся на карте; в момент `event_type == -2` все сбежавшие **одновременно** появляются у края карты, если игрок рядом. Для рандомных встреч это фарм опыта, для города отключено (`is_random_encounter_map`). Фикс: не начислять XP либо начислять только при реальном уходе с карты; возвращать видимость только вне кадра игрока.

#### M-3. Лаунчер переносит `ProcessorIdle`/`SingleCore`/`OverrideArtCacheSize` в секцию `[System]`, которой нет в эталонном `ddraw.ini`
`tools/ddraw_vanilla.ini`: `[Main]`, `[Misc]`, `[Scripts]`, `[Debugging]`; `OverrideArtCacheSize=1` (стр. 12), `ProcessorIdle=1` (стр. 16) — в `[Misc]`. `_normalize_ddraw_sections` (main.py:184–242) удаляет эти ключи вне `[System]` и вставляет их в `[System]` (текущий `ddraw.ini:524–527`). Если sfall 5.1.5.1 не читает `[System]`, `ProcessorIdle=0` из FIX-102 — плацебо. Косвенный признак обратного: `sfall-log.txt` печатает `Applying override art cache size patch`. **Требует живой проверки:** сравнить загрузку CPU при `ProcessorIdle` в `[Misc]` и `[System]`.

#### M-4. `_normalize_ddraw_sections` молча удаляет ключи `GraphicsMode`/`GPUSync` и любые `SingleCore/ProcessorIdle/OverrideArtCacheSize` вне `[System]`
main.py:207–215. Пользовательские/модовые значения теряются без предупреждения, а `_safe_write_ini_key` затем дописывает дефолты. Фикс: не удалять, а комментировать с пометкой или мигрировать значение в `[System]`.

#### M-5. `gl_qol_interface` в HD без мастер-переключателя (следствие C-2)
В `.ssl` нет ключа `Enabled`; `start` регистрирует хуки всегда (75–76). Даже `mods/gl_qol_interface.ini` c `SpacebarEntersCombat=1` в HD означает, что «каноничный» профиль меняет управление. Фикс: добавить `Enabled` (0 по умолчанию для HD) и проверять его перед регистрацией.

#### M-6. `tools/audit_gvar_bounds.py` непригоден как релизный гейт: 15 547 ложных срабатываний
Запуск: `Total GVARs in vault13.gam: 791 (valid range: 0..790)`, затем `Potential OOB GVAR accesses: 15547` с «индексами» 3150, 23520, 9162… — это не GVAR, а байты операндов/скриптовые константы (сканер не разбирает кодировку опкодов `0x80C5/0x80C6`). Вывод: сам лимит GVAR соблюдён (791 запись, 0..790), но инструмент нельзя использовать для приёмки — он «шумит» на каждом втором скрипте.

---

### LOW

* **L-1.** `ecco_top_compat.dat` содержит `data\quests.txt`, побайтово идентичный `rpu_y_ecco.dat` (SHA-1 `71a06d7051`, 10 459 Б). Безвредно сегодня, но при следующем апдейте EcCo появится «замороженная» копия и рассинхрон квестовых описаний. Убрать дубль из оверлея.
* **L-2.** `mods/gl_laststand.ini` (HD): комментарий «SurrenderBaseChance … default: 30%», код `cfg_surrender_chance := 25` (`gl_laststand.ssl:64`), в Gameplay-ини `25`. Привести комментарий к 25.
* **L-3.** `mods/gl_qol_interface.ini` (HD): комментарий «Auto-close … 'D' (Take All)», скрипт использует scancode 30 = `A` (`gl_qol_interface.ssl:190`), а `D` — это `DropAllButtonKey` из InvenFilter. Игрок нажимает не ту клавишу.
* **L-4.** `gl_laststand.ssl:243–249` — процедура `drop_held_weapon` не вызывается ни из одной ветки (мёртвый код); в `trigger_surrender` логика продублирована вручную.
* **L-5.** `mods_order.txt` в **корне** `Fallout2_Gameplay` (514 Б, старая HD-раскладка без EcCo/WV/dynamic_theft) не читается движком (`ddraw.ini:43` — путь `<GameRoot>\mods\mods_order.txt`), но вводит в заблуждение тестировщиков и инструменты, которые ищут файл «рядом с exe». Удалить или пометить.

---

## 3. Проверено — чисто / отклонённые гипотезы

1. **`Message string #107/108/109 not found` — в текущем логе отсутствует.** `Fallout2_Gameplay/sfall-log.txt` (03.12 01:01) и `Fallout2_HD/sfall-log.txt` (01.12 02:49) не содержат ни одной строки `Message string`. Лог прошлой сессии перезаписан, поэтому атрибуция по нему невозможна; это не «закрытый баг», а **непроверяемый по логу** дефект. Статически проверено: единственные вызовы `mstr(107..109)` в исходниках — `tools/kaga/eckaga4.ssl:121,235` (`mstr(109)`) и `gen_eckaga1.ssl:427` (`mstr(108)`); в активном VFS `eckaga4.msg`/`eckaga1.msg` (слой `rpu_russian_uncensored.dat`) содержат 100–110, включая 107–109. `dcjoey.ssl:211` использует `display_mstr(100 + herebefore)`, где `herebefore` — булев флаг (0/1), а не 7–9. `rpg26.msg` содержит только 100–105, но ни один скрипт не запрашивает из него 106+. Вывод: ошибки не воспроизводятся; для поимки нужен `DebugMode=1` и чистый запуск.
2. **Кодировки текста.** Полный скан эффективного VFS (`text\russian\**`, `text\english\**`, `.msg`+`.txt`): **0** файлов с UTF-8 BOM, **0** русских файлов, декодирующихся как UTF-8 (то есть все строго CP1251), **0** невалидных CP1251, **0** английских файлов с не-ASCII байтами. Инвариант PRODUCT.md §3 по тексту выполнен; кракозябры в консоли — артефакт вывода, байты `perk.msg {1138}` = `C2 FB 20 E7 ED E0…` (валидный CP1251).
3. **`custom.msg` от Wasteland Voices не потерял ванильные ID.** `master.dat`/`rpu.dat` — 41 запись (0..604), `wasteland_voices.dat` — 733 записи (0..5984); список отсутствующих в диапазоне 0–104 **идентичен** ванильному (WV только добавил 5000+). Потери диалоговых ID нет.
4. **`door.msg`.** Верхний русский слой (`rpu_russian_uncensored.dat`) — 100..621, включая 107–109; английский — 100..621. Ошибки дверей не подтверждаются.
5. **Нет жёстких адресов памяти в авторских `.ssl`.** `grep` по `tools/` и `standalone_mods/` для `write_byte|write_int|write_short|read_byte|read_int|call_offset` — **0** совпадений. Риск краша под `dustlight.exe` из-за `0x400000+` в нашем коде отсутствует (сторонние `fo2tweaks .int` не проверялись — их исходников в репо нет).
6. **Порядок загрузки VFS корректен.** `ddraw.ini:43` читает `<GameRoot>\mods\mods_order.txt`; `rpu_y_ecco.dat` стоит **до** `rpu_russian.dat`/`ecco_top_compat.dat`, наши `gl_pbs_steal.int` (17 800 Б) и `gl_rpg26.int` (6 604 Б) действительно перекрывают апстрим (`rpu_y_ecco` 7 770 Б / отсутствует), `gl_laststand.int` 11 992 Б и `gl_qol_interface.int` 4 218 Б — верхние. «Старый байткод» наши фиксы не перекрывает (проверено хэшами по слоям).
7. **Сдача/побег боссов.** `is_fanatic_or_boss` + `is_random_encounter_map` (`gl_laststand.ssl:180–215`) исключают города, Кагу (`AI_KAGA`, PID 489–493), Enclave-патрули, `AI_END_BOSS`, `AI_NAV_GUARD`; Фрэнк Хорриган/Мецгер/Сальваторе/Мордино/Бишоп в городах недостижимы для surrender/escape. Гипотеза «боссы сдаются» отклонена.
8. **`gl_highlighting` Shift после FIX-102.** Сброс `shift_hold_active` вынесен **до** проверки модальных режимов (`KeyPressHandler`, строки 292–302) — залипание при открытии инвентаря с зажатым Shift закрыто; `InventoryMoveHandler` читает `arg0=slot, arg1=item` в соответствии с `hookscripts.md:530–540` (slot 7 = picking up) — корректно.
9. **`gl_qol_interface` сброс `loot_had_items_*`.** В `start` (строки 70–73) оба флага обнуляются — L-7 первого отчёта закрыт.
10. **GVAR-лимит.** `vault13.gam` — 791 запись (0..790); наших OOB-обращений нет (см. M-6 — инструмент шумит).
11. **`scripts.lst`.** 1558 строк, 1544 уникальных; 53 «отсутствующих» `.int` — это ванильные заглушки (`reserved.int` ×15, `Generic.int`, `Containr.int`, `Test*.int`), движок их не грузит. Наши глобальные скрипты (`gl_laststand`, `gl_pbs_steal`, `gl_rpg26`, `gl_qol_interface`, `gl_highlighting`, `gl_wv_core`, `gl_dynamic_theft`, `gl_keyshelp`) в `scripts.lst` **не значатся**. Механизм их запуска (sfall global scripts) статически по VFS не подтверждается: в `ddraw.ini` секция `[Scripts]` содержит только `IniConfigFolder=mods`, явного списка глобальных скриптов нет. Это хрупкая зависимость: при смене сборки/загрузчика `.int` могут перестать стартовать без единой ошибки в логе. Рекомендация — вести явный список глобальных скриптов и проверять его на старте.
12. **`glasses`/`temple_hints`/`kcyellow`.** Верхние копии в `rpu_russian_uncensored.dat`; конфликтов `.msg`/`.int` с `foxx_rebuild_tribute.dat` не найдено (foxx — нижний слой).

---

## 4. План закрытия до релиза (Prioritized Fix Order)

1. **C-1 (ai.txt).** Убрать `data\ai.txt` (и `party.txt`/`aibdymsg.txt`/`aigenmsg.txt`) из `rpu_russian_uncensored.dat`; проверить `sha1` эффективного `ai.txt` = `7828dfb554…`. Это 30 минут работы и снимает главный геймплейный регресс.
2. **C-2 + H-4 + M-5 (HD).** Собрать HD-only текст-оверлей без `scripts\gl_*`; убрать `wasteland_voices.dat`/`KeysHelp.dat` из HD; запретить лаунчеру писать `AllowUnsafeScripting`/`TimeLimit`/`ProcessorIdle` в HD; пересобрать `checksums.json`. После — прогнать `Play_Dustlight.bat` и `fallout2.exe` HD на чистом сейве.
3. **C-3 (laststand reload).** Хранить сбежавших в `save_array` и восстанавливать видимость в `start` при `game_loaded`; проверить сценарий F5/F9 в бою.
4. **H-1 (WV talk_proc).** Убрать `set_sfall_return(-1)` (строка 331) либо ограничить белым списком PID; проверить диалоги 10 горожан в Кламате/Модоке.
5. **H-2/H-3 (кража).** Либо вернуть `isStandingWeapon`, либо вычистить мёртвые ключи/сообщения; на фазе 1 `dynamic_theft` заменить форс-провал на штраф. Проверить кражу у торговца в Дыре при 3+ свидетелях.
6. **H-5/M-1 (урон/патроны).** Убрать возвраты `dmg_target` из `gl_rpg26`, оставить только `new_flags`; переписать `count_ammo_rounds` без `remove_all_items_pid`. Живой тест: очередь по игроку в силовой броне и кража патронов у охраны.
7. **H-6/M-6 (инструменты).** Пересобрать манифест; починить или убрать `audit_gvar_bounds.py` из релизного чек-листа. Остальное (L-1…L-5) — косметика, можно после релиза.

**Ограничения аудита:** игра не запускалась; выводы по HOOK_* и NVAPI — статические. Пункты, требующие живой проверки, помечены явно (M-1, M-3, H-5). Ни один файл сборки, конфиг или скрипт не изменён; временные скрипты лежали в `%TEMP%` и удалены.
