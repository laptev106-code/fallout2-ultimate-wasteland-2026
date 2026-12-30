# INDEPENDENT_AUDIT_OPUS_TECH — Fallout 2: Ultimate Wasteland Edition (2026)

**Дата:** 3 декабря 2026
**Профиль:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` (EcCo + 248 talking heads + авторские модули)
**Движок:** sFall **5.1.5.1** (`ddraw.dll`, 1 832 960 B, 19.03.2026; версия подтверждена строкой `5.1.5.1` в бинаре), DX9, `Mode=6`, кадр 1280×720 → вывод 2560×1440.
**Режим работы:** READ-ONLY. Ни один файл сборки не изменён. Временные парсеры лежали в `%TEMP%\f2audit\` и после работы удалены.
**Оговорка о подвижности конфигов:** во время аудита (23:34–00:10) лаунчер перезаписал `ddraw.ini` и `f2_res.ini` (`Mode 4→6`, `TextureFilter 2→0`, `IFACE_BAR_WIDTH 800→640`, `IFACE_BAR_SIDE_ART 3→6`, `SCALE_BUTTONS_AND_TEXT_MENU 0→1`, `gl_map_blur_fx.ini Enable 0→1`). Все выводы по INI даны по финальному снапшоту; выводы по коду, DAT и `.int` от этого не зависят.

---

## 1. Исполнительное резюме

**Готовность к сборке инсталлятора: «условно да», после закрытия 2 HIGH и 2 MEDIUM.**

Что реально проверено (не по документации, а по байтам на диске):

| Объект | Объём проверки |
|---|---|
| Слои VFS | 29 записей `mods\mods_order.txt`, из них **4 — каталоги, а не файлы** |
| Скрипты в VFS | 1 595 `.int`, из них **97 `gl_*.int`** |
| Коллизии `data/`, `proto/`, `text/` | 982 перекрытия; `data\ai.txt` — 4 владельца, победитель `ecco_top_compat.dat` (FIX-104 подтверждён) |
| Тексты | 833 `.msg`; `custom.msg`, `intface.msg`, `scrip.msg`, `ScrnSet.msg`, `rpg26.msg` разобраны по ID |
| Байткод vs исходники | `gl_wv_core`, `gl_wv_extended`, `gl_dynamic_theft` — **побайтовое совпадение** MD5 с `standalone_mods\*\scripts\*.int` |
| Лог | `sfall-log.txt`, 2 848 строк, все `Error/ERROR/WARN` разобраны |
| Лаунчер | `launcher_nextgen\main.py` (2 096 строк), `launcher_config.json`, guards-логика |
| Референсы | sfall-team: `global-scripts`, `hook-types`, `hook-functions`, `artifacts/ddraw.ini`; локальные `tools\hookscripts.md`, `tools\headers\*` |

**Ключевой вывод.** Сами скрипты написаны аккуратно: аргументы хуков соответствуют контракту 5.1.5.1, `HOOK_STEAL ret0=2` — документированное «force fail без закрытия окна», `active_hand` в `gl_molotov` разыменован верно, `talk_proc = 11`. Основные проблемы — **не в логике, а в слоях поставки**: один и тот же каталог `rpu_russian_uncensored.dat` одновременно является переводческим оверлеем, сборочной площадкой для 8 глобальных скриптов и хранилищем 26 NPC-скриптов, и из-за позиции в `mods_order.txt` он затирает 12 файлов совместимого пака.

---

## 2. Подтверждённые дефекты, регрессы и нестыковки

### HIGH-01. Каталог `rpu_russian_uncensored.dat` затеняет 12 NPC-скриптов пака `talking_heads_that_rpu_map_update_patch.dat`

**Координаты.** `mods\mods_order.txt`, позиции: `talking_heads_that_rpu_map_update_patch.dat` — 18-я строка, `rpu_russian_uncensored.dat` — 21-я, `ecco_top_compat.dat` — 22-я.
Каталог `mods\rpu_russian_uncensored.dat\scripts\` содержит **34** скомпилированных `.int` (939 файлов, 15 МБ всего каталога).

**Доказательство.**
Пересечение «каталог ∩ пак» с проверкой, восстанавливает ли файл верхний слой `ecco_top_compat.dat`:

```
dclara.int, kcardin.int, kcdunton.int, kctorr.int, mccornel.int, mcfarrel.int,
mcmiria.int, nctray.int, qcgranit.int, scelise.int, tribec4.int, tribec7.int
```

12 из 12 **не восстанавливаются** верхним слоем — побеждает каталог. Два файла объективно старее пака по размеру:

| Файл | каталог | пак | вывод |
|---|---|---|---|
| `kcdunton.int` | 39 972 B | 40 322 B | каталог меньше на 350 B |
| `tribec7.int` | 12 668 B | 12 828 B | каталог меньше на 160 B |

Прямой симптом в логе (`sfall-log.txt:234-237`, `1006-1009`, `1116-1119`):

```
ERROR: Attempt to set_obj_visibility in load/save-game: scripts\dcg2grd.int
ERROR: Attempt to set_obj_visibility in load/save-game: scripts\dclara.int
```

`dclara.int` — ровно один из 12 затенённых файлов.

**Сценарий у игрока.** NPC, чьи скрипты затенены (`Clara` в Дэне, `Kardinin`, `Dunton`, `Torry`, `Cornelius`, `Farrel`, `Miria`, `Tray`, `Granit`, `Elise`, `tribec4/7`), работают на версии скрипта, собранной до map-update-патча. Для `dclara` это подтверждено логом: движок отказывается выполнять `set_obj_visibility` в контексте загрузки, из-за чего объект может остаться в состоянии, отличном от сохранённого.

**Минимальный фикс (не выполнен).** Не менять порядок «на глаз», а разделить слой:
1. Вынести 8 глобальных `gl_*.int` из `rpu_russian_uncensored.dat\scripts\` в отдельный `mods\wasteland_gl_scripts\` и поставить его **после** `ecco_top_compat.dat`.
2. Из `rpu_russian_uncensored.dat\scripts\` удалить 12 перечисленных `.int` (или весь каталог `scripts`, если переводческие правки уже в `.msg`).
3. Пересобрать `mods_order.txt`; контроль — повторный прогон пересечения «каталог ∩ пак» должен дать 0.

---

### HIGH-02. `gl_laststand.ssl`: возврат видимости сбежавших врагов выполняется в запрещённом контексте Load Game; сохранённый массив не очищается при штатном конце боя

**Координаты.** `tools\gl_laststand.ssl` (== `mods\rpu_russian_uncensored.dat\scripts\gl_laststand.int`, MD5 `b06b6b34dc9a9d9e824e4b26daa96c0e`):
- строки 293–305 — обработка `event_type < 0`;
- строка 296–300 — `if (event_type == -2) ... set_obj_visibility(who, 0); unsave_array(...)`;
- строка 375 — `save_array(SAVED_ESCAPED_LIST, escaped_list)`;
- строка 99–103 — `map_exit_p_proc`.

**Доказательство.**
1. Ветка `event_type == -2` — это `COMBAT_END_DUE_TO_LOAD`, т.е. выполнение **внутри** загрузки сейва. Движок это запрещает: та же ошибка видна в логе для `dcg2grd.int` / `dclara.int` (см. HIGH-01). Значит `set_obj_visibility` здесь либо не выполнится, либо выполнится частично — ровно тот сценарий, который FIX-104 пытался закрыть.
2. При штатном конце боя (`event_type == -1`) массив освобождается (`free_array`, строка 302), но **`unsave_array` не вызывается**. `save_array` регистрирует массив в хранилище сейва; после `free_array` запись остаётся. При следующей загрузке `start` делает `escaped_list := load_array("ls_esc")` и получает массив с указателями на уже удалённых криттеров.

**Сценарий у игрока.** Враг сбежал за край карты (получил XP и был скрыт), бой закончился, игрок сохранился и загрузился — «сбежавший» либо остаётся невидимым, либо массив тянет мёртвые ссылки до конца игры (раздувание сейва, лишние проверки в каждом ходу). Ошибка `Attempt to set_obj_visibility in load/save-game: scripts\gl_laststand.int` появится в логе при непустом списке.

**Минимальный фикс.**
- Убрать `set_obj_visibility(..., 0)` из ветки `event_type == -2`. Вместо этого в `start` (после `load_array`) и в `map_enter_p_proc` выполнять отложенное восстановление: собрать массив ID и снять видимость на первом кадре карты.
- Добавить `unsave_array(escaped_list)` **до** `free_array` в ветке `event_type < 0` для любого отрицательного типа (не только `-2`).

---

### MEDIUM-01. `wasteland_voices`: 13 ID реплик отсутствуют в `custom.msg`

**Координаты.** `mods\wasteland_voices.dat` → `text\russian\game\custom.msg` (70 808 B) и `text\english\game\custom.msg` (74 243 B). Скрипты: `gl_wv_core.ssl:277-299`, `gl_wv_extended.ssl:166-228`.

**Доказательство.** Разобраны все 694 ID, которые скрипты могут запросить (`random(a,b)` по диапазонам). Отсутствуют **13**:

```
5739, 5749, 5756, 5757, 5758, 5759, 5764, 5765, 5766, 5767, 5768, 5769, 5774
```

Все — внутри «extended» диапазонов (Abbey/племя/EPA/Vault Village/Slaver Camp). Дубликатов ID нет, пустых строк нет, базовые 0–604 сохранены полностью (проверено против `master.dat` и `rpu.dat`).

**Сценарий.** При выпадении одного из этих чисел `mstr_custom(id)` не находит строку → `float_msg` не показывает ничего (в лучшем случае — ошибка в лог). Это ~1,9 % от всех возможных реплик, но в extended-локациях — до 15 % от диапазона `5730–5778`.

**Минимальный фикс.** Добавить 13 строк в оба `custom.msg` внутри `wasteland_voices.dat` (ID уже зарезервированы диапазонами) либо сузить `random()` до существующих поддиапазонов.

---

### MEDIUM-02. `wasteland_voices`: настройки `MinCooldownSeconds` и `RNGChance` читаются, но нигде не используются

**Координаты.** `gl_wv_core.ssl:29-30, 88, 91`; `gl_wv_extended.ssl:28-29, 81, 84`. Использование — только присваивание; в логике стоят константы: `gl_wv_core.ssl:405` `if (game_time - last_shout_time < 40) then return;`, `:425` `random(1, 100) <= 45`.

**Следствие.** `mods\wasteland_voices.ini`:

```ini
MinCooldownSeconds=90
RNGChance=20
```

не влияют ни на что: реальный кулдаун — 40 тиков (≈ 4 с при 10 fps-логике), а «шанс» зашит как 45 % для крит-возгласов. Пользователь меняет INI, эффекта нет — классическая «мёртвая настройка».

**Минимальный фикс.** Заменить `40` на `cfg_cooldown * 10` и `45`/`20` на `cfg_rng_chance` (или удалить ключи из INI и из `load_config`, чтобы не обманывать).

---

### MEDIUM-03. `wasteland_voices`: цепочка `else if` в `get_player_react_line` блокирует реакции на PA/тяжёлое оружие/спутников

**Координаты.** `gl_wv_core.ssl:150-171`, `gl_wv_extended.ssl:143-164`.

```
if (cfg_react_iq and dude_is_stupid) then begin
   if (roll <= 40) then return ...;
end else if (cfg_react_pa and dude_wearing_power_armor) then ...
```

Если герой глупый (`IN < 4`) и `roll > 40`, ветка `else if` не выполняется — реакции на силовую броню, тяжёлое оружие и спутников недостижимы для такого персонажа. Это не краш, но заявленная «реактивность» работает неполно.

**Минимальный фикс.** Разбить на независимые `if` с ранним `return` (или вычислять приоритет явно).

---

### MEDIUM-04. Переключатель «Map Blur FX» в лаунчере — no-op

**Координаты.** `launcher_nextgen\main.py:977, 1156` (пишет только `Enable` в `mods\gl_map_blur_fx.ini`); `mods\mods_order.txt` — строка `; DB_MapBlurFX.dat` **закомментирована**.
Текущее состояние INI: `mods\gl_map_blur_fx.ini` → `Enable=1`, `Pause=1`, `CharacterScreen=1`, `PipBoy=1`.
`launcher_config.json` → `"mapBlurFx": true`.

**Следствие.** Лаунчер сообщает «эффект включён», INI говорит `Enable=1`, но сам DAT не загружается — шейдер не регистрируется, эффекта нет. Это хуже, чем «выключено»: пользователь считает, что функция работает.

**Минимальный фикс.** Либо вернуть `DB_MapBlurFX.dat` в `mods_order.txt` (после исправления нормировки весов из `GRAPHICS_ENGINE_AUDIT_OPUS.md`), либо в лаунчере связать тумблер с наличием строки в `mods_order.txt` и явно писать «модуль не установлен».

---

### MEDIUM-05. `tools\engine_full_audit.py` `[L0_CPU_IDLE_FIX]` даёт ложное предупреждение на правильной конфигурации

**Координаты.** `tools\engine_full_audit.py:289-294`.

```python
if m_cpu and int(m_cpu.group(1)) == 0:
    self.log_pass('L0_CPU_IDLE_FIX', '... CPU_USAGE_FIX=0 (No double slowdown conflict with ProcessorIdle=1).')
else:
    self.log_warn('L0_CPU_IDLE_FIX', '... CPU_USAGE_FIX is non-zero (causes slow run/scroll alongside ProcessorIdle).')
```

Проверка смотрит только `CPU_USAGE_FIX` и **не читает `ProcessorIdle`**. Документация f2_res прямо говорит: `CPU_USAGE_FIX=1` нельзя включать **только если** `ProcessorIdle=1`. В сборке `ProcessorIdle=0` и `CPU_USAGE_FIX=1` — это корректная пара (сон отдаётся f2_res, sFall не спит). Аудит же выдаёт WARN на каждом прогоне.

**Минимальный фикс.** Условие: PASS при `(ProcessorIdle==1 and CPU_USAGE_FIX==0)` **или** `(ProcessorIdle==0 and CPU_USAGE_FIX==1)`; WARN — только при `ProcessorIdle==1 and CPU_USAGE_FIX==1`.

---

### MEDIUM-06. `data`-слой: два `.pro` перекрываются `foxx_rebuild_tribute.dat`, минуя EcCo

**Координаты.** `proto\items\00000278.pro`, `proto\items\00000329.pro` — владельцы `rpu.dat` и `foxx_rebuild_tribute.dat`, победитель — `foxx`.

**Проверка.** В `rpu_y_ecco.dat` этих файлов нет (`null`), т.е. EcCo их не трогал — регресса баланса нет. Зафиксировано как «намеренно», но при будущем добавлении EcCo-правок в эти PID слой foxx их молча съест.

**Рекомендация.** Внести оба PID в список «контролируемых перекрытий» и проверять автоматически (см. раздел 3).

---

### LOW-01. Отсутствующие озвучки в логе

`sfall-log.txt:303, 599, 937, 1591, 2036` — `SLK65.ACM` (Sulik) отсутствует и в `SOUND\russian\...`, и в `SOUND\...`; `:1487-1489` — `TYLER34.ACM` отсутствует в обоих путях. Липсинк-тег в диалоге есть, файла нет → реплика «немая», `lips_make_speech` пишет ошибку. Лечится только добавлением `.acm`/`.lip` (в `armored_talking_heads_speech.dat` / `upu_russian_sound.dat`).

### LOW-02. `SFXLIST: Can't open file for write sound\sfx\SNDLIST.LST`

`sfall-log.txt` (строка после `partyMember_init`). Игра пытается обновить список SFX, но `sound\sfx` приходит из DAT только для чтения. На геймплей не влияет; убирается созданием физического каталога `data\sound\sfx\` или отключением записи списка.

### LOW-03. `Message string #107/#108/#109 not found` — источник не локализован

`sfall-log.txt:163-165, 1707-1709, 1926-1928, 2212-2214, 2831-2833`. Тройка подряд, на старте, после боёв и на выходе.
Проверено и **исключено**: `intface.msg` (содержит только 100–104, как в ваниле), `misc.msg`, `custom.msg`, `rpg26.msg`, `ScrnSet.msg` (в нём 107–109 **есть**). Ни один `.ssl` в проекте не запрашивает 107–109 из `custom.msg`.
**Что делать:** включить `[Debugging] Enable=1` (sFall печатает имя скрипта-источника) и повторить сессию; до этого считать косметическим шумом лога, а не дефектом контента.

### LOW-04. `cycle_speed_factor=1.550000` вместо ванильного `1.0`

`fallout2.cfg`, секция `[system]`. Ускоряет палитровую циклизацию (огонь, вода, терминалы) на 55 % относительно канона 1998. Не ошибка, но визуальное отклонение; для «строгого канона» вернуть `1.000000`.

### LOW-05. `COMBATAI.MSG message #-1`

`sfall-log.txt:2820`. AI выбирает taunt-сообщение из прототипа криттера, у которого `message_id = -1`. Косметика: конкретный NPC не произносит насмешку. Исправляется только в его `.pro`.

### LOW-06. `art_cache_size=8` в `fallout2.cfg` — не проблема, но вводит в заблуждение

`ddraw.ini [System] OverrideArtCacheSize=1` принудительно ставит кэш арта 256 МБ (sFall 4.3.2: «set the art cache size to 261 instead of 256»), значение из `fallout2.cfg` игнорируется. При 57 МБ UI-пака и 166 МБ голов 256 МБ может быть впритык — при наблюдаемых подгрузках имеет смысл `OverrideArtCacheSize=0` + `art_cache_size=261`.

### LOW-07. Четыре «мода» в `mods_order.txt` — каталоги с суффиксом `.dat`

`fo2_interface_upscaled.dat\`, `fo2_pip_timers.dat\`, `InventoryFilter.dat\`, `rpu_russian_uncensored.dat\`.
sFall 5.1.5.1 их грузит (в логе — `> mods\rpu_russian_uncensored.dat : Done.`), но **штатные аудиторы их не видят**: `tools\audit_vfs_collisions.py` использует `os.path.isfile(full)` и молча пропускает все четыре слоя. Именно поэтому 12 затенённых скриптов из HIGH-01 не были найдены предыдущими волнами аудита. Это дефект инструментария, а не игры, но он прямо привёл к пропуску HIGH-01.

---

## 3. Аудит оптимизации старого кода под sFall 5.1.5.1 / Windows 10-11

### 3.1. Безопасно внедрить до релиза

| # | Место | Проблема | Действие | Риск |
|---|---|---|---|---|
| O-01 | `audit_vfs_collisions.py`, `audit_dat.py` | `isfile()` отсекает 4 каталога-мода; 982 коллизии считаются неполно | добавить обход `os.walk` для каталогов (готовый код — в этом аудите, `%TEMP%\f2audit\coll.js`) | нулевой, только инструменты |
| O-02 | `gl_wv_core.ssl` + `gl_wv_extended.ssl` | ~380 строк дублируются (load_config, is_heavy_wpn_pid, get_player_react_line, is_generic_*); на `HOOK_STDPROCEDURE` и `_END` висят 2 обработчика, каждый разбирает 4 аргумента и проверяет `proc_id` | слить в один `gl_wv.int` с ветвлением по `is_extended_area()` | средний (нужна перекомпиляция и тест диалогов) |
| O-03 | `gl_laststand.ssl:168-187` | `get_closest_player_target` каждый ход создаёт `party_member_list_critters` (новый массив) | заменить на 5 вызовов `party_member_obj(PID_*)`, как в `gl_wv_core:346-359` | низкий |
| O-04 | `gl_dynamic_theft.ssl` | `check_witnesses` сканирует радиус на каждый клик кражи | кэшировать список свидетелей на 1 игровой тик | низкий |
| O-05 | `launcher_nextgen/main.py:823-880` | `_safe_write_ini_key` переписывает **все** вхождения ключа по всему файлу, без привязки к секции; не найденные ключи дописываются в конец (в последнюю секцию) | искать ключ в границах целевой секции; добавить `section_hints` для всех guard-ключей | низкий, но трогает запись конфигов |
| O-06 | `gl_pbs_steal.ssl:145-181` | `remove_ammo_rounds` при неудачном `create_object_sid` в `add_ammo_rounds` теряет остаток патронов (P2-13 не закрыт) | при `break` возвращать `rounds` в инвентарь через `add_obj_to_inven` до 1 патрона | низкий |
| O-07 | `engine_full_audit.py:289-294` | ложный WARN (MEDIUM-05) | см. фикс MEDIUM-05 | нулевой |

### 3.2. Отложить в `v1.1`

| # | Место | Суть |
|---|---|---|
| V-01 | `mods_order.txt` / слой переводов | Разделить «текст/арт» и «байткод» на разные слои (HIGH-01). Сейчас переводческий каталог — де-факто сборочная площадка, из-за чего любая новая строка в `mods_order.txt` может молча откатить совместимость. |
| V-02 | `gl_wv_*` | 733 сообщения × 2 языка в одном `custom.msg` (74 КБ): при каждом `mstr_custom` sFall читает файл сообщений. Для 6000-х ID разумно вынести в отдельный `*.msg` через `add_extra_msg_file` (как сделано в `gl_rpg26`) и не раздувать базовый `custom.msg`, который является engine-wide файлом. |
| V-03 | `launcher_nextgen` | `enforce_hardware_thermal_guards` вызывается на каждый запуск и перезаписывает 12+ ключей в двух профилях. Это уже приводило к «миганию» конфигов во время аудита. Нужен diff-режим: писать только реально изменившиеся ключи и логировать. |
| V-04 | `launcher_nextgen` | `gameSpeed` по умолчанию `175`, фактический `SpeedMultiInitial=200`; UI и лог расхода не совпадают до первого сохранения конфига. |
| V-05 | `gl_laststand.ssl` | Хардкод `pid >= 489 and pid <= 493` для «боссов» — вынести в INI-список, иначе любой мод с новыми PID потребует пересборки. |
| V-06 | Все `gl_*` | 97 глобальных скриптов на 6 общих хуках (`STDPROCEDURE`, `STDPROCEDURE_END`, `COMBATDAMAGE`, `COMBATTURN`, `KEYPRESS`, `USESKILLON`). Порядок регистрации обратный, `register_hook_proc_spec` нигде не используется. Для предсказуемости (например, `gl_pbs_damage_mod` vs `gl_wv` на `COMBATDAMAGE`) критичные модификаторы урона стоит перевести на `_spec`. |

---

## 4. Проверено — чисто (гипотезы, которые не подтвердились)

1. **`HOOK_COMBATDAMAGE` аргументы.** `gl_wv_core:384-398` читает 13 аргументов — ровно столько, сколько даёт sFall 5.1.5.1 (`arg0..arg12`). Усечения нет, `ctd := combat_data` валиден.
2. **`HOOK_STDPROCEDURE`.** `proc_id = 11` — это `talk_proc` (`headers\define.h:43`). `arg3` действительно `0` до и `1` после (`_END`), поэтому FIX-104 с регистрацией на двух хуках корректен.
3. **`HOOK_STEAL ret0 = 2`.** Не эксплойт: документация sFall — `2 — force fail without closing window`, `1 — success`, `0 — fail`, `-1 — engine`. `set_sfall_return(2); set_sfall_return(0)` = ret0=2, ret1=0 (XP). Всё верно.
4. **`active_hand` в `gl_molotov`.** `0 = левая, 1 = правая` (подтверждено макросом `get_active_weapon` в `headers\sfall\lib.obj.h:19`). Ветвление в скрипте верное.
5. **`mcmiria.int` из каталога vs `DB_Enchanced_Miria.dat`.** Каталожная версия — **надмножество**: все строки DB-версии присутствуют, добавлены `miria_can_wait` и чтение `mods\rpu.ini`. Регресса нет (в отличие от 12 других файлов, HIGH-01).
6. **`proto\critters\critters.lst`.** Победитель — каталог, 553 строки: полностью совпадает с `DB_Enchanced_Miria.dat` и является надмножеством `rpu.dat` (549). Потерь записей нет.
7. **`custom.msg` не потерял ванильные ID.** Все 41 базовых ID (`0-5,10,11,99-104,200-205,...,600-604`) сохранены в обеих языковых версиях `wasteland_voices.dat`.
8. **`data\ai.txt`.** FIX-104 держится: владельцы `rpu.dat`, `DB_Enchanced_Miria.dat`, `rpu_y_ecco.dat`, `ecco_top_compat.dat`; `rpu_russian_uncensored.dat` больше не перекрывает.
9. **`ProcessorIdle=0` + `CPU_USAGE_FIX=1`.** Совместимая пара (документация f2_res: не включать `CPU_USAGE_FIX` только при `ProcessorIdle=1`). P2-01 закрыт.
10. **`LimitFPS=0` + `ProcessorIdle=0` + NVIDIA DRS.** Лаунчер (`main.py:406-415`) не пишет `LimitFPS`, а создаёт профиль DRS с `fpsLock`; `Mode=6` + `TextureFilter=0` + целочисленный 2× (1280×720 → 2560×1440) даёт пиксель-в-пиксель без «мыла».
11. **Байткод свежих модулей совпадает с исходниками.** `gl_wv_core.int` (14 956 B), `gl_wv_extended.int` (9 390 B), `gl_dynamic_theft.int` (15 250 B) — MD5 идентичны файлам в `standalone_mods\`.
12. **`gl_qol_interface` / `gl_highlighting` / `gl_glasses` / `gl_pariah_fix` / `gl_temple_hints` / `gl_k_walking_speed` / `gl_laststand` в каталоге** — побайтово совпадают с `tools\*.int`, т.е. это актуальные сборки, а не устаревшие копии.
13. **`OverrideArtCacheSize=1`** действительно перекрывает `art_cache_size=8` (sFall ставит 256/261 МБ) — низкое значение в `fallout2.cfg` ни на что не влияет.

---

## 5. Приоритетный список действий до сборки инсталлятора

| # | Приоритет | Действие | Файл | Критерий приёмки |
|---|---|---|---|---|
| 1 | **P0** | Разделить слои `rpu_russian_uncensored.dat`: убрать 12 затеняющих NPC `.int`, глобальные скрипты — в отдельный слой после `ecco_top_compat.dat` | `mods\mods_order.txt`, `mods\rpu_russian_uncensored.dat\` | повторный аудит коллизий: 0 затенённых файлов пака |
| 2 | **P0** | `gl_laststand`: убрать `set_obj_visibility` из `event_type == -2`, добавить `unsave_array` при любом `event_type < 0` | `tools\gl_laststand.ssl:293-305` | в новом `sfall-log.txt` нет `set_obj_visibility ... gl_laststand`; после F9 сбежавшие видимы |
| 3 | **P1** | Добавить 13 отсутствующих ID в `custom.msg` (RU+EN) | `standalone_mods\wasteland_voices\`, `mods\wasteland_voices.dat` | прогон «все ID из диапазонов существуют» = 0 пропусков |
| 4 | **P1** | Оживить `MinCooldownSeconds` / `RNGChance` или удалить ключи | `gl_wv_core.ssl`, `gl_wv_extended.ssl`, `wasteland_voices.ini` | изменение INI наблюдаемо в игре |
| 5 | **P1** | Синхронизировать тумблер Map Blur с `mods_order.txt` | `launcher_nextgen\main.py`, `mods\mods_order.txt` | состояние UI == фактическая загрузка DAT |
| 6 | **P2** | Исправить `L0_CPU_IDLE_FIX` (учитывать `ProcessorIdle`) | `tools\engine_full_audit.py:289` | PASS на `0/1` и `1/0`, WARN только на `1/1` |
| 7 | **P2** | Научить `audit_vfs_collisions.py` / `audit_dat.py` каталогам-модам | `tools\` | 4 каталога видны в отчёте |
| 8 | **P2** | Разбить `else if` в `get_player_react_line` | `gl_wv_core.ssl:150`, `gl_wv_extended.ssl:143` | глупый герой в PA получает PA-реплики |
| 9 | **P3** | `cycle_speed_factor=1.0` (канон) | `fallout2.cfg` | визуальная проверка огня/воды |
| 10 | **P3** | Найти источник `#107-109` (`[Debugging] Enable=1`) | `ddraw.ini` | имя скрипта в логе |

---

## 6. Что НЕ проверялось

- Игра не запускалась: визуальный результат, поведение диалогов в рантайме, порядок срабатывания хуков в бою — не наблюдались.
- Нагрузка GPU/CPU не измерялась (`fpsLock=60` через NVIDIA DRS проверить без запуска нельзя).
- `dustlight.exe` / профиль `Fallout2_HD` в этом проходе не аудировался (только Gameplay).
- Содержимое `albedo_*.dds` / `pack.json` Dustlight и качество HD-арта не оценивались.
- `gl_molotov`: применение `set_attack_explosion_radius` на `HOOK_AFTERHITROLL` (а не до атаки) требует in-game проверки — по документации sFall параметры сбрасываются после каждой атаки, и «слишком поздний» вызов может дать эффект со следующего броска.
