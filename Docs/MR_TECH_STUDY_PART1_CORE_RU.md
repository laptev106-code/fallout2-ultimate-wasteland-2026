# Техническое исследование Fallout 2: Mutants Rising (Заход 1 из 2: индекс, ядро движка, хуки и OBJ_DUDE.int)

**Дата:** `2026-12-30`
**Режим:** строго чтение (read-only). Игры, лаунчеры и GUI не запускались; файлы MR, UWE, `Fallout.md`, `NEXT_PATCH.md` и `PATCHES_REGISTRY.md` не изменялись.
**Инструмент разбора:** [mr_part1_indexer.py](../Agent_Bridge/MR_Deep_Tech_Study/mr_part1_indexer.py) (загружает 646 точных 16-битных числовых опкодов из `sslc/{opcodes.h,oplib.h,opextra.h}` и `sfall/sfall/Modules/Scripting/Opcodes.cpp`, корректно пропускает 4-байтные операнды `0x9001`/`0x9801`/`0xA001`/`0xC001` и резолвит строки `sfall_func*` из пула строк `.int`).

---

## 1. Паспорт исследования и охват базы

### Проверенные источники
- **Установленный MR (RU):** `E:\Games\FALLOUT_COLLECTION\Games\Fallout_Mutants_Rising\MutantsRising-RU\` (`VersionString = Mutants Rising v1.0.1`, `CONFIG_VERIFIED`: `ddraw.ini`).
- **Установленный MR (EN):** `E:\Games\FALLOUT_COLLECTION\Games\Fallout_Mutants_Rising\MutantsRising\`. Сверка всех `.int`: `MR-RU = 1229`, `MR-EN = 1229`, отличий по составу и размерам `0` (`BINARY_VERIFIED`).
- **Архив дистрибутива:** `D:\Games\Fallout_Nevada_Sonora\Fallout_Mutants_Rising_v1.0.1.zip` (`22 019` записей; размеры `ddraw.dll = 904 192`, `f2_res.dll = 290 816`, `sfall.dat = 543 207`, `ce.dat = 345 175`, `ddraw.ini = 44 468`, `f2_res.ini = 10 038`, `sfall-mods.ini = 2 253` совпадают с установленной папкой, `BINARY_VERIFIED`).
- **Исходники движка и компилятора:** `E:\Projects\Fallout2_DevKit\repos\{fallout2-ce,sfall,sslc}` (все доступны, `ENGINE_VERIFIED`).
- **Уже разобранные ранее темы (не дублируются):** базовый разбор кровотечения/перков (`MUTANTS_RISING_FINDINGS_AND_PLAN.md`, `MR_ADAPTATION_AND_BLEEDING_FOR_ASTRA_20261229.md`), кражи/закон (`MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md`), небоевые навыки/экономика (`MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md`).

### Объём проиндексированных данных (`Agent_Bridge/MR_Deep_Tech_Study/`)
| Артефакт | Назначение | Объём |
| --- | --- | --- |
| `scripts_index.csv` | Полный индекс всех `1 229` `.int` (процедуры, редкие числовые опкоды, `sfall_func*`, хуки, повторы, типы, INI, глобалы, массивы) | `1 229` скриптов (`336 165` Б) |
| `hooks_and_mem.csv` | Все хуки (`hs_*.int` + `register_hook*`) и все прямые обращения к памяти `0x400000+` | `10` строк (`911` Б) |
| `anomalies_index.csv` | Нестандартные `.pro` (по точным смещениям `SID=0x1C`), крупные/плотные `.map` (`114` карт) и пропуски кадров `critters.lst` (`158` строк) | `211` строк (`17 706` Б) |
| `summary_stats.json` | Сводная статистика опкодов, `sfall_func*`, всех `gl*` и встроенных скриптов `sfall.dat`/`ce.dat` | `14 172` Б |

**Проиндексировано прототипов `.pro` (`5 231` шт.):** `critters = 602`, `items = 565`, `misc = 2`, `scenery = 1 469`, `tiles = 998`, `walls = 1 595` (`BINARY_VERIFIED`).

### Топ редких/системных числовых опкодов по всем 1 229 `.int` (`BYTECODE_VERIFIED`)
1. `metarule`: `3 182` вызова (`inven_unwield`, проверки карты/партии/городов).
2. `sfall_func2`: `3 068` вызовов, из них **`3 061` раз это `critter_inven_obj2`** (авторы массово заменили ванильный `critter_inven_obj` на безопасный sFall-вариант с корректным возвратом слотов брони/рук).
3. `add_timer_event`: `2 761` вызов, `rm_timer_event`: `177` вызовов.
4. `set_light_level`: `1 242`, `obj_set_light_level`: `39` (в `7` скриптах: `dgc1.int`, `gl_Tesla_Lance_Glow.int`, `LVC133.int`, `LVC56.int`, `PITBoss1.int`, `shfi6.int`, `VLTM1.int`).
5. `gfade_out`: `662`, `gfade_in`: `657`.
6. `save_array`: `265`, `load_array`: `244` (в `89` скриптах!), `fix_array`: `18`, `create_array`: `5`.
7. `reg_anim_animate`: `260`, `reg_anim_animate_forever`: `122`, `reg_anim_obj_move_to_tile`: `20`.
8. `metarule3`: `112`.
9. `addbutton`: `24`, `addbuttonproc`: `24`, `createwin`: `3`, `selectwin`: `3`, `deletewin`: `3`, `fillwin`: `16`, `showwin`: `16` (концентрировано в `zcfairy.int` + закрытие окна письма в `glkeys.int`).
10. `set_global_script_type`: `18`, `set_proto_data`: `16` (в 3 скриптах: `gl_fo_farm.int`, `gl_opendoors.int`, `PITBoss1.int`), `get_sfall_arg`: `16`, `set_sfall_return`: `14`, `register_hook`: `6`, `register_hook_proc`: `4`, `register_hook_proc_spec`: `0`.

---

## 2. Блок 1: Движок, DLL, конфиги, `VAULT13.GAM` и память `0x400000+`

### 2.1. Версии исполняемых файлов MR vs UWE 2026 (`BINARY_VERIFIED`)
| Компонент | Mutants Rising v1.0.1 | UWE 2026 (`Fallout2_Gameplay`) | Вывод |
| --- | --- | --- | --- |
| `ddraw.dll` | `4.5.2.1` (`904 192` Б, `1b27f5a616ef1b8b`) | `5.1.5.1` (`1 832 960` Б, `6961040d672712f0`) | У нас sFall новее на целое поколение; все опкоды MR штатно поддерживаются |
| `f2_res.dll` | `4.1.8.0` (`290 816` Б, `62ebf4980b4cee4d`) | `4.1.8.0` (`290 816` Б, `2d3c52cf624b2295`) | Та же версия HRP |
| `fallout2-ce.exe` + `ce.dat` | Присутствует (`7 444 992` Б + `345 175` Б) | Нет в `Gameplay` (есть `dustlight.exe` в `HD`) | MR изначально строился с совместимостью под `fallout2-ce` |
| Скрипты в `sfall.dat` / `ce.dat` | `gl_highlighting.int`, `gl_partycontrol.int` / `gl_highlighting.int` | Свои расширенные аналоги | MR почти не трогал базовый `sfall.dat` |

### 2.2. Прямые обращения к памяти `0x400000+` (`BYTECODE_VERIFIED` + `CONFIG_VERIFIED`)
- **Факт:** по всем `1 229` `.int` скриптам MR найдено **`0` вызовов** `write_byte` (`0x81cf`), `write_short` (`0x81d0`), `write_int` (`0x81d1`), `write_string`, `read_byte` (`0x8156`), `read_short`, `read_int` (`0x8158`), `read_string` и `call_offset_*`.
- **Подтверждение в конфиге:** `ddraw.ini [Debugging] AllowUnsafeScripting = 0`.
- **Инженерный вывод:** 23-летний масштабный мод целиком построен без единого хакерского патча x86-памяти. Именно это позволило авторам без переписывания скриптов добавить поддержку `fallout2-ce.exe` с общими сейвами.

### 2.3. Редкие и ценные ключи `ddraw.ini` и `f2_res.ini` в MR (`CONFIG_VERIFIED`)
Ниже только те ключи, которые отличаются от UWE и представляют инженерный интерес:

| Файл / Секция / Ключ | Значение MR | Значение UWE | Что даёт и стоит ли изучить для UWE |
| --- | --- | --- | --- |
| `ddraw.ini [Interface] ExpandBarter` | `1` | `0` | Расширенное окно бартера. В UWE не включено (нужна проверка совместимости с нашим UI 1440p) |
| `ddraw.ini [Misc] FullItemDescInBarter` | `1` | `0` | Полное описание предмета прямо в окне бартера вместо обрезанной строки (кандидат в Quick Win QoL) |
| `ddraw.ini [Misc] ItemCounterAutoCaps` | `1` | `0` | Автоматический расчёт суммы денег в счётчике при передаче/торговле |
| `ddraw.ini [Misc] DialogGenderWords` | `1` | `0` | Автоподстановка родовых окончаний в диалогах (у нас используется `FemaleDialogMsgs=2` с отдельной папкой `dialog_female/`) |
| `ddraw.ini [Misc] ScienceOnCritters` | `2` | `0` | Разрешает применять навык Наука на живых существах/роботах (важно для будущей ветки небоевых навыков `UWE 1.1.5+`) |
| `ddraw.ini [Misc] ExplosionsEmitLight` | `1` | `0` | Динамическая вспышка света при взрывах |
| `ddraw.ini [Sound] AllowSoundForFloats` | `1` | `0` | Позволяет привязывать `.acm` звук к `float_msg` |
| `ddraw.ini [Misc] ExtraGameMsgFileList` | `gvar,mvar` | нет | Подключение дополнительных `.msg` глобально через INI (в дополнение к `add_extra_msg_file` в скрипте) |
| `ddraw.ini [Misc] BoxBarColours` | `11100` | нет | Цвета пользовательских статус-баров (`show_iface_tag(6/7)`) |
| `ddraw.ini [Misc] RemoveCriticalTimelimits` | `1` | `0` | Отключает жёсткий 13-летний лимит движка на таймеры |
| `ddraw.ini [Misc] AnimationsAtOnceLimit` | `127` | `120` | Максимальный безопасный лимит одновременных анимаций |
| `ddraw.ini [Misc] ReloadReserve` | `0` | `-1` | Резерв автоперезарядки |
| `f2_res.ini [IFACE] ALTERNATE_AMMO_METRE` | `2` | `0` | Числовой/альтернативный индикатор патронов на интерфейсе |
| `f2_res.ini [MAPS] NumPathNodes` | `2` | `4` | В MR намеренно держится `2` (меньше просадок на поиске пути в плотных картах) |
| `f2_res.ini [MAPS] FOG_LIGHT_LEVEL` | `4` | `0` | Мягкий туман войны вместо чёрного |

*(Примечание: `DontTurnOffSneakIfYouRun=1` в MR включён, но для UWE ранее уже отвергнут решением владельца, так как обесценивает перк `Silent Running`.)*

### 2.4. Организация `VAULT13.GAM` (`BINARY_VERIFIED`)
- **Объём:** `1 504` глобальных переменных (`0..1503`; ваниль F2 = `609`, RPU = `791`, MR добавил `895` слотов).
- **Главный архитектурный приём на 23 года разработки:** в хвосте `VAULT13.GAM` зарезервировано **204 пустых слота** (`GVAR_MR_RESERVED_0 .. GVAR_MR_RESERVED_203`, индексы `1300..1503`). Это гарантирует, что при выходе патчей новые глобальные переменные занимают зарезервированные ячейки без сдвига размера `VAULT13.GAM` и без поломки старых сохранений `SAVE.DAT`.
- **Именование и битовые состояния:** `193` GVAR имеют явную структуру `*_STATUS` / `*_STATE` / `*_FLAGS` (единая переменная на квестовую ветку или персонажа с побитовыми/этапными состояниями вместо десятков разрозненных флагов).
- **Нестандартные дефолты (`24` ненулевых GVAR):** таймеры этапов болезни Кэссиди (`GVAR_HEART_TIME_LIMIT1..4 = 77760000..311040000` тиков), `GVAR_HEALING_MOD = 1`, `GVAR_V22_NO_OF_TANKS = 12`, `GVAR_KHANS_ARMOR_CARAVAN_FORCE = 5`.
- **Для UWE:** расширять `VAULT13.GAM` в UWE мы по-прежнему не можем (сломает старые сейвы RPU на 791 GVAR), поэтому в UWE роль «резервного хранилища» выполняют `set_sfall_global` (`<= 8` символов) и `save_array`/`load_array`.

---

## 3. Блок 2: Хуки и все 18 глобальных скриптов (`gl*.int`)

### 3.1. Архитектурная дисциплина: всего 10 хуков и 0 `hs_*.int` (`BYTECODE_VERIFIED`)
Во всей игре MR нет ни одного отдельного файла `hs_*.int`. Все `10` хуков регистрируются из `gl*.int` при `game_loaded`. При этом `register_hook_proc_spec` не используется ни разу (`0` вызовов) из-за отсутствия конкурирующих сторонних модов вроде EcCo поверх MR.

| Скрипт | Размер | `type` | `repeat` | Хук (ID и имя) | Суть механики (`BYTECODE_VERIFIED`) |
| --- | ---: | :---: | :---: | --- | --- |
| `gl_ammopa.int` | `960` Б | `0` | нет | `register_hook_proc(1)` `HOOK_AFTERHITROLL` | Корректирует расход патронов (`get_weapon_ammo_count`/`set_weapon_ammo_count`) через `critter_inven_obj2` и `get_attack_type` |
| `gl_fo_farm.int` | `4 328` Б | `0` | нет | `register_hook_proc(20)` `HOOK_MOUSECLICK` | Интерактивное фермерство: перехват клика (`get_cursor_mode`), лопата + посадка фруктов (`objects_in_radius`), мутация флагов прототипов грядок `set_proto_data(67109580..84, 20, 8)`, хранение грядок в `save_array("qfarming")`, визуальный прогресс роста через `float_msg` `(-   )` .. `(----)` |
| `gl_mentats.int` | `504` Б | `0` | нет | `register_hook_proc(8)` `HOOK_USEOBJON` | Спецреакция на применение Ментатов при активном `GVAR_MUTANT` (`802`), перехват через `set_sfall_return(1)` / `-1` |
| `gl_Tesla_Lance_Glow.int` | `756` Б | `0` | нет | `register_hook(25)` `HOOK_INVENWIELD` | Динамический свет оружия (`obj_set_light_level`) при экипировке/снятии пики Теслы (аналог уже адаптирован в UWE `gl_weapon_glow.ssl`) |
| `gl_toothache.int` | `854` Б | `0` | нет | `register_hook(40)` `HOOK_STDPROCEDURE` | Перехватывает `talk_p_proc` у конкретных NPC при `GVAR_TOOTHACHE` (`691`), отменяет стандартный диалог (`set_sfall_return(-1)`) и проигрывает кастомный шепелявый обмен `float_msg` без правки диалоговых скриптов NPC |
| `gl_weapon_reload.int` | `936` Б | `0` | нет | `register_hook_proc(2)` `HOOK_CALCAPCOST` | Индивидуальная цена ОД перезарядки по оружию (уже разобрано и адаптировано в UWE) |
| `glhealit.int` | `4 326` Б | `0` | нет | `register_hook(8)` `HOOK_USEOBJON` | Применение аптечек/расходников на себя и других, связь с кровотечением (`GVAR_BLEEDING_WOUNDS`, `GVAR_FIRST_AID_USES`) |
| `glhmcrit.int` | `392` Б | `0` | нет | `register_hook(1)` `HOOK_AFTERHITROLL` | Фиксирует крит-попадание для системы кровотечения (`GVAR_HEALING_MOD`, `GVAR_PERK_WOLVERINE`) |
| `glhmdmg.int` | `720` Б | `0` | нет | `register_hook(5)` `HOOK_COMBATDAMAGE` | Накладывает раны/кровотечение при уроне (уже адаптировано в UWE `gl_status_bleeding.ssl`) |
| `glvrax.int` | `592` Б | `0` | нет | `register_hook(5)` `HOOK_COMBATDAMAGE` | Точечный квестовый перехват урона для боя в Вендовере (`GVAR_WEND_SLAVER_SHOWDOWN_TASK`, `GVAR_WEND_RID_TOWN_OF_SLAVERS`) |

### 3.2. Не-хуковые глобальные скрипты MR (самые сильные приёмы!) (`BYTECODE_VERIFIED`)

| Скрипт | Размер | `type` | `repeat` | Инженерный приём |
| --- | ---: | :---: | :---: | --- |
| `gl_mutantsrising.int` | `1 074` Б | `0` | нет | **Динамическая подмена карты мира на лету (`check_worldmap_swap` @`0x0354`):** при `GVAR_RS_EXPLODED` (`1290`) вызывает `fs_find` -> `fs_delete` -> `fs_copy("art\\intrface\\worldmaps\\WRLDMP03b.FRM")` поверх `WRLDMP03a.FRM` в виртуальной ФС sFall и сбрасывает кэш через `sfall_func0("art_cache_clear")`. Также в `start` регистрирует `add_extra_msg_file("intrface.msg")` и задаёт текст 3 кастомных статус-тегов через `set_iface_tag_text` (строки `105, 106, 107`) |
| `gl_opendoors.int` | `1 062` Б | `0` | `25` | **Проходимость открытых дверей (`set_door_walkthrough` @`0x0268`):** проходит `list_as_array(LIST_SCENERY)`, читает `get_proto_data(pid, 36)` (`PROTO_SC_FLAGS_EXT`) и динамически включает/выключает флаг проходимости (`+4` / `-5` через `set_proto_data`) |
| `gl_morrowbomb.int` | `1 488` Б | `0` | нет | **Сквозной таймер взрыва города без `repeat`:** проверяет `GVAR_RC_COUNTDOWN_TIMER` (`830`) строго на `map_enter_p_proc` / `map_exit_p_proc` / `map_update_p_proc`, показывая обратный отсчёт и эвакуацию без постоянной нагрузки на CPU |
| `gl_encounter.int` | `1 942` Б | `2` (worldmap) | `25` | **Скриптовые спецвстречи на карте мира:** работает только в режиме карты мира (`type=2`, `in_world_map`), проверяет координаты (`metarule(44/45, 0)`) и вызывает `force_encounter` (`152`, `138`, `102`) |
| `glkeys.int` | `402` Б | `1` (local+UI) | `30` | **Закрытие кастомного окна по клавише:** проверяет `key_pressed(1)` (Esc) / `key_pressed(256)` + `get_game_mode`, закрывает окно `deletewin("win_letter")` и сбрасывает `set_sfall_global("letterwin", 0)` |
| `glmovies.int` | `546` Б | `2` (worldmap) | `1` | **Поэтапные сюжетные ролики по игровому времени:** проверяет `GVAR_HEART_TIME_LIMIT1..4` в режиме карты мира и запускает `gfade_out` -> `play_gmovie(4/5/8/9)` -> `gfade_in` |
| `glperks.int` | `1 222` Б | `0` | `300` | **Фейковые/динамические перки:** использует `perk_add_mode`, `set_selectable_perk`, `has_fake_perk`, `mod_skill_points_per_level`, `set_pc_extra_stat`, `set_pc_base_stat` с редким опросом `repeat=300` (не тратит FPS) |
| `glaimwep.int` | `210` Б | `0` | нет | **Принудительный прицельный выстрел для конкретных стволов:** на `game_loaded` вызывает `force_aimed_shots(399)` и `force_aimed_shots(679)` (иначе движок запрещает прицел у некоторых классов оружия) |

### 3.3. Как MR избегает просадок FPS в глобальных скриптах (`BYTECODE_VERIFIED`)
1. **13 из 18 `gl*.int` вообще НЕ используют `set_global_script_repeat`!** Они работают строго событийно (хук + `map_enter_p_proc` / `map_update_p_proc` / `map_exit_p_proc`).
2. **Жёсткое разделение `set_global_script_type`:** скрипты карты мира (`gl_encounter`, `glmovies`) имеют `type=2` и вообще не тикают на локальных картах; `glkeys` имеет `type=1`; остальные `type=0`.
3. **Экономные интервалы опроса:** `glperks` тикает раз в `300` кадров, `glkeys` раз в `30`, `gl_encounter` и `gl_opendoors` раз в `25`. Единственный `repeat=1` (`glmovies`) изолирован в `type=2` (только на карте мира).
4. **Обмен данными без поломки сейвов:** постоянное состояние хранится в зарезервированных `GVAR` и `save_array("qfarming")` (с `fix_array`), а временный флаг UI-окна в `set_sfall_global("letterwin", ...)` (`<= 8` символов). `89` обычных скриптов также используют `save_array`/`load_array` (кандидат на подробный разбор в Заходе 2).

---

## 4. Блок 3: Полный разбор `OBJ_DUDE.int` и безопасная схема переноса в UWE 2026

`OBJ_DUDE.int` в MR (`31 792` Б, `23` процедуры, `BYTECODE_VERIFIED`) является центральным «органом состояния» героя. Авторы MR могли править `OBJ_DUDE.int` напрямую, так как делают самостоятельную кампанию. **В UWE 2026 подменять `OBJ_DUDE.int` нельзя** (конфликт с RPU и существующими сейвами), но **каждый приём из него переносится в UWE через чистые глобальные скрипты и хуки `sFall 5.1.5.1`**.

### Полная карта всех 23 процедур `OBJ_DUDE.int` (`BYTECODE_VERIFIED`)

| Процедура | Смещение / Размер | Что делает в MR | Как повторить в UWE на `sFall 5.1.5.1` без замены `OBJ_DUDE.int` |
| --- | --- | --- | --- |
| `start` | `0x06c0` (`26` Б) | Пустая заглушка | Не требуется |
| `timed_event_p_proc` | `0x06da` (`5 770` Б) | Крупный диспетчер (`fixed_param`): отложенные телепорты арены (`gfade_out` -> `move_to` -> `gfade_in`), каскадная раздача `add_timer_event` спутникам (`16777728`, `16777799`, `16777917` и др.), `GVAR_WHOLE_PARTY_WAITING`, принудительное разоружение (`critter_inven_obj2` + `metarule(43, ...)` = `inven_unwield`) | Глобальный скрипт + очередь отложенных событий в `temp_array` (или `map_update_p_proc` + `game_time`) + `metarule(43, obj)`. Для квестовых телепортов использовать картовый скрипт |
| `map_exit_p_proc` | `0x1d64` (`166` Б) | Фиксирует `GVAR_EXIT_BLEEDING_TIME` (`905`) и `GVAR_BLEEDING_PILLS_TIME` (`906`) перед выходом с карты | `map_exit_p_proc` в глобальном скрипте (уже реализовано в нашем `gl_status_bleeding.ssl`) |
| `description_p_proc` | `0x1e0a` (`26` Б) | Заглушка | При необходимости `HOOK_DESCRIPTIONOBJ` (`register_hook_proc_spec`) |
| `damage_p_proc` | `0x1e24` (`400` Б) | Проверяет попадание пули (`GVAR_RUS_BULLET_IN_UR_CHEST = 899`, `GVAR_DG_MURDERS = 738`), читает слоты через `critter_inven_obj2`, выводит `display_msg` | `HOOK_COMBATDAMAGE` (`arg0 == dude_obj`) |
| `critter_p_proc` | `0x1fb4` (`4 256` Б) | Тики кровотечения (`critter_heal`), пересчёт кармы/титулов (`GVAR_PLAYER_REPUTATION`), проверка сюжетных таймеров (ультиматум Кагана 24ч, нападение на бордель Вендовера, лифт V22, мутация `GVAR_MUTANT`), `critter_add_trait` | `map_update_p_proc` + `HOOK_COMBATTURN` в глобальном скрипте (без `repeat=1`!) |
| `map_enter_p_proc` | `0x3054` (`392` Б) | Проверка болезни (`GVAR_DUDE_HAS_VD = 882`), хирургии (`1293`), ран (`904`), `critter_add_trait` | `map_enter_p_proc` в глобальном скрипте |
| `combat_p_proc` | `0x31dc` (`490` Б) | Тик кровотечения в бою (`GVAR_BLEEDING_WOUNDS`, `GVAR_PERK_LOWBLOODPRESSURE`) | `HOOK_COMBATTURN` (`arg0 == 1 and arg1 == dude_obj`, уже есть в `gl_status_bleeding.ssl`) |
| `map_update_p_proc` | `0x33c6` (`2 816` Б) | **Управление кастомными HUD-плашками:** `show_iface_tag(6/7)` / `hide_iface_tag(6/7)`; дневной/ночной переключатель перка `GVAR_CHILD_OF_THE_SUN_FLIP` (`939`); проверка машины (`GVAR_PLAYER_GOT_CAR`); синхронизация кровотечения | `map_update_p_proc` + `HOOK_GAMEMODECHANGE` в глобальном скрипте (паттерн `show_iface_tag` + `set_iface_tag_text` уже работает у нас в `gl_status_bleeding.ssl` и пригоден для любых новых статусов) |
| `is_dropping_p_proc` | `0x3ec6` (`48` Б) | Реакция на выбрасывание конкретного предмета (`obj_pid`) | `HOOK_REMOVEINVENOBJ` (`arg3 == RMOBJ_DROP`) |
| `use_obj_on_p_proc` | `0x3ef6` (`1 712` Б) | Применение квестовых предметов на себя (`GVAR_INJECTED_LONGEVITY_FORMULA = 875`, анимация `reg_anim_animate(..., 20, -1)` + `gfade_out`/`in`), безопасная переэкипировка брони (`rm_obj_from_inven` + `add_obj_to_inven` + `critter_inven_obj2` + `metarule(43)`) | `HOOK_USEOBJON` (`arg0 == dude_obj and arg1 == dude_obj`) |
| `use_skill_on_p_proc` | `0x45a6` (`732` Б) | Применение Первой помощи и Доктора на себя для лечения ран и извлечения застрявшей пули (`GVAR_RUS_BULLET_IN_UR_CHEST`) | `HOOK_USESKILL` (`arg0 == dude_obj and arg1 == dude_obj`) |
| `vd` | `0x4882` (`1 630` Б) | Многоэтапная болезнь с временным снижением `EN` (`GVAR_DUDE_HAS_VD`, `GVAR_DUDE_VD_TIME`, `GVAR_VD_REDUCED_EN`) | Глобальный скрипт (`map_update_p_proc` + `set_pc_extra_stat`) |
| `first_aid_test` / `doctor_test` / `dop_healing` / `use_up_med_supplies` / `pull_rus_bullet` / `treat_wounds` / `use_up_fa_supplies` / `check_wounds_after_travel` / `remove_holodisk_items` / `apply_first_aid_healer_bonus` | `0x4ee0..0x7af8` (`11 984` Б) | Вспомогательные процедуры медицины, списания зарядов расходников, проверки ран после путешествия (`set_can_rest_on_map`, `set_rest_mode`), очистки прочитанных голодисков (`remove_holodisk_items`) | `HOOK_USESKILL` + `HOOK_USEOBJON` + `HOOK_RESTTIMER` + `sfall_func*("set_can_rest_on_map" / "set_rest_mode")`. Отдельно интересен паттерн **`set_can_rest_on_map` / `set_rest_mode`** для запрета сна в опасных зонах или при тяжёлых состояниях |

---

## 5. Ключевые инженерные находки Захода 1 (что передать в Заход 2)

1. **Динамическая подмена артов карты мира без хаков памяти (`gl_mutantsrising.int`):** `fs_find` + `fs_delete` + `fs_copy` + `sfall_func0("art_cache_clear")`. Позволяет на лету менять любые `.frm` (карту мира, экраны, текстуры интерфейса) по игровым событиям.
2. **Точечный перехват диалогов без редактирования скриптов NPC (`gl_toothache.int`):** `HOOK_STDPROCEDURE` (`40`) + `set_sfall_return(-1)` + `float_msg`. Идеальный паттерн для мировых реакций, штрафов репутации/кармы (`IDEA-005`) и состояния ареста (`FIX-214`) без правки сотен ванильных `.int`.
3. **Интерактивные объекты на карте через `HOOK_MOUSECLICK` + `set_proto_data` + `save_array` (`gl_fo_farm.int`):** создание полноценных новых интерактивных систем на карте (посадка/рост/таймеры) с визуальным прогрессом `float_msg` и сохранением в `save_array`.
4. **Динамическое управление проходимостью дверей (`gl_opendoors.int`):** `set_proto_data(pid, 36, ...)` на `map_enter_p_proc`.
5. **Массовое использование `save_array` / `load_array` в `89` обычных скриптах и кастомного окна с `24` кнопками в `zcfairy.int`:** вынесены в приоритет для Захода 2 (`scripts_index.csv` и `anomalies_index.csv` готовы).
6. **100% отказ от raw x86 memory writes (`AllowUnsafeScripting=0`, `0` вызовов `write_*`/`read_*`) и событийная модель `gl*.int` (`13/18` без `repeat`):** эталон надёжности и совместимости с `fallout2-ce`.
7. **204 резервных слота в `VAULT13.GAM` и массовая замена `critter_inven_obj` на `critter_inven_obj2` (`3 061` вызов):** системная защита от багов инвентаря и поломки старых сейвов.
8. **Полезные конфиг-находки `ddraw.ini` для UWE:** `FullItemDescInBarter=1`, `ItemCounterAutoCaps=1`, `ScienceOnCritters=2`, `ExplosionsEmitLight=1`, `AllowSoundForFloats=1`, `RemoveCriticalTimelimits=1` (каждый требует отдельной проверки совместимости перед включением).
