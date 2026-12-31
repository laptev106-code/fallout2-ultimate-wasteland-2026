# Мастер-карта реализации Fallout 2: Ultimate Wasteland Edition (2026)

> **Дата:** 2026-12-31
> **Статус:** единая рабочая карта этапов (код игры и настройки в рамках составления карты не менялись).
> **Эталон:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` (`version.json = 1.1.5`, `checksums.json = 0de84268cb38`, `138/138 OK`, `RELEASE_HOLD: YES`).
> **Базовый принцип владельца:** сначала добиваем найденные баги и технические хвосты, потом делаем новые надстройки.
> **Связанные документы:** [NEXT_PATCH.md](../NEXT_PATCH.md), [DECISIONS_AND_QUESTIONS.md](DECISIONS_AND_QUESTIONS.md), [SYSTEM_MAP_AND_STATE.md](SYSTEM_MAP_AND_STATE.md), [IDEAS_BACKLOG.md](../IDEAS_BACKLOG.md), [DOCS_INDEX.md](../DOCS_INDEX.md), [PLAYTEST_FIX_QUEUE_20261230_RU.md](PLAYTEST_FIX_QUEUE_20261230_RU.md).
> **Роль файла:** единый источник очерёдности этапов, зависимостей и критериев перехода (`AGENTS.md §2`). Принятые/пересмотренные решения живут в [DECISIONS_AND_QUESTIONS.md](DECISIONS_AND_QUESTIONS.md), текущий статус задач окна в [NEXT_PATCH.md](../NEXT_PATCH.md).

---

## Сводная очередь этапов

| Этап | Название | Цель | Зависимости | Статус |
| --- | --- | --- | --- | --- |
| **Этап 1** | Дочистка мелких хвостов | Закрыть пробелы в боевых фразах, выровнять настройки, копии лаунчера и номер версии | Нет | **Выполнено на `E:`** (`dist/` EXE выравнивать при пересборке лаунчера) |
| **Этап 2** | Порядок в списках и справочник «UWE vs RPU» | Заархивировать старые черновики и собрать обновляемый PDF для игроков | После Этапа 1 | **Выполнено** (`4` файла в архиве, PDF ~7 стр.) |
| **Этап 3** | «Закон Пустоши», карма и репутация | Починить Старейшину в Арройо, внедрить пилот полиции в Реддинге, связать репутацию с ценами и репликами | После Этапа 1 | Крупная волна |
| **Этап 4** | Навыки, экономика, Mutants Rising и 5 таймеров | Небоевые уровни 150-300%, слабые перки, патроны, оружие и механики MR, сон 5 скриптов в простое | После Этапа 3 (5 таймеров можно вынести отдельно) | Запланировано |
| **Этап 5** | Дальний ящик | Снятие брони с трупов, режим на движке C++ (`Fallout2_HD`), нейроозвучка 248 голов | Отложено до переработки экономики/ядра | Отложено |

*(Уже реализованное на `E:` в рамках `UWE-1.1.5-UNIFIED`, `WAVE2`, `WAVE3`, `BUGFIX-PACK`, `THROWING-PACK` и `LOCAL-STATS 5.1` сюда не дублируется: двери, Нью-Рино, подъём спутников и Трой, дробовики и очереди, двурежимная защита ОД, лежачие животные, метание и подбор, карта `1280x720`, аналитика `5.1`.)*

---

## Этап 1. Дочистка мелких хвостов

### 1.1. Боевые фразы у Ханов и в Сан-Франциско (`IDEA-014`)
- **Источники:** `mods/ecco_top_compat.dat::data\ai.txt`, `text\russian\game\combatai.msg`, `text\english\game\combatai.msg`, карта [UWE_115_BUGFIX_PACKAGE_MAP_RU.md](UWE_115_BUGFIX_PACKAGE_MAP_RU.md).
- **Что сделать:**
  1. Сверить с ванилью RPU реальные пропуски индексов: `Khan` / `Tough Khan` (`hit_head 1707..1709`) и `9` пакетов Сан-Франциско (`move 32127/32227/32427/32827/33027/33127`).
  2. Поправить границы `*_end` в `data\ai.txt` (не добавлять пустые заглушки в `combatai.msg` и не ломать канон `1C + Fargus` в `RU` / `EN`).
  3. Сохранить `COMBATAI.MSG #4` (Мисс Китти) под точечную трассировку при следующей сцене (в пакете `[Tough Citizen]` пропусков нет).
  4. Проверить братские двери (`ziwoddor`, `zilckdor`, `didoor`, `nidoor`): правок не вносить, пока ошибок в логах нет.
- **Проверка:** скрипт сверки всех `ai.txt` диапазонов против обоих `combatai.msg` (`EN`/`RU`), `engine_full_audit.py` (`0` блокеров), `test_balance_switch.py` (`21/21`).

### 1.2. Вычистка настроек (`ddraw.ini`, шаблоны `combat.ini` / `combat_ballistics.ini`, `gl_qol_interface.ini`)
- **Проверено на 2026-12-31:** внутри самих живых файлов дублей ключей в одной секции **нет** (`dups=[]`). Реальные мелкие расхождения:
  1. `Fallout2_Gameplay\ddraw.ini`: ключ `WorldMapSlots=21` указан в **двух разных секциях** (`L296 [Interface]` и `L596 [Misc]`). Перед удалением проверить по исходникам `E:\Projects\Fallout2_DevKit\repos\sfall`, какую секцию реально читает движок `sFall 5.1.5.1`, и убрать только лишнюю.
  2. `Fallout2_Gameplay\ecco_config\combat.ini` (`weapon_role_ai=1`) и `Fallout2_Gameplay\mods\combat_ballistics.ini` (`IgnoreCreatures..MinEnemyAP`): одинаковые ключи лежат на разных строках с разными комментариями относительно `balance_presets/rework_2026/` и `installer/release_defaults/Fallout2_Gameplay/`. Выровнять единый порядок и комментарии.
  3. `balance_presets/rework_2026/mods/gl_qol_interface.ini`: отличаются только переводы строк (`CRLF/LF`), текст идентичен. Привести к единому стандарту окончания строк.
  4. **Не трогать:** `fallout2.cfg` (`combat_difficulty=2`), `mods/rpg_balance_2026.ini` (`ClassicCombat=1` на живом ПК), `mods/gl_highlighting.ini`.
- **Проверка:** побайтовое совпадение шаблонов и чистый `diff` без дублей и лишних расхождений; обновление `checksums.json`, если изменится любой хешируемый файл в `E:`.

### 1.3. Три копии лаунчера и номер версии
- **Текущие расхождения (проверено на 2026-12-31):**
  - `E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe` (`24.87 МБ`, `9fff6e8b8260`, `1.1.5`);
  - `E:\FALLOUT Ult pjt\launcher_nextgen\dist\Fallout2_NextGen_Launcher.exe` (`24.86 МБ`, `50f2bb80b1ac`, старый `1.1.4 r3`);
  - `E:\FALLOUT Ult pjt\Fallout2_NextGen_Launcher.exe` (`126.33 МБ`, `25c0c187196f`, устаревший файл от 28.12);
  - `E:\FALLOUT Ult pjt\launcher_nextgen\version.json` = `1.1.3` vs `E:\Games\Fallout2_Ultimate\version.json` = `1.1.5`.
- **Что сделать:**
  1. Поднять `launcher_nextgen/version.json` до `1.1.5` (сверив дату и формат).
  2. Выровнять `launcher_nextgen/dist/` и `E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe` из одной чистой сборки PyInstaller (`excludes=['System']`, только по команде пересборки).
  3. Убрать устаревший 126-МБ файл в корне проекта в `Backups/` (не удалять молча, если на него нет жёстких ссылок в скриптах; сначала проверить поиском по репо).
  4. Проверить поведение `mods/rpu_russian_uncensored.dat`: на `E:` это каталог, а не архив `.dat` (убедиться, что переключатель языка в `launcher_nextgen/main.py` и упаковщики корректно работают с каталогом).
- **Проверка:** `verify_bundle()` / `preflight()` (без публикации), `unittest` лаунчера и апдейтера (`63+` тестов), совпадение SHA-256 живой и `dist/` копий.

---

## Этап 2. Порядок в списках и обновляемый справочник «UWE vs RPU»

### 2.1. Архивация старых черновиков `Docs/PATCH_INPUTS*.json`
- **Сейчас в `Docs/` лежат 6 файлов:**
  - `PATCH_INPUTS.json` (`1.1.3`, активно привязан к `check_patch_board.py`);
  - `PATCH_INPUTS_1_1_4.json`, `PATCH_INPUTS_1_1_4_DRAFT.json`, `PATCH_INPUTS_1_1_4_RC2.json`;
  - `PATCH_INPUTS_1_1_5.json` (устарел до `WAVE2`/`WAVE3`/`BUGFIX`/`THROWING`), `PATCH_INPUTS_1_1_5_AI.json`.
- **Что сделать:**
  1. **До** ротации доски `1.1.3 -> 1.1.5` не трогать `PATCH_INPUTS.json` и не ломать `tools/check_patch_board.py`.
  2. Переместить через `git mv` устаревшие файлы `1.1.4*` и `PATCH_INPUTS_1_1_5_AI.json` в `Docs/_archive_unused/2026-12/release_manifests/` и зарегистрировать каждую строку в [ARCHIVE_INDEX.md](_archive_unused/ARCHIVE_INDEX.md) (перед перемещением проверить поиском, не ссылается ли на них активный скрипт).
  3. При ротации доски на `1.1.5`: заархивировать закрытый `1.1.3` в [PATCH_ARCHIVE.md](PATCH_ARCHIVE.md), обновить единый `PATCH_INPUTS.json` до `1.1.5`, обновить [DOCS_INDEX.md](../DOCS_INDEX.md).
  4. Зафиксированные обзоры (`PRODUCT.md`, `PROJECT_MAP.md`, `README.md` из `DOCS_INDEX.md §3`) обновлять **только** при полной смене базового снимка (не посреди RC).
- **Проверка:** `py -B tools/check_patch_board.py` exit `0`, `0` битых ссылок в `DOCS_INDEX.md` и `ARCHIVE_INDEX.md`.

### 2.2. Обновляемый PDF-справочник «Чем UWE отличается от RPU» (`IDEA-017`)
- **Задача:** один большой, понятный для игрока файл PDF, который автоматически пересобирается из единого исходника при крупных обновлениях.
- **Проверенный инструмент на ПК:** в Python нет `weasyprint`/`reportlab`/`fpdf`, но на ПК установлены **Chrome** (`C:\Program Files\Google\Chrome\Application\chrome.exe`) и **Edge** (`C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`). Оптимальный путь без тяжёлых установок на `C:` -> генератор `Markdown -> HTML -> PDF` через `--headless --print-to-pdf`.
- **Структура документа (строго для игроков, без `FIX-XX` и имён файлов):**
  1. Коротко: что это за сборка и как выбрать режим (`Классический` / `Расширенный` / `UWE` vs `Классический EcCo`).
  2. Боевая система и ИИ (дальность, укрытия, стойка и манёвр, дробовики, очереди, лежачие цели, инициатива, спутники, спасение напарников).
  3. Метание, подбор и снаряжение (копьё, кол, обычные ножи, автосбор, кнопка подбора, индивидуальная перезарядка).
  4. Здоровье, медицина, выживание и экранные индикаторы (кровотечение, яд, бомба, сон, еда).
  5. Перки, трейты, навыки и баланс (обновлённые перки и трейты, что поменялось относительно RPU).
  6. Живой мир, города и кража (разнообразие жителей, случайные встречи, текущие правила кражи и планы).
  7. Графика, интерфейс, перевод `18+`, озвучка и программа запуска.
- **Источники правды:** `CHANGELOG_2026.txt`, `launcher_nextgen/ui/js/mods_data.js`, `Docs/MODS_CATALOG_VERIFICATION_REPORT_RU.md`, актуальные `INI`.
- **Ограничения:** чистый русский без воды и длинных/средних тире; без личной телеметрии и тестовых ключей; результат складывать в `Docs/` (единый исходник + скрипт сборки в `tools/`).

---

## Этап 3. «Закон Пустоши», карма и репутация

### 3.1. Исправление Старейшины в Арройо (`FIX-214`) и пилот полиции в Реддинге (`Q-OWNER-1`)
- **Готовые исходные карты (не дублировать, опираться на них):**
  - [WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md](WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md) (`52 882` Б, L0-L6, 24 проверки);
  - [MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md](MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md);
  - [IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md](IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md);
  - пункт `FIX-214` и `Q-OWNER-1-COMPAT` в [PLAYTEST_FIX_QUEUE_20261230_RU.md](PLAYTEST_FIX_QUEUE_20261230_RU.md).
- **Точные точки правки (проверены в коде):**
  - `standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl:2199` (`if (witness == 0) then return;`) -> провал карманной кражи без свидетеля уходит в ванильный бой;
  - `standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl:2229-2230` (`if ((phase == 3) and (pending_arrest_witness == 0)) then set_sfall_return(0);`) -> на 3-й фазе без отдельного охранника скрипт снова отдаёт ход ванильному бою.
- **Порядок реализации:**
  1. Сначала закрыть `:2199` и `:2229-2230`: у мирных и ключевых NPC за мелкую кражу сначала диалог, предупреждение, изъятие, минус к карме и репутации района (бой только при отказе, редком/дорогом предмете или злостном рецидиве).
  2. Совместимость с Морлис (`acmorlis.msg {151}`, `{302}`): исключить двойной перехват (ванильная реплика + системный диалог).
  3. Свидетели и задержка тревоги: считать таймер от реального расстояния (`tile_distance`) до ближайшего охранника (успел уйти с карты или скрыться -> погони нет, остаётся след в репутации).
  4. Временные патрули (`1..4` безымянных бойца, только в городах с законом, **не** в Арройо): через `gfade_out -> сцена -> gfade_in`; **не** клонировать именных шерифов; обязательный `destroy_object` при откупе, тюрьме или выходе с карты.
  5. Пилот в центре Реддинга по готовой карте (владелец, представитель шерифа, штраф/взятка, камера, гарантированный выход, повторные нарушения, старые сейвы).
  6. После пилота: перенос на остальные крупные города (Волт-Сити, НКР, Нью-Рино, Ден, Кламат, Модок, Сан-Франциско) с уникальными правилами под тип поселения и защитой арен/рингов.
- **Отдельно (не мешать в первую волну полиции):** нелетальные драки (`1 HP KO`) с белым списком сброса враждебности.
- **Проверка:** сценарные проверки в `tools/`, `audit_gvar_strict.py`, `engine_full_audit.py`, контроль отсутствия висячих временных NPC в сейвах.

### 3.2. Карма и репутация городов (`Q-REP-KARMA` / `IDEA-005`)
- **Точки правки:** `tools/_pbs_fork/gl_pbs_barter.ssl`, `ecco_config\barter.ini`, реплики `float_msg` (по шаблону перехвата `HOOK_STDPROCEDURE` из `IDEA-007`).
- **Что сделать:**
  1. Мягкие городские модификаторы цен `+-10..15%` от `GVAR_TOWN_REP_*` и `GVAR_PLAYER_REPUTATION` (разделить по характеру города: Волт-Сити/Арройо/НКР/Модок наказывают за плохую репутацию; Ден и Нью-Рино терпимы к низкой карме).
  2. Жёсткий инвариант анти-арбитража: `SELL MaxPriceCoef < BUY MinPriceCoef` на всех крайних значениях.
  3. Редкие фразы `float_msg` от 1-2 ближайших жителей с кулдауном (уважаемый герой / вор / злодей), связать с `FIX-214`.
  4. Путь отмыться: добрые квесты и оплаченные штрафы из Этапа 3.1.
  5. На перспективу (связка с `Replayability Pack`): редкие встречи с охотниками за головами при очень низкой карме (`HOOK_ENCOUNTER arg0=0`).
- **Проверка:** юнит-модель крайних значений цен (`SELL < BUY` на `-1000..+1000`), `deep_balance_audit.py`, `engine_full_audit.py`.

---

## Этап 4. Навыки, экономика, Mutants Rising и 5 таймеров

### 4.1. Небоевые навыки и перки (`Q-OWNER-2`)
- **Готовые источники:** [MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md](MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md), [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md), [UWE_115_SYSTEMS_RU.md](UWE_115_SYSTEMS_RU.md), [UWE_115_QUESTS_RU.md](UWE_115_QUESTS_RU.md).
- **Две раздельные категории (сначала составить короткую карту внедрения по этим 4 файлам):**
  1. Постоянные мировые механики: ступени `150/200/250/300%` для небоевых навыков; `Traps` + `Light Step` на полевых минах/капканах; оживление слабых перков (`Mental Block`, `Empathy`, `Presence`, `Mr. Fixit`, `Medic` и др.); `Repair` (разбор хлама поверх `gl_pbs_craft`); `Outdoorsman` (`HOOK_ENCOUNTER arg0=1`); `Lockpick` (тихий vs громкий); `Science` (скриптовые терминалы); `19` иконок из Nevada.
  2. Квестовые и сценовые выходы (`16` сцен + `10` правил): сначала правка технических поломок, затем `1-3` логичных выхода по `SPECIAL`/навыкам с проверкой всей цепочки флагов (`GVAR`/`LVAR`).
- **Не делать:** бросок камня для отвлечения (ломает мирный ИИ RPU).

### 4.2. Экономика патронов и крышек (`MR-ECON`)
- **Точки:** `ecco_config\loot.ini`, `ecco_config\barter.ini`, контейнеры/пачки патронов.
- **Что сделать:** на базе собранной статистики `LOCAL-STATS` аккуратно урезать размеры пачек патронов (`qty`) и оценить дефицит крышек, чтобы Бартер и репутация (Этап 3.2) реально влияли на прохождение, без удушения игрока на старте.

### 4.3. Контент и механики из `Mutants Rising` (`IDEA-003`, `IDEA-006..013`)
- **Подтверждённые доноры на диске:**
  - `E:\Games\FALLOUT_COLLECTION\Games\Fallout_Mutants_Rising\MutantsRising-RU`;
  - `D:\Games\Fallout_Nevada_Sonora\Fallout_Mutants_Rising_v1.0.1.zip`;
  - `D:\Games\Fallout_Nevada_Sonora\Fallout_Nevada_Extended_HD_v2.0.3.4.exe`;
  - `D:\Games\Fallout_Nevada_Sonora\Fallout_Sonora_v1.16.4_Complete.zip`.
- **Готовые источники:** [MR_TECH_STUDY_PART1_CORE_RU.md](MR_TECH_STUDY_PART1_CORE_RU.md), [MUTANTS_RISING_FINDINGS_AND_PLAN.md](MUTANTS_RISING_FINDINGS_AND_PLAN.md), `Agent_Bridge/MR_Deep_Tech_Study/scripts_index.csv`.
- **Порядок работ:**
  1. Заход 2 изучения MR (`IDEA-013`): разобрать окно `zcfairy.int` (`24` вызова кнопок) и `89` скриптов с `save_array`/`load_array`.
  2. Полный аудит оружия MR (`IDEA-003`): разобрать `.pro`, арт, анимации, звуки, канон 1998 и баланс под EcCo/UWE (метательные, холодное, пика Теслы, копьё с динамитом, бумеранг); позже повторить такой же отбор для Sonora и Nevada.
  3. Выборочные механики под `sFall 5.1.5.1`:
     - живой журнал сообщений и мысли героя (60-80 строк, градации провала, подавление спама);
     - `IDEA-006`: подмена артов карты мира по сюжетным событиям (`fs_copy` + `art_cache_clear`);
     - `IDEA-007`: перехват реплик жителей хуком без правки сотен диалогов;
     - `IDEA-008`: интерактивные объекты на земле по клику;
     - `IDEA-009`: проверка проходимости открытых дверей (`LIST_SCENERY`, сверить с `fo2tweaks`);
     - `IDEA-010`: запрет сна в опасных зонах и ролики на карте мира (`type=2`);
     - `IDEA-011`: точечный тест совместимости опций `ddraw.ini`/`f2_res.ini` (кроме отклонённого `DontTurnOffSneakIfYouRun=1`);
     - свечение оружия в руке (`gl_Tesla_Lance_Glow`), точный расход патронов (`gl_ammopa`), примеры лифтов/книг.
  4. **Правила надёжности (`IDEA-012`):** ноль прямых записей `0x400000+`, события вместо постоянных циклов, `critter_inven_obj2`, переменные `set_sfall_global <= 8` символов / `save_array` вместо расширения `VAULT13.GAM`.
  5. **Точно не берём:** мемные предметы, `240` чужих голов Элко, общие `.msg` целиком, `Small Frame` со штрафом `-20` фунтов, `DontTurnOffSneakIfYouRun=1`.

### 4.4. Оптимизация 5 фоновых таймеров (`set_global_script_repeat` под `120 FPS`)
- **Причина:** `sFall 5.1.5.1` (`ScriptExtender.cpp:644-667`) считает кадры, а не секунды. На `120 FPS` `repeat(2)` даёт до `60` вызовов/с, `repeat(10)` до `12`/с, `repeat(20)` до `6`/с. Все 5 скриптов можно перевести на динамическое усыпление (`0 <-> N`):
  1. `tools/gl_uwe_travel_recovery.ssl`: `type=2`, поднять `repeat(2)` -> `repeat(10..15)` (проверить границу `dt > 2 * ONE_GAME_HOUR` на высокой скорости карты мира).
  2. `tools/gl_survival_rest.ssl`: держать `repeat(0)` при пустой `food_queue`; включать только при отложенной еде и гасить обратно, перенеся сброс `NAG_CHAS` полностью в `mode_changed`.
  3. `tools/gl_companion_revive.ssl`: держать `repeat(0)`, когда нет лежащих напарников (`len_array(downed_turns) == 0`), будить при падении; аккуратно сохранить детекцию окончания сна в отеле (`hotel_clock` / `410169`) через `HOOK_GAMEMODECHANGE` / `HOOK_RESTTIMER`.
  4. `tools/gl_highlighting.ssl`: держать `repeat(0)`, когда подсветка выключена и нет боя; будить в `KeyPressHandler` / `GameModeChangeHandler` (обновить комментарий `~3/sec`).
  5. `tools/gl_status_bleeding.ssl`: закэшировать `msg_s(110/112/115/116)` при загрузке; сразу выходить из `prune_bombs`/`sync_live_bombs` при пустом списке; усыплять `repeat(0)`, когда нет раны, яда, бомб, `cand_valid` и `get_perk_owed == 0` (перенести страховку редких промоток времени в `map_enter`/`GAMEMODECHANGE`/`RESTTIMER`).
- **Проверка:** компиляция `compile.exe -p -q -s -Iheaders -O2`, юнит-тесты срабатывания пробуждения/засыпания, `engine_full_audit.py` (`0` блокеров).

---

## Этап 5. Дальний ящик (отложено, не в ближайшие волны)

1. **Снятие брони с трупов (`EXT-LOOT-ARMOR`, `DEFERRED`):** не отменено окончательно. Вернуться после переработки экономики (Этап 4.2), чтобы продумать износ, вес, цену скупки и защиту от слома баланса EcCo.
2. **Режим на новом движке C++ (`E:\Games\Fallout2_Ultimate\Fallout2_HD\dustlight.exe`):** отложен до стабилизации `Fallout2_Gameplay`. При возврате проверить перенос CE-флагов из MR (`perk_carryover`, `fast_ammo_load`, `move_landing_marker`, `party_loot_and_barter`, `walk_when_sneaking`, `melee_move_and_attack`, `expand_barter_window`, `emit_light`) и `2560x1440` `scale=2`.
3. **Озвучка 248 говорящих голов (`VaultVox`, опциональный пакет):** по [TALKING_HEAD_PIPELINE.md](TALKING_HEAD_PIPELINE.md) (`22050 Hz Mono ACM` + `.lip` + клонированные голоса 1998, отдельные архивы под RU/EN).

---

## Правило сопровождения карты

- **Закрытый нюанс по клавише `G` (`DEC-006`):** в `FIX-217`/`FIX-219` `QuickPickup` переведён на `Hotkey=0` (кнопка HUD, клавиша `G` оставлена `party_orders.ini`); осталось синхронизировать текст пользовательского гайда [UWE_VS_RPU_GUIDE_RU.md](UWE_VS_RPU_GUIDE_RU.md) (`DEC-022`).
- Новые идеи и варианты фиксируются в [IDEAS_BACKLOG.md](../IDEAS_BACKLOG.md), решения и открытые вопросы в [DECISIONS_AND_QUESTIONS.md](DECISIONS_AND_QUESTIONS.md), факты выполнения в `Fallout.md §0` (5-строчный паспорт), `NEXT_PATCH.md`, `PATCHES_REGISTRY.md` и `MASTER_CHANGELOG.md`.
- Не включать в публичную поставку `patch098.dat`, `patch099.dat`, `UWE_Analytics/`, сейвы, ключи и личные настройки.
