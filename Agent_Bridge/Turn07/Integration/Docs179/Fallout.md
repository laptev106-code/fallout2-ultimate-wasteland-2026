# PRODUCT BLUEPRINT & MASTER ROADMAP
# Fallout 2: Ultimate Wasteland Edition (2026)

> 🧭 **ГЕНЕРАЛЬНАЯ КАРТА ПРОЕКТА И ФИЛОСОФИЯ СБОРКИ:** [PROJECT_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/PROJECT_MAP.md)  
> ⚡ **АРХИТЕКТУРНЫЙ СТАНДАРТ И ДИЗАЙН-КОДЕКС ЛАУНЧЕРА:** [LAUNCHER_ARCHITECTURE_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/LAUNCHER_ARCHITECTURE_MAP.md)  
> ☢️ **ГЕНЕРАЛЬНЫЙ КОДЕКС ЛОРА И КАНОНА 2241 ГОДА:** [FALLOUT_LORE_CANON.md](file:///E:/FALLOUT%20Ult%20pjt/FALLOUT_LORE_CANON.md)  
> 📋 **РЕЕСТР РУЧНЫХ ПРАВОК И МОД-ФИКСОВ (FIX-01..FIX-170+):** [PATCHES_REGISTRY.md](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md)  
> 📜 **ПОЛНЫЙ ПОДРОБНЫЙ ЧЕНДЖЛОГ (ДОБАВЛЕНО / ИСПРАВЛЕНО):** [MASTER_CHANGELOG.md](file:///E:/FALLOUT%20Ult%20pjt/MASTER_CHANGELOG.md)  
> 🏛️ **АРХИТЕКТУРНЫЙ АУДИТ И ДЕРЕВО СКИЛЛОВ:** [AUDIT_FALLOUT_MODDING_ARCHITECTURE.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/AUDIT_FALLOUT_MODDING_ARCHITECTURE.md)  
> 🔬 **МАТРИЦА ЗАИМСТВОВАНИЯ И РАСШИРЕНИЯ КОНТЕНТА ФОКСА:** [FOXX_PORTING_AND_EXPANSION_MATRIX.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md)  
> ⚠️ **ОБЯЗАТЕЛЬНАЯ ДИРЕКТИВА АГЕНТА:** При любой разработке, добавлении модов, правке диалогов, скриптов и сборке инсталлятора агент ОБЯЗАН строго ссылаться и руководствоваться принципами и каталогом из [PROJECT_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/PROJECT_MAP.md). Никакого наваливания мусора, строгий канон, баланс и закрытый цикл проверки.

---

## 0. Inter-Agent Communication Bridge (Мост синхронизации всех чатов)

> 📡 **ПРАВИЛО СИНХРОНИЗАЦИИ:** Перед началом работы каждый агент (Основной чат и Вспомогательный чат) ОБЯЗАН прочитать этот журнал и свериться с [PATCHES_REGISTRY.md](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md), чтобы видеть актуальный статус и не дублировать задачи!

### Журнал обмена статусами (Live Sync Log):

- **2026-12-17 · FIX-179 · Синхронизация мастер-артефактов.**
  - Синхронизация 8 бинарных копий мастер-проекта с фактическим Gameplay без изменения профилей. Три DAT: dynamic_theft, npc_variety, tactical_encounters. Пять INT-копий: gl_pbs_steal (DYN_BLK1), gl_highlighting и gl_qol_interface (победители qa_phase4_input), gl_laststand в tools и в каталоге мода. ecco_top_compat уже идентичен в мастере, Gameplay и rework_2026; версия Бальтаза FIX-177 сохранена. Заметки FIX-178 сохранены без переписывания. Сейвы не читались и не менялись. Миррор INT не доказывает актуальность SSL; SHA и откат: Agent_Bridge/Turn07/Integration/MasterSync/sync-rollback.

- **2026-12-17 · FIX-178 · Очистка пользовательского журнала `CHANGELOG_2026.txt` и UI лаунчера от `FIX-XX`, технических правок и дублей.**
  - Переписан [CHANGELOG_2026.txt](file:///E:/FALLOUT%20Ult%20pjt/CHANGELOG_2026.txt) (`17 746` Б вместо `127 КБ`): оставлены только актуальные игровые исправления (включая Модок/Бальтаза `FIX-177`, Арройо Нагора, `FLAG_MULTIHEX`) и финальное состояние механик (`Медицина V2`, `Воровство`, `Тактика`, `Разнообразие NPC`, `Живые голоса`, `QoL/Подсветка`) для `Fallout2_Gameplay` и `Fallout2_HD`, без `FIX-XX`, правок лаунчера и промежуточных итераций.
  - Из [mods_data.js](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/js/mods_data.js), [index.html](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/index.html) и [i18n.js](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/js/i18n.js) убраны внутренние номера `FIX-151/170/63/104` и старые счётчики тестов, а в карточке медицины поправлен таймер нокаута на `3+EN/2` (по `companion_revive.ini`).
  - Вся полная хронология `FIX-01..FIX-178` сохранена в `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md` и `Fallout.md`, а в `GEMINI.md` добавлено правило разделения пользовательского и инженерного журналов. Синхронизированы все копии, пересобран `Fallout2_NextGen_Launcher.exe` и обновлён `release_baseline.json`.
- **2026-12-17 · FIX-177 · Фикс диалога Балтаза с ружьём Джонни (`mcbaltha.ssl`/`mcbaltha.msg`, `Gameplay` и `HD`) + правило цепочек состояний.**
  - Исправлена регрессия `FIX-151` в `Node002` ([mcbaltha.ssl](file:///E:/FALLOUT%20Ult%20pjt/tools/mcbaltha.ssl)): возвращено взаимное исключение `else if` перед `{172}` (версия о гибели Джонни в колодце больше не появляется, если `node_25` или `jonny_spoken` активны); в `talk_p_proc` и `Node996` добавлена защита `gave_jonny_gun and (node_25 == false)`, чтобы Балтаз не входил в траурную `Node004` после того, как узнал о живом сыне.
  - Добавлен спокойный возврат ружья в `Node030` (при `node_25`) и `Node031` (дома в `Node027`) с одноразовой наградой (`+2` кармы, `+2` репутации Модока, `+50 XP`, `25` монет) без отката Пип-Боя; добавлены строки `{5003..5006}` в RU (`CP1251`) и EN (`Latin-1`) `mcbaltha.msg`.
  - Скомпилированы обе версии (`-DECCO_BUILD` `23 970` Б в `ecco_top_compat.dat` для `Gameplay`, без `ECCO_BUILD` `17 182` Б в `rpu_russian_uncensored.dat` для `HD`), восстановлен случайно затёртый `pack_dat.py` `resurrection_interface.dat` (`731 512` Б), обновлены `checksums.json` (`127/127 OK`) и пересобран `Fallout2_NextGen_Launcher.exe`.
  - В [GEMINI.md](file:///E:/FALLOUT%20Ult%20pjt/GEMINI.md) и `fallout2-modder/SKILL.md` добавлен обязательный `State-Chain & Mutual-Exclusion Gate` для всех правок квестов/диалогов.
- **2026-12-17 · FIX-176 · Устранение сильных лагов в `Fallout2_Gameplay`: сброс NVIDIA DRS `FRL=60`, `f2_res.ini REFRESH_RATE=60` и починка чтения `fpsLock` в лаунчере.**
  - **Диагностика (`sfall-FAQ.txt`, NVAPI, `ddraw.ini`/`f2_res.ini`, процессы Windows):** выявлены две причины тормозов: (1) в `E:\Games\Fallout2_Ultimate\launcher_config.json` (`fpsLock="60"`), `f2_res.ini` обоих профилей (`REFRESH_RATE=60`) и активном профиле NVIDIA DRS (`0x10835002 = 60`) был включён драйверный ограничитель кадров 60 FPS — по `sfall-FAQ.txt` (`Fallout is noticeably lagging in DX9 graphics modes`) и `Graphics.cpp` (`Present()` в `Unlock`/`SetEntries`/`Refresh`) ограничитель драйвера тормозит каждый вызов `Present()`; (2) `LauncherBridge.read_config()` в [main.py](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/main.py#L877-L880) ошибочно перезаписывал `cfg["fpsLock"]` значением `f2_res.ini` `REFRESH_RATE=60`. Дополнительно в фоне во время теста была запущена `StardewModdingAPI` (`335–336` модов, `208–233% CPU` на 4-ядерном Xeon, блокировавшая создание D3D9-устройства при параллельном старте).
  - **Что исправлено:** в [main.py](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/main.py) убрано чтение `REFRESH_RATE` в `fpsLock`, в `enforce_hardware_thermal_guards()` и `_apply_config()` зафиксирован `REFRESH_RATE=0`, в [index.html](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/index.html) / [i18n.js](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/js/i18n.js) добавлены явные пометки для `0` (`Рекомендуется · sFall FAQ`) и `60` (`может вызывать лаги DX9`), в `E:\Games\Fallout2_Ultimate\launcher_config.json` выставлен `fpsLock="0"`, в обоих `f2_res.ini` — `REFRESH_RATE=0`, профиль NVIDIA DRS `0x10835002` сброшен в `0`. Пересобран [Fallout2_NextGen_Launcher.exe](file:///E:/Games/Fallout2_Ultimate/Fallout2_NextGen_Launcher.exe) (`122 667 083` Б) и обновлены теги инсталлятора (`FIX-176`).
- **2026-12-17 · FIX-175 · Аудит квестов под Медицину V2 и починка ЭЛТ-эффектов / 6 каналов мини-ТВ лаунчера.**
  - Проверены 1500+ `.ssl` исходников RPU (`SKILL_DOCTOR`, `SKILL_FIRST_AID`, `SKILL_REPAIR`, `DAM_CRIP_*`, `use_obj_on_p_proc` с медикаментами): все квестовые проверки кроме двух браминов (`mcbess.ssl` и `ncangbra.ssl`) вызывают `script_overrides`; оба `FLAG_MULTIHEX` случая уже закрыты в `FIX-174`.
  - По результатам двойного аудита починен лаунчер: отвязаны ЭЛТ-анимации (`crt.css`, `authentic-crt.css`, `app.js`) от системного `prefers-reduced-motion` при `MinAnimate=0` в Windows (`crtMode` и `pipboyMotion` теперь сохраняются в `launcher_config.json` через `LauncherBridge.save_panel` и не обнуляются при выходе из `pywebview`); убран 2-слойный SVG+PNG бутерброд из мини-ТВ (`index.html`, `pipboy-tv.css`), сгенерированы отдельные прозрачные `256x256` PNG [vault_boy_saves.png](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/assets/vault_boy_saves.png) и [vault_boy_changelog.png](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/assets/vault_boy_changelog.png), возвращены мягкое свечение, зерно `tuner-rf-grain.png` и вспышка `.crt-channel-zap` при смене вкладок, исправлен ярлык `Запуск Лаунчера.lnk`.
  - Пересобран [Fallout2_NextGen_Launcher.exe](file:///E:/Games/Fallout2_Ultimate/Fallout2_NextGen_Launcher.exe) (`122 667 816` Б, SHA-256 `0444CE8E...`), обновлены версии в `installer\setup_script.iss` / `info_before_*.txt` (`FIX-175`), проверены рендер 6 вкладок в Edge headless (с эмуляцией `prefers-reduced-motion: reduce`), `EXE_ASSETS_PARITY=OK`, `verify_integrity` (`127/127 OK`), `engine_full_audit` (`46/46` x2), тесты апдейтера/пулов и `release_baseline.json` (`v1.1.0`).
- **2026-12-17 · FIX-174 · Починка лечения `FLAG_MULTIHEX` существ (`gl_pbs_healing_skills.ssl` + `gl_companion_revive.ssl`, брамин Босс в Модоке).**
  - Исправлена ошибка в `qa_near` ([gl_pbs_healing_skills.ssl](file:///E:/FALLOUT%20Ult%20pjt/tools/_pbs_fork/gl_pbs_healing_skills.ssl#L186-L195)) и `before_actual_rescue` ([gl_companion_revive.ssl](file:///E:/FALLOUT%20Ult%20pjt/tools/gl_companion_revive.ssl#L228-L236)): проверка дистанции `tile_distance_objs(user, target) > 1` не учитывала `FLAG_MULTIHEX` (`0x800`), из-за чего вплотную к брамину Боссу/Бесс (`tile_distance_objs == 2`, по `object.cc` движка `objectGetDistanceBetween == 1`) Доктор всегда выдавал отказ `{126}` («Подойдите ближе: цель должна быть рядом и на том же уровне»).
  - Добавлен расчёт `max_dist := 1 + (FLAG_MULTIHEX у user) + (FLAG_MULTIHEX у target)` (как в `sfall.h:distance_objs`), пересобран `qa_medicine_nagor_revive.dat` (`50 084` Б, SHA-256 `355c9e437de04f29...`), обновлены `checksums.json` (`127/127 OK`, тройная сверка с `Fallout2_NextGen_Launcher.exe` `122 516 416` Б) и `release_baseline.json` (`v1.1.0`).
  - Проверены `engine_full_audit.py` (`46/46 GREEN` оба профиля) и загрузка `mods\qa_medicine_nagor_revive.dat : Done.` в `sfall-log.txt` (живой захват окна D3D9 в `verify_engine_launch.py` не прошёл из-за параллельно открытой `Stardew Valley`; ждёт живого теста у Бесс в Модоке).
- **2026-12-17 · FIX-173 · Релизный префлайт `v1.1.0`: починка `checksums.json` (`127/127 OK`) и актуализация текстов инсталлятора.**
  - Устранено расхождение в `checksums.json` после `FIX-171`: обновлена сумма `Fallout2_HD/mods/mods_order.txt` и добавлен `Fallout2_HD/mods/arroyo_nagor_fix.dat` (`127` записей), синхронизированы `E:\Games\Fallout2_Ultimate\checksums.json`, `launcher_nextgen\checksums.json` и встроенный ресурс в пересобранном `Fallout2_NextGen_Launcher.exe` (`122 517 653` Б, SHA-256 `92E82D5F...`).
  - Актуализированы [setup_script.iss](file:///E:/FALLOUT%20Ult%20pjt/installer/setup_script.iss) (`v1.1.0 (FIX-173)` / `1.1.0.173`, описание выбора движка `Dustlight CE` / `sFall`), `info_before_ru/en.txt` и `info_after_ru/en.txt` (`127` контрольных сумм вместо `33`, убран устаревший маркер `Open Beta v1.0 FIX-135` и уже внедрённый `npc_variety` из списка будущих планов).
  - Подтверждены: `CHECKSUMS_TRIPLE_PARITY=OK`, `verify_integrity` `127/127` (`overall: ok`), `check_smart_health` (`can_launch=True`, `0` чужих модов), холодный старт `Fallout2_NextGen_Launcher.exe` (`4s`), `engine_full_audit` (`46/46` x2) и свежий `release_baseline.json` (`v1.1.0`).
- **2026-12-17 · FIX-172 · Переключатель движка `Dustlight CE` / `sFall 5.1.5.1` для профиля `Canon / Clean` прямо на главном экране лаунчера.**
  - В карточку `CANON / CLEAN (КЛАССИКА)` на главном экране (`launcher_nextgen/ui/index.html`, `components.css`, `app.js`, `i18n.js`) добавлен двуязычный переключатель движка `Dustlight CE` (DX11 динамическое освещение, мягкие тени, тёмные ночи `Ctrl+F7` и поддержка HD-пака 2x/3x/4x `Ctrl+F8`; по умолчанию) / `Classic sFall 5.1.5.1` (подсветка по Shift, автоперезарядка, автодвери и полные sFall-ветки Нагора) с пояснением компромиссов под кнопками и автосохранением в `launcher_config.json` (`hdEngine`).
  - В `launcher_nextgen/main.py` (`read_config`, `_apply_config`, `launch_profile`) поддержан ключ `hdEngine` (`"dustlight"` / `"sfall"`), синхронизированы UI-исходники и `launcher_config.json` в `E:\Games\Fallout2_Ultimate`, пересобран `Fallout2_NextGen_Launcher.exe` (`122 517 541` Б, SHA-256 `19EF0429...`).
  - Проверены `node -c`, маршрутизация `LauncherBridge.launch_profile('hd')`, живой запуск EXE (4s), `engine_full_audit` (`46/46 GREEN` оба профиля), `verify_engine_launch.py` (`Fallout2_HD` `dustlight.exe` + `fallout2.exe`, `Fallout2_Gameplay` `fallout2.exe` — все `[PASS]`), `test_update_signatures.py` (`20/20`), `test_updater_resume.py` (`8/8`) и `test_npc_variety_pools.py` (`40/40`), обновлён `release_baseline.json` (`v1.1.0`).
- **2026-12-16 · FIX-171 · Перенос чистых квестовых/диалоговых фиксов в `Fallout2_HD` (`Canon / Clean`) без `EcCo` и медицины.**
  - Из `qa_medicine_nagor_revive.dat` выделен и перенесён в `Fallout2_HD\mods\rpu_russian_uncensored.dat` (+ `arroyo_nagor_fix.dat` поверх `english_female_dialog_fix.dat` в `Fallout2_HD\mods\mods_order.txt`) чистый фикс клонирования/спасения Нагора и Дымка (`acnagor.int`, `acdog.int`, `argarden.int`, `acnagor.msg` RU/EN `dialog` и `dialog_female`) без скриптов медицины, отдыха и нокаута напарников.
  - Синхронизированы в `Fallout2_HD\mods\rpu_russian_uncensored.dat` `6` чистых недостающих `.msg` паритета `dialog_female`/LipTag (`vcmclure`, `acmynoc`, `dcmom`, `vcstark`, `dcvic`, `ncalgern`); подтверждено наличие `FIX-151` (Модок) и `vcconnar.int` (`FIX-147`) в HD; `4` файла с двойным `{{` в `GP` (`hczaius`, `ncwritee`, `rcascgrd`, `vcrandal`) намеренно не переносились.
  - Прогнаны `engine_full_audit.py` (`46/46 GREEN` оба профиля, `L8_CANON_ISOLATION` PASS) и `verify_engine_launch.py` (`Fallout2_HD` `[PASS]`, `sfall-log.txt` грузит `rpu_russian_uncensored.dat` и `arroyo_nagor_fix.dat`), переснят `release_baseline.json` (`v1.1.0`).
- **2026-12-16 · Предрелизная готовность v1.1.0 (после технического аудита `UWE_technical_audit_16`).** Обновлена карточка `survival_medicine_revive` в `mods_data.js` до `v2.0 (FIX-170 · Тест)`, внесены технические правки в `launcher_nextgen/main.py` (`_settings_dir` для работы при установке только `Fallout2_HD`), `installer/setup_script.iss` (`[Dirs]` для `DATA\sound\sfx`), `tools/switch_balance_preset.py` (защита секций `FIX-170` в `misc.ini`) и `tools/pack_qa_medicine_revive.py`; пересобран `Fallout2_NextGen_Launcher.exe` (`123 547 454` Б, SHA-256 `A42461BE0BE3F377...`, синхронизирован в оба корня), обновлены `release_baseline.json` и `version.json` под финальную `v1.1.0`. Все автотесты зелёные (`engine_full_audit` `46/46` x2, `test_npc_variety_pools` `40/40`, `test_update_signatures` `20/20`, `test_updater_resume` `8/8`, `checksums.json` `126/126`). Сборка готова к упаковке в `Setup_Fallout2_Ultimate_2026.exe` по команде пользователя.
- **2026-12-16 · ПЛАН (v1.1+) · «Слух врагов, тревога по звуку выстрелов и тихие убийства» (`Fallout.md` §7 п.21).** Зафиксирована новая глобальная механика к глубокой проработке: эмуляция слышимости выстрелов/взрывов по гексам, реакция ближайших союзников одной команды без «агра всей карты через стены» и полноценная работа `Sneak` / тихих убийств. Пока только идея в плане до завершения теста медицины и Нагора.
- **2026-12-16 · FIX-170 · Медицина V2 (`qa_medicine_nagor_revive.dat` + `qa_ecCo_apcost_fix.dat`), фикс `updater.py`, перевод QA-сборки в основную `E:\Games\Fallout2_Ultimate` (v1.1.0) и подготовка дистрибутива.**
  - **Медицина V2 (`[ТЕСТИРУЕТСЯ]`):** боевая Первая помощь через Skilldex за `2 ОД` (крит `x1.5`, потолки `50/65/75%`, кровотечение `1-3 HP` при критпровале, наборы `47/408/91/409` запрещены в бою), суточный лимит только на XP (`25/50`), ступени HP (`FA 6-32`, `Doctor 3-16`), усталость Доктора по `EN` врача (`2/3/4`) только за прирост HP со сбросом после одного непрерывного сна `>= 6 ч` или в 4 платных ветках гостиниц, закрытие дыр нокаута напарников (таймер `get_uptime()`, `Overkill 50/50%`, `Elem 25/25%`, `Doctor >= 25` для глубины `16+`), штраф стимпаков `+0/+2/+4 ОД` в едином владельце `gl_pbs_apcost.int` и инициализация 47 исходных картных наборов с `0` зарядов.
  - **Продвижение сборки и апдейтер:** исправлена нормализация коротких/кириллических путей (`Path.resolve()`) и бэкап `.ini` в `launcher_nextgen/updater.py` (`test_update_signatures.py` `20/20`, `test_updater_resume.py` `8/8`); в `main.py` расширен `canon_excluded`; QA-профиль переведён в `E:\Games\Fallout2_Ultimate` (`rework_2026`, `checksums.json` `126` записей, `Docs`, `launcher_nextgen`, `engine_full_audit` `46/46` на обоих профилях, `test_npc_variety_pools` `PASS`).
- **2026-12-16 · FIX-169 · `[ТЕСТИРУЕТСЯ]` Медицина, отдых, еда, квест Нагора и нокаут напарников (`qa_medicine_nagor_revive.dat`, `43 527` Б — в закрытой QA).**
  - Собрано, проверено в статическом аудите Astra 6 (`turn_04_codex_fixes_and_recheck.md`: `engine_full_audit` 46/46, `npc_variety` 44/44, VFS 17/17, 19/19 ночлег) и упаковано в `E:\Games\Fallout2_QA_Recheck_20261215\Fallout2_Gameplay\mods\qa_medicine_nagor_revive.dat`: полевой отдых `<= 25%` (`RESTMODE_NO_HEALING` + `HOOK_RESTTIMER`), еда `<= 70%` (`HOOK_DRUGSEFFECT` с очередью `627/628`), ночлег `100%` (Кламат + Реддинг), стимпаки дороже на покупку (`300/550`, продажа по старой базе `150/350` + `reduce_drugs_percent=65`), `First Aid`/`Doctor` от `EN` (`3/4/5` и `2/3/4`, пороги травм `60/50/30` и глаз `75/65/45`), фикс Нагора/Дымка (`0x44`, спасение `100 XP`, `CH >= 6`, женские `.msg`) и `gl_companion_revive.ssl` (нокаут `1 HP`, защита AI, поднятие только после боя).
  - Добавлен постер и карточка-тумблер `[ТЕСТИРУЕТСЯ]` в лаунчер (`survival_medicine_revive`). Ожидает ручного прогона в `fallout2.exe` перед переносом в живую сборку.
- **2026-12-14 — FIX-152–157:** Локальный лаунчер и автообновление прошли проверку на Windows; уточнены каталог, настройки и два профиля сейвов. Исходная установка и публичный релиз не менялись. [Отчёт QA](Docs/LAUNCHER_QA_REPORT.md).
- **2026-12-14 · FIX-151 · Исправление тупиков квеста Модока / Фермы Призраков и выделение Джонни (`mcjo`, `mcvegeir`, `mcjonny`, `mcbaltha`, `mcchild`, `[ТЕСТИРУЕТСЯ]`).**
  - **Диагностика и причины затыков:** (1) В пещерах под Фермой Призраков сидит **Джонни** (`mcjonny`, сын Бальтаза), а пропавший фермер **Карл** (`mckarl`) бежал в Дыру; (2) Джо (`mcjo`) давал только враждебный вариант с заложником `{289}` и не принимал послание Вегейра в `Node000`/`Node001`/`Node003`, если игрок обошёл стартовый квест фермы; (3) Вегейр (`mcvegeir`) блокировал весь диалог заглушкой-флоатером до доставки письма, давал расплывчатый отказ `Node033` без пояснения условия мира и не позволял повторно переспросить, что случилось с фермером; (4) Бальтаз (`mcbaltha`) после `node_25` блокировал торговлю и крафт EcCo заглушкой `{240}` и требовал `PE >= 6` при старте; (5) на карте `gstcav2.map` 3 мальчика ушельцев (`mcchild`) делили один спрайт `nachld` (idx 27) с Джонни.
  - **Что исправлено (`tools/{mcjo,mcvegeir,mcjonny,mcbaltha,mcchild}.ssl`, `rpu_russian_uncensored.dat`, `ecco_top_compat.dat`):**
    - `mcjo.ssl` / `mcjo.msg`: сохранён `HEAD_JOMOD (27, 7)`, добавлен приём послания `{171}/{172}` в `Node000`/`Node001`/`Node003`, мирная ветка про Джонни (`{5000}` -> `Node070b`/`Node070p`), напоминание о фермере `{5003} -> Node089` и возврат из `Node089` в `Node003`.
    - `mcvegeir.ssl` / `mcvegeir.msg`: сохранены `HEAD (28, 14)` и разделение EcCo/HD (`#ifdef ECCO_BUILD`), снята блокировка диалога при недоставленном письме (`Node036`), добавлен вопрос «Напомни, что случилось с тем фермером...» (`{5001} -> Node037` без явных спойлеров), добавлена ветка вопроса про мальчика (`{5007} -> Node038`, строго при `jonny_known`, т.е. после встречи с ним в пещере) с лорным объяснением Вегейра (`{5008}/{5011}/{5009}` и обновлением Пип-Боя при активном квесте), уточнены ответы `Node033` (`{5005}/{5006}` + возврат в `Node002`/`Node036`/`Node001`), снято требование `jonny_seed_active` для отпускания Джонни в `Node003`.
    - `mcjonny.ssl` / `mcjonny.msg`: восстановлена 3D-голова Джонни `HEAD_JONNY (170, 7)` дома и `(170, 14)` в пещере, добавлена фиксация `set_jonny_known` при разговоре, в `Node002`/`Node013`/`Node020` разрешён диалог об уходе домой без активного квеста Бальтаза (`{5000}`), а наведение `{100}` уточнено («Светловолосый мальчик с поверхности.»).
    - `mcbaltha.ssl` / `mcbaltha.msg`: снята блокировка `floater(240)` в `talk_p_proc`, добавлены `Node028`/`Node029` (доступ к торговле/крафту EcCo во время ожидания и старт квеста напрямую по факту встречи с Джонни без `PE >= 6`), сохранены `23` `BAL*` LipTag и `#ifdef ECCO_BUILD`.
    - `mcchild.ssl`: на `MAP_GHOST_LAKE`/`MAP_GHOST_CAVERN` мальчики ушельцев переводятся на `nmchld` (`0x010000A1`, при `art_exists`), оставляя `nachld` (27) уникальным внешним видом Джонни.
  - **Проверки:** все 5 `.ssl` скомпилированы `compile.exe` (exit 0, проверены 3D-головы и контракты `EcCo`/`HD`), 14 `.msg` проверены на `CP1251`/`Latin-1` и целостность ID (`missing=[]`), пересобран `ecco_top_compat.dat` (41 файл) и синхронизирован во все 4 точки + `rpu_russian_uncensored.dat`; `engine_full_audit.py` **46/46 PASS** (оба профиля), `deep_balance_audit.py` **PASS**.
- **2026-12-13 · FIX-150 · Public Release Repo + Updater Safeguards.** В `PRODUCT.md`, `GEMINI.md` и `Fallout.md` (§7 п.19) зафиксирован инвариант открытого репозитория (`laptev106-code/fallout2-ultimate-wasteland-2026` Public для анонимных автообновлений и релизов) и перестраховки апдейтера: резервные URL зеркал, пропуск уже скачанных тяжёлых файлов по `target_sha256` без потери кумулятивности, автонарезка `<= 1.5 ГБ` под лимит GitHub 2 ГБ, откат `Backups/pre_update_*.zip`, retry-замена `--onefile` EXE и ре-применение личных настроек из `launcher_config.json`.
- **2026-12-13 · FIX-149 · Roadmap Audit Gate.** В план разработки (`Fallout.md` §7 п.18, `PRODUCT.md` `Slice 0.2` / `Горизонт Б`) добавлен обязательный глубокий аудит всех спорных и непроверенных вживую механик через сильную модель с глубоким мышлением (`GPT-6.3 Astra` / `Google Неон` / `Карбон`) со сверкой по исходникам `sFall`/`fallout2-ce`, картам и сейвам (без доверия одним лишь синтетическим проверкам).
- **2026-12-13 · FIX-148 · Launcher + Updater Sync.** Актуализированы `CHANGELOG_2026.txt` (FIX-01..FIX-147), каталог лаунчера (`mods_data.js`, 40 активных из 52 карточек), тексты профилей/квоты исключений HD (`index.html`, `i18n.js`) и добавлены постеры `smooth_arrow.png`, `tactical_encounters.png`. В интерфейс добавлена ручная кнопка проверки обновлений (`#btn-manual-check-update`), в `updater.py` — явный статус отсутствия релиза (`no_release` на 404), в `tools/publish_update.py` — трекинг `CHANGELOG_2026.txt`. `Fallout2_NextGen_Launcher.exe` пересобран по `.spec` (`excludes=['System']`) и развёрнут в 3 корня.
- **2026-12-13 · FIX-147 · P0–P2.** Обновлены контракты sFall, списки NPC и обработчики краж. Исправлены курсор, подсветка, разведка, учёт опыта за побег и остатка боеприпасов. Восстановлены теги диалогов и голова Коннара в HD.
- **P2.** Выкрики спутников проверяют критический флаг атакующего. Подсказка Храма срабатывает на старте хода игрока. Пробел вне боя перехватывается, закрытие мышью и клавишей A настраивается отдельно. Shift в инвентаре и окне добычи оставлен для переноса вещей. DAT2 сортируется до упаковки.
- **Доставка.** Обновлены публикация и установка патчей, 75 контрольных сумм и три корневые копии лаунчера. Исключения HD перечислены в profile_overrides/Fallout2_HD/allowed_scripts.json.
- **Проверки.** По 46 проверок профилей, баланс и 44 FID прошли. Статус игровых изменений — [ТЕСТИРУЕТСЯ]. В консольной сессии проверен старт Dustlight. Оба классических запуска останавливаются на инициализации D3D9. Интерактивная проверка P2 ещё требуется.
- **История.** Система арестов перенумерована из второго FIX-141 в FIX-145. Доработка ЭЛТ и каталога лаунчера перенумерована из второго FIX-74 в FIX-146.
- **[2026-12-13 12:15] Вспомогательный Чат — `FIX-144`: аудит 9 карт городов, перенос `nmchld` из `Nevada`, расширение whitelist до 66 скриптов и `NV_MAPS3` (`gl_npc_variety`, `[ТЕСТИРУЕТСЯ]`)**:
  - **Диагностика (`sfall` + `fallout2-ce` + 9 `.map`)**: подтверждена корректность `0`-based `OBJ_DATA_SCRIPT_INDEX` (`56/56` `SCR_*` без сдвига) и `art_change_fid_num` (`buildFidInternal` маскирует `frmId & 0xFFF`); выявлены и добавлены `10` пропущенных массовых скриптов: `dccraps`, `dctubfri`, `dcorphan` (Дыра), `zidcegrl` (Реддинг), `sccop` (`24` копа НКР!), `sccgtgrd`, `ncmormen` (`24` бойца Мордино!), `ncdrgdrl`, `nccasbou` (Нью-Рино), `fcshigrd` (`16` стражей Ши в СФ!) — всего `66` скриптов.
  - **Перенос из `Fallout: Nevada Extended HD v2.0.3.4`**: извлечены `40` `.frm` новой модели мальчика `nmchld` (`18x43`, `wep=True`), визуально проверена `nmchldaa.png` (канон 1998), добавлена в конец `critters.lst` (`161`, всего `162` строки без сдвига `0..160`) и подключена для сирот Дыры (`dcorphan` -> `NMCHLD`/`NACHLD`/`NFCHLD`).
  - **Доработки `gl_npc_variety.ssl`**: добавлен `tile_refresh_display` при `changed > 0`, `debug_msg` при `DebugLog=1`, ключ сменён на `NV_MAPS3` для повторного обновления всех городов.
  - **Проверки**: `test_npc_variety_pools.py` **PASS**, `engine_full_audit.py` **45/45 GREEN**, `deep_balance_audit.py` **PASS**, `verify_engine_launch.py` OK (`PID 23428`). Синхронизировано в `AG_MIRROR`.
- **[2026-12-13 06:21] Вспомогательный Чат — `FIX-143`: полный аудит всех 248 Talking Heads, восстановление 3D-головы Дантонов (`kcdunton.int`) и `{LipTag}` в 8 `dialog_female/*.msg`**:
  - **Корневая причина неработавших Дантонов в Кламате**: в `tools/kcdunton.ssl` уже был прописан `HEAD_DUNTON (183)`, но в `mods/rpu_russian_uncensored.dat/scripts/kcdunton.int` лежала старая версия (`39 972` Б вместо `42 726` Б) с `-1, -1` во всех 10 вызовах `start_gdialog`. Перекомпилирован `tools/kcdunton.ssl` -> `kcdunton.int` (`42 726` Б, `[87, 4, 183, 0]`) и развёрнут в `REPO`, `Fallout2_Gameplay`, `Fallout2_HD` и `AG_MIRROR`.
  - **Восстановление `{LipTag}` в `dialog_female/*.msg`**: сплошная проверка всех `291` скрипта и `.msg` из `talking_heads.dat` + `that_patch.dat` выявила потерю всех `{LipTag}` в `rpu_russian_uncensored.dat/text/{russian,english}/dialog_female/{ahmonk,gcfestus,gcwooz,ncnikki}.msg` (`38/52/60/47` тегов). Теги восстановлены в `CP1251` (RU) и `Latin-1` (EN) во всех 4 корнях.
  - **Примечание по `Fallout2_HD`**: у Коннара (`vcconnar.int`) в `HD` 3D-голова (`70`) перекрыта `foxx_rebuild_tribute.dat` (`-1, -1`), в `Fallout2_Gameplay` `ecco_top_compat.dat` голову сохраняет.
  - **Проверки**: `Gameplay BROKEN 3D HEADS: 0`, `Gameplay LOST ALL LIPTAGS: 0`, `engine_full_audit.py` **45/45 GREEN** (оба профиля), `verify_engine_launch.py` OK (`PID 21912`).
- **[2026-12-13 01:09] Вспомогательный Чат — `FIX-141`: критический фикс сортировки DAT2 (`bsearch`) в `npc_variety.dat` / `tactical_encounters.dat` и словарей `create_array(-1, 0)` в `gl_npc_variety.ssl`**:
  - **Причина неработавшего `gl_npc_variety`**: по `sfall-log.txt:211` (`ERROR: Couldn't open scripts\gl_npc_variety.int for read.`) и `fallout2-ce/src/dfile.cc:635` (`bsearch`) установлено, что `npc_variety/build.py` и `tactical_encounters/build.py` паковали каталог DAT2 без регистронезависимой алфавитной сортировки (`scripts\` шла до `art\`, а `russian` до `english`), из-за чего движок не находил `gl_npc_variety.int` и часть файлов.
  - **Второй фикс в `gl_npc_variety.ssl`**: `maps_done` (`NV_MAPS2`) и `cap_map` переведены со списков `create_array(0, 0)` / `temp_array(0, 0)` на ассоциативные карты `create_array(-1, 0)` / `temp_array(-1, 0)`.
  - Все 4 авторских `.dat` (`npc_variety.dat`, `dynamic_theft.dat`, `smooth_arrow.dat`, `tactical_encounters.dat`) проверены на `bsearch_sorted=True`; `test_npc_variety_pools.py` **PASS** (`37/37`), `engine_full_audit.py` **45/45 GREEN**, `verify_engine_launch.py` OK (`PID 18516`), синхронизировано в `AG_MIRROR`.
- **[2026-12-10 05:14] Основной Чат — `FIX-142`: фикс ошибки `Требуется WebView2` в `Fallout2_NextGen_Launcher.exe` при установленном WebView2 Runtime**:
  - **Причина:** В прошлой сборке `Fallout2_NextGen_Launcher.exe` (`10.12.2026 03:05:11`, `116 040 859` Б) внутри `PYZ.pyz` попал пустой namespace-пакет `System` (`(3, 17, 0)`), который перехватывал `.NET`-пространство имён `System` у `pythonnet` (`clr`) в `pywebview`. Любая ошибка внутри `try` на этапе запуска окна в `launcher_nextgen/main.py` при `console=False` молча гасилась в `show_webview_error()`, показывая пользователю ложное окно `Требуется WebView2`.
  - **Что исправлено (`launcher_nextgen/Fallout2_NextGen_Launcher.spec`, `Fallout2_NextGen_Launcher.spec`, `launcher_nextgen/main.py`):**
    1. В обоих `.spec` добавлено `excludes=['System']`, чтобы PyInstaller гарантированно не подхватывал `System` из окружения сборки и не перекрывал `pythonnet`.
    2. В `launcher_nextgen/main.py` блок обработки исключений при старте окна теперь пишет полный traceback в `%LOCALAPPDATA%\f2_launcher_error.log` и проверяет реальное наличие ключей `EdgeUpdate` WebView2 Runtime в реестре Windows: диалог `Требуется WebView2` показывается только при отсутствии компонента, а при установленном WebView2 выводится реальная ошибка и путь к логу.
  - **Проверки и деплой:** Пересобран `Fallout2_NextGen_Launcher.exe` (`116 041 507` Б, `System in PYZ: False`), разложен в `E:\FALLOUT Ult pjt\`, `E:\Games\Fallout2_Ultimate\` и `AG_MIRROR`; проверен прямой запуск из `E:\Games\Fallout2_Ultimate\` — окно `Fallout 2 Ultimate Wasteland Edition 2026 // Pip-Boy 2000 Plus` открывается без ошибок; `engine_full_audit.py` **45/45 GREEN** в обоих профилях, `verify_engine_launch.py` **OK** (`PID 7276`).
- **[2026-12-10 04:58] Основной Чат — `FIX-145`: полная архитектура ареста, вызова охраны, тюрем по всем городам, защиты квестовых вещей и анти-абуза в `dynamic_theft v1.2` `[ТЕСТИРУЕТСЯ]`**:
  - **Выявлены и закрыты баги `FIX-140`:** сброс `last_arrest_track_key` после мирного исхода/отсидки (против бесконечного цикла ареста), `set_sfall_return(2)` в `HOOK_STEAL` на фазе 3 при `pending_arrest_witness != 0`, защита от закрытия диалога по `Esc` (`arrest_outcome := 1` до `start_gdialog` + `reg_anim_clear`).
  - **Вызов охраны и анти-абуз (`gl_dynamic_theft.ssl`, `PROJECT_BLUEPRINT_V1_2.md`):**
    1. *Возврат без `destroy_object`:* при поимке на Фазах 1–2 в `INTFACELOOT` взятое возвращается в контейнер через `rm_mult_objs_from_inven` + `add_mult_objs_to_inven`; при чистой краже в Стелсе буфер очищается; при конфискации перебор `inven_ptr` с защитой экипированного (`WORN`/`LEFT_HAND`/`RIGHT_HAND`) передаёт вещи обратно в контейнер или охраннику.
    2. *Квестовые и ключевые предметы (`is_quest_or_unique_pid` + `item_type_key_item`):* сюжетные вещи с ценой `0..50` (`GECK`, `NAVCOMP`, `TANKER_FOB`, модули памяти и др.) никогда не уничтожаются и всегда включают `major = 1` (запрет откупа).
    3. *Вызов патруля (`GuardCallRadius=12`):* безоружные свидетели зовут ближайшего вооружённого охранника (отсечены торговцы `not critter_can_barter`, тупые `STAT_iq < 4` и будущие спутники `scripts.h`; приоритет безымянным `PROTO_CR_HEAD_FID <= 0`), с постановкой на свободный гекс (`obj_blocking_tile`), возвратом на пост при мирном исходе и поддержкой команды (`OBJECT_TEAM_NUM`) при выборе `[Бой]`; без охраны доступна ветка `[Запугать]`.
    4. *Тюрьмы, рецидивы и перки:* `dyn_dt_rc` / `dyn_dt_rt` (`7` дней затухания, `+10%` к `Speech` и `x1.5` к откупу, блок отмазки при `>= 3`), НКР камера `17889 -> 16291`, Брокен Хиллс (`18287 -> 18284`) и Реддинг (`23286 -> 22281`) с проверкой `obj_is_locked`, Гражданин ГУ (`CITIZEN_REAL_CITIZEN = 4` / `CAPTAIN_GUARD = 5`), Арройо без крышек, исключение `MAP_RANGER_SAFE_HOUSE1..3`, баланс навыков `Sneak`/`Steal`/`Lockpick` и перков (`Silent Running`, `Pickpocket`, `Empathy`, `Presence`, `Harmless`, `Cult of Personality`, `Karma Beacon`, `Sex Appeal`, `Kama Sutra`) без двойного учёта сверх `sfall/perks.ini`.
  - **Сборка и QA:** обновлены `dynamic_theft.ini`, `.msg` (`RU CP1251` без BOM + `EN ANSI`, `7612..7641`, лорные `7630`/`7635`), `README.md`; пересобран `gl_dynamic_theft.int` (`50 912` Б) -> `dynamic_theft.dat` (`22 980` Б) -> `Fallout2_Gameplay/mods/` (`Fallout2_HD` изолирован); `engine_full_audit.py` **45/45 GREEN**, `verify_engine_launch.py` OK (`PID 13540`, `sfall-log.txt` `> mods\dynamic_theft.dat : Done.`, без `crash.dmp`). Синхронизировано в `AG_MIRROR`.
- **[2026-12-10 03:36] Вспомогательный Чат — `FIX-140`: диалог при поимке на воровстве, тюрьма по городам и избиение в подворотне (`dynamic_theft`, `[ТЕСТИРУЕТСЯ]`)**:
  - В `standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl` на фазе 3 вместо мгновенного боя запускается отложенный внехуковый диалог со свидетелем/охраной (`pending_arrest_witness`, `set_self` + `start_gdialog` при `get_game_mode == 0` и `ArrestDialog=1` в `dynamic_theft.ini`).
  - **Баланс и ветвление (`7600..7611` в `text/*/game/dynamic_theft.msg`, `CP1251`/`ANSI`)**:
    1. `[Красноречие]` (база `65%`, НКР/ГУ `80%`, Дыра/Нью-Рино `55%`, бонусы `-10%` за `Presence`, `Harmless`, `Smooth Talker`) — мирно выкрутиться на первый раз.
    2. **Откуп** (база `150` / `300` / `500` кр. по уровню города, скидка до `40%` от `Barter + Speech`) — сброс преследования без боя.
    3. **Сдаться**: при наличии тюрьмы (`MAP_REDDING_DOWNTOWN` -> камера `23286, 0`, `MAP_BROKEN_HILLS1` -> `18287, 0`, `MAP_VAULTCITY_DOWNTOWN`/`COUNCIL` -> выдворение в `MAP_VAULTCITY_COURTYARD`) — отсидка `6` часов + штраф до `100` кр. без софтлока; в городах без тюрьмы (Дыра, Кламат, Модок, Нью-Рино, СФ, Гекко) — **избиение в подворотне** (`4–10 HP`, `ANIM_fall_back`, `2` часа, потеря до `150` кр.).
    4. **Бой** — честное начало схватки (`attack_setup`).
  - Скомпилировано (`gl_dynamic_theft.int` `30 726` Б -> `dynamic_theft.dat` `17 057` Б), развёрнуто в `Fallout2_Gameplay`, проверено: `engine_full_audit.py` **45/45 GREEN**, `verify_engine_launch.py` OK (`PID 3756`), синхронизировано в `AG_MIRROR`.
- **[2026-12-10 03:06] Основной Чат — `FIX-139`: система автообновления через GitHub Releases с докачкой (`updater.py`), публикатор обновлений и фиксация базового релиза `v1.0.0` на диске `E:`**:
  - **Модуль автообновления (`launcher_nextgen/updater.py` + `main.py`)**: добавлены фоновая проверка `manifest.json` (`releases/latest/download/manifest.json`, не блокирует оффлайн-запуск), потоковая докачка через `HTTP Range` с проверкой `ETag` (`_update_staging/*.part`), верификация `SHA-256`, защита пользовательских данных (`savegame/`, `Backups/`, `launcher_config.json`), проверка запущенных процессов игры перед заменой файлов и самообновление `Fallout2_NextGen_Launcher.exe` через фоновый `.bat`-хелпер.
  - **Интерфейс (`ui/index.html`, `ui/css/components.css`, `ui/js/app.js`)**: на главном экране добавлена плашка «ДОСТУПНО ОБНОВЛЕНИЕ ИГРЫ» с версией, размером, списком изменений, прогресс-баром, скоростью и кнопкой паузы/докачки (RU/EN).
  - **Публикатор обновлений (`tools/publish_update.py`, `ВЫПУСТИТЬ_ОБНОВЛЕНИЕ.bat`)**: зафиксирован эталонный снимок `release_baseline.json` (`2691` файл, `v1.0.0`) и `E:\Games\Fallout2_Ultimate\version.json`. Скрипт автоматически собирает кумулятивный `patch_vX.Y.Z.zip` + `Fallout2_NextGen_Launcher.exe` + `manifest.json` в `E:\Projects\Fallout2_Dist\Updates\vX.Y.Z\` и загружает на GitHub.
  - **Сборка и проверки**: пересобран `Fallout2_NextGen_Launcher.exe` и синхронизирован во все 3 корня (`REPO`, `Fallout2_Ultimate`, `AG_MIRROR`); `engine_full_audit.py` **45/45 GREEN** (оба профиля); `verify_engine_launch.py` OK (`PID 19120`); запущена сборка базового инсталлятора `E:\Projects\Fallout2_Dist\Setup_Fallout2_Ultimate_2026.exe` через Inno Setup 6.
- **[2026-12-10 00:14] Вспомогательный Чат — `FIX-138`: перенос 4 гулей Sonora в `npc_variety` + `CombatLofHighlight` в `gl_highlighting` + `tactical_encounters` (`[ТЕСТИРУЕТСЯ]`)**:
  - **Перенос моделей (`standalone_mods/npc_variety/`)**: из `Fallout_Sonora_v1.16.4_Complete.zip` (`critter.dat` + `fission.dat`) извлечены `84` `.frm`-файла `4` светящихся гулей (`nfd2gl`, `nfdglw`, `nmdglw`, `nmghlw`), добавлены в конец `art\critters\critters.lst` (`157..160`, всего `161` строка без сдвига ванильных индексов `L6_ARMOR_BOUNDS_OK`) и запакованы в `npc_variety.dat` (`3 849 063` Б, `86` файлов). В `gl_npc_variety.ssl` подключены для Гекко (`KILL_TYPE_ghoul_kills`), обновлены пулы Дыры, снижен `eff_keep` для карт `<= 20` целей и сменён ключ на `NV_MAPS2` для обновления уже посещённых городов.
  - **Подсветка прострела в бою (`tools/gl_highlighting.ssl` + лаунчер)**: добавлен `CombatLofHighlight=1` (`mods\gl_highlighting.ini`, тумблеры `#quick-toggle-hl-combat-lof` / `#toggle-hl-combat-lof` в `launcher_nextgen`). В бою (`in_cbt` и `get_cursor_mode != CURSOR_TARGETING`) враги на линии огня (`obj_blocking_line(..., BLOCKING_TYPE_SHOOT) == obj` и в пределах дальности активного оружия `PROTO_WP_RANGE_1/2`) сразу горят `OUTLINE_RED_GLOW`. Перекомпилирован `gl_highlighting.int` (`12 764` Б) во все профили.
  - **Тактические случайные встречи (`standalone_mods/tactical_encounters/`, `[ТЕСТИРУЕТСЯ]`)**: создан `gl_tactical_encounters.ssl` (`6 172` Б -> `tactical_encounters.dat` `2 316` Б) + `tactical_encounters.ini` + двуязычные `tactical_encounters.msg` (`CP1251`/`ANSI`). Связаны `Outdoorsman` (по дельте XP на `HOOK_ENCOUNTER arg0=0`), `Sneak` (`SneakAvoidMin=40`) и перки `Scout`/`Ranger`/`Pathfinder`/`Ghost` с переносом отряда на край карты (`14–18` гексов) или честной засадой (`"Вы попали в засаду!"`). Подключено в `Fallout2_Gameplay` и лаунчер (`#toggle-tactical-encounters`, `Fallout2_HD` изолирован).
  - **Проверки**: `Fallout2_NextGen_Launcher.exe` пересобран (`17 170 314` Б) в 3 корня; `test_npc_variety_pools.py` **PASS** (`37/37`); `engine_full_audit.py` **45/45 GREEN** (оба профиля); `verify_engine_launch.py` OK (`PID 9840`), `sfall-log.txt` без ошибок скриптов. Синхронизировано в `AG_MIRROR`.
- **[2026-12-09 23:37] Вспомогательный Чат — `FIX-137`: починка `gl_smooth_arrow.ssl` (гонка `MainGameLoopHook`) и доработка пулов/шанса `gl_npc_variety.ssl` в `vctyctyd`**:
  - **`gl_smooth_arrow.ssl` (`FIX-136` fix)**: по исходникам `sfall` (`MainLoopHook.cpp:50-61`, `InputFuncs.cpp:275`) и `fallout2-ce` (`game.cc:519-578`, `game_mouse.cc:927-950`) установлено, что `set_global_script_repeat(1)` (`MainGameLoop`) срабатывал сразу после `get_input_()` и **до** `game_handle_input_()` (`_gmouse_handle_event`), мгновенно сбрасывая `CURSOR_MOVEMENT` обратно в `CURSOR_COMMAND` на том же кадре. Исправлено через задержку `restore_cursor := 2` (`2 -> 1` в текущем тике, возврат `CURSOR_COMMAND` на следующем тике после `_dude_move`/`_dude_run`).
  - **`gl_npc_variety.ssl` (`FIX-132` fix)**: аудит `vctyctyd.map` (`35` криттеров: `5` браминов, `14` именных, `4` охранника в металле под `is_protected_fid`, итого `12` целей массовки) показал, что при `KeepClassicPct=50` и женском пуле `[nfpeas, nftrmp, nfnice]` менялись лишь ~5–6 человек на визуально похожие спрайты. Для малых карт (`elig_cnt <= 14`) введён `eff_keep := cfg_keep_classic / 2` (`25%`), а для `MAP_VAULTCITY_COURTYARD` обновлены пулы без комбинезонов Убежища у чужаков (`NMPEAS`, `NMBPEA`, `NMBSNP`, `NMOLDD`, `NMFATT`, `NMNICE` / `NFNICE`, `NFVRED`, `NFLYNN`, `NFASIA`, `NFTRMP`, `NFBRLP`).
  - Скомпилировано и развёрнуто в `Fallout2_Gameplay/mods/` (`smooth_arrow.dat` `984` Б, `npc_variety.dat` `3373` Б); `test_npc_variety_pools.py` **PASS** (`37/37`), `engine_full_audit.py` **45/45 GREEN** (оба профиля), `verify_engine_launch.py` OK (`PID 3268`), `sfall-log.txt` без ошибок скриптов. Синхронизировано в `AG_MIRROR`.
- **[2026-12-09 23:18] Основной Чат — `FIX-136`: реализация и деплой модуля «Плавная стрелка и бег по клику вне боя» (`standalone_mods/smooth_arrow/`, `[ТЕСТИРУЕТСЯ]`)**:
  - На базе анализа `sfall` (`HookCommon::MouseClickHook`, `mf_set_cursor_mode`) и `fallout2-ce` (`_gmouse_handle_event`, `gameMouseSetMode`) в `E:\Projects\Fallout2_DevKit\repos\` собран автономный модуль `standalone_mods/smooth_arrow/` (`gl_smooth_arrow.ssl` -> `gl_smooth_arrow.int` `2 788` Б -> `smooth_arrow.dat` `965` Б, `smooth_arrow.ini` с `Enabled=1`, `AutoArrowOutOfCombat=1`).
  - Вне боя (`get_game_mode == 0`, `not combat_is_initialized`) при клике ЛКМ стрелкой (`CURSOR_COMMAND`) по пустой земле (`obj_under_cursor(0, 1) == 0`, `tile_under_cursor >= 0`, вне нижней панели HUD) курсор на 1 кадр переключается в `CURSOR_MOVEMENT` для запуска штатного `_dude_move`/`_dude_run` (с сохранением `AlwaysRun` и `Shift`), а на следующем тике восстанавливает `CURSOR_COMMAND`. При входе в бой (`HOOK_GAMEMODECHANGE`) автоматически включается классический гекс, при выходе из боя и входе на карту — стрелка.
  - Развёрнут в `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\mods\smooth_arrow.dat` (+ `mods_order.txt`). Добавлен тумблер `#toggle-smooth-arrow` (`smoothArrow`), карточка `smooth_arrow` (`[ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]`) в `launcher_nextgen/`, изоляция `Fallout2_HD` (`canon_excluded` + `smooth_arrow.ini Enabled=0`); пересобран `Fallout2_NextGen_Launcher.exe` в 3 корня и обновлён `checksums.json`. Проверено: `engine_full_audit.py` **45/45 GREEN** (0 FAIL в обоих профилях), `verify_engine_launch.py` OK (`PID 15388`), в `sfall-log.txt` `> mods\smooth_arrow.dat : Done.` без ошибок скриптов.
- **[2026-12-09 23:06] Вспомогательный Чат — Развёртывание `E:\Projects\Fallout2_DevKit` и `codebase-memory-mcp` + аудит сборки**:
  - В `E:\Projects\Fallout2_DevKit\repos\` клонированы (`--depth 1`) 8 эталонных/исходных репозиториев: `sfall-team/sfall`, `sfall-team/sslc`, `alexbatalov/fallout2-ce`, `BGforgeNet/FO2tweaks`, `BGforgeNet/Fallout2_Restoration_Project`, `phobos2077/fo2_ecco`, `phobos2077/sfall_script_editor`, `JanSimek/gecko` (с подмодулями `vfspp`/`miniz-cpp`).
  - В `E:\Projects\Fallout2_DevKit\tools\sslc\` скачаны бинарники `compile.exe`, `parser.dll`, `sslc-debug.exe` (`2026-09-17-13-26-18`; штатный `tools\compile.exe` проекта не тронут).
  - В `E:\Projects\Fallout2_DevKit\tools\codebase-memory-mcp\` установлен `codebase-memory-mcp` (`v0.12.1`) и прописан в `C:\Users\Геннадий\.gemini\config\mcp_config.json` (для графа вызовов C++/Python/JS).
  - Перепроверены: `engine_full_audit.py` (**45/45 GREEN** в обоих профилях), `deep_balance_audit.py` (**PASS**), `verify_engine_launch.py` (`PID 12240`, без крашей), `test_npc_variety_pools.py` (`37/37` PASS). Подтверждено, что `gl_npc_variety` (`FIX-132`) установлен и активен в `Fallout2_Gameplay` (`Enabled=1`), а перенос моделей `FIX-133` оставлен в плане `v1.1`.
- **[2026-12-07 03:07] Основной Чат — `FIX-136`: фиксация в плане `v1.1` механики «Плавная стрелка и движение по клику вне боя» (`Smooth Arrow Move`, код `v1.0` не затронут)**:
  - В [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (§7 п.17), [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md) (`Slice 5`) и [PATCHES_REGISTRY.md](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md) зафиксирована QoL-идея `[ТЕСТИРУЕТСЯ]`: движение/бег вне боя по клику ЛКМ в режиме стрелки (`CURSOR_COMMAND = 1`) по пустой земле (`obj_under_cursor(0, 1) == 0`) без переключения на прыгающий по гексам `CURSOR_MOVEMENT`.
  - Зафиксированы обязательные предохранители и технические нюансы: отключение в бою (`combat_is_initialized` -> оставлять классический гекс ради цены ОД и красных крестов), защита от мискликов по HUD/интерфейсу/мелким объектам (опциональный порог/модификатор или проверка границ экрана), а также проверка в sFall `5.1.5.1` способа запуска движения внутри `HOOK_MOUSECLICK` (`set_cursor_mode` vs `reg_anim_func` / `animate_move_obj_to_tile`) и совместимости с `AlwaysRun`.
- **[2026-12-07 02:57] Основной Чат — `FIX-135`: аудит и ликвидация причин лагов в 2K/4K (`fpsLock=0` в NVIDIA DRS, `SCALE_2X=0`, `Mode=6`, оптимизация `gl_highlighting.ssl`)**:
  - **Графический конвейер и драйвер NVIDIA**: в `E:\Games\Fallout2_Ultimate\launcher_config.json` снят унаследованный `"fpsLock": "60"` -> `"0"` (синхронизирован `NVIDIA DRS` профиль `Fallout 2 Ultimate Wasteland` с `FRL=0`, устранены `16.6 мс` блокировки главного потока внутри `Present()` по `sfall-FAQ.txt`), включён `"mode": "borderless"` (`ddraw.ini Mode=6`, `WINDOWED=1`, `WINDOWED_FULLSCREEN=1`, `REFRESH_RATE=0`). В `launcher_nextgen/main.py` (`save_config` и `enforce_hardware_thermal_guards`) зафиксирован `SCALE_2X=0` при половинных `SCR_WIDTH`/`SCR_HEIGHT` (`1280x720` для 1440p), чтобы 2x/4x-апскейл выполнялся аппаратно на RTX 2060 Super без 4x софтверного буфера CPU. В `Fallout2_Gameplay/fallout2.cfg` и `Fallout2_HD/fallout2.cfg` синхронизированы `art_cache_size=256`, `free_space=0`.
  - **Оптимизация скриптов (`tools/gl_highlighting.ssl`)**: добавлен троттлинг шагов (пересчёт `ApplyOutlines` при перемещении `>= 2` гексов либо однократно при остановке с `pending_refresh`), фильтрация `GameModeChangeHandler` по `prev_mode` (`WORLDMAP`/`DIALOG`/`ESCMENU`/`LOADGAME`/`CHARSCREEN`/`PIPBOY`/`AUTOMAP`/`BARTER`/`INVENTORY`/`INTFACELOOT`) и пропуск отключённых списков в `ClearAllOutlines`. Перекомпилирован `gl_highlighting.int` (`10 166` Б, `compile.exe` exit `0`) и развёрнут в `mods/rpu_russian_uncensored.dat/scripts/`.
  - **Синхронизация и проверки**: обновлены `REPO`, `templates/golden_configs/`, `Fallout2_Gameplay`, `Fallout2_HD`, `AG_MIRROR`; пересобран `Fallout2_NextGen_Launcher.exe` (`17 169 009` Б) в 3 корня; `engine_full_audit.py` **45/45 GREEN** (оба профиля, 0 FAIL, 1 некритичный `[L0_SCALE_2X]`).
- **[2026-12-07 02:27] Основной Чат — `FIX-134`: реализация `dynamic_theft v1.1` `[ТЕСТИРУЕТСЯ]` (`HOOK_REMOVEINVENOBJ` + `HOOK_INVENTORYMOVE` + `HOOK_GAMEMODECHANGE`, сборка `v1.0` не затронута)**:
  - **Изолированный модуль (`standalone_mods/dynamic_theft/`)**: в `gl_dynamic_theft.ssl` добавлены перехват бесскриптовых контейнеров (`HOOK_REMOVEINVENOBJ` с `RMOBJ_ITEM_MOVE`, `arg4 == dude_obj`, анти-спам сеанса `INTFACELOOT` через `HOOK_GAMEMODECHANGE`), перехват открытых вещей со столов/полок (`HOOK_INVENTORYMOVE slot == 7` с отменой `set_sfall_return(0)`), фильтр 46 мирных городских карт (`is_peaceful_town_map`), исключение багажника/сумок/костей/могил (`is_free_container_pid`), жёсткий штраф без Стелса (`NoSneakPenalty=45`, `NoSneakSkillPct=25`), синергия `Steal`/`Pickpocket`/`Ghost`/`Empathy`, фильтр `FLAG_HIDDEN`/`TEAM_PLAYER`, учёт своих сброшенных вещей (`own_drop_map`, `own_cont_map`) и read-only осмотр биноклем (`has_active_witness_readonly`).
  - **Тексты и конфиг**: обновлены `dynamic_theft.ini`, `README.md` (`[ТЕСТИРУЕТСЯ]`), `text/russian/game/dynamic_theft.msg` (`CP1251`, без BOM) и `text/english/game/dynamic_theft.msg` (`ANSI`, строки `7035`, `7043..7045`).
  - **Проверки**: `build.py` (`compile.exe` -> `gl_dynamic_theft.int` `26 484` Б, `dist/dynamic_theft.dat` `15 036` Б) exit `0`; `engine_full_audit.py` **46/46 GREEN** (оба профиля). `tools/gl_highlighting.ssl` в `v1.0` не изменялся.
- **[2026-12-07 01:37] Основной Чат — `FIX-133`: фиксация в плане `v1.1` находок из Nevada/Sonora и новой механики «Опасные ловушки и сапёрка» (код `v1.0` не затронут)**:
  - В [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md), [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (§7 п.8 / п.16), [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md) (`Slice 4` / `Slice 5`) и [PATCHES_REGISTRY.md](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md) зафиксированы:
    1. Встраивание подсказок доступных проверок и условий диалога прямо в `Empathy` («Эмпатия») поверх цветовой подсветки реакции (`Kama Sutra Master` сохранён за Нью-Рино; `Swift Learner` и `Here and Now` остаются свободными под другие механики `v1.1`).
    2. Замена мёртвого `Mental Block` («Стойкий разум») на «Закалённый боец» (`+2` к пределу сопротивляемости обычному урону) с жёстким предохранителем EcCo под силовую броню в лейте.
    3. «Патронщик» для `gl_pbs_craft` с лимитом `+25–33%` выхода боеприпасов (или сохранением гильз/компонентов, **без x2**).
    4. Новая ключевая механика «Опасные ловушки и сапёрка» (`Traps` + `Light Step` через `map_enter_p_proc` + `save_array`, без правки `.map` и Новой игры: пещеры, логова, базы, засады, строго без мирных улиц; капканы 15–30 + перелом/кровотечение, мины 40–90+ + нокдаун; обнаружение за 2 гекса, защита напарников и добыча деталей/взрывчатки для `gl_pbs_craft`).
    5. `19` иконок перков из Nevada, `4` модели светящихся гулей из Sonora (`nfd2gl`, `nfdglw`, `nmdglw`, `nmghlw`) и `1` модель ребёнка из Nevada (`nmchld`) для `gl_npc_variety` — строго после рендера `aa.frm -> PNG`, проверки канона 1998 и добавления только в конец `critters.lst` без сдвига индексов (`L6_ARMOR_BOUNDS_OK`).
- **[2026-12-07 00:58] Основной Чат — `FIX-132`: создание и интеграция модуля разнообразия внешности массовки `gl_npc_variety` (`[ТЕСТИРУЕТСЯ]`) для `Fallout2_Gameplay`**:
  - **Аудит и визуальная проверка**: проверены `critters.lst` (157 строк), VFS `Fallout2_Gameplay`, `Sonora v1.16.4` (`nfasia` — кровать `117x68`, `nmrgng` — сомбреро/пончо — отбракованы по канону 1998) и `Nevada Extended HD v2.0.3.4`; `critters.lst` сохранён без сдвига индексов (`L6_ARMOR_BOUNDS_OK`).
  - **Реализация (`standalone_mods/npc_variety/`)**: скомпилирован `gl_npc_variety.int` (`14 242` Б -> `mods/npc_variety.dat` `3 345` Б, добавлен строго в `Fallout2_Gameplay/mods/mods_order.txt`) и `npc_variety.ini` (`Enabled=1`, `KeepClassicPct=50`, `PerModelCap=2`). Реализованы: whitelist из 56 шаблонных скриптов массовки (`OBJ_DATA_SCRIPT_INDEX`), фильтр людей (`KILL_TYPE_men_kills` / `women_kills`, `head_fid <= 0`), Tier Lock (защита кожаной брони от раздевания и запрет апгрейда в металл), проверка оружейных анимаций через `art_exists` по всему инвентарю, локационные пулы под климат городов, Keep-Classic ~50% + Per-Model Cap `2` (`3` при `>=30` целях), персистентность в `sFall` `NV_MAPS` (`load_array`/`save_array`, без правки `VAULT13.GAM`) и защита случайных встреч по `is_loading_game`.
  - **Лаунчер и изоляция**: добавлена настройка `#toggle-npc-variety` (`npcVariety`), карточка `npc_variety` (`[ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]`, счётчики `38/50` и постер `npc_variety.png`) в `launcher_nextgen/`, изоляция `Fallout2_HD` (`canon_excluded` + `npc_variety.ini Enabled=0`); пересобран `Fallout2_NextGen_Launcher.exe` в 3 корня и обновлены 4 копии `checksums.json` (`34/34`).
  - **Проверки**: `compile.exe` exit `0`; `tools/test_npc_variety_pools.py` **PASS** (37/37 FID); `engine_full_audit.py` **46/46 GREEN** (оба профиля); `deep_balance_audit.py` **PASS**; `verify_engine_launch.py` OK (`Gameplay` PID `14396`, `HD` PID `2964`, 0 ошибок скриптов в `sfall-log.txt`).
- **[2026-12-07 00:22] Основной Чат — `FIX-131`: закрытие расхождений по итогам послойного аудита Foxx ReBuild (`HD/mods/sfall.dat`, `AllowUnsafeScripting=2`, QoL-ключи `ddraw.ini`, `golden_configs`)**:
  - **Лечение `Fallout2_HD`**: `mods/sfall.dat` заменён на эталонный (`SHA-256: 88AB2AF9...`, идентичен `Gameplay` и Фоксу), восстановлены `wmaphv.frm`/`invbox2.frm`/`loot2.frm`/`apbar.frm`/`egg.frm`, убран лишний `gl_partycontrol.int`; удалён случайно попавший в `HD` `gl_laststand.int`; включён `AllowUnsafeScripting=2` в `HD/ddraw.ini` и `launcher_nextgen/main.py` для штатной работы `InventoryFilter.dat` (`23` unsafe-опкода).
  - **Проверка VFS и озвучки**: подтверждено, что `eckaga5.int` из `talking_heads_that_rpu_map_update_patch.dat` сохраняет 3D-голову Каги (в 5-й встрече ролевые проверки не планировались, `FIX-56` в `eckaga1..4`); `5` аудиофайлов Кэссиди у Фокса (`cas0257`, `cas10103`, `cas10104`, `cas10124`, `cas10132`) не привязаны к тегам наших диалогов.
  - **QoL и шаблоны**: в `ddraw.ini` обоих профилей, `templates/golden_configs/ddraw.ini` и `launcher_nextgen/main.py` добавлены безопасные ключи (`ActionPointsBar=1`, `StackEmptyWeapons=1`, `DisplayKarmaChanges=1`, `DisplayCityReputation=1`, `DisplayBonusDamage=1`, `DisplayElectricalResist=1`, `DisplaySwiftLearnerExp=1`, `PartyMemberExtraInfo=1`, `PartyMemberTakeOffItem=1`, `NPCAutoLevel=1`, `NPCPoisonDamage=1`, `FastShotFix=1`, `SmallFrameFix=1`, `PathfinderFix=1`, `GhostPerkTweak=1`, `EncounterCombatSetupFix=1`, `StartGDialogFix=1`, `Interface.WorldMapSlots=21`), `golden_configs/ddraw.ini` синхронизирован с `FIX-127`/`FIX-130`. Пересобран `Fallout2_NextGen_Launcher.exe` в 3 корня. Проверено: `engine_full_audit.py` **46/46 GREEN**, `deep_balance_audit.py` **PASS**, `verify_engine_launch.py` OK (`PID 29488`).
- **[2026-12-06 04:29] Основной Чат — `FIX-130`: включение полноэкранной широкой карты мира (`ExpandWorldMap=1`, `WideWorldMap=1`, `WorldMapTravelMarkers=1`, `WorldMapBlackTranslucency=1`, `WorldMapFontPatch=1`) в обоих профилях и лаунчере**:
  - Причина: в `ddraw.ini` обоих профилей стояли `ExpandWorldMap=0`, `WorldMapTravelMarkers=0`, `WorldMapFontPatch=0` и отсутствовал `WideWorldMap=1`, из-за чего карта мира рисовалась в маленьком окне 640×480 посреди чёрного экрана, а в `Fallout2_HD/mods/sfall.dat` не было `worldmap_wide.frm` и `worldmap_ws.frm`.
  - Правка: в `rpu_russian_uncensored.dat/art/intrface/` (`REPO`, `Gameplay`, `HD`, `AG_MIRROR`) развёрнуты `worldmap_wide.frm` и `worldmap_ws.frm` (`921 674` Б) из `sfall.dat`; в `ddraw.ini` и `launcher_nextgen/main.py` закреплены `ExpandWorldMap=1`, `WideWorldMap=1`, `WorldMapTravelMarkers=1`, `WorldMapBlackTranslucency=1`, `WorldMapFontPatch=1`; пересобран `Fallout2_NextGen_Launcher.exe`.

- **[2026-12-06 04:13] Основной Чат — `FIX-129`: разбор вылета `0x100b257f` (`crash_12062026_040041.dmp`) + восстановление битых CP1251-строк в `aibkdor.ssl` и `gl_laststand.ssl`**:
  - **Причина вылета `0x100b257f` (по разбору минидампа + дизассемблированию `fallout2.exe` / `ddraw.dll` sFall 5.1.5.1)**: процесс `fallout2.exe` (`PID 11688`), запущенный в `03:49:31`, держал в RAM старую таблицу смещений `mods\ecco_top_compat.dat`. В `03:59:32` (`FIX-127`) `ecco_top_compat.dat` был перезаписан на диске со сдвинутым смещением `scripts\gl_molotov.int`. При загрузке `SLOT40` в `04:00:41` (`InitGlobalScripts` -> `LoadScript` `0x100b2330`) `dopen_`/`dfileReadCompressed` открыли новый файл на диске по старому смещению, `inflate()` вернул `0`, а `LoadScript` (`0x100b23be`) не проверил возврат `db_fread` и начал парсить неперезаписанную кучу (`0x0f8239e0`, с остатками освобождённого буфера `gl_laststand.int`: `\xef\xbf\xbd`), упав на `0x100b257f` (`0x0950b3f6`). Проверка всех `2125` `.int` в `Gameplay` и `1886` `.int` в `HD` подтвердила 0 структурных ошибок; свежий запуск (`verify_engine_launch.py`) прошёл без крашей.
  - **Попутный фикс битой кодировки (`tools/aibkdor.ssl`, `tools/gl_laststand.ssl`)**: восстановлены `9` и `17` русских строк в `CP1251` из коммитов `1f88213`/`033375c` вместо попавших в `d8098b6` символов замены `U+FFFD` (`\xef\xbf\xbd`). Перекомпилированы `AIBKDOR.INT` (`2982` Б) и `gl_laststand.int` (`12756` Б), развёрнуты в `REPO`, `Gameplay`, `HD` и `AG_MIRROR`, обновлены 4 копии `checksums.json`. Проверено: `verify_integrity` `33/33`, `engine_full_audit.py` **46/46 GREEN** (`Gameplay` и `HD`), `deep_balance_audit.py` **PASS**, `verify_engine_launch.py` OK.
- **[2026-12-06 04:01] Основной Чат — `FIX-128`: ликвидация тормозов курсора в режиме прицеливания (`CURSOR_TARGETING`) через `ProcessorIdle=1` и низкую задержку `NVIDIA DRS`**:
  - **Первопричина (по дизассемблированию `fallout2.exe` + `ddraw.dll` sFall 5.1.5.1)**: в режиме прицеливания (`0x19..0x1A`) `gmouse_set_cursor` (`0x44c867`) не выходит досрочно и на каждом проходе `combat_input` перезапускает `tile_refresh_rect` + `mouse_set_shape` + цикличную палитру красных рамок (`target_highlight=2` -> `SetPaletteEntries`), вызывая `Present()` при `LimitFPS=0`. При `ProcessorIdle=0` (`Sleep(0)` спин-флуд) и внешнем ограничителе `NVIDIA DRS FRL=120` с очередью из 3 кадров каждый `Present()` упирался в `8.33 мс` блокировку драйвера на главном потоке.
  - **Правка**:
    - В `ddraw.ini` (`Gameplay`, `HD`, `REPO`, `golden_configs`, `AG_MIRROR`) и `launcher_nextgen/main.py` выставлен `[System] ProcessorIdle=1` (`Sleep(1)` при таймере `1.000ms` и `CPU_USAGE_FIX=0` — гасит спин-флуд `combat_input` без `MsgWait` скролл-лагов).
    - В `NVIDIA DRS` (`Fallout 2 Ultimate Wasteland`) и `main.py`/`index.html`/`app.js`/`launcher_config.json` дефолт `fpsLock="0"` (`FRL=0` по `sfall-FAQ.txt`), добавлены `MaxPreRenderedFrames=1` (`0x007BA09E`) и `ThreadedOptimization=Off` (`0x20C1221E`). Пересобран `Fallout2_NextGen_Launcher.exe` (`18 910 058` Б) в 3 корня.
- **[2026-12-06 03:58] Основной Чат — `FIX-127`: математический аудит и ребаланс карты мира и случайных встреч (`ddraw.ini`, `worldmap.txt` в `Gameplay` и `HD`, лаунчер) [ТЕСТИРУЕТСЯ]**:
  - **Первопричина спама (~10–12 встреч на пути `Дыра -> Убежище 13`)**: в `ddraw.ini` стояли `WorldMapEncounterFix=0` и `WorldMapEncounterRate=14`. Дизассемблирование `fallout2.exe` (`0x4C0634`, `0x4C1F90`) и проверка `sFall Worldmap.cpp` подтвердили: при `WorldMapEncounterFix=0` параметр `Rate` игнорируется, а проверка идёт раз в `1500 мс` реального времени; при плавной скорости карты (`WorldMapFPSPatch=1`, `WorldMapDelay2=66 мс`) переход в `1413` тиков занимает ~93 сек (~61 бросок -> `E[N]=11.96` встреч).
  - **Применённый баланс**: включён `WorldMapEncounterFix=1`, установлен `WorldMapEncounterRate=28` в `ddraw.ini` (все 7 копий, `templates/golden_configs`, `Backups/golden_configs`) и `launcher_nextgen/main.py` (`Fallout2_NextGen_Launcher.exe` пересобран в 3 корня). В `tools/build_run3_balance.py` добавлена функция `rebalance_worldmap_txt`: `[Data]` `Frequent=8%, Common=5%, Uncommon=3%, Rare=2%` (вместо `43/27/15/6`); бои ботов `FIGHTING` урезаны в 2–3x (`min 1%`), а одноразовые `Special` (`Counter:1`), `KAGA1..5` (`80->100%`, потолок парсера движка), `Morton_Brother` (`10->25%`), `NAV_Enclave_Patrol` в `Wild5` (`2->6%`) и патрули (`VPAT_Patrol`, `NCR_Rangers`, `BROK_Unity_Patrol`) усилены для сохранения их абсолютной частоты. Обновлены `ecco_top_compat.dat` (`Gameplay`, база `rpu_y_ecco.dat`), `HD\mods\rpu_russian_uncensored.dat\data\worldmap.txt` (база `rpu.dat`) и 4 копии `checksums.json`. На маршруте `Дыра -> Убежище 13` пешком `E[N]=1.93` (`P95=4`), приток халявного лута в крышках снизился с ~`4 455` до ~`627` кр. (в `7.1x`).

- **[2026-12-06 03:26] Основной Чат — `FIX-126`: детальный план тактического входа в случайные встречи для `v1.1` (край карты, Стелс и инициатива по `Sequence`) (код `v1.0` не затронут)**:
  - В [TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md) (раздел `1.6`), [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md), [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (`Task Н-4.5`), [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md) (`Slice 3`) зафиксирована трёхуровневая схема случайных встреч (`HOOK_ENCOUNTER` + `map_enter_p_proc` для обычных `AREA_RND_*`, не трогая караваны и спецвстречи): 1) в засаде первый ход решается сравнением `STAT_sequence` игрока и врагов, а не безусловным агром врага; 2) при обнаружении встречи («Встретиться» / `Outdoorsman`) отряд спавнится на проходимом краю карты в 12–16 гексах от врагов; 3) при `Outdoorsman >= 60%` + `Sneak >= 50%` (или перках `Scout`/`Ranger`/`Pathfinder`, либо включённом Стелсе) — старт на краю карты вне боя и в активном Стелсе. Синхронизировано в 3 корня.

- **[2026-12-05 21:35] Основной Чат — `FIX-125`: расширение плана `v1.1` до глобальной переработки «Перки + Навыки + SPECIAL + Квесты/Поле» (код `v1.0` не затронут)**:
  - В [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md) (новый раздел 5), [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (§7 п.8 и `Task Н-3.5`), [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md) (`Slice 4`) и карточке `perks_special_revival` в [mods_data.js](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/js/mods_data.js) снят старый статус «в последнюю очередь / под вопросом» с правки перков и зафиксирована единая система ребаланса `v1.1`: переработка слабых и мёртвых слотов из 119 перков через `sfall\Perks.ini` + `perk.msg` + `gl_perk_reactivity` в прямой связке с 18 навыками (в бою/на поле, в `gl_pbs_craft`, `dynamic_theft`, `town_law_nonlethal`, `HOOK_ENCOUNTER` и в диалогах/квестах городов) с жёсткими предохранителями ЛЛБ. Синхронизировано в 3 корня.

- **[2026-12-05 16:31] Основной Чат — `FIX-124`: перенос английской озвучки (`en_Voice.dat`, `en_Cassidy_Voice.dat`), субтитров `intro.sve` и 106 бронированных 3D-голов Майрона/Сулика из Foxx + автопереключение `RU/EN` в лаунчере**:
  - Из `E:\Games\Fallout 2 (Expansion Version)` перенесены `en_Voice.dat` (`287 991 983` Б, 9 228 файлов речи и `art\cuts\*.mve`) и `en_Cassidy_Voice.dat` (`52 600 666` Б, 1 220 файлов) в `Fallout2_Gameplay\mods\` и `Fallout2_HD\mods\`. В `mods_order.txt` обоих профилей добавлены `; en_Cassidy_Voice.dat` и `; en_Voice.dat` (по умолчанию выключены для `RU`).
  - В `launcher_nextgen/main.py` добавлен метод `_sync_language_voice_mods`, который при переключении языка в лаунчере (`RU` / `EN`) автоматически переключает в `mods_order.txt` пару `upu_russian_sound.dat` + `cassidy_voice_joey_bracken_hq.dat` <-> `en_Voice.dat` + `en_Cassidy_Voice.dat`. Пересобран `Fallout2_NextGen_Launcher.exe` и синхронизирован в 3 корня.
  - Из `master.dat` Фокса извлечены отсутствовавшие в нашем VFS **106** `.frm`-файлов бронированных 3D-голов **Майрона** (`myrap`, `myrca`, `myrpa`, `myrro`) и **Сулика** (`sulap`, `sulca`, `sulla`, `sullj`, `sulma`, `sulpa`, `sulro`), которые уже были зарегистрированы в `heads.lst`, а также `text\english\cuts\intro.sve` и `cuts_female\intro.sve` (`108` файлов развёрнуты в `rpu_russian_uncensored.dat` в `REPO`, `Gameplay`, `HD` и `AG_MIRROR`). `engine_full_audit.py` **46/46 GREEN** (оба профиля).

- **[2026-12-05 09:35] Основной Чат — `FIX-123`: добавление в план `v1.1` разнообразия внешности массовки (`gl_npc_variety`) и точечного режима дня ключевых городов (код `v1.0` не затронут)**:
  - В [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (§7 п.16) и [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md) (`Slice 5`) зафиксированы: 1) глобальный скрипт `gl_npc_variety` на `map_enter_p_proc` + `art_change_fid_num` для безымянной массовки (пулы FRM из базы Fallout 2 / RPU + гражданские модели `Sonora`/`Nevada`, строго по `STAT_gender` и совместимости оружейных анимаций, без ломки именных/квестовых NPC и напарников); 2) точечный день/ночь по `game_time_hour` (`22:00–06:00`) только в локальных скриптах 2–4 ключевых городов (Дыра, Кламат, Модок) с ручными безопасными координатами помещений (глобальный перехват `critter_p_proc` в `sFall 5.1.5.1` невозможен). Синхронизировано в 3 корня.

- **[2026-12-05 09:15] Основной Чат — `FIX-122`: проработка и запись в план `v1.1` сценария правопорядка, штрафов, откупа и событий при поимке охраной (код `v1.0` не затронут)**:
  - Зафиксирован дизайн в `sFall 5.1.5.1`: никаких новых гуляющих патрулей и тонн скриптов — при палеве на драке/воровстве/убийстве в мирном городе, **если в радиусе есть существующая охрана** (кроме сюжетных боёв и вражеских баз), срабатывает один скрипт -> `gfade_out` -> охрана из радиуса оказывается рядом -> `dialogue_system_enter`.
  - Ветвление диалога и событий: откуп/отмазка (зависит от тяжести проступка и лора города: в Дыре/Нью-Рино откупиться проще, в НКР/ГУ за убийство не откупиться), бой, избиение в подворотне (1–10 HP, анимация падения, невысокий шанс травмы `critter_injure`, фразы охраны) и другие городские события без спавна патрулей. Обновлены [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md), [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md), [mods_data.js](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/js/mods_data.js), синхронизированы 3 корня.

- **[2026-12-05 08:49] Основной Чат — `FIX-121`: включение наркоманов, гулей-жителей и прохожих (`AI_ADDICT_WIMPY`, `AI_REDDING_ADDICT`, `AI_GHOUL_PEASANT`, `AI_PROSTITUTE`, `AI_PEASANT_KAMAKAZI`) в `Wasteland Voices`**:
  - В `standalone_mods/wasteland_voices/scripts/gl_wv_core.ssl` (`is_generic_citizen`) и `gl_wv_extended.ssl` (`is_generic_ext_critter`) добавлены пропущенные AI-пакеты `AI_ADDICT_WIMPY` (`179` — бродячие наркоманы в Дыре `dcaddict.int`), `AI_REDDING_ADDICT` (`52`), `AI_GHOUL_PEASANT` (`35`), `AI_PROSTITUTE` (`45`) и `AI_PEASANT_KAMAKAZI` (`183`). Дети (`AI_CHILD`) и диалоговые NPC (`wv_saw_dialog`) по-прежнему исключены.
  - Пересобран и задеплоен `wasteland_voices.dat` (`135 221` Б; `gl_wv_core.int` `15 146` Б, `gl_wv_extended.int` `9 262` Б), обновлены 4 копии `checksums.json`, синхронизированы `REPO`, `Fallout2_Gameplay` и `AG_MIRROR`.

- **[2026-12-05 08:40] Основной Чат — `FIX-120`: занесение в план `v1.1` бага реакции безоружных горожан на стрельбу и закрытие боя (код `v1.0` не затронут)**:
  - По живому тесту в Жилом районе Дыры (`SLOT34` `DENRES1.sav` / `sfall-log.txt`) разобраны `dcpeasnt.int`, `dcpesnt2.int`, `dcaddict.int`, `dcaddct2.int` из `rpu.dat` и проверены все активные `gl_*` хуки и `ddraw.ini`: наши моды не ломают враждебность. Причина в ванильных скриптах RPU 1998 года — разные `team` (`8`/`13`/`212`) без реакции прохожих на выстрел по соседу, закрытие боя с трусливым `Addict - Wimpy` (`min_hp=100`), плюс проверка `obj_can_see_obj` (спина) и `anim_busy` (ходьба по `timed_event_p_proc`) в макросе `Flee_From_Dude` (`command.h`), из-за чего подстреленный безоружный житель после закрытия боя спокойно дошагивает маршрут.
  - По решению PO задача добавлена в план `v1.1` без правки сборки `v1.0`: [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (§7 п.12), [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md) (Slice 3 Слой 3) и карточку `town_law_nonlethal` в [mods_data.js](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/ui/js/mods_data.js); документы синхронизированы в `E:\Games\Fallout2_Ultimate\` и зеркало `D:\`.

- **[2026-12-05 08:38] Основной Чат — `FIX-119`: включение полной нейро-озвучки всех 248 говорящих 3D-голов в план `v1.1+`**:
  - В [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (§7 п.14 и §8 P3), [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md) и карточке `track_b_vaultvox` в `launcher_nextgen/ui/js/mods_data.js` зафиксирован план полной нейро-озвучки (Voice Cloning по образцам 1998 года + кастомные тембры для 233 новых 3D-голов, генерация `.lip` липсинка и `22050 Hz Mono ACM` для RU/EN опциональным подключаемым `.dat`-архивом, без ломки немых массовку-NPC). Синхронизированы `REPO`, `E:\Games\Fallout2_Ultimate\` и зеркало `D:\`, переснят [03_planned_mods_page2.png](file:///D:/Boosty_Screenshots/03_planned_mods_page2.png).

- **[2026-12-05 08:12] Основной Чат — `FIX-118`: устранение лагов на завершении боя, тормозов при беге со скроллом камеры (`CPU_USAGE_FIX=0`, `FOG_OF_WAR=0`, `Mode=4`) и оптимизация `gl_highlighting.ssl`**:
  - **Подгрузка на выходе из боя и туман войны**: в `f2_res.ini` (`Gameplay`, `HD`, `REPO`, `golden_configs`, `AG_MIRROR`) отключён `FOG_OF_WAR=0` (пересчёт видимости каждого гекса на `End Combat` и скролле вызывал паузы).
  - **Плавность бега и камеры без «киселя»**: в `f2_res.ini` и `launcher_nextgen/main.py` (`enforce_hardware_thermal_guards` + `save_config`) выключен `CPU_USAGE_FIX=0` (в `FIX-104` он был повторно включён и тормозил цикл ввода/скролла через `MsgWaitForMultipleObjectsEx`), дефолт и живой конфиг возвращены на `Mode=4` (`Fullscreen`, `WINDOWED=0`, `WINDOWED_FULLSCREEN=0` без DWM-буфера при `NVIDIA DRS FRL=120` и `ProcessorIdle=0`). Пересобран `Fallout2_NextGen_Launcher.exe` (`18 910 563` Б) в 3 корня.
  - **Оптимизация скриптов**: в `tools/gl_highlighting.ssl` добавлены раннее отсечение по дистанции (`<= 45`), O(1)-пропуск обычного окружения при `Scenery=0`, кэш `sc_trans_cache` (`fix_array`) вместо тысяч вызовов `get_proto_data` на карту и `tile_refresh_display` только по факту изменения контура (`dirty_outlines` + `get_outline`); в `tools/gl_g_auto_reload.ssl` `intface_redraw` вызывается только при фактической перезарядке.
- **[2026-12-05 07:54] Основной Чат — `FIX-117`: скрытие врагов за стенами (`FOG_OF_WAR=1`), фикс зависания при завершении боя (`gl_g_auto_reload.ssl`) и восстановление `hurt_too_much=` у напарников**:
  - **Враги за стенами**: в `f2_res.ini` (`Fallout2_Gameplay`, `Fallout2_HD`, `REPO`, `AG_MIRROR`) включён `FOG_OF_WAR=1` (в паре с `CheckLOS=1`, `Critters=0` и `target_highlight=2` убирает видимость и контуры криттеров за закрытыми стенами/дверями).
  - **Зависание на End Combat (`Event ID 1002`)**: в `tools/gl_g_auto_reload.ssl` исправлено `set_item_count` (`while (rem_qty > 0)` по пачкам патронов), добавлены проверки `inc <= 0` / `ammopid <= 0` / `magsize <= 0`, убраны `reg_anim_clear` / `animate_stand_obj` на выходе из боя; перекомпилирован `.int` и обновлён `mods/fo2tweaks.dat` в `Gameplay` и `HD`.
  - **Попутная регрессия `FIX-102`**: в `ecco_top_compat.dat` (`data\ai.txt`) восстановлены `54` строки `hurt_too_much=` для `PARTY *` (4 копии, `checksums.json` синхронизированы). Проверил: `engine_full_audit.py` **46/46 GREEN** (оба профиля), `deep_balance_audit.py` **PASS**, `verify_engine_launch.py` OK.
- **[2026-12-05 07:40] Основной Чат — `FIX-116`: автопоиск `E:\Games\Fallout2_Ultimate` из корня репозитория и чистка ярлыка рабочего стола**:
  1. **Корень лаунчера (`launcher_nextgen/main.py`)**: в `possible_roots` (включая собранный `.exe`) добавлены резервные пути `..\Fallout2_Ultimate` и `..\..\Fallout2_Ultimate` после проверки своей папки, поэтому запуск `Fallout2_NextGen_Launcher.exe` из `E:\FALLOUT Ult pjt\` или `dist\` больше не ищет `E:\FALLOUT Ult pjt\fallout2.exe`, а подхватывает живые профили из `E:\Games\Fallout2_Ultimate\`. Пересобран `Fallout2_NextGen_Launcher.exe` и синхронизирован в 3 корня (`REPO`, `E:\Games\Fallout2_Ultimate\`, `AG_MIRROR`).
  2. **Ярлык рабочего стола**: обновлён `Desktop\Fallout 2 Ultimate 2026.lnk` (раньше указывал на удалённый `E:\Fallout2_CleanTest\Fallout2_NextGen_Launcher.exe`) -> `E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe`. Оба профиля (`Fallout2_Gameplay`, `Fallout2_HD`) проверены на запуск (`verify_engine_launch.py` OK).

- **[2026-12-05 07:05] Основной Чат — `FIX-115`: Reality-Check планов `v1.1+` по живым конфигам и `sFall 5.1.5.1` (`hookscripts.md` / `ecco_config`)**:
  1. **Документация (`Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md`, `Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md`, `Fallout.md`, `PRODUCT.md`, `PROJECT_MAP.md`, `Docs/{PROMO_AND_POSTS_PACK,RELEASE_PUBLICATION_KIT}.md`)**: убраны уже работающие в `v1.0` фичи (красная обводка `target_highlight=2` в `fallout2.cfg`, `AutoQuickSave=7`, `AutoCloseEmptyContainers=1`, штраф длинностволу `-30/-20`, `BONUS_MOVE`, `called_tweaks`/`bestweapon`, `improved_grenades=1`, `FearlessBrutes=1`, `Awareness` вместо «Анатомии») и невозможные в `sFall 5.1.5.1` механики (подавление очередью при промахе, укрытия `Cover`/поиск пути ИИ, алкогольный шейдер без `set_shader_type(..., 4)`, перестройка ночных маршрутов патрулей в `HOOK_STDPROCEDURE`, отвлекающий бросок камня, глобальный взлом турелей `Science`, сплошная озвучка немых NPC `VaultVox`). Зафиксированы реальный объём `v1.1` и пограничные ограничения (`tactical_lootable_armor`, `town_law_nonlethal`, отсутствие архивов `RP-CE`/`Scrapheap`/`Bunker 21`/`Mades Redo` на диске).
  2. **Лаунчер (`launcher_nextgen/ui/js/mods_data.js`, `index.html`, `i18n.js`, `app.js`)**: все **11** плановых карточек `[В ПЛАНАХ]` переписаны без выдумок и дублей активных модулей, добавлена пропущенная карточка `keys_help` (`KeysHelp.dat`, постер `keys_help.png`) — итого **49** карточек (**37** активных + `1` HD/CE + `11` в планах, счётчики в `index.html`/`i18n.js`/`app.js`/`README.md` синхронизированы); `Fallout2_NextGen_Launcher.exe` пересборки не требовал (UI читается с диска из `launcher_nextgen/ui`, `ddraw.ini` и игровые профили не затрагивались). Синхронизированы мастер-репо, `E:\Games\Fallout2_Ultimate\` и зеркало `D:\`, обновлены скриншоты и обложка в `D:\Boosty_Screenshots\`, подтверждены `engine_full_audit.py` и `deep_balance_audit.py`.

- **[2026-12-05 06:45] Основной Чат (Buffy) — `FIX-114`: глубокий аудит `Fallout2_Gameplay` (Ultimate/Expanded + EcCo) и подготовка инсталлятора**:
  1. **Тексты**: финальный VFS (29 слоёв, 21 015 путей, 2 476 перекрытий) терял 8 английских строк `{371}`-`{378}` в `text\english\dialog\vcmclure.msg` — верхний `talking_heads_that_rpu_map_update_patch.dat` (279 ID) перекрывал `rpu_y_ecco.dat` (287 ID), русская ветка была полной. В `rpu_russian_uncensored.dat` (Gameplay, мастер-репо, зеркало) создан файл-победитель: 22 647 Б из `th_patch` + 8 строк EcCo (23 654 Б). Повторный прогон: **2 931 путь, 0 потерь**; `dialog` RU/EN — 1 039/1 039, `dialog_female` — 374/359 (15 RU-only имеют EN-fallback).
  2. **Скрипты**: все активные `gl_*` регистрируют хуки внутри `if game_loaded` (или `if (not game_loaded) then return`) — официальный шаблон sfall, где `game_loaded` = 1 при первом вызове после новой игры и после загрузки; пропуска регистрации при `New Game` и дублей при `Load Game` нет. Пять `.int` без `.ssl` (`kcardin`, `mcmiria`, `scelise`, `tribec7`, `gl_k_walking_speed`) не ссылаются на EcCo/`custom.msg`/`.pro`.
  3. **Графика**: `ddraw.dll` в обоих профилях — официальный sFall 5.1.5.1 (`04178b0d27b6e64bb0a74fb6252e11fb`), в списке опкодов нет `set_shader_type(shader, 4)`/`0x284`, поэтому любой активный шейдер мылит весь кадр вместе с интерфейсом. Возвращён `Enable=0` в обоих профилях, `mapBlurFx=false` во всех трёх `launcher_config.json`, дефолт `main.py` — `False`, с чекбокса `#toggle-mapblur` снят `checked`; `.exe` пересобран (18 910 206 Б, MD5 `2d68aa5d...`) и разложен во все три корня; `Setup_Fallout2_Ultimate_2026.exe` пересобран (`ISCC rc=0`).
  4. **Чистота профиля**: удалены 3 корневых `.bak`, 7 `mods/*.bak`, `rpu-install.*`, `DATA/scripts_disabled`; `DATA/scripts` пуста, loose `.msg` нет.
  5. **Инсталлятор**: `setup_script.iss` копирует оба профиля рекурсивно (все правки попадают), `launcher_config.json` исключён намеренно — поэтому дефолт задаёт `.exe`; `checksums.json` — **33/33 SHA-256**, пересчёт не требовался; `tools/` в дистрибутив не входит (dev-only).
  6. **Проверки**: `engine_full_audit.py` **46/46 GREEN** (оба профиля), `deep_balance_audit.py` **100% PASS**. Найдено и не тронуто (косметика): в слитом `ecco_top_compat` `ai.txt` у пресетов `[Berserker]` и `[Tough Citizen]` отсутствуют строки `called_freq` (частота боевых реплик), краша нет.

- **[2026-12-05 06:20] Основной Чат (Buffy) — `FIX-113`: глубокий аудит `Fallout2_HD` (графика, Foxx, QoL, скрипты)**:
  1. **Тексты и липсинк**: верхний слой `text/english/dialog/vcdrtroy.msg` и `text/english/dialog_female/vcdrtroy.msg` терял озвученные строки `{7700}..{7705}` (`TROY8`, `TROY27`, `TROY28`, `TROY42`, `TROY57`, `TROY58`) из `talking_heads_that_rpu_map_update_patch.dat` — в русской ветке они были, в английской нет. Строки дословно возвращены во все 4 копии; полный прогон всех соседних слоёв `.msg` даёт **0 потерь ID**.
  2. **Клавиши**: `party_orders.ini SwitchKey=11` совпадал с `InvenFilter.ini nArmor=11` (обе — клавиша «0»). Переключатель авто-сбора переведён на `11+29` (`Ctrl+0`) в HD, Gameplay и мастер-репозитории; памятка `KeysHelp` эту клавишу не документирует, расхождения нет.
  3. **Графика**: `gl_map_blur_fx.ini` имел `Enable=0` при `launcher_config.json mapBlurFx=true`; тогда был выставлен `Enable=1`, но в `FIX-114` отменён обратно на `Enable=0` — в sFall 5.1.5.1 нет `set_shader_type(...,4)`, шейдер мылит весь кадр с интерфейсом. `hd_art_missing.txt` — устаревший лог CE о 40 базовых артах без апскейла (косметика экспериментального `dustlight.exe`), удалён; `hd/` содержит только два DDS-атласа CE.
  4. **Canon / Clean**: из HD вынесен `gl_laststand.int` (оставлен `gl_laststand.ini Enabled=0`, который пишет лаунчер), бейдж карточки приведён к `[ТОЛЬКО EXPANDED]`. Профиль очищен от корневого `mods_order.txt`, 7 `*.bak`, `rpu-install.*`, дубля `mods/ce.dat`, `AmmoGlovz.ini`/`AmmoYAAM.ini`, `DATA/scripts_disabled` и лога CE.
  5. **Проверки**: `audit_vfs_collisions.py --profile HD` — 25 слоёв / 205 перекрытий; `heads.lst` (247+kcbob) и `critters.lst` (152+5) — строгие надмножества с сохранённым порядком; `ai.txt`/`party.txt` Miria — надмножества RPU; все 32 `.int` побайтово равны Gameplay, без ссылок на EcCo; `engine_full_audit.py` **46/46 GREEN**; `verify_engine_launch.py` rc=0 на обоих профилях, в HD `D3D9 Device... Done` + shaders + textures и **ноль** ошибок в `sfall-log.txt`.

- **[2026-12-05 06:02] Основной Чат — `FIX-112`: актуализация релизной документации и защита сценария установщика (без сборки дистрибутива)**:
  1. **Документация для игроков (`README.md`, `CREDITS.md`, `PROJECT_MAP.md`, `CHANGELOG_2026.txt`, `Docs/RELEASE_PUBLICATION_KIT.md`, `Docs/PROMO_AND_POSTS_PACK.md`)**: убраны устаревшие упоминания `FIX-94`, `28/28 SHA-256`, `TextureFilter=2`, `sfall v4.4.8`, `Director's Cut`, `247` голов и несуществующего TG-канала; всё приведено к актуальному состоянию сборки (`FIX-112`, `sFall 5.1.5.1`, `33/33 SHA-256`, `248` голов, `48` карточек лаунчера, `RU/EN`, `point`/borderless). В `CHANGELOG_2026.txt` (UTF-8 BOM) добавлены записи `FIX-108`..`FIX-112`.
  2. **Сценарий установщика (`installer/setup_script.iss`)**: добавлены исключения для внутренних отчётов разработки и логов в `Docs\*`, временных файлов/конфигов (`launcher_config.json`, `build\*`, `dist\*`, `*.spec`, `main.py`, `*.pyc`) в `launcher_nextgen\*`, а также `save_backups\*`, `Backups\*`, `rpu-install.*` в обоих профилях. Сам инсталлятор `Setup_*.exe` не собирался, личные конфиги и сохранения пользователя не затрагивались. Все документы синхронизированы с `E:\Games\Fallout2_Ultimate\` и зеркалом `D:\`.

- **[2026-12-05 05:22] Основной Чат — `FIX-111`: вычитка и фактическая сверка текстов лаунчера (`mods_data.js`, `index.html`, `i18n.js`)**:
  1. **Исправлена фактология по сборке**: в `talking_heads` исправлено `247` (`14+233`) -> `248` (`15+233` по `heads.lst`); в `honest_loot_barter` исправлено `14 городов` -> `10 городов` (по `[TOWNDEMAND]` в `barter.ini`); в `index.html` исправлено описание `#toggle-mapblur` (размытие за Паузой/Персонажем/Pip-Boy без мыла в диалогах и инвентаре по `FIX-106`) и пометка `(по умолчанию)` на скорости `175%` (по `default_cfg`); в `master_patch` уточнён лимит `60–144 FPS` (по умолч. `60`), в `weapons` и `marcus` убраны предположительные цифры (`18 спрайтов`, `+40%`).
  2. **Грамотность, лор и стиль**: исправлена опечатка EN в `party_orders` (`holsters` -> `holster`), согласованы топоним `Кламат` (`pip_timers`), `Колёсико` и `ОТЧЁТ` в `index.html`/`i18n.js`, обновлены счётчики `48`/`36`, убраны канцеляризмы/жаргон и дубль нокаута в `tactical_combat_ai`. Синхронизировано в `E:\Games\Fallout2_Ultimate\` и зеркало `D:\`.

- **[2026-12-04 17:38] Основной Чат — `FIX-110`: дополнение плановых модулей `v1.1+` в лаунчере (41 -> 48 карточек) и план разработки**:
  1. **Аудит и дополнение каталога планов (`launcher_nextgen/ui/js/mods_data.js`, `ui/index.html`)**: проверены все дорожные карты (`PRODUCT.md`, `Fallout.md`, `Docs/CANDIDATE_MODS_REGISTER.md`, `Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md`). К 4 имевшимся плановым карточкам (`angela`, `tactical_lootable_armor`, `tactical_combat_ai`, `llb_skills_quests`) добавлены 7 недостающих модулей `[В ПЛАНАХ · НЕ ВКЛЮЧЁН]` с полными RU и EN описаниями: `perks_special_revival`, `companion_roles_expansion`, `town_law_nonlethal`, `tactical_hud_qol`, `world_replayability_v11`, `dlc_locations_craft`, `track_b_vaultvox`. Итого в каталоге **48** карточек (**36** активных, **1** HD/CE эксперимент, **11** в планах `v1.1+`).
  2. **Постеры (`ui/assets/posters/`)**: все **48/48** модулей укомплектованы полноценными артами в стиле 1998 Interplay / Black Isle (`1376x768`, включая `perks_special_revival`, `tactical_hud_qol`, `companion_roles_expansion`, `town_law_nonlethal`, `world_replayability_v11`, `dlc_locations_craft` и `track_b_vaultvox`); все файлы проверены и синхронизированы в `E:\Games\Fallout2_Ultimate\` и зеркало `D:\`.

- **[2026-12-04 16:58] Основной Чат — `FIX-109`: двуязычность лаунчера (RU/EN), чистые каналы связи, статусы экспериментальных модов и новый постер RPU**:
  1. **Двуязычный переключатель `RU / EN` (`launcher_nextgen/main.py`, `ui/index.html`, `ui/js/i18n.js`, `ui/js/app.js`)**: добавлены кнопка `LANG: RU/EN` в шапке и выбор `#select-game-language` в Настройках с записью `language=russian|english` в `fallout2.cfg` обоих профилей (`Gameplay` и `HD`) и живым переводом интерфейса лаунчера; правило `L8_CFG_SPEED_LANG` в `tools/engine_full_audit.py` разрешает оба языка; в `installer/setup_script.iss` убран `Director's Cut` и добавлен `english` (`compiler:Default.isl`).
  2. **Каталог модов (`ui/js/mods_data.js`, `ui/index.html`)**: для всех **41** карточки добавлен английский перевод (`title_en`, `category_en`, `badge_en`, `version_en`, `desc_en`, `cancels_en`, `specs_en`), добавлена недостающая карточка `rpu_explosions_stranger` («Новые взрывы и Таинственный Незнакомец») с новым постером `ui/assets/posters/rpu_explosions_stranger.png` (41/41 постеров), обновлён `master_patch` под `FIX-108`.
  3. **Явное разделение статусов модов**: 7 активных модулей помечены `[ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]` (фильтр `ТЕСТИРУЕТСЯ`), 4 модуля `v1.1` (`angela`, `tactical_lootable_armor`, `tactical_combat_ai`, `llb_skills_quests`) помечены `[В ПЛАНАХ · НЕ ВКЛЮЧЁН]` (фильтр `В ПЛАНАХ`), `dustlight` помечен `[ЭКСПЕРИМЕНТ · ТОЛЬКО HD/CE]`.
  4. **Каналы связи (`ui/index.html`)**: удалены неактивные ссылки на Telegram-канал и Patreon; оставлены живые **Telegram Support Bot** (`@fallout2_ult_support_bot`) и **Boosty** (`boosty.to/fallout2ultimate`).
  5. **Сборка и проверки**: пересобран только `Fallout2_NextGen_Launcher.exe`, синхронизирован с `E:\Games\Fallout2_Ultimate\` и зеркалом `D:\`; проверены запуск лаунчера (PID жив), `engine_full_audit.py` **46/46 GREEN** (оба профиля), `deep_balance_audit.py` **100% PASS** и `verify_engine_launch.py` OK (`Fallout2_Gameplay` PID 13904).

- **[2026-12-04 02:30] Основной Чат (Buffy) — `FIX-108`: три ошибки `Message string #107/108/109 not found` из `sfall-log.txt`**:
  - **Причина**: `ddraw.ini [Misc] BoxBarCount=5`, а `sfall/Modules/BarBoxes.cpp` даёт доп. боксам `msg = 100 + i` (`i = 5..9`), т.е. `105..109`; в `intrface.msg` (vanilla+RPU) были только `100..106`. Ошибки печатались при `intface_init` и после каждой загрузки/сохранения.
  - **Правка**: в `rpu_russian_uncensored.dat/text/{russian,english}/game/intrface.msg` добавлены пустые `{107}{}{}`, `{108}{}{}`, `{109}{}{}` (никто из `.ssl` не вызывает `show_iface_tag`/`add_iface_tag`); базовые `100..106` сохранены байт-в-байт. Синхронизированы `Fallout2_Gameplay`, `Fallout2_HD`, мастер-репо и `AG_MIRROR`.
  - **Проверки**: VFS `RESULT: PASS` (победитель `rpu_russian_uncensored.dat`, 10 ID); `engine_full_audit.py` **100% GREEN**, `PIPE_RC=0` (оба профиля). D3D9 в свежем логе — `Done`, прошлый блокер не воспроизвёлся.

- **[2026-12-04 00:22] Основной Чат (Lead CTO Antigravity) — `FIX-107`: исправления по аудиту `Docs/INDEPENDENT_AUDIT_OPUS_TECH.md`**:
  - **HIGH-01 (VFS-затенение в `rpu_russian_uncensored.dat/scripts`)**: удалены `dclara.int` (битый остаток мода найма Лары с `set_obj_visibility` в load-game) и байт-идентичный дубликат `tribec4.int` из всех 4 каталогов сборки; `tribec7.int` (`12 668` Б без `Node029`) заменён версией `12 828` Б из `talking_heads_that_rpu_map_update_patch.dat`. Авторские/головастые NPC-скрипты в слое перевода сохранены; ложные срабатывания аудита (`MEDIUM-01`, `MEDIUM-04`, `O-03`) отклонены с проверкой.
  - **HIGH-02 (`tools/gl_laststand.ssl`)**: добавлена очистка в `map_enter_p_proc` вне боя, а `unsave_array(escaped_list)` в `combatturn_handler` перенесён на любой `event_type < 0` при `is_load == 0` и `(get_game_mode bwand LOADGAME) == 0` (`set_obj_visibility(who, 0)` остаётся строго вне `LOADGAME`). Пересобран `gl_laststand.int` (`13 602` Б).
  - **O-06 (`tools/gl_pbs_steal.ssl`)**: `remove_ammo_rounds` для одиночного остатка пачки обновляет количество на месте через `set_weapon_ammo_count` без удаления/пересоздания предмета. Пересобраны `gl_pbs_steal.int` (`17 588` Б) и `ecco_top_compat.dat` (`235 964` Б, 40 файлов).
  - **MEDIUM-02 & MEDIUM-03 (`standalone_mods/wasteland_voices/`)**: цепочка `else if` в `get_player_react_line` разделена на независимые `if` в `gl_wv_core.ssl` и `gl_wv_extended.ssl` (реакции PA/тяжёлого оружия/напарников работают и при `IN < 4`); мёртвые ключи `MinCooldownSeconds`/`RNGChance` заменены рабочими `[Combat] CombatCooldownSeconds=4` и `CritShoutChance=45` (`wasteland_voices.ini` в CP1251). Пересобраны `gl_wv_core.int` (`14 976` Б), `gl_wv_extended.int` (`9 092` Б) и `wasteland_voices.dat` (`135 161` Б).
  - **MEDIUM-05 & O-01 (`tools/engine_full_audit.py`, `tools/audit_vfs_collisions.py`)**: в `engine_full_audit.py` проверка `L0_CPU_IDLE_FIX` учитывает валидную пару `CPU_USAGE_FIX=1 + ProcessorIdle=0`; `audit_vfs_collisions.py` обходит каталоги модов через `os.walk` и проверяет `scripts/`.
  - **Верификация**: обновлены все 4 `checksums.json` (`33/33 PASS`), `engine_full_audit.py` **100% GREEN** (46/46 оба профиля), `deep_balance_audit.py` **100% IN TACT & BALANCED**, `verify_engine_launch.py` rc=0 (Gameplay PID 10692, HD PID 10004).
- **[2026-12-03 23:59] Основной Чат (Графика / Lead CTO Antigravity) — `FIX-106`: исправление графических багов по аудиту `Docs/GRAPHICS_ENGINE_AUDIT_OPUS.md`**:
  1. **`MapBlur.fx` + `DB_MapBlurFX.dat` (`1260` Б)**: исправлена математика (вместо `clr * 0.04` -> `acc / wsum` с радиусом от `rcpres`, яркость `1.0`, десатурация `12%`); в `gl_map_blur_fx.ini` оставлены `Pause`, `CharacterScreen`, `PipBoy` (убрано мыло в `Dialog`, `Inventory`, `Barter`, `Containers`, `UseScreen`).
  2. **ReShade (`launcher_nextgen/presets/reshade/preset_{cinema_88,soft_163}.ini`)**: удалены `FXAA` и `SoftBloom`, оставлены `Deband,LUT`.
  3. **Резкость 2×, HUD и лаунчер (`main.py`, `index.html`, `app.js`, `{ddraw,f2_res}.ini`)**: дефолт `filtering="point"` (`TextureFilter=0`), `mode="borderless"` (`Mode=6`), `SCALE_BUTTONS_AND_TEXT_MENU=1`, `IFACE_BAR_WIDTH=640`, `IFACE_BAR_SIDE_ART=6`. Пересобран `Fallout2_NextGen_Launcher.exe` (`97 876 754` Б), обновлены `checksums.json` и `AG_MIRROR`. `engine_full_audit.py` — 100% GREEN.
- **[2026-12-03 03:34] Основной Чат — `FIX-105`: возвращён честный вес всего инвентаря (`CritterInvSizeLimitMode=0` в `ddraw.ini` и `launcher_nextgen/main.py`)**:
  - В `ddraw.ini` (все профили, пресеты и `golden_configs`) стоял `CritterInvSizeLimitMode=6` (бит `+4` отключал учёт веса вещей в рюкзаке — считался только вес надетых/взятых в руки предметов). Заменено на `CritterInvSizeLimitMode=0`, добавлено в `launcher_nextgen/main.py`, пересобран `Fallout2_NextGen_Launcher.exe`.
- **[2026-12-03 02:45] Основной Чат — `FIX-104` (волна 2): точечные фиксы из `Docs/INDEPENDENT_AUDIT_PHASE2.md` (`P2-01..P2-17`; `P2-07` и `P2-16` не трогали) [ТЕСТИРУЕТСЯ]**:
  1. **Лаунчер и конфиги (`P2-01`, `P2-03`, `P2-04`, `P2-06`, `P2-12`)** — `launcher_nextgen/main.py`: при `ProcessorIdle=0` лаунчер сам ставит `CPU_USAGE_FIX=1` (и в Ultimate-, и в Canon-ветке записи INI), в `default_cfg` добавлены `gameSpeed="175"`, `runSpeed=True`, `smoothScroll=True`, а при загрузке `launcher_config.json` недостающие ключи дочитываются из `ddraw.ini` (`SpeedMultiInitial`, `ProcessorIdle`) и `fo2tweaks.ini` (`run_speed`) без затирания уже сохранённых `175` на `145`; для Canon-профиля пишется строго `SpeedMultiInitial=100` и `run_speed=0` (`dir_game_speed`/`dir_run_speed`), в строке паспорта честно указано, что `dustlight.exe` (CE) не исполняет sfall-скрипты и не читает `ddraw.ini`. В `ui/js/mods_data.js` убрана карточка `resurrection_ui` (мод закомментирован в `mods_order.txt`), счётчик модулей — `38`; в `ui/index.html:136` и `Fallout2_HD/Play_Dustlight.bat` добавлено предупреждение о несовместимости CE со sfall-модами.
  2. **Скрипты (`P2-02`, `P2-09`, `P2-10`, `P2-13`, `P2-14`, `P2-17`)** — `gl_wv_extended.ssl`: подключён `register_hook_proc(HOOK_STDPROCEDURE_END, ext_stdprocedure_handler)` (41), из-за отсутствия которого молчали `249` реплик (`wasteland_voices.dat` `135224` Б); `aibkdor.ssl`: `destroy_object(self_obj)` вызывается только при `Door != 0` (`AIBKDOR.INT` `3900` Б); `gl_pbs_steal.ssl`: `rounds -= chunk` перенесён внутрь `if (obj)` с `else break` (`gl_pbs_steal.int` `17506` Б); `gl_molotov.ssl`: `set_proto_data` убран полностью, огонь задаётся `set_attack_explosion_radius(2)` + `set_attack_is_explosion_fire` (`gl_molotov.int` `692` Б), оба файла перепакованы в `ecco_top_compat.dat` (`235926` Б); `gl_laststand.ssl`: видимость возвращается при `event_type == -2` без привязки к `is_load`/`LOADGAME` (`gl_laststand.int` `13180` Б); `gl_dynamic_theft.ssl`: `witness_map` освобождается перед сбросом хэндлов в `start` и зануляется после `free` в `map_enter_p_proc` — реальная утечка была только в runtime-копии (`create_array_map` защищены проверкой `== 0`), `dynamic_theft.dat` `12481` Б.
  3. **HD, диалоги и инсталлятор (`P2-05`, `P2-08`, `P2-11`, `P2-15`)** — в `Fallout2_HD/mods/rpu_russian_uncensored.dat/scripts/` синхронизированы актуальные `gl_qol_interface.int` (`4218` Б, `582c4cec`), `gl_highlighting.int` (`8136` Б, `611fa406`), `gl_laststand.int` (`13180` Б, `b06b6b34`) и `AIBKDOR.INT` (`3900` Б); из `Fallout2_HD/mods/` удалены `wasteland_voices.ini.bak`, `dynamic_theft.dat` и `dynamic_theft.ini`; в `installer/setup_script.iss` (строки `73` и `76`) `crash.dmp` заменён на `*.dmp` (сам `Setup_*.exe` по указанию игрока не пересобирался); в `text/russian/dialog_female/` долиты `42` недостающие строки в `7` файлах (`dcvic.msg` +`27`, `ncwritee.msg` +`10`, `hczaius`/`ncalgern`/`mcvegeir`/`rcascgrd`/`vcrandal` по `+1`) в CP1251 из мужской версии с пустым LipTag, чтобы не подставить чужой голос; проверка VFS — `0` файлов с мужскими ID, которых нет в женской версии.
  4. **Сборка и проверки** — пересобран только `Fallout2_NextGen_Launcher.exe` (`97 876 659` Б, md5 `69a87edd1541726a1f99b300fa47c144`), синхронизированы `E:\Games\Fallout2_Ultimate\` и зеркало `d:\AG games mods\fallout2-ultimate-wasteland-2026`; обновлены `4` записи в `33` чек-суммах и все `4` копии `checksums.json`; `engine_full_audit.py` — `92/92 GREEN` (`46` проверок на профиль, `4` предупреждения), `deep_balance_audit.py` — `100% PASS`, `verify_engine_launch.py` — OK на `Fallout2_Gameplay` и `Fallout2_HD`.
- **[2026-12-03 01:48] Основной Чат — `FIX-104`: закрытие багов из аудита Buffy (`Docs/INDEPENDENT_AUDIT_BUGS_BUFFY.md`), кража по прокачке из инвентаря и очистка HD [ТЕСТИРУЕТСЯ]**:
  1. **`C-1` + `L-1` + `L-5` (`data/ai.txt` в `ecco_top_compat.dat`, `rpu_russian_uncensored.dat`)**: удалена папка `data/` (`ai.txt`, `aibdymsg.txt`, `aigenmsg.txt`, `PARTY.TXT`) из `rpu_russian_uncensored.dat` во всех профилях и репо (чтобы не перекрывать AI EcCo файлами без `crippled`). В `tools/build_run3_balance.py` собран объединённый `data/ai.txt` = `rpu_y_ecco.dat` (`127` пакетов с `crippled, blind`) + 5 секций Мирии (`103..107`, `body_type=Miria`) из `DB_Enchanced_Miria.dat`, удалён дубль `data/quests.txt` в `ecco_top_compat.dat` (`235929` Б, `40` файлов), убран устаревший `Fallout2_Gameplay\mods_order.txt` из корня.
  2. **`C-3` + `L-4` (`tools/gl_laststand.ssl` -> `gl_laststand.int` `12396` Б)**: `escaped_list` сохраняется в сейв через `save_array("ls_esc", escaped_list)` / `load_array`, с очисткой `unsave_array` на штатном конце боя (`event_type == -2`) и на `map_exit_p_proc` — сбежавшие враги больше не остаются невидимыми после `F5 -> F9` в бою. Удалена неиспользуемая процедура `drop_held_weapon`.
  3. **`H-1` (`gl_wv_core.ssl` `14942` Б, `gl_wv_extended.ssl` `9376` Б -> `wasteland_voices.dat` `135225` Б)**: убран `set_sfall_return(-1)` на `talk_proc` (`proc_id == 11`). Внедрено отслеживание `HOOK_GAMEMODECHANGE` (`DIALOG`): на `is_end == 1` реплики прохожих показываются только если диалог НЕ открывался. Развёртывание в `build.py` ограничено строго `Fallout2_Gameplay`.
  4. **`H-2` + `M-1` (`tools/gl_pbs_steal.ssl` -> `gl_pbs_steal.int` `17496` Б, `rpg26.msg`, `perk.msg`)**: из рук у стоячего NPC оружие не крадётся (`useskillon_hook` только для `is_target_prone`), а для кражи любых предметов с `size >= 2` из инвентаря бодрствующего NPC действует порог навыка Кражи `30 + size*15` (`60%..105%`, `-25%` с перком «Карманник») и жёсткий потолок `size <= 5` (громоздкое оружие и броня `size 6..15` — только через нокаут). В `remove_ammo_rounds` убран пересчёт с удалением всех пачек сразу, в `count_ammo_rounds` добавлен clamp по `pack_sz`.
  5. **`H-3` (`gl_dynamic_theft.ssl` -> `gl_dynamic_theft.dat` `12475` Б)**: в `steal_proc_handler` сбрасывается `DYN_BLK` и на каждом клике перепроверяется `check_witnesses` (уход в скрытность / за спину / Стелс-бой после 1-го предупреждения позволяет красть, а не блокируется вслепую); для карманной кражи радиус свидетелей ограничен `<= 6` гексами без реакции спиной без шума тяжёлой брони.
  6. **`H-4` + `M-4` + `C-2` + `H-6` (`launcher_nextgen/main.py`, `Fallout2_HD`)**: удалён `Fallout2_HD/mods/wasteland_voices.dat` (и запись в `checksums.json`); в `Fallout2_HD\ddraw.ini` выставлен `AllowUnsafeScripting=0`; `LauncherBridge.__init__` больше не трогает `Fallout2_HD`; `_normalize_ddraw_sections` мигрирует значения в `[System]` без затирания, `_safe_write_ini_key` не перезаписывает файл без изменений; исправлены комментарии `L-2`/`L-3` в `gl_laststand.ini` и `gl_qol_interface.ini`; обновлены 4 копии `checksums.json` (`33` записи), пересобран и развёрнут `Fallout2_NextGen_Launcher.exe`.
- **[2026-12-03 01:01] Основной Чат — `FIX-103`: калибровка экономики, энергооружия, Выносливости и каноничного Бозара по итогам ЛЛБ-аудита (`Docs/INDEPENDENT_AUDIT_LLB_DEEPSEEK.md`) [ТЕСТИРУЕТСЯ]**:
  1. **`ecco_config/barter.ini`**: в `[TOWNDEMAND]` закрыт арбитраж жетонов Реддинга (`13=494*5.0|420*5.0` -> `13=494*1.5|420*1.5`); в `[BUY]` мягко снижены `Bias` (`0.84` -> `0.80`) и `MerchantSkillOffset` (`200` -> `175`), сохраняя жёсткий порог `MinPriceCoef=0.65` > `SELL MaxPriceCoef=0.60`.
  2. **`ecco_config/combat.ini` (`[AMMOCOST]`)**: снижен расход батарей энергооружия, чтобы убрать отрицательную экономику в мидгейме (`118=1`, `401=1`, `15=2`, `233=2`, `396=3`, `397=3`).
  3. **`ecco_config/loot.ini` и `misc.ini`**: `reduce_drugs_percent=55` (с `65`) для сбалансированной находки медикаментов; `heal_time_travel=480` (с `1440`, 1 HP за 8 часов пути).
  4. **`mods/rpg_balance_2026.ini` (`[EnduranceResilience]`)**: сглажена кривая сопротивления сбиванию/нокауту (`MinEnduranceForResist=6`, `StunResistPerPoint=6`: `6%..30%` вместо резкого порога на `EN 7`).
  5. **Каноничный Бозар (`tools/build_run3_balance.py` -> `ecco_top_compat.dat`)**: в RU (`CP1251`) и EN (`ANSI`) `pro_item.msg` `{35000}` возвращено имя `Бозар` / `Bozar` (вместо `Бозар АМВ` / `Bozar AMR`); пересобран `ecco_top_compat.dat` (`228457` Б). `Fallout2_HD` не затронут; обновлены 4 копии `checksums.json`, синхронизированы `rework_2026` и `AG_MIRROR`.
- **[2026-12-03 00:19] Основной Чат — `FIX-102`: плавность камеры/города, быстрый бег и вариативность в лаунчере + закрытие багов из отчёта DeepSeek [ТЕСТИРУЕТСЯ]**:
  1. **Плавность скролла, производительность в городе и скорость бега**:
     - В `Fallout2_Gameplay\mods\fo2tweaks.ini` включено `run_speed=1` (`dude=1`, `party=1`) — быстрый бег героя и напарников без ускорения времени всего мира.
     - В `Fallout2_Gameplay\ddraw.ini` `[System]` выставлено `ProcessorIdle=0` при `LimitFPS=0` + `NVIDIA DRS FRL=120`, убраны 15.6-мс паузы `Sleep(1)` на скролле карты и в нагруженных городах (`tools/engine_full_audit.py` `L0_SYS_IDLE` обновлён под `ProcessorIdle=0|1`).
     - В `launcher_nextgen` (`main.py`, `ui/index.html`, `ui/js/app.js`) добавлены настройки: **Ускоренный бег (`run_speed`)**, **Плавная камера (`ProcessorIdle=0`)** и **Скорость игры (`SpeedMultiInitial`: `100%/125%/145%/175%/200%`)**, пересобран `Fallout2_NextGen_Launcher.exe`.
  2. **Баги из независимого отчёта `Docs/INDEPENDENT_AUDIT_DEEPSEEK.md`**:
     - **[C-1]** Мастер-репо `E:\FALLOUT Ult pjt\mods\` синхронизирован с `Fallout2_Gameplay\mods\` (`ecco_top_compat.dat`, `wasteland_voices.dat`, `dynamic_theft.dat`, `KeysHelp.dat`, `DB_MapBlurFX.dat`, `mods_order.txt`, `fo2tweaks.ini`, `dynamic_theft.ini`).
     - **[C-2] `tools/gl_laststand.ssl`**: `set_sfall_return(-1)` на старте хода (`event_type == 1`) исправлен на документированный `set_sfall_return(1)` (`skip turn`), на штатном конце боя (`event_type == -2` и `is_load == 0` вне `LOADGAME`) сбежавшим криттерам возвращается видимость (`gl_laststand.int` `11992` Б).
     - **[M-1] `launcher_nextgen/main.py`**: чтение/запись `mods/dynamic_theft.ini` переведены с `utf-8` на `cp1251`, чтобы лаунчер не стирал русские комментарии.
     - **[M-3, M-4] `gl_dynamic_theft.ssl`**: `has_active_stealth_boy` проверяет активный флаг невидимости `FLAG_TRANSGLASS` (`0x20000`) вместо наличия предмета `210` в рюкзаке; `get_track_key` использует `OBJ_DATA_ID` для разделения одинаковых охранников (`gl_dynamic_theft.int` `15152` Б, `dynamic_theft.dat` `12471` Б).
     - **[L-3, L-6, L-7]**: поправлен комментарий в `ecco_config/barter.ini:43` (`0.55` -> `0.60`), в `tools/gl_highlighting.ssl` добавлен сброс `shift_hold_active` при открытии меню/окон (`8136` Б), в `tools/gl_qol_interface.ssl` добавлен сброс `loot_had_items_*` в `start` (`4218` Б). `Fallout2_HD` не затронут; обновлены 4 копии `checksums.json`, синхронизирован `AG_MIRROR`.
- **[2026-12-02 05:02] Основной Чат — `FIX-101`: закрытие багов живого теста в Дыре (кража по стоячим, краш Load Game `100b257f` -> `86e0fbbe`) [ТЕСТИРУЕТСЯ]**:
  1. **`tools/gl_pbs_steal.ssl` + `ecco_config/misc.ini` + `perk.msg` `{1138}` (`ecco_top_compat.dat`)**: снятие оружия из рук (`inven_unwield`) и извлечение магазина в `useskillon_hook` ограничены строго лежачими/нокаутированными целями (`is_target_prone(target)`); стоячих NPC скрипт больше не разоружает, чтобы не ломать ИИ при переходе в бой (исправляет драку Джои кулаками). В `steal_hook` при поимке (`result == 0`) вызывается `restore_stashed_target`; в `start` (`game_loaded`), `restore_stashed_target` и `gamemodechange_hook` добавлено обнуление `stashed_*` и защита по `LOADGAME` / `COUNTERWIN`. Обновлено описание `{1138}` («Карманник» RU/EN) в `build_run3_balance.py`, пересобран `ecco_top_compat.dat` (`168810` Б).
  2. **`tools/gl_laststand.ssl` (`rpu_russian_uncensored.dat`)**: из `HOOK_COMBATTURN` (`event_type < 0`) убран `destroy_object(who)` на `escaped_list` (беглецы скрываются через `set_obj_visibility(cr, 1)` и перевод в `AI_COWARD`), чтобы `COMBAT_END_DUE_TO_LOAD` / `QuickLoad` посреди боя не обращался к выгруженным криттерам (`gl_laststand.int` `11652` Б).
  3. **`standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl` (`dynamic_theft.dat`)**: в `start` (`game_loaded`) принудительно зануляются `witness_map`, `theft_phase_map`, `theft_time_map`, `theft_tile_map`, `last_luck_save_time` — защищает от протухших указателей `witness` при Load Game на той же карте (когда `map_enter_p_proc` не срабатывает); пересобран `dynamic_theft.dat` (`12418` Б) только для `Fallout2_Gameplay`.
  4. **Проверка `gl_pbs_ai` и `loot.ini`**: подтверждено по коду `gl_pbs_ai.ssl` (`bestweapon_tweaks=1` сравнивает только два однотипных оружия, не затрагивает кулаки), `ai.txt` (`[Thugs]` с `Spear AP=4` при остатке 3 ОД после сближения) и `gl_pbs_critter_loot.ssl` (`weapon_drop_chance=30`, `destroy_weapon_percent=0`: оружие 3-го панка сбрасывается в радиусе 2 гексов). `Fallout2_HD` не затронут; обновлены 4 копии `checksums.json`, синхронизирован `AG_MIRROR`.
- **[2026-12-02 04:36] Основной Чат — `FIX-100`: закрытие 5 групп замечаний ЛЛБ-аудита (пресет `rework_2026`, `Fallout2_Gameplay`) [ТЕСТИРУЕТСЯ]**:
  1. **Wasteland Voices (`gl_wv_core.ssl` + `{russian,english}/{custom.msg,wv_dialog.msg}` -> `wasteland_voices.dat`)**: исправлен маппинг всех городов в `get_small_talk_line()` и `get_quest_line()`, наивные проверки `== 1` заменены на реальные константы завершения из `global.h`/`den.h`/`modoc.h`/`newreno.h`/`sanfran.h`/`v13.h`, реплики Убежища 13 (`5713..5716`) вынесены из `AREA_VAULT_15` в `AREA_VAULT_13`. Вычищены лорные огрехи (`хвост бобра`/`beaver tail` -> `шкуру золотого гекко`/`golden gecko pelt`, `Кокавин` -> `Коковеф`, `Джет` -> `Винт`, `крышки`/`caps` -> `баксы`, `paper script` -> `paper scrip`). Пересобран `wasteland_voices.dat` (`135111` Б) строго для `Fallout2_Gameplay` (`Fallout2_HD` не тронут).
  2. **`tools/gl_laststand.ssl` (`rpu_russian_uncensored.dat`)**: сдача врагов (`trigger_surrender`) ограничена случайными встречами (`is_random_encounter_map`), а `AI_KAGA` (`141`) и прототипы Каги (`PID 489..493`) исключены из сдачи и побега с края карты (`gl_laststand.int` `11806` Б).
  3. **`tools/gl_pbs_steal.ssl` (`ecco_top_compat.dat`)**: хук `HOOK_STEAL` переведён на `register_hook_proc_spec(HOOK_STEAL, steal_hook)`, `is_in_front` считает угол через `rotation_to_tile` (убрано сложение штрафов `-25` и `-35` при краже экипированного оружия), а в `restore_stashed_target` в магазин возвращается `min(loose_now, stashed_mag_cnt)` патронов (`gl_pbs_steal.int` `16902` Б).
  4. **`ecco_config/barter.ini`**: `[SELL] MaxPriceCoef=0.60` (с `0.55`), `Bias=0.35` (с `0.32`), `[BUY] Bias=0.84` без изменений.
  5. **Мелкие чистки**: в `ecco_config/combat.ini` (`melee_range_exclude_pids=385,11,400`) добавлены огнемёты; в `tools/gl_rpg26.ssl` `tohit_handler` учитывает модифицированный апстрим-хуками `hit_chance`; восстановлена CP1251-кодировка в `mods/dynamic_theft.ini` и `sfall/drugs.ini`; в `mods/gl_qol_interface.ini` исправлена опечатка `'D'` -> `'A'`. Пересобран `ecco_top_compat.dat` (`168750` Б), обновлены 4 копии `checksums.json`, синхронизирован `AG_MIRROR`.
- **[2026-12-01 03:13] Основной Чат — `FIX-99`: каноничные описания перков в `perk.msg` (`ecco_top_compat.dat`)**:
  - В `tools/build_run3_balance.py` обновлены RU (`CP1251`) и EN (`ANSI`) описания 6 перков (`{1118}` Великий торговец, `{1138}` Карманник, `{1202}` Пироман, `{1192}` Безобидный, `{1206}` Вор, `{1134}` Мастер воровства) в стиле 1С/1998 без технических формул: добавлены +15% к продажам у Великого торговца, оговорка о крупном оружии в руках у Карманника, `+10` к огненному/зажигательному урону у Пиромана и упоминание скрытности от свидетелей у воровских перков.
  - Пересобран `ecco_top_compat.dat` для `Fallout2_Gameplay` и `rework_2026` (`Fallout2_HD` не затронут), обновлены 4 копии `checksums.json`, синхронизирован `AG_MIRROR`.
- **[2026-12-01 03:03] Основной Чат — `FIX-98`: синхронизация механики и описания «Быстрый доступ» (`combat.ini`, `perk.msg` в `ecco_top_compat.dat`)**:
  - В `ecco_config/combat.ini` (`Fallout2_Gameplay` и пресет `rework_2026`) включено `inventory_cost_per_action=1` (бесплатный вход в инвентарь в бою `0 ОД`, каждое действие с вещами внутри стоит `2 ОД`, с перком «Быстрый доступ» 1 ранга — `1 ОД вместо 2`). `Fallout2_HD` полностью нетронут.
  - Обновлён `{1149}` в `perk.msg` (RU CP1251 + EN ANSI) внутри `ecco_top_compat.dat` (`build_run3_balance.py`), добавлена проверка `inventory_cost_per_action == "1"` в `deep_balance_audit.py`. Пересчитаны 4 копии `checksums.json`, синхронизирован `AG_MIRROR`.
- **[2026-12-01 02:50] Основной Чат — Этап 3 (аудит и доработка стоящих модулей `[ТЕСТИРУЕТСЯ]`, `FIX-97`) [ТЕСТИРУЕТСЯ]**:
  - **[ГОТОВО] Аудит всех уже установленных авторских модулей (`gl_wv_core.ssl`, `gl_laststand.ssl`, `gl_qol_interface.ssl`, `gl_rpg26.ssl`, `gl_highlighting.ssl`) по коду и хукам sFall**:
    1. `gl_wv_core.ssl` (`wasteland_voices.dat`): исправлено смещение аргументов `HOOK_COMBATDAMAGE` (`flags` читало `arg3` = урон по атакующему вместо `arg4` = `flags_target`, из-за чего крики напарников при критических ударах `5970..5984` не срабатывали никогда); добавлен фильтр `flags_src bwand DAM_HIT` и проверка `combat_data` против ложных криков на расчётах ИИ (с fallback `main_ctd == 0` для `dustlight.exe`).
    2. `gl_laststand.ssl` (`rpu_russian_uncensored.dat`): в `trigger_surrender` поправлен порядок операций — ссылки на `INVEN_TYPE_RIGHT_HAND` и `LEFT_HAND` теперь сохраняются *до* вызова `inven_unwield(cr)`, чтобы сдавшиеся враги реально бросали оружие на землю, а не прятали его к себе в рюкзак.
    3. `gl_qol_interface.ssl` (`rpu_russian_uncensored.dat`): исправлен конфликт автозакрытия `INTFACELOOT` — полностью исключены живые NPC (`Steal` / подкладывание взрывчатки больше не захлопываются), а контейнеры/трупы закрываются только если в них реально были предметы на момент нажатия ЛКМ или клавиши `A` (защищает пустые шкафы и багажник). Клавиша `A` теперь закрывает пустой после лута ящик с первого нажатия.
    4. `gl_rpg26.ssl` (`ecco_top_compat.dat` / `rework_2026`): в `tohit_handler` убрано завышение шанса `< 5%` вверх до 5% при штрафе низкой Харизмы; в `combatdamage_handler` добавлена фильтрация `DAM_HIT` и `combat_data`, чтобы при проверке безопасности очереди врагом не спамило `"Выносливость помогла вам устоять на ногах."`.
    5. `gl_highlighting.ssl` (`rpu_russian_uncensored.dat`): снятие временной подсветки при отпускании `Shift` больше не блокируется модальными меню (не залипает после открытия инвентаря с зажатым `Shift`), а `InventoryMoveHandler` читает `get_sfall_arg_at(0/1)` с проверкой `itm != 0`.
  - Синхронизированы: `E:\FALLOUT Ult pjt`, `Fallout2_Gameplay`, `Fallout2_HD`, `balance_presets/rework_2026`, `AG_MIRROR`, 4 копии `checksums.json`. Инсталлятор (`Setup_*.exe`) не перепакован до живого прогона баланса в игре.
- **[2026-12-01 02:30] Основной Чат — Этап 1 плана (`Slice 0.1` завершение, `FIX-96`) [ТЕСТИРУЕТСЯ]**:
  - **[ГОТОВО] Калибровка экономики под честный лут (`ecco_config/barter.ini`)**:
    1. С учётом 100% сохранения оружия и неизрасходованных патронов (`FIX-95`) откалиброван сбыт (`[SELL] Bias=0.32`, `DudeSkillCoef=0.008`, `PerkCoef=0.15`, `MaxPriceCoef=0.55` < `BUY MinPriceCoef=0.65`) и коэффициенты `[PRICE_PER_TYPE]` (`3=0.48` оружие, `0=0.55` броня, `2=0.75` медикаменты, `4=0.90` патроны, `5=1.0` шкуры/трофеи/прочее). Бои и охота выгодно окупаются в `$` НКР, без превращения перестрелок с рейдерами в станок денег.
    2. Переработан `[TOWNDEMAND]` по логике канона 1998 года и караванных маршрутов (добавлен Сан-Франциско `14`, уточнены Ден `1`, Кламат `2`, Модок `3`, Убежище `4`, Гекко `5`, Брокен Хиллс `6`, Нью-Рино `7`, НКР `10`, Реддинг `13`; каждая строка `< 255` символов, без арбитража).
  - **[ГОТОВО] Реалистичное воровство оружия и заряженных патронов у охраны (`tools/gl_pbs_steal.ssl`, `ecco_config/misc.ini`, `rpg26.msg` -> `ecco_top_compat.dat`) [ТЕСТИРУЕТСЯ]**:
    1. В `gl_pbs_steal.ssl` добавлены перехватчики `HOOK_USESKILLON` (`SKILL_STEAL`) и восстановление в `HOOK_GAMEMODECHANGE` (при любом выходе из окна кражи, даже при `steal_count == 0`): у мирных гуманоидных NPC вне боя (исключая напарников) временно открываются для кражи оружие в руках и патроны, заряженные прямо в магазин оружия. При выходе из окна оставшиеся патроны точно возвращаются в ствол, а неиспользованное оружие берется обратно в руки (`wield_obj_critter`); при краже целого заряженного ствола без трогания пачки патронов в кармане магазин возвращается в украденное оружие.
    2. Реалистичный анти-абуз в `ecco_config/misc.ini` (`[STEAL]`): у бодрствующего бойца нельзя стащить тяжелое двуручное оружие (`equip_max_size_awake=5`: Бозар, Миниган, M60, Огнемет, Гранатомет, LSW — только после нокаута), действует порог навыка `30 + size * 15` (нож 45%, пистолет 60%, ПП/дробовик 75%, винтовка 90-105%), усилены штрафы со стороны лица (`-35` vs `-15` со спины) и `-10` на извлечение заряженных патронов; добавлены RU/EN сообщения `{104}`–`{105}` в `rpg26.msg`.
  - Синхронизированы: `E:\FALLOUT Ult pjt`, `balance_presets/rework_2026`, `Fallout2_Gameplay` (`Fallout2_HD` изолирован), `AG_MIRROR`, 4 копии `checksums.json`, `tools/deep_balance_audit.py`.
- **[2026-12-01 00:20] Интеграция инженерного стека MCP в глобальную конфигурацию и скиллы**:
  - **[ГОТОВО] Настроены и установлены MCP-серверы в `~/.gemini/config/mcp_config.json`**:
    1. `sequential-thinking` (npm `@modelcontextprotocol/server-sequential-thinking`): динамический пошаговый движок рассуждений с ветвлением мыслей для анализа сложных скриптовых гонок и расчетов урона.
    2. `sqlite` (pip `mcp-server-sqlite`): быстрый доступ через SQL к базе данных прототипов и баланса `E:\FALLOUT Ult pjt\fallout_data.db`.
    3. `git` (pip `mcp-server-git`): семантический просмотр истории правок и диффов репозитория `E:\FALLOUT Ult pjt`.
    4. `fetch` (pip `mcp-server-fetch`): легкое извлечение веб-документации, форумов NMA/TeamX и GitHub-референсов сразу в чистый Markdown без запуска браузера.
    5. `telegram-bot` (npm `@node2flow/telegram-bot-mcp`): управление ботом баг-репортов (`tools/bug_reporter_bot`), приём отчетов тестеров и рассылка алертов.
  - **[ГОТОВО] Обновлены скиллы**:
    - `fallout2-modder` (добавлен раздел 7: интеграция с MCP-серверами и Ghidra MCP протокол).
    - `universal-web-scraper` (добавлен Уровень 0: встроенный Fetch MCP).
    - `telegram-bot` (добавлен модуль прямого управления через Telegram Bot MCP).
    - `software-craftsmanship` (добавлен раздел 8: пошаговый анализ архитектуры через Sequential Thinking MCP).
  - Верификация: `mcp_config.json` валидирован, `engine_full_audit.py` **46/46 GREEN** на обоих профилях.
- **[2026-11-30 23:40] Основной Чат (Гейм-директор / Lead CTO Antigravity)**:
  - **[ГОТОВО] Создан единый `PRODUCT.md`, актуализированы карты проекта и внедрены честный лут + недушная кража (`FIX-95`)**:
    1. *Видение и карта (`PRODUCT.md`, `PROJECT_MAP.md`, `README.md`)*: создан корневой `PRODUCT.md` по стандарту `product-md-architect` с закреплением закона **ЛЛБ + здравый недушный реализм** и разбивкой улучшений на срезы (`Slices` для `v1.0` и `v1.1`); из `PROJECT_MAP.md` и `README.md` убран «Director's Cut» и устаревшие цифры (`sfall v4.4.8`, `FIX-49`).
    2. *Честный лут (`ecco_config/loot.ini` во всех копиях и `rework_2026`)*: выставлены `destroy_weapon_percent=0`, `reduce_ammo_percent=0,0`, `reduce_ammo_to_zero_chance=0` (оружие и неизрасходованные патроны врага не испаряются после боя; экономика держится через `barter.ini`).
    3. *Недушная кража (`ecco_config/misc.ini` во всех копиях и `rework_2026`)*: в `[STEAL]` для `gl_pbs_steal` смягчены штрафы на пачки патронов и вещи (`chance_steal_count_mod_mult=-1`, `chance_size_mod_mult=-2`, `target_agility_mult=3`, `catch_perception_mult=3`, `town_rep_caught=-2`).
    4. *Верификация*: обновлена проверка `loot.ini` в `tools/deep_balance_audit.py`; пройдены `engine_full_audit.py` (**46/46 GREEN**), `deep_balance_audit.py` (**100% PASS**) и `verify_engine_launch.py` OK.
- **[2026-11-30 04:35] Запланированная корректировка баланса лута, брони и воровства (НА ЗАВТРА, без правки файлов сегодня)**:
  - **[В ПЛАНЕ]** По решению владельца проекта: убрать искусственное исчезновение оружия (`destroy_weapon_percent=0`) и обнуление/урезание патронов (`reduce_ammo_to_zero_chance=0`, честный остаток патронов, которые враг не успел отстрелять в бою) из `ecco_config/loot.ini`; экономику держать за счёт `barter.ini`, веса и редкости у торговцев, без «испарения» вещей (как в оригинале Fallout 2 и у Фокса).
  - **[В ПЛАНЕ]** Разобрать и докрутить кражу у охранников (`gl_dynamic_theft` + `gl_pbs_steal` + логика экипированного оружия в руках): возможность нормально воровать патроны и при высокой прокачке Кражи/условиях оружие, а также перепроверить логику выпадения и разрушения брони от типа смерти.
- **[2026-11-30 03:55] Исправление побега покалеченных напарников и дефолта MapBlurFX (`FIX-94`)**:
  - **[ГОТОВО]** Найдена точная причина побега Сулика в `sfall-log.txt` (`[AI] Сулик FLEEING: I'm Hurt!` при `curHP: 72`, даже на `PARTY SULIK BERSERK` / `minHP: 0`): во всех 95 пресетах `PARTY *` в `rpu_russian_uncensored.dat\data\ai.txt` стояло `hurt_too_much=crippled, blind`, из-за чего при переломе ноги/руки любой напарник (включая `AGGRESSIVE`, `CUSTOM` и `BERSERK`) бросал бой и убегал каждый ход.
  - **[ГОТОВО]** В `data/ai.txt` (`Fallout2_Gameplay`, `Fallout2_HD`, мастер-репо) обновлены 54 пресета напарников: у `PARTY * BERSERK` выставлено `hurt_too_much=` (никогда не бегут от травм), у `PARTY * AGGRESSIVE` / `CUSTOM` — `hurt_too_much=blind` (сражаются со сломанной ногой/рукой, отступают только при ослеплении); `DEFENSIVE`/`COWARD` сохранили `crippled, blind`. В `tools/gl_laststand.ssl` сброс залипшего `DAM_FLEE` для напарников (`HP > 30%`) оставлен при условии отсутствия `DAM_BLIND`.
  - **[ГОТОВО]** В `mods/gl_map_blur_fx.ini` обоих профилей выставлен `Enable=0` по умолчанию (в sFall 5.1.5.1 нет `set_shader_type(shader, 4)`, поэтому любой DX9-шейдер размывает весь кадр вместе с окнами интерфейса; тумблер в лаунчере сохранён). Пройдены `engine_full_audit.py` **46/46 GREEN** (оба профиля), `deep_balance_audit.py` **100% PASS** и `verify_engine_launch.py` OK.
- **[2026-11-30 02:34] Исправление инверсии MapBlurFX и локализации Hero Appearance (`FIX-93`)**:
  - **[ГОТОВО]** Исправлена инверсия размытия экрана в `tools/gl_map_blur_fx.ssl` (`DB_MapBlurFX.dat`): в sFall `set_shader_mode(shader, mask)` задаёт список *исключённых* режимов, поэтому связка `set_shader_mode(mask) + activate_shader` размывала саму игру и отключалась при нажатии Escape / открытии меню. Заменено на `HOOK_GAMEMODECHANGE` (`gamemode_handler`): `activate_shader` вызывается строго при `get_game_mode bwand active_mask`, а на карте/в бою вызывается `deactivate_shader`. Перекомпилирован `gl_map_blur_fx.int`, пересобран `DB_MapBlurFX.dat` (`1345` Б) во всех 4 копиях, обновлены 4 манифеста `checksums.json`.
  - **[ГОТОВО]** В `appearance/APPEARANCE.DAT`, `hmr01s00.dat` и `HMR01S01.DAT` обоих профилей (`Fallout2_Gameplay`, `Fallout2_HD`) добавлена отсутствовавшая папка `text\russian\game\*.msg` (ранее русские `.msg` лежали только в `text\english\game\`). Проверены валидность DAT2/FRM в `hmr00s01.dat`, `hmr00s02.dat`, `hmr02s00.dat` и отсутствие конфликтующих `_hmjmps*` в `mods/` и `data/`.
  - Пройдены `engine_full_audit.py --profile` **46/46 GREEN** (оба профиля) и `verify_engine_launch.py` OK.
- **[2026-11-30 01:58] Lead CTO & Release Engineer (Antigravity)**:
  - **[ГОТОВО] Релизная приёмка и сборка дистрибутива v1.0 (`FIX-92`, Release Freeze)**:
    1. *Чистые пути (`launcher_nextgen/main.py`, `tools/verify_engine_launch.py`)*: убрана жёсткая синхронизация в `E:\Games\Fallout2_Ultimate` из `save_config()`, dev-путь вынесен только под `not getattr(sys, 'frozen', False)`; в `verify_engine_launch.py` добавлены `--profile` и `--exe`; профили `Fallout2_Gameplay` и `Fallout2_HD` очищены от 29 остаточных логов и `.bak`/`.bak448`; пересобран `Fallout2_NextGen_Launcher.exe` (97 874 872 Б).
    2. *Инсталлятор и Clean-Install Smoke Test (`installer/setup_script.iss`)*: исправлена синтаксическая ошибка `Types:` в `[Types]`, в сборку добавлены `balance_presets/` (без `.bak`), `README.md`, `CREDITS.md`, актуальный `Docs/engine_full_audit.py` и `CHANGELOG_2026.txt`; скомпилирован `E:\Projects\Fallout2_Dist\Setup_Fallout2_Ultimate_2026.exe` + `Setup_Fallout2_Ultimate_2026-1.bin` (`ISCC rc=0`, ~4.49 ГБ). Выполнена тихая тестовая установка в `E:\Fallout2_CleanTest`: **Integrity Doctor 28/28 PASS**, `engine_full_audit.py --profile` **46/46 GREEN** (Gameplay и HD), `verify_engine_launch.py` OK для `Gameplay\fallout2.exe`, `HD\fallout2.exe` и `HD\dustlight.exe`, `0` ошибок в `sfall-log.txt`/`debug.log`, временная папка удалена.
    3. *Публичная документация и бот*: обновлены `README.md` (Director's Cut v1.0, `46/46`, `FIX-91`, горячие клавиши с `K`, ссылки на Boosty и `@fallout2_ult_support_bot`), создан `CREDITS.md` и `Start_Bug_Bot.bat`; проверено закрытие `tools/bug_reporter_bot/config.json` и `bugs_inbox/` в `.gitignore`.
    4. *Синхронизация и Git*: синхронизированы `E:\Games\Fallout2_Ultimate`, зеркало `d:\AG games mods\fallout2-ultimate-wasteland-2026` и выполнен локальный коммит.
- **[2026-11-30 00:55] Исправление активации шейдера размытия `DB_MapBlurFX.dat` (`FIX-91`)**:
  - **[ГОТОВО]** Найдена причина, по которой после выключения и обратного включения размытие фона (`MapBlurFX`) не работало даже при `Enable=1` в `mods\gl_map_blur_fx.ini`: в `tools/gl_map_blur_fx.ssl` (`DB_MapBlurFX.dat\scripts\gl_map_blur_fx.int`) после `load_shader` вызывался только `set_shader_mode(shader, mask)`, а вызов **`activate_shader(shader)`** отсутствовал (по дизассемблеру `ddraw.dll` v5.1.5.1 `load_shader` создаёт шейдер с флагом активности `+0x14 = 0`, а `set_shader_mode` его не включает); вдобавок внутри `DB_MapBlurFX.dat\shaders\MapBlur.fx` оставалась старая 1225-байтная версия шейдера вместо оптимизированной 1662-байтной.
  - В `tools/gl_map_blur_fx.ssl` добавлен `activate_shader(shader);`, скрипт перекомпилирован (`compile.exe`, 1642 Б), пересобран `DB_MapBlurFX.dat` (с оптимизированным `MapBlur.fx`, 1241 Б), обновлён в `Fallout2_Gameplay`, `Fallout2_HD`, `mods/` и зеркале AG, пересчитаны 4 манифеста `checksums.json` и пересобран `Fallout2_NextGen_Launcher.exe`. Пройдены `verify_integrity` (`28/28`), `engine_full_audit.py` (`46/46` оба профиля), `deep_balance_audit.py` (`100%`) и `verify_engine_launch.py`.
- **[2026-11-29 23:58] Системная диагностика GPU и оптимизация DX9-цикла (`FIX-90`)**:
  - **[ГОТОВО]** Устранена первопричина 94% / 171 Вт / 69.4°C загрузки `RTX 2060 Super` (подтверждено дизассемблером `ddraw.dll` sFall `v5.1.5.1` и `f2_res.dll`):
    1. В `ddraw.ini` отсутствовала секция `[System]` (ключи `ProcessorIdle=1`, `SingleCore=0`, `OverrideArtCacheSize=1` лежали в `[Misc]`, откуда sFall 5.1.5.1 их не читает; переменная простоя главного цикла оставалась `-1`, без `Sleep()`).
    2. `f2_res.ini` держал `CPU_USAGE_FIX=0` (в лаунчере принудительно блокировался в `0`, тогда как `f2_res.dll` использует `MsgWaitForMultipleObjectsEx(..., 1ms)` и sFall 5.1.5.1 специально интегрирован с этим флагом).
    3. `LimitFPS=1` в `ddraw.dll` v5.1.5.1 включал принудительный DX9 `Refresh()` на каждом вызове опроса ввода `GetDeviceState` (`0x1000c989 -> 0x100f6b50`), гнал полный шейдер палитры 2560×1440 до `EndScene()` и сбрасывал `Present()` до 8 мс (`125 FPS`, `D3DPRESENT_INTERVAL_IMMEDIATE`) без `Sleep()`.
    4. Профиль `fallout2.exe` в драйвере NVIDIA DRS отсутствовал.
  - **[ПРИМЕНЕНО И ПРОВЕРЕНО]**: во всех копиях `ddraw.ini` (`Gameplay`, `HD`, `golden_configs`, `balance_presets`, корень репо) добавлена секция `[System]` (`ProcessorIdle=1`, `SingleCore=0`, `OverrideArtCacheSize=1`), убраны мёртвые ключи `GraphicsMode=6`/`GPUSync=0`, выставлен `LimitFPS=0`; в `f2_res.ini` оставлен `CPU_USAGE_FIX=0` (во избежание двойного замедления бега/скролла с `ProcessorIdle=1`); создан профиль NVIDIA DRS `"Fallout 2 Ultimate Wasteland"` (`fallout2.exe`, `dustlight.exe`, `fallout2-ce.exe` -> `Frame Rate Limiter=120`, `Vertical Sync=App Controlled`, `Power Management=Normal` — т.к. `VSync Force On` / 60 Гц блок в синхронном 2D DX9 рендере резал бег, скролл и курсор до ~20–30 FPS); обновлены `launcher_nextgen/main.py` (`_normalize_ddraw_sections`, `_ensure_nvidia_drs_profile`) и `tools/engine_full_audit.py` (**46/46 PASS** на обоих профилях, `deep_balance_audit.py` **100% PASS**).
- **[2026-11-29 22:22] Интеграционный аудит (Adversarial Integration Audit Antigravity)**:
  - **[ГОТОВО] Сквозной аудит интеграции Прогонов 1–3 (`FIX-86..FIX-88`) и всех 29 слоёв VFS (`FIX-89`)**:
    1. *Аудит всех 97 глобальных/хук-скриптов (`HOOK_*`, `set_sfall_global`), INI-ключей и хоткеев*: проверены цепочки всех `HOOK_*` (`HOOK_TOHIT`, `HOOK_COMBATDAMAGE`, `HOOK_COMBATTURN`, `HOOK_STEAL`, `HOOK_DESCRIPTIONOBJ`, `HOOK_USESKILL`, `HOOK_USESKILLON`, `HOOK_USEOBJ`, `HOOK_USEOBJON`, `HOOK_STDPROCEDURE`, `HOOK_KEYPRESS`, `HOOK_GAMEMODECHANGE`), sFall-глобалы `<= 8` символов и матрица клавиш (`0` коллизий). Подтверждено отсутствие конфликтов у отключённых модулей `fo2tweaks.ini` и корректное сложение `gl_g_grenades_tohit` (`arg7`) с `gl_rpg26`, а также корректный мёрж `rpu_russian_uncensored.dat\data\ai.txt` (`EcCo` + `Miria`).
    2. *Устранение 5 доказанных дефектов (`FIX-89`)*: (a) исправлен NULL-вызов `obj_pid(weapon)` в `tools/gl_g_auto_reload.ssl` (`mods/fo2tweaks.dat` обоих профилей — причина `Script Error: op_obj_pid: obj is NULL` в `debug.log`); (b) в `ecco_top_compat.dat` (`Gameplay`, `rework_2026`, `baseline_verified`) возвращены диалоги изучения крафта EcCo (`CRFT_EXP` у Смитти, `CRFT_DRG` у д-ра Троя и EN-строки `1001..1041`/`7700..7705` в `vcdrtroy.msg`) поверх `rpu_russian_uncensored.dat` с сохранением 3D-голов и `FIX-66`/`FIX-80`; (c) в `InventoryFilter.dat\InvenFilter.ini` (оба профиля) очищен `ToolGroupPids` от `556, 647, 247, 393` и поправлен `.strip()` в `tools/engine_full_audit.py`; (d) в `tools/switch_balance_preset.py` ветка `baseline` переключена на `engine_full_audit.py --profile`; (e) пересчитаны 4 манифеста `checksums.json` (`verify_integrity()` **28/28 PASS**).
    3. *Верификация и изоляция*: `Fallout2_HD` (`Canon / Clean`) полностью изолирован (`0` скриптов EcCo); `engine_full_audit.py` **42/42 GREEN** (оба профиля), `deep_balance_audit.py` **100% PASS**, round-trip `baseline <-> rework` (`rc=0`), `verify_engine_launch.py` OK (`0 crash.dmp`).
- **[2026-11-29 21:48] Баланс и Ролевой Дизайн (Balance & Lore Director Antigravity)**:
  - **[ГОТОВО] [ТЕСТИРУЕТСЯ] Прогон 3 из 3 — Экономика, бартер, лут, крафт, перки и химия (`FIX-88`, завершение трилогии ребаланса, только `Fallout2_Gameplay`)**:
    1. *Экономика и защита от арбитража (`ecco_config/barter.ini`)*: активирован `gl_pbs_barter` (`Enabled=1`, `PartyMoneyMult=0.8`, `PartySkillDiffCoef=0.4` для помощи спутников без подмены навыка игрока); цена продажи привязана к навыку (`Sell Bias=0.30`, оружие `0.6`, броня `0.7`, химия `0.8`), а потолок продажи `MaxPriceCoef=0.55` жёстко отделён от минимального порога покупки `MinPriceCoef=0.65` (защита от 1:1 арбитража даже при 150% Бартера + *Великий торговец*), сохранены региональные цены `TOWNDEMAND` и расчёт цены от остатка зарядов меднаборов.
    2. *Трофеи и дефицит патронов (`ecco_config/loot.ini`)*: активированы `weapon_drop_chance=30`, поломка дублей оружия в хлам `destroy_weapon_percent=30` (первый ствол каждого PID гарантированно сохраняется), урезание лишних патронов (`45..65%` / `35%` сгорания стека — согласовано с дорогим энерговыстрелом из Прогона 2) и химии (`65%`) на трупах, разрядка оружия на картах (`unload_weapons=1`) и сохранение частей монстров (`[MONSTER_PARTS] enable=1`). Проверены рецепты `config/pbs_craft.ini` — эксплойтов заработка не выявлено.
    3. *Перки, химия и разведение `HOOK_STEAL` (`sfall/perks.ini`, `sfall/drugs.ini`, `gl_dynamic_theft.ssl` + `gl_pbs_steal.ssl`)*: усилены *Мастер воровства* (`MasterThiefBonus=25`) и *Переговорщик* (`NegotiatorBonus=15`), *Bonus Rate of Fire* оставлен на `Level=999`, обновлены RU/EN описания 6 перков в `ecco_top_compat.dat\text\*\game\perk.msg` (*Наблюдательность*, *Целитель 6–12*, *Мастер воровства +25*, *Быстрый доступ 2 ОД*, *Понимание до 7 книг*, *Переговорщик +15%*). В `sfall/drugs.ini` (`Count=8`, `JetWithdrawal=0`) запрещено стаканье 2–4 доз для *Mentats*, *Buffout*, *Psycho*, *Jet*, *Hercules* и *Dragon Skin* (`NumEffects=2`). Устранён конфликт `HOOK_STEAL` через флаг `DYN_BLK` между `gl_dynamic_theft.int` (свидетели) и `gl_pbs_steal.int` (формула веса/ловкости и репутация, в `ecco_top_compat.dat`).
    4. *Замкнутый аудит и фиксация трилогии (`tools/deep_balance_audit.py`)*: в `deep_balance_audit.py` добавлена сквозная проверка всех инвариантов Прогонов 1–3 (`rework_2026` и чистый откат `baseline_verified`); `sfall-log.txt` подтвердил `Added 8 of 8 drugs`, `engine_full_audit.py` **42/42 PASS** на обоих профилях (`Fallout2_HD` полностью изолирован), `deep_balance_audit.py` **100% PASS**, round-trip `baseline <-> rework` OK, `verify_engine_launch.py` OK (`0 crash.dmp`).
- **[2026-11-29 21:33] Баланс и Ролевой Дизайн (Balance & Lore Director Antigravity)**:
  - **[ГОТОВО] [ТЕСТИРУЕТСЯ] Прогон 2 из 3 — Боевая система, баллистика, броня и тактика ИИ (`FIX-87`, только `Fallout2_Gameplay`)**:
    1. *Активация и калибровка `ecco_config/combat.ini` (`rework_2026`)*: впервые включён модуль урона EcCo `[DAMAGE] enabled=1` (при `DamageFormula=0` в `ddraw.ini`), откалибрована формула бронебойности (`dt_mode_positive=0`, `dt_mode_negative=1`, `dt_mult_negative=1.3`) и `burst_critical_fraction=0.5`, включён бонус базового рукопашного удара на кастетах (`unarmed_weapon_punch_bonus=1`) и ограничены нелепые отбросы (`knockback_limit=8`, `div=14`, `perk_div=6`).
    2. *Матрица боеприпасов, энергооружия, взрывчатки и CQB*: активированы `[AMMOCOST]` (энергооружие расходует `2..5` зарядов с проверкой `CheckWeaponAmmoCost=1`), `[ATTACK_MODES]` (`-20` DR Adjust на колющий удар и обычный бросок), `[DAMAGE_TYPE]` (огонь для Молотова `159`, `632`, `641` в связке с `gl_molotov.int`), `[EXPLOSIVES]` (динамит `40..65`, пластид `55..100`), `[EFFECTS]` (ЭМИ-граната выводит из строя сервоприводы силовой брони `3/232/348/349` на 1 ход), `[CRITICALS]` (`enable_tweaks=1`, `drop_flag_fix=1`), `[DEATHANIM]` (`duplet_fix_pids=94,385`, `melee_gore`) и `[TOHIT]` (штраф `-30/-20` в упор для длинноствола без обреза `385`). В `[APCOST]` для перезарядки выставлено `reload_cost=3` (выгоднее открытия инвентаря за `4 ОД`, с перком Быстрая перезарядка — `1 ОД`), остальные параметры Прогона 1 (`[THROWING]`, `[STEALTH]`, `[BONUS_MOVE]`, `[EXP_FOR_KILL]`, `carry_unspent_ap=2`) сохранены без изменений.
    3. *Тактика ИИ и совместимость хуков*: в `[AI]` включены `called_tweaks=1` (`called_int_req=6,4,3`, `called_freq_mult=0.7` — ~14% прицельных у бойцов и 25% у боссов без спама по глазам от тупых рейдеров) и `bestweapon_tweaks=1` (`bestweapon_ref_armor_pid=17`); проверена полная совместимость с 5 секциями Мирии в `ai.txt`, `gl_pbs_damage_mod` + `gl_pbs_weapons` + `gl_pbs_critical_table` -> `gl_rpg26` (`_spec`) и `gl_laststand` (`HOOK_COMBATTURN`). Прототипы оружия/брони (включая `0x0D` у `PID 10/351/500`) прошли симуляцию по 5 тирам без конфликтов; экономика (`barter.ini`, `loot.ini`, `perks.ini`) не трогалась (вынесено в Прогон 3).
    4. *Верификация и синхронизация*: пересобран пресет `rework_2026`, пройден round-trip `baseline <-> rework`, `engine_full_audit.py` **42/42 GREEN** на обоих профилях (`Fallout2_HD` полностью изолирован), `deep_balance_audit.py` **100% PASS**, `verify_engine_launch.py` OK (`0 crash.dmp`).
- **[2026-11-29 21:08] Баланс и Ролевой Дизайн (Balance & Lore Director Antigravity)**:
  - **[ГОТОВО] [ТЕСТИРУЕТСЯ] Прогон 1 из 3 — Ролевой фундамент 2026 (`FIX-86`, только `Fallout2_Gameplay`)**:
    1. *Бэкап и переключатель пресетов*: полный эталонный баланс до правок упакован в `Backups/balance_backup_full_verified_20261129_200407.zip` (481 файл) и `balance_presets/baseline_verified/`; добавлен переключатель `tools/switch_balance_preset.py` и `.bat`-ярлыки в `E:\Games\Fallout2_Ultimate\` (`ПЕРЕКЛЮЧИТЬ_НА_БАЗОВЫЙ_БАЛАНС.bat` / `ПЕРЕКЛЮЧИТЬ_НА_НОВЫЙ_БАЛАНС_2026.bat`).
    2. *SPECIAL и производные статы (`sfall/stats.ini`)*: `HPDependOnBonusStats=1`, `[7]` Max HP (`15+ST+2*EN`), `[8]` Max AP (`5+AG/2`), `[14]` Heal Rate сдвинут на поощрение нечетных значений Выносливости (`shift2=-1, multi2=0.5` -> EN 5=2, EN 7=3, EN 9=4), `[31]` Rad Resist `3*EN`, `[32]` Poison Resist `(EN-1)*6%`.
    3. *Навыки и честные подписи (`sfall/skills.ini`, `skill.msg` RU/EN)*: перенастроены `Throwing` (`15+4*AG+PE`), `First Aid` (`5+2*(PE+IN)`), `Doctor` (`10+PE+2*IN`), `Traps` (`15+2*PE+AG`), `Speech` (`6*CH`), `Barter` (`5*CH+IN`), `Outdoorsman` (`5+3*EN+2*IN`); формулы `{305..317}` синхронизированы в `ecco_top_compat.dat`.
    4. *Модуль `[ТЕСТИРУЕТСЯ] gl_rpg26` (`tools/gl_rpg26.ssl`, `mods/rpg_balance_2026.ini`, `rpg26.msg`)*: аура лидерства Харизмы напарников в радиусе 12 гексов (`CH>=6 -> +2%..+10%` CtH, `CH<=2 -> -3%..-6%`), сопротивление Выносливости нокдаунам/оглушению (`EN>=7 -> 10%..40%`), и лимит книг (`MaxBooksPerSkill=5`, `+2` за *Comprehension*, потолок `85%`, упаковано в `RPG_BK_A`/`RPG_BK_B`, 0 инвазивных записей в память).
    5. *`ecco_config/combat.ini` (срез 1)*: активированы `[APCOST]` (`inventory_cost_per_action=0` -> 4 AP базово, `carry_unspent_ap=2`), `[BONUS_MOVE]` (`move_points_per_level=3`), `[THROWING]`, `[STEALTH]` (нокаут и скрытая атака) и `[EXP_FOR_KILL]`, при `[DAMAGE] enabled=0` (отложено строго на Прогон 2).
    6. *Верификация*: `compile.exe` 0 ошибок, `quest_designer_audit.py` CLEAN, round-trip `baseline <-> rework` OK, `engine_full_audit.py` **42/42 GREEN** (Gameplay & HD изолированы), `deep_balance_audit.py` **100% PASS**, `verify_engine_launch.py` OK.
- **[2026-11-29 20:22] Основной Чат (Senior Game Developer Antigravity)**:
  - **[ГОТОВО] Второй круг контрольного аудита и шлифовки (`FIX-85`, Feature Freeze)**:
    1. *`[ТЕСТИРУЕТСЯ] dynamic_theft` (`gl_dynamic_theft.ssl`)*: вложенные временные `create_array(4, 0)` и сырой `Critter*` заменены на плоские сохранённые карты скаляров (`dyn_dt_ph`, `dyn_dt_tm`, `dyn_dt_tl`) и runtime `fix_array` карту свидетелей с очисткой в `map_enter_p_proc`.
    2. *`wasteland_voices` (`gl_wv_core.ssl` / `gl_wv_extended.ssl`)*: добавлена проверка `critter_kill_type` (исключены животные/роботы/растения), добавлены `PID_K9`..`PID_CAT_JULES` в исключения (незавербованный K-9 больше не блокируется), разведены территории `core` vs `extended` через `is_extended_area()`.
    3. *`gl_qol_interface.ssl` + `InventoryFilter`*: пустой сундук закрывается по `'A'` (30) вместо `'D'` (32 = `DropAllButtonKey`), а автозакрытие по `pressed==0` ограничено координатами основного окна лута, не задевая боковые вкладки фильтров.
    4. *Квесты, EN `dialog_female` и `setup_script.iss`*: добавлена проверка `get_super_car == false` в `tools/nctray.ssl` (`Node024`), досинхронизированы недостающие EN-строки в 11 `dialog_female/*.msg` (`rpu_russian_uncensored.dat` и `foxx_rebuild_tribute.dat`), актуализирован `Canon / Clean` (`fallout2.exe`) в `installer/setup_script.iss`, убран `tmp3wdiwo2t.ssl` в архив, синхронизированы оба профиля, `E:\Games\Fallout2_Ultimate`, зеркало AG и `checksums.json`.
    5. *Верификация*: `verify_integrity` **28/28 PASS**, `engine_full_audit.py` (дефолт, Gameplay, HD) **100% GREEN**, `deep_balance_audit.py` **100% PASS**, `verify_engine_launch.py` OK.
- **[2026-11-29 19:57] Основной Чат (Senior Game Developer Antigravity)**:
  - **[ГОТОВО] Полировка текущей базы без добавления новых фич (`FIX-84`, Feature Freeze)**:
    1. *Лаунчер (`main.py`)*: в `read_config()` включён `SetProcessDpiAwareness(1)` для точного определения `2560x1440` без `launcher_config.json` при DPI scaling Windows, `round()` для громкости (`80%` вместо `79%`) и чтение `f2_res.ini`/`ddraw.ini` при холодном старте.
    2. *Английский паритет и `KeysHelp`*: добавлены 15 недостающих строк `1000..1031` в EN `dialog/kcdunton.msg` и `dialog_female/kcdunton.msg`; переведён на английский `InventoryFilter.dat/text/english/game/inventory_filter.msg`; оверлей `KeysHelp.dat` переведён с конфликтующей клавиши `J` (`fo2tweaks J=Home`) на свободную `K` (`0x25`) с точными подписями (`F4/F9`, `F5/F8`, `Ctrl+T/G`, `Shift/Caps Lock`), кнопка `K` добавлена в `ui/index.html`.
    3. *Шрифты CP1251 и чистота `tools/`*: убраны «ёлочки» `«»` из `gl_temple_hints.ssl` (перекомпилирован), 8 `.msg` и `wasteland_voices` `custom.msg`; пересобраны `foxx_rebuild_tribute.dat`, `wasteland_voices.dat`, `checksums.json` и `Fallout2_NextGen_Launcher.exe`; старые черновики/тесты перенесены в `tools/_archive_unused/`.
    4. *Верификация*: `verify_integrity` **28/28 PASS**, холодный тест `read_config()` OK (`2560x1440`, `80%`), `engine_full_audit.py` **42/42 GREEN** (оба профиля), `deep_balance_audit.py` **100% PASS**, `verify_engine_launch.py` OK, smoke-тест EXE OK.
- **[2026-11-27 02:32] Основной Чат (Senior Game Developer Antigravity)**:
  - **[ГОТОВО] Сквозной аудит игры, модов и лаунчера (`FIX-83`)**:
    1. *Talking Heads (9 персонажей)*: восстановлены потерянные 3D-головы при `start_gdialog` (`-1,-1` -> `HEAD_ID, BKG_ID`) для Сержанта Гранита (`112,15` в `tools/enclave/qcgranit.ssl`), Каги 1..4 (`123,21` в `tools/kaga/eckaga1..4.ssl`), Лары (`15,3`), Ардин Бакнер (`45,2`), Элизы (`35,20`) и Мирии (`26,13`); пересобран `foxx_rebuild_tribute.dat`.
    2. *VFS-изоляция `Canon / Clean`*: 26 EcCo/Ultimate-файлов (`00000011/351/500.pro`, `quests.txt`, `gl_pbs_useobjon_sneak.int`, `gl_molotov.int`, 20 NPC-скриптов) вынесены из `Gameplay/mods/rpu_russian_uncensored.dat` в `ecco_top_compat.dat` с изоляцией в `enforce_canon_isolation()`.
    3. *Скрипты, INI и тексты*: перекомпилирован `wasteland_voices.dat` (`gl_wv_extended.int` 8194 Б), добавлен `;` перед первой строкой `wasteland_voices.ini`, синхронизирован полный `Gameplay/mods/gl_qol_interface.ini`, удалены дубли мужских реплик `{113}`/`{108}` в `dialog_female/vcrandal.msg` и `vcskeeve.msg`, удалены мёртвые `MapBlurFX.ini` и `game#patch.cfg`.
    4. *ReShade DX9 и лаунчер*: в `presets/reshade` добавлены 2D-шейдеры `FXAA.fx` и `SoftBloom.fx`, настроенные `lut_soft.png`/`lut_cinema.png`, обновлены `preset_soft_163.ini`/`preset_cinema_88.ini` и логика применения в `main.py`; в `ui/index.html` исправлена подсказка `R / X / Ctrl+T`, в `mods_data.js` уточнён статус `Dustlight`, обновлены `golden_configs` и `checksums.json` (28/28), пересобран `Fallout2_NextGen_Launcher.exe`.
    5. *Верификация*: `verify_integrity` **28/28 PASS**, `engine_full_audit.py` **42/42 GREEN** (оба профиля), `deep_balance_audit.py` **100% PASS**, `verify_engine_launch.py` OK, smoke-тест EXE OK.
- **[2026-11-27 01:43] Основной Чат (Senior Game Developer Antigravity)**:
  - **[ГОТОВО] Починено аппаратное GPU-сглаживание картинки (`FIX-82`)**:
    - В `launcher_nextgen/main.py` (`save_config()`) исправлена передача `GraphicsWidth=0, GraphicsHeight=0` в `ddraw.ini` (из-за которой sFall DX9 создавал BackBuffer 1280×720 в масштабе 1:1 и `TextureFilter=2` не работал). Теперь для `fullscreen` и `borderless` передаются нативные `GraphicsWidth=w, GraphicsHeight=h` (`2560×1440`), так что видеокарта аппаратно сглаживает игровой рендер `1280×720` при выводе на экран.
    - Обновлены оба профиля, `golden_configs`, пересобран `Fallout2_NextGen_Launcher.exe` (smoke-тест OK), `verify_engine_launch.py` OK, `engine_full_audit.py` **42/42 GREEN**.
- **[2026-11-27 01:36] Основной Чат (Гейм-директор / Lead CTO Antigravity)**:
  - **Зафиксирован двухслойный план углубления боёвки и ИИ врагов для `v1.1` (`Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md`, `[ТЕСТИРУЕТСЯ]`)**:
    1. *Слой 1 (Прокачка врагов)*: Динамические боевые специализации/перки врагов в хуках sFall (снайперы, штурмовики, рукопашники, тяжи, боссы), поднятие `called_freq` (`25..35`) + `chem_use` в `data/ai.txt`, умная смена длинноствола на пистолет/нож в клинче через `HOOK_BESTWEAPON` + `HOOK_CANUSEWEAPON`.
    2. *Слой 2 (Новые механики боёвки)*: Позиционные укрытия (`Cover` через `BLOCKING_TYPE_SHOOT`) и бонусы за фланг/спину (`OBJECT_CUR_ROT` + `rotation_to_tile`) в `HOOK_TOHIT`/`HOOK_AFTERHITROLL`; бесплатные шаги манёвра (`set_combat_free_move`) от Ловкости и веса брони; штраф длинностволу в упор (`1–2` гекса) + подавление очередью; защита в обороне (бонус `AC` за неизрасходованные ОД).
    3. *Ограничения движка*: Отказ от рискованного XCOM-Overwatch в `HOOK_MOVECOST`; полная Dual-Engine совместимость без прямой записи в память x86. В `v1.0` не добавляется (Release Freeze).
- **[2026-11-27 01:35] Основной Чат (Senior Game Developer Antigravity)**:
  - **[ГОТОВО] Исправление подсветки (ящики, лестницы/люки, враги заранее), отключения `MapBlurFX` и аудит всех галочек лаунчера (`FIX-81`)**:
    1. *Подсветка (`tools/gl_highlighting.ssl`)*: для контейнеров `item_type_container` убран отсев по `FLAG_NOHIGHLIGHT` (сохранены фильтр `FLAG_HIDDEN` и пустых полок `148/150/154/156`); в `LIST_SCENERY` добавлены переходы `stype 1..4` (`Stairs`/`Elevator`/`Ladder`) и люк `33554629` даже при `sid == -1`; реализован `IsInLOS` (`CheckLOS` через `BLOCKING_TYPE_SHOOT`), `SkipEmpty` и опциональная подсветка живых врагов/существ до боя (`Critters`, оранжевый контур 32).
    2. *Отключение размытия (`DB_MapBlurFX.dat`, `tools/gl_map_blur_fx.ssl`)*: скрипт Фокса внутри `DB_MapBlurFX.dat` (игнорировавший `gl_map_blur_fx.ini`) заменен на наш `gl_map_blur_fx.int` с поддержкой `Enable=0/1` и защитой `shader < 0`.
    3. *Аудит всех галочек лаунчера (`main.py`, `index.html`, `app.js`, `gl_temple_hints.ssl`)*: восстановлены `[Highlighting]` и `[Settings]` в `gl_highlighting.ini`/`gl_qol_interface.ini` (`_ensure_ini_section`), добавлены `section_hints` (перенес `TempleTutorial` в `[Misc]` и `GPUSync` в `[Graphics]`), `gl_temple_hints.ssl` переведен на 8-символьный `GL_TMPLT` и развернут в VFS, `qolCloseOnTakeAll` теперь переключает и `AutoCloseEmptyContainers`, починен `Borderless` (`Mode=6`), добавлен переключатель `hlCritters` и убран конфликт `hlSkipEmpty` с серыми пустыми ящиками.
    4. *Верификация*: round-trip тест всех 18+ настроек лаунчера OK, `Fallout2_NextGen_Launcher.exe` пересобран и развернут (smoke-тест OK), `sfall-log.txt` 0 ошибок скриптов, `engine_full_audit.py` **42/42 GREEN** на обоих профилях, `verify_engine_launch.py` OK.
- **[2026-11-27 00:26] Вспомогательный Чат (Balance & Lore Director)**:
  - **[ГОТОВО] Калибровка баланса EcCo, закрытие эксплойтов и изоляция Canon-профиля (`FIX-80`)**:
    1. *Активация EcCo в `Gameplay`*: в `ddraw.ini` раскомментированы 5 балансных INI (`DerivedStats`, `SkillsFile`, `PerksFile`, `BooksFile`, `DrugsFile` в `sfall\`) и закреплены в `launcher_nextgen/main.py` (`_sync_ecco_ddraw_inis()`); удалены мертвые `mods\Perks.ini` (`Traits Plus`), `mods\Drugs.ini` и корневые `gl_ammomod.int`. В `fo2tweaks.ini` (`Gameplay`) выставлены `no_drop_items_on_death=0` и `no_scope_penalty=0`; в `upu.ini` обоих профилей отключен повторный фарм перегона браминов (`repeatable_brahmin_drive=0`).
    2. *Скрипты и эксплойты*: в `vcdrtroy.ssl` закрыт бесконечный фарм `+500 XP` / `+5` кармы (`LVAR_Flags bwand 512`), в `nimrbsf.ssl` добавлен `unlock_xp_given` для `NodeScience`, в `gl_laststand.ssl` (`[ТЕСТИРУЕТСЯ]`) шанс сдачи снижен до `25%` с однократной проверкой на врага за бой (`surrender_rolled_list` / `laststand_rolled_list`).
    3. *VFS и изоляция `Fallout2_HD`*: из `foxx_rebuild_tribute.dat` убран ошибочный `00000455.pro` (вернулась вместимость багажника `300`), в `Gameplay` восстановлены `vcharry.int` и `vcconnar.int` от EcCo, из `Fallout2_HD\mods\rpu_russian_uncensored.dat` вычищены 27 артефактов EcCo/`gl_molotov.int`.
    4. *Верификация*: пересобран `Fallout2_NextGen_Launcher.exe` (синхронизировано с `E:\Games\Fallout2_Ultimate` и `D:\AG games mods`), обновлены `deep_balance_audit.py` (Big-Endian `.pro`) и `engine_full_audit.py` (`L8_ECCO_SFALL_INIS`/`L8_CANON_ISOLATION`). Проверены загрузка `3/3 books` и `4/4 drugs` в `sfall-log.txt`, `engine_full_audit.py` **42/42 GREEN**, `deep_balance_audit.py` **100% PASS**, `verify_engine_launch.py` **OK**.
- **[2026-11-26 23:45] Основной Чат (Senior Game Developer Antigravity)**:
  - **[ГОТОВО] Починена музыка в игре и закрыты найденные баги (`FIX-79`, баланс не затрагивался)**:
    1. *Первопричина отсутствия музыки*: в `fallout2.cfg` (и `Backups/golden_configs/fallout2.cfg`) стояли `music_path1=sound\music\` и `music_path2=sound\music\` (пустая папка) вместо `data\sound\music\` (где лежат 31 `.acm` 44.1 кГц), а в `ddraw.ini` было `OverrideMusicDir=1` (не перекрывал путь из `fallout2.cfg`), `NumSoundBuffers=8`, `AllowDShowSound=1`.
    2. *Фикс музыки и защита от отката*: в `fallout2.cfg`, `ddraw.ini`, `golden_configs/`, `templates/golden_configs/` и `launcher_nextgen/main.py` зафиксированы `music=1`, `music_path1=data\sound\music\`, `music_path2=data\sound\music\`, `OverrideMusicDir=2`, `EnableMusicInDialogue=1`, `NumSoundBuffers=32`, `AllowDShowSound=0`; удалена пустая `Fallout2_Gameplay\sound`. В `engine_full_audit.py` добавлен замок `L8_MUSIC_CONFIG`.
    3. *Устраненные явные баги*: удален сломанный теневой `gl_g_auto_reload.int` (2842 Б) из `rpu_russian_uncensored.dat/scripts/`, вызывавший `Script Error: op_obj_pid: obj is NULL` в `debug.log` (теперь работает чистый 3408 Б скрипт из `fo2tweaks.dat`); очищены `[unknown]` и двойные переводы строк в `fallout2.cfg`; обновлен `_safe_write_ini_key` в `main.py`.
    4. *Верификация*: `Fallout2_NextGen_Launcher.exe` пересобран и развернут, smoke-тест OK, `engine_full_audit.py` **41/41 GREEN** на обоих профилях, `verify_engine_launch.py` OK.
- **[2026-11-26 23:38] Основной Чат (Senior Game Developer Antigravity)**:
  - **[ГОТОВО] Закрыты первые 3 задачи этапа `v1.1` (`FIX-78`)**:
    1. *Разделение режимов в лаунчере (`Canon / Clean` vs `Ultimate / Expanded`)*: в `launcher_nextgen/` карточки запуска, сейвы и баг-репорт разделены на **Ultimate / Expanded** (EcCo + авторские моды + добавлен тумблер `Dynamic Theft [ТЕСТИРУЕТСЯ]`) и **Canon / Clean** (чистый RPU без EcCo и без авторских геймплейных модов). В `tools/gl_laststand.ssl` добавлен мастер-тумблер `Enabled` (скомпилирован и развернут), в `main.py` внедрена `enforce_canon_isolation()` для автоматической изоляции `Fallout2_HD`.
    2. *Универсальный `tools/engine_full_audit.py` (`--profile <путь>` / `--root <путь>`)*: добавлены многократный `--profile`, автопоиск профилей от cwd/репо без привязки к `E:\Games\Fallout2_Ultimate`, UTF-8 stdout, определение режима `Ultimate` vs `Canon` и корректная проверка чистого RPU без EcCo.
    3. *Паспорт прохождения в баг-репорте*: добавлен `get_mod_passport()` и виджет предпросмотра активных `.dat` из `mods_order.txt` в форме отправки в `@fallout2_ult_support_bot` (+ сбор `sfall-log.txt`).
    4. *Верификация*: пересобран `Fallout2_NextGen_Launcher.exe` (smoke-тест OK), `engine_full_audit.py` 40/40 GREEN (с `--profile` и без), `verify_engine_launch.py` OK.
- **[2026-11-26 23:25] Основной Чат (Гейм-директор / Lead CTO Antigravity)**:
  - **Фундаментальный закон ЛЛБ (Лор · Логика · Баланс) и план первых этапов `v1.1`**:
    1. *Система «ЛЛБ» как обязательный фундамент*: Любая новая доработка (квесты, навыки, перки, механики) в следующих чатах обязана проверяться по 3 столпам: **Лор** (канон Black Isle 1998, 2241 г.), **Логика** (идем от конкретной существующей сцены/объекта/хука движка, без абстрактных «сканеров»), **Баланс** (честный выбор, цена/риск, частичный успех вместо бесплатных кнопок).
    2. *Приоритеты первого этапа `v1.1` (сразу после Open Beta `v1.0`)*:
       - **Разделение линий в лаунчере**: `Canon / Clean` (RPU без EcCo) vs `Ultimate / Expanded` (EcCo + авторские моды).
       - **Универсальный аудит**: флаг `--profile <путь>` в `tools/engine_full_audit.py` для запуска на любом ПК (без жесткой привязки к `E:\Games\Fallout2_Ultimate`).
       - **«Паспорт прохождения» в баг-репорте**: автодобавление списка активных `.dat` в форму обратной связи лаунчера для `@fallout2_ult_support_bot`.
    3. *Уточненное ТЗ `Tactical Lootable Armor` (`v1.1`)*: Работаем только штатными средствами движка (без выдуманной прочности/верстаков: результат «броня осталась / уничтожена» через `HOOK_COMBATDAMAGE` + `HOOK_ONDEATH`). **Силовая броня Анклава (APA)** в обычном бою **не выпадает (0%)** (мертвый анклавовец = уничтоженный танк); редкий шанс возможен только при экстремальном мастерстве рукопашного боя (`Unarmed >= 250–300%` без разрушения корпуса).
    4. *Расширение перков (`Task Н-3.5`)*: переведено в статус **[ПОД ВОПРОСОМ / ПРЕДЕЛЬНО ОСТОРОЖНО]** — только при строгом соответствии ЛЛБ без слома баланса.
- **[2026-11-26 03:35] Основной Чат (Lead CTO Antigravity)**:
  - **Создан и привязан к лаунчеру Telegram-бот баг-репортов (`@fallout2_ult_support_bot`, FIX-77)**:
    1. *Бот (`tools/bug_reporter_bot/bot.py`)*: На аккаунте пользователя создан `@fallout2_ult_support_bot` (`Fallout 2 Ultimate Support`), настроен через Bot API, токен сохранен локально в `tools/bug_reporter_bot/config.json` (защищен в `.gitignore`), входящие отчеты пишутся в `bugs_inbox/`.
    2. *Привязка к лаунчеру (без изменения верстки)*: Обновлены 2 ссылки в `launcher_nextgen/ui/index.html` и `app.js` на `https://t.me/fallout2_ult_support_bot`, пересобран и развернут `Fallout2_NextGen_Launcher.exe`. Аудит `engine_full_audit.py` **39/39 GREEN**.
    3. *Промо-пакет (`Docs/PROMO_AND_POSTS_PACK.md`)*: Подготовлены готовые тексты для Telegram-канала, Boosty, DTF/Пикабу и план продвижения Open Beta v1.0.
- **[2026-11-26 04:23] Вспомогательный Чат (Balance & Lore Director)**:
  - **Подключен `dynamic_theft.dat` (`FIX-57`, `[ТЕСТИРУЕТСЯ]`) в оба профиля**:
    - `dynamic_theft.dat` и `mods/dynamic_theft.ini` развернуты в `E:\FALLOUT Ult pjt`, `Fallout2_Gameplay` и `Fallout2_HD`, добавлены в `mods_order.txt`. Аудит `engine_full_audit.py` **100% GREEN**, `verify_engine_launch.py` **OK**.
- **[2026-11-26 04:05] Вспомогательный Чат (Balance & Lore Director)**:
  - **[ГОТОВО] Закрыты 4 бага баланса/логики в живых скриптах `v1.0` (`FIX-77`)**:
    1. `tools/bishop_safes/nimrbsf.ssl` (`18,658 Б`): закрыт бесконечный фарм XP (`+250/+350 XP`) и взрывчатки в `Node001` (`get_boomw(boomw_none)` + однократный `unlock_xp_bit`).
    2. `tools/gl_glasses.ssl` (`3,366 Б`): защищен базовый стат `10` от падения до `9` (`GL_GLBON`), исправлен `HOOK_REMOVEINVENOBJ` для стеков (`remaining - count <= 0`) и добавлена очистка потерянного бонуса при загрузке.
    3. `tools/gl_laststand.ssl` (`10,788 Б`, `[ТЕСТИРУЕТСЯ]`): реализованы `EnableSurrender` (сброс оружия на землю и `AI_COWARD`) и `EnableMapEscape` (побег за край на случайных встречах с 50% XP, безопасным удалением после боя и защитой городских квестов/Анклава).
    4. `tools/vccasidy.ssl` (`51,664 Б`): лечение сердца Кэссиди при `Doctor >= 75` теперь требует `PID_HEART_PILLS` (расходуется) или мед. набор (`PID_DOCTORS_BAG`/`PID_PARAMEDICS_BAG`).
    5. Скрипты скомпилированы, развернуты в `E:\FALLOUT Ult pjt`, `Fallout2_Gameplay` и `Fallout2_HD`. Проверки: `engine_full_audit.py` **100% GREEN**, `deep_balance_audit.py` **100% BALANCED**, `verify_engine_launch.py` **OK**.
- **[2026-11-26 03:56] Вспомогательный Чат (Balance & Lore Director)**:
  - **Глубокий аудит баланса, логики и лора (`dynamic_theft.dat` доработан; найдены баги в `v1.0`)**:
    1. **`dynamic_theft.dat` (FIX-57, `[ТЕСТИРУЕТСЯ]`, 12,265 байт, 94/94 RU/EN)**: закрыты лорные косяки (`7500..7551` без фальшивого БС в Наварро/СФ, убраны «русским языком», «бетон», слэши); добавлены `combat_is_initialized` гард, фильтр разумных говорящих существ (`critter_kill_type` — брамины/собаки/роботы больше не кричат), `TRAIT_sex_appeal` только на людей (`0/1`), честный шанс Удачи `5%–25%` на Фазе 0 с кулдауном 60 сек без спама в пустых комнатах, и 30-сек окно отступления `RetreatCalmSeconds`.
    2. **Выявлено в живом коде `v1.0` (передано PO на решение перед релизом)**:
       - `tools/bishop_safes/nimrbsf.ssl` (сейф Бишопа): бесконечный фарм XP (`+250/+350 XP`) в `Node001` (`NodeDisarmTrap` / `NodeRewireTrap` без проверки `boomw_disarmed` / `boomw_trapped`).
       - `tools/gl_glasses.ssl`: при базе `CH=10` / `PE=10` снятие очков роняет стат с 10 до 9; стек `HOOK_REMOVEINVENOBJ` при продаже/сбросе пачки из 2 очков.
       - `tools/gl_laststand.ssl` vs `gl_laststand.ini` / `launcher_nextgen`: в `.ini` и лаунчере выведен `EnableSurrender` и `EnableMapEscape`, но в самом скрипте `gl_laststand.ssl` этих механик нет.
       - `tools/vccasidy.ssl`: лечение сердца Кэссиди в баре (`NodeHeartCureBar`) за `Doctor >= 75` без `PID_HEART_PILLS`.
- **[2026-11-26 02:21] Вспомогательный Чат (Balance & Lore Director)**:
  - **База знаний, скилл и бэклог `v1.1` по оживлению перков, навыков и SPECIAL (`Task Н-3.5`, `[ТЕСТИРУЕТСЯ]`)**:
    1. Создан скилл `fallout2-balance-lore-director` (`SKILL.md` + 3 справочника в `references/` по точным константам `define.h`, лору 2241 г. и экономике EcCo).
    2. В `Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md` и бэклог `v1.1` (`Task Н-3.5` + Секция 7) зафиксирована концепция оживления редких перков, навыков и SPECIAL без читов и перегибов.
- **[2026-11-25 03:47] Основной Чат (Lead CTO Antigravity)**:
  - **Калибровка мыши, анимации смены оружия/атаки и возврат оригинального `DB_MapBlurFX.dat` Фокса (FIX-76)**:
    1. *Мышь*: В `f2_res.ini` возвращён `ALT_MOUSE_INPUT=0`, в `ddraw.ini` и `main.py` выставлены `BackgroundMouse=1` и `MouseSensitivity=65` (сбалансированная скорость на 2K).
    2. *Анимации и курсоры*: В `ddraw.ini` и `main.py` зафиксированы `InstantWeaponEquip=0`, `[Speed] Enable=1`, `SpeedMultiInitial=145`, курсоры навыков `Lockpick=478..Repair=484`; пересобран `Fallout2_NextGen_Launcher.exe`.
    3. *Размытие Фокса*: Удалён перекрывающий `data\shaders\MapBlur.fx` и восстановлен оригинальный `DB_MapBlurFX.dat` из сборки Фокса. Аудит `engine_full_audit.py` Level 0–8: **100% GREEN**.
- **[2026-11-25 03:20] Основной Чат (Lead CTO Antigravity)**:
  - **Восстановление курсоров навыков Фокса, скорости анимаций и Level 8 Regression Lock (FIX-75)**:
    1. *Курсоры навыков и скорость Фокса*: В `foxx_rebuild_tribute.dat` добавлен `art\intrface\intrface.lst` (485 строк с `CURScrak..CURSrepr`); в `fallout2.cfg` и `launcher_nextgen/main.py` зафиксированы `player_speedup=1`, `cycle_speed_factor=1.550000`, `combat_speed=50`; пересобран `Fallout2_NextGen_Launcher.exe`.
    2. *Защита от откатов (`engine_full_audit.py`)*: Добавлен **Level 8 Regression Lock** — 6 жёстких проверок на отсутствие нулевых байтов, целостность секций INI, `ExtraCRC`/`WorldMapSlots`/`BackgroundMouse=0`, скорость и русский язык в `fallout2.cfg`, наличие курсоров в `intrface.lst`, путь `gl_highlighting.ini` и отсутствие loose `.msg` в `data/text/`. Обновлены `Backups/golden_configs/`.
- **[2026-11-25 03:11] Основной Чат (Lead CTO Antigravity)**:
  - **Атомарная запись INI, золотое самовосстановление конфигов, русский язык и плавность курсора (FIX-74)**:
    1. *Атомарность и самовосстановление (`launcher_nextgen/main.py`)*: `_safe_write_ini_key` переведен на `.tmp` + `os.replace`, добавлена принудительная запись `language=russian` в `fallout2.cfg` и метод `_validate_and_heal_ini` для автовосстановления поврежденных INI из `Backups/golden_configs/`.
    2. *Восстановление профилей и курсор*: Восстановлены полные `ddraw.ini` (45 КБ, `ExtraCRC=0xffd65e6d,...`, `WorldMapSlots=21`, `HiResMode=1`, `Mode=6`), `f2_res.ini` (0 нулевых байтов, `1280x720`, `SCALE_2X=1`, `MAIN_MENU_SIZE=1`, `SPLASH_SCRN_SIZE=1`), `fo2tweaks.ini`. Выставлен `BackgroundMouse=0` для плавного курсора в меню.
    3. *Сборка и аудит*: Пересобран и развернут `Fallout2_NextGen_Launcher.exe` во все каталоги, аудит `engine_full_audit.py` 34/34 GREEN.
- **[2026-11-25 01:55] Основной Чат (Lead CTO Antigravity)**:
  - **Доработка NextGen Launcher: натуральный ЭЛТ-кинескоп, синхронизация настроек и редактура каталога модов (FIX-146)**:
    1. *Настройки и связь с игрой (`main.py`, `app.js`, `index.html`)*: Подключены `AutoQuickSave` (`ddraw.ini`), `autodoors` (`fo2tweaks.ini`), `MapBlurFX` (`gl_map_blur_fx.ini`), `Wasteland Voices` (`wasteland_voices.ini`), `EnableSurrender` (`gl_laststand.ini`) и полный блок категорий подсветки (`gl_highlighting.ini`); исправлен `open_saves_folder(profile)` для HD-профиля.
    2. *Верстка и токены (`index.html`, `tokens.css`)*: Исправлен выпавший из секции блок `FPS LOCK`, добавлены недостающие CSS-алиасы цветов текста и акцентов, обновлены плашки движка на `sFall v5.1.5.1`.
    3. *Описания модов (`mods_data.js`)*: Вычитаны и переписаны все 36 карточек в стиле Fallout + Фаргус, убраны выдумка про «Убежище 23» и дубль в `foxx_pack`.
    4. *Эффект кинескопа (`crt.css`, `crt_legacy_backup.css`) и звук (`audio.js`)*: Внедрен мягкий натуральный ЭЛТ-эффект с переключателем `CRT: NEW / CLASSIC / OFF` и полным бэкапом старого стиля; в `audio.js` убран риск щелчков при выключении гула и добавлено сохранение состояния звука.
    5. *Постеры модов (`assets/posters/`)*: Вместо 3 программных заглушек с битой кириллицей нарисованы 3 полноценных арта в стиле Black Isle 1998 (`wasteland_voices.png`, `party_orders.png`, `resurrection_ui.png`, 1376×768).
    6. *Сборка и проверка*: Пересобран и развернут `Fallout2_NextGen_Launcher.exe`, пройден smoke-тест запуска и аудит `engine_full_audit.py` (34/34 GREEN).
- **[2026-11-25 01:50] Основной Чат (Lead CTO Antigravity)**:
  - **Финальная зачистка диалогов, лора `wasteland_voices` и NULL-защиты хуков (FIX-73)**:
    1. *Диалоги (`vcdrtroy.msg`, `dcvic.msg`)*: Добавлены 11 отсутствующих строк `750..773` в `vcdrtroy.msg` (`RU dialog`/`dialog_female` + `773` `EN`); в `dcvic.msg` (`5106`, `5108`, `5116`) убраны «Окей» и ошибки с дефисами.
    2. *Лор и стиль `wasteland_voices`*: В `wv_dialog.msg` и `custom.msg` убраны ретконы (крышки в Нью-Рино -> баксы, Анклав в СФ, бобры -> гекко), выровнен род (`5240`, `5357`), кавычки `«»` заменены на `"..."`.
    3. *NULL-safety и режимы хуков*: В `gl_qol_interface.ssl` добавлена защита `COUNTERWIN`/`INTFACEUSE` и ограничение Пробела картой; в `gl_laststand.ssl`, `gl_wv_core.ssl` и `gl_wv_extended.ssl` убраны вызовы `obj_pid`/`obj_item_subtype` без проверки на `NULL`. Пересобран `wasteland_voices.dat`, аудит `engine_full_audit.py` 34/34 GREEN.
- **[2026-11-25 00:58] Основной Чат (Гейм-директор / Lead CTO Antigravity)**:
  - **РЕЛИЗНЫЙ СТОП (RELEASE FREEZE v1.0) И ПЛАН ВЫХОДА В ПРОДАКШН**:
    1. *Правило остановки бесконечной доработки*: Ветка `v1.0` заморожена по новым фичам. Никаких крупных геймплейных систем в `v1.0` больше не добавляем — все новые идеи идут строго в `v1.1`.
    2. *Статус `dynamic_theft.dat` (FIX-57)*: Дорабатывается и интегрируется в отдельном чате (для `v1.0` не блокирует релиз, идет в `v1.1` или тумблером после обкатки).
    3. *Статус `gl_laststand.int` (FIX-59, `[ТЕСТИРУЕТСЯ]`)*: Поведение ИИ в бою оставляем в сборке на живое тестирование игроками (при необходимости поправим или отключим точечно).
    4. *Что перенесено в `v1.1`*: `Tactical Lootable Armor` (Task Н-4.2), волна проверок Н-3.4, **оживление перков, навыков и SPECIAL (Task Н-3.5, [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md), `[ТЕСТИРУЕТСЯ]`)**, авто-подсветка врагов в бою (Н-4.4), Трек В (Megamod/Sonora/Nevada), **`Companion Downed & Revive` (`gl_companion_revive.ssl`, `[ТЕСТИРУЕТСЯ]`, в дальний ящик)** — опциональная реанимация напарников без лужи крови (`HOOK_COMBATDAMAGE` + `DAM_KNOCKED_OUT`, таймер до смерти зависит от `EN` напарника, пороги `First Aid` / `Doctor 100–150%` / `Repair` для роботов + перки `Medic` / `Living Anatomy`, оверкилл и крит-смерть плазмой/взрывом фатальны).
    5. *Чеклист до релиза `v1.0` (для любого чата)*:
       - Обновить инсталлятор `installer/setup_script.iss` (сейчас от 19.11, не включает FIX-20..FIX-72) и пересобрать `Setup_Fallout2_Ultimate_2026.exe`.
       - Перегенерировать `checksums.json` в `E:\Games\Fallout2_Ultimate\` (Integrity Doctor).
       - Провести сквозной живой плейтест обоих профилей (`fallout2.exe` DX9 и `dustlight.exe` CE) с проверкой `sfall-log.txt` и `debug.log`.
       - Почистить временные/отладочные файлы в `E:\FALLOUT Ult pjt\`, синхронизировать зеркало `d:\AG games mods\fallout2-ultimate-wasteland-2026\` и сделать релизный коммит.
       - Подготовить публикацию: оформление Boosty, соцсети, анонсы и промо-материалы (рутину по оформлению и текстам берет на себя агент).
    6. *Чистка лаунчеров*: Все устаревшие лаунчеры (`Fallout2_Launcher.*`, `Fallout2_PipBoy_Launcher*`, `launcher.py`, `Run_*.bat`, старая папка `launcher/`) перенесены в `_old_files\launchers\`. Актуальным оставлен только `Fallout2_NextGen_Launcher.exe` (87.4 МБ от 25.11.2026).
- **[2026-11-25 00:30] Основной Чат (Lead CTO Antigravity)**:
  - **Восстановление размытия фона `DB_MapBlurFX.dat` и аудит конфликтов/термозащиты (FIX-72)**:
    1. *Починка `gl_map_blur_fx.ssl`*: Убраны ложные `#define` на `sfall_func1("load_shader")` (причина `OPCODE ERROR`), переведен на нативные опкоды sFall (`load_shader`, `set_shader_mode`, `activate_shader`, `deactivate_shader`) с защитой `graphics_funcs_available`.
    2. *Оптимизация `MapBlur.fx`*: Сокращен с 17 до 9 выборок текстуры на пиксель (вдвое меньше нагрузка на GPU при мягком размытии), пересобран `DB_MapBlurFX.dat` и включен в `mods_order.txt`.
    3. *Аудит всех 26 модов и хоткеев*: Проверены все перекрытия `scripts/` (329), `proto/` (62), `data/` (7) и все `mods/*.ini` — конфликтов хоткеев и скриптов не выявлено. Аудит `engine_full_audit.py` 34/34 GREEN.
- **[2026-11-25 00:20] Основной Чат (Lead CTO Antigravity)**:
  - **Глубокая ревизия и устранение скрытых дефектов сборки `E:\Games\Fallout2_Ultimate` (FIX-71)**:
    1. *Восстановлен запуск `Fallout2_HD\FALLOUT2.EXE` и `dustlight.exe`*: Заменен конфликтовавший с `HiResMode=1` бинарник `FALLOUT2.EXE` (с вшитым `f2_res.dll`) на чистый LAA-движок; из `Fallout2_HD\mods\mods_order.txt` удален отсутствующий `rpu_y_ecco.dat`; `ce.dat` скопирован в корень `Fallout2_HD` (исчезла ошибка `Error opening base mod`); очищены остаточные `.sav` в `Fallout2_HD\data\MAPS\` и `proto\`.
    2. *Исправлен радар подсветки `gl_highlighting.int`*: В `tools/gl_highlighting.ssl` исправлен экранированный путь `"mods\\gl_highlighting.ini"` (ранее компилировался как `modsgl_highlighting.ini`), перекомпилирован и развернут.
    3. *Устранено теневое перекрытие VFS и мусор*: Удалены 15 устаревших loose `.msg` в `data\text\` (включая старый `vccasidy.msg`, блокировавший FIX-67), удален остаточный `gl_map_blur_fx.int` и вложенная папка `mods/rpu_russian_uncensored.dat/mods/`.
    4. *Паритет женских диалогов (`dialog_female`)*: Синхронизирован 641 недостающий ID в 45 файлах `text/russian/dialog_female/` в CP1251 (проверены все 840 `.msg` — 0 ошибок).
    5. *Синхронизация лаунчера и скорости*: В `launcher_nextgen/main.py` зафиксирован `AnimationsAtOnceLimit=120`, в `Fallout2_Gameplay\fallout2.cfg` — `cycle_speed_factor=1.550000`, `Fallout2_NextGen_Launcher.exe` пересобран и развернут.
- **[2026-11-24 23:58] Основной Чат (Lead CTO Antigravity)**:
  - **Консолидация и вычитка скилла моддинга Fallout 2 (`fallout-*` 5 -> 1 `fallout2-modder`)**:
    1. *Единый регламент `fallout2-modder`*: 5 разрозненных скиллов (`fallout-audit-god`, `fallout-engine-craft`, `fallout-narrative-craft`, `fallout-rpg-tactics-designer`, `fallout-mod-comparator`) объединены в `C:\Users\Геннадий\.gemini\config\skills\fallout2-modder\` с 6 модулями `references/` и 2 скриптами.
    2. *Ликвидированы критические ошибки прежних скиллов*: исправлен порядок VFS `mods_order.txt` (сверху вниз, база сверху — патч снизу), убран миф про пул GVAR `1100-1499` (лимит `vault13.gam` — `0..790`, новые глобалы — только 8-символьные `set_sfall_global`), убраны выдуманные `#`/`@` липсинка (реальный механизм — `{ID}{LipTag}{Text}`), зафиксирован Launcher-First Lock и RTX 2060S Thermal Guard (`LimitFPS=1`, `GPUSync=0`, `ProcessorIdle=1`, `Mode=6`), добавлен разбор `sfall-log.txt` и `debug.log`.
    3. *Фикс `tools/diff_engine.py`*: исправлено смещение бинарного парсинга `.pro` (`0x39` после 1-байтового `SoundID@0x38` + резолв через `items.lst`), обновлены `GEMINI.md` и `SKILLS_EVOLUTION.md`.
- **[2026-11-23 22:15] Вспомогательный Чат (Lead CTO Antigravity)**:
  - **Объединение тактической подсветки, эмблема Vault-Tec, автовыход лаунчера и анти-слоп чистка описаний (FIX-66)**:
    1. *Объединение блока подсветки («обедени !!!»)*: В интерфейсе лаунчера (index.html, components.css) подсветка лута по Shift, линия видимости CheckLOS и выпадающий список выделения врагов в бою объединены в единую полноразмерную карточку (qol-unified-highlight-card). Устранен визуальный перекос высоты и пустая дыра в сетке QoL.
    2. *Эмблема Vault-Tec и золотая шестеренка 13*: В шапке лаунчера внедрена чистая векторная эмблема Vault-Tec (vault_tec_clean_emblem.svg) взамен сплющенного текстового баннера. Иконка окна, панели задач Windows и ярлыка на 100% зафиксирована на золотой шестеренке с числом 13 (vault13_icon.ico).
    3. *Автовыход и мгновенное глушение звука*: При запуске игрового профиля метод launchProfile() мгновенно отключает фоновый CRT-гул (stopCrtHum()), воспроизводит звук гермошлюза, а в main.py запущен 1.2-секундный фоновый таймер, корректно закрывающий окно лаунчера и процесс Python без остаточной нагрузки на CPU и RAM во время игры.
    4. *Анти-слоп чистка каталога (36 модов)*: Из базы mods_data.js удалены все нейросетевые штампы («хирургический», «монолит», «колоссальный»), очки (+1 PE / +1 CH) удалены из master_patch и атрибутированы Foxx (ReBuild) в glasses_mod и foxx_pack, а во всех авторских модах имя разработчика строго зафиксировано как genix106.
    5. *Сборка бинарника*: Исполняемый файл Fallout2_NextGen_Launcher.exe (87.4 МБ) пересобран через PyInstaller 6.22.3 с чистым кэшем и развернут во все каталоги (E:\Games\Fallout2_Ultimate, E:\FALLOUT Ult pjt, d:\AG games mods\fallout2-ultimate-wasteland-2026).

- **[2026-11-23 20:45] Основной Чат (Lead CTO Antigravity)**:
  - **Развертывание FIX-70 (Авто-закрытие контейнеров при клике «Забрать все» и вход в боевой режим по Пробелу вне боя)**:
    1. *Авто-закрытие контейнеров*: В `gl_qol_interface.ssl` в `mouseclick_handler` добавлен перехват отпускания мыши на кнопке лута: если инвентарь контейнера опустошен (`inven_ptr(l_obj, 0) == 0`), автоматически симулируется закрытие `tap_key(1)` (ESC). В `gl_qol_interface.ini` включен `AutoCloseEmptyContainers=1` во всех профилях.
    2. *Вход в боевой режим по Пробелу*: В `keypress_handler` добавлен перехват клавиши Пробел (сканкод 57). Вне боя и вне меню/диалогов нажатие Пробела инициирует вход в боевой режим через вызов 'A' (`tap_key(30)`). Во время боя Пробел продолжает нативно завершать раунд/ход.
    3. *Аудит*: 100% GREEN (34/34 assertions во всех профилях).
- **[2026-11-23 19:55] Основной Чат (Lead CTO Antigravity)**:
  - **Развертывание FIX-69 (Строгая 8-символьная переменная sFall радара, ликвидация сбоя KeysHelp и генерация CHANGELOG_2026.txt)**:
    1. *Аппаратный радар объектов Shift & Caps Lock*: В `gl_highlighting.ssl` глобальная переменная sfall переведена в строгий 8-символьный формат `GL_PHIGH` (ликвидация ошибки `OPCODE ERROR: get_sfall_global_int`), `start` вынесена на первое место с forward-декларациями, скомпилирован чистый бинарник (5134 байта) и развернут в слой 1 VFS (`mods/rpu_russian_uncensored.dat/scripts/`) всех профилей.
    2. *Коллизии fo2tweaks*: В `fo2tweaks.ini` форсирован параметр `highlighting=0` во всех директориях.
    3. *Защита стека KeysHelp*: В `KeysHelp.dat` восстановлен оригинальный чистый `gl_keyshelp.int` от Foxx, устранивший ошибку `Stack underflow short`.
    4. *Шейдеры sFall*: Отключен устаревший `DB_MapBlurFX.dat` в `mods_order.txt`, вызывавший ошибку `load_shader`.
    5. *Прототипы*: Добавлена строка описания `{48901}` для оружия боксера PID 489 в `pro_item.msg` всех профилей (0 ошибок аудита).
    6. *Генерация CHANGELOG_2026.txt*: Сформирован исчерпывающий сводный текстовый отчет (90,199 символов) по всей проделанной работе (FIX-01 .. FIX-69), развернут в корень репозитория и обоих игровых профилей.
    7. *Интеграция в NextGen Launcher*: В боковую панель лаунчера добавлен раздел `[06] ЖУРНАЛ ИЗМЕНЕНИЙ` со встроенным просмотрщиком, поисковым фильтром и кнопкой быстрого открытия файла в Блокноте. Авторские модули снабжены обязательной маркировкой `[ТЕСТИРУЕТСЯ]`.
    8. *Верификация*: Тотальный аудит `engine_full_audit.py` подтвердил 100% GREEN (34/34 assertions в Gameplay и HD).
- **[2026-11-23 19:25] Основной Чат (Lead CTO Antigravity)**:
  - **Развертывание FIX-68 (Плавный аппаратный курсор и разгон скорости боя/существ по эталону Foxx)**:
    1. *Аппаратный курсор 1:1*: Видеорежим переведен на `Mode=4` (D3D9 Fullscreen) в `ddraw.ini` без оконной DWM-буферизации Windows, включен эксклюзивный захват `BackgroundMouse=0` и активирована прокачка оконных сообщений `EXTRA_WIN_MSG_CHECKS=1` в `f2_res.ini`. Отключены паразитный дисковый лог `DebugMode=0` и однопоточный лок `SingleCore=0`.
    2. *Синхронизация скорости боя и существ*: В `fallout2.cfg` выставлен эталонный `cycle_speed_factor=1.550000` (+55% к скорости анимаций всех криттеров и атак), очередь анимаций расширена до `AnimationsAtOnceLimit=120`, стартовая скорость `SpeedMultiInitial=110`.
    3. *Бустер походки UPU*: Развернут `gl_k_walking_speed.int` в `mods/rpu_russian_uncensored.dat/scripts/` с активацией `critters_walk_faster=1` в `mods/upu.ini`.
    4. *Бэклог*: Задача «Автоматическая красная подсветка врагов в боевом режиме» внесена в бэклог [В ОЧЕРЕДИ] без изменения текущей стабильной подсветки.
    5. *Аудит*: 100% GREEN (34/34 assertions в Gameplay и HD).
- **[2026-11-23 19:15] Основной Чат (Lead CTO Antigravity)**:
  - **Архитектурный стандарт NextGen Launcher и дизайн-кодекс (LAUNCHER_ARCHITECTURE_MAP.md)**:
    1. *Защита от слома UI и верстки*: Сформирован генеральный документ `LAUNCHER_ARCHITECTURE_MAP.md` со строгими инвариантами лаунчера для всех чатов.
    2. *Иконка золотая шестеренка 13*: 7-слойный `vault13_icon.ico`, `AppUserModelID: gold13`, `EnumWindows` + `WM_SETICON`.
    3. *Шапка*: Официальный векторный герб Vault-Tec `assets/vault_tec_emblem.svg` с золотистым свечением.
    4. *Блок QoL*: Объединена тактическая подсветка предметов и врагов в одну сбалансированную карточку без дыр и пустот.
    5. *Аудио*: Мягкий механический гермозатвор при старте игры (`playGameLaunch`), старт катодной трубки (`playLauncherBoot`) и фоновый 50/100 Гц CRT-гул с WebAudio auto-unlock.
    6. *Постеры*: 16:9 соотношение, уникальный концепт-арт мейнфрейма для кумулятивного патча (`master_patch.png`), арты для Foxx Pack и модулей в разработке.
- **[2026-11-23 19:00] Основной Чат (Lead CTO Antigravity)**:
  - **Регистрация ТРЕКА В (Исследование внешних модификаций: Мегамод, Сонора, Невада)**:
    1. *Бэклог на будущее (Low Priority)*: Зафиксирован исследовательский трек декомпиляции сторонних тотал-конверсий.
    2. *Источники данных*: Найдены локальные дистрибутивы `D:\Downloads\Fallout_Nevada_Sonora\Fallout_Sonora_v1.16.4_Complete.zip` и `Fallout_Nevada_Extended_HD_v2.0.3.4.exe`, подготовлен план по разбору Megamod.
    3. *Принцип заимствования*: Только чистые графические ассеты (анимации, спрайты окружения) и звуки без переноса устаревших скриптов и без слома баланса EcCo.
- **[2026-11-23 17:30] Основной Чат (Lead CTO Antigravity)**:
  - **Тотальная синхронизация MD-архитектуры и пресечение амнезии задач (Unified MD Architecture & Pre-Flight Sync)**:
    1. *Ликвидация рассинхрона задач*: Все 7 каноничных квестов Black Isle (Смитти, Джоуи/Анна, Корнелиус/Фаррел, Дантоны, Доктор Трой, Т-Рэй, Кэссиди) переведены в статус [ГОТОВО] со строгими ссылками на соответствующие номера в PATCHES_REGISTRY.md (FIX-30, FIX-53, FIX-54, FIX-63, FIX-66, FIX-67).
    2. *Устранение коллизий номеров*: Вся цепочка фиксов выстроена строго последовательно (FIX-01..FIX-147) без единого повтора или пропуска.
    3. *Единая навигационная шапка и Золотой Регламент*: Интегрированы в заголовки всех ключевых MD-файлов (Fallout.md, PROJECT_MAP.md, PATCHES_REGISTRY.md, MASTER_CHANGELOG.md).
    4. *Верификация*: Аудит engine_full_audit.py подтвердил 34/34 assertions GREEN.
- **[2026-11-23 13:30] Основной Чат (Lead CTO Antigravity)**:
  - **Релиз и внедрение FIX-67 (New Reno & Cassidy Veteran Lore)**:
    1. *Ти-Рэй (`nctray.ssl` / `nctray.msg`)*: Внедрена инженерная развилка (`Repair >= 70%` или `Science >= 70%`). При наличии набора инструментов (суперремнабор/мультитул) Ти-Рэй соглашается на совместную форсировку двигателя на подъемнике (+600 XP) без оплаты $500.
    2. *Ветеран Кэссиди (`vccasidy.ssl` / `vccasidy.msg`)*: Интегрирована диалоговая ветка о прошлом караванщика от Хаба до Реддинга, отношении к Рейнджерам НКР и истории оседания у стен Города Убежища из-за больного сердца.
    3. *Talking Heads и паритет*: 100% сохранение 61 тега анимации губ Кэссиди `{Cas0103..20002}`, зеркальный паритет RU CP1251 и EN Latin-1.
    4. *Верификация*: Тотальный аудит `engine_full_audit.py` подтвердил 100% GREEN (34/34 assertions). Зафиксировано в `PATCHES_REGISTRY.md` (FIX-63) и `MASTER_CHANGELOG.md`.
- **[2026-11-23 13:20] Основной Чат (Lead CTO Antigravity)**:
  - **Интеграция глубокого аудиовизуального наследия Фокса (Armored Heads, Speech 5486 files, Skill Cursors & Missing Quests, FIX-63)**:
    1. *Говорящие головы Кэссиди*: 89 файлов FRM для всех видов брони (`casap`, `casca`, `caslj`, `casma`, `caspa`, `casro`) добавлены в `foxx_rebuild_tribute.dat` (30.0 МБ).
    2. *Озвучка и липсинк напарников в броне*: Создан выделенный пакет `armored_talking_heads_speech.dat` (166 МБ, 5 486 файлов), восстановивший голос и движение губ Кэссиди, Сулика и Майрона в любой броне. Зарегистрирован в `mods_order.txt`.
    3. *Курсоры навыков*: Интегрированы 7 курсоров Vault Boy (`curscrak`..`curstrap`) для окна навыков.
    4. *Пропущенные диалоги*: Внедрены `dcliljny.msg`, `dcljfthr.msg`, `wstrpwr.msg`, `zclvillrat.msg` в RU (CP1251) и EN (ANSI).
    5. *Документация*: Скопированы `RP_Walkthrough_(RU).pdf`, `Fallout_Bible.pdf`, `Fallout2_Manual.pdf` в `Docs/`.
    6. *Верификация*: `engine_full_audit.py` (34/34 assertions GREEN, 29 813 файлов в VFS) и `deep_balance_audit.py` подтвердили 100% стабильность. Зафиксировано в `PATCHES_REGISTRY.md` (FIX-63).
- **[2026-11-23 13:15] Основной Чат (Lead CTO Antigravity)**:
  - **Релиз и внедрение FIX-62 (Den Quest Overhaul: Smitty & Anna's Locket)**:
    1. *Смитти (`dcsmitty.ssl` / `dcsmitty.msg`)*: Разблокирована ролевая сборка Хайвеймена для персонажей с `Repair >= 60%` или `Science >= 60%`. Своими руками при наличии ремнабора/мультитула и батарей (+800 XP) либо аренда мастерской за $750 (+500 XP).
    2. *Джоуи и Анна (`dcjoey.ssl` / `dcjoey.msg`)*: Снята искусственная блокировка диалога (расспрос о призраке доступен сразу после встречи с Анной). Внедрены психологические развилки допроса (`Speech >= 55%` или `IN >= 7` / `IN >= 6`, +350 XP) — Джоуи отдает медальон без денег и стрельбы.
    3. *Talking Heads и паритет*: 100% сохранение лицевой анимации голов Смитти (151) и Джоуи (17), зеркальный паритет RU CP1251 и EN Latin-1.
    4. *Верификация*: Тотальный аудит `engine_full_audit.py` подтвердил 100% GREEN (34/34 assertions). Зафиксировано в `PATCHES_REGISTRY.md` (FIX-62) и `MASTER_CHANGELOG.md`.
- **[2026-11-23 12:45] Основной Чат (Lead CTO Antigravity)**:
  - **Экстренное устранение дефектов торговли (FIX-63) и радара подсветки предметов Shift & Caps Lock (FIX-64)**:
    1. *Изоляция торговли (FIX-63)*: Из `gl_qol_interface.ssl` исключен экран `BARTER`, диалоги и бой. Клик вне окна и увеличенная зона «ГОТОВО» работают строго в инвентаре и сундуках; выбор количества предметов ползунком и стрелками в магазинах полностью восстановлен без сброса сделки по `ESC`.
    2. *Радар подсветки Shift & Caps Lock (FIX-64)*: Доработан `gl_highlighting.int` (4090 байт) с поддержкой удержания Shift (42/54), постоянного тумблера Caps Lock (58) с выводом статуса «Подсветка: ВКЛ / ВЫКЛ», фильтром этажа и цветовой кодировкой (желтый/зеленый/красный/фиолетовый/серый). Скрипт развернут в слой `mods/rpu_russian_uncensored.dat/scripts/` обоих профилей, устаревшие копии удалены.
    3. *Верификация*: `engine_full_audit.py` подтвердил 100% GREEN (34/34 assertions пройдены).
- **[2026-11-23 12:35] Основной Чат (Lead CTO Antigravity)**:
  - **Завершение интеграции наследия Фокса, анимаций супермутантов Pixote и оверлея клавиш 2026 (FIX-62)**:
    1. *Анимации Pixote*: 409 файлов крупноформатных анимаций смерти супермутантов упакованы в oxx_rebuild_tribute.dat (16.09 МБ).
    2. *Тайминги снов Хакуина*: В ddraw.ini выставлены расширенные интервалы (120, 235, 350, 470 дней).
    3. *Оверлей горячих клавиш F1/J*: gl_keyshelp.int обновлен под актуальную раскладку 2026 (Ctrl+T, Shift, Caps Lock, 1..9, колесо мыши), собран в чистый KeysHelp.dat (52.3 КБ).
    4. *Умные очки и Напарница Мирия*: Подтвержден статус [ГОТОВО] для Glasses Mod (перетаскивание на фигурку + использование из контекстного меню) и Enhanced Miria (4 уровня, смена брони, боевой ИИ).
    5. *Верификация*: engine_full_audit.py (34/34 assertions GREEN) и deep_balance_audit.py подтвердили 100% стабильность. Зафиксировано в PATCHES_REGISTRY.md (FIX-62).
- **[2026-11-23 12:20] Основной Чат (Lead CTO Antigravity)**:
  - **Релиз и внедрение FIX-61 (Sonora Skilldex Art, Krom Proto & Female Grammar Cleanup)**:
    1. *Арт панели навыков Fallout Sonora (`skldxbox.frm`)*: Извлечен и интегрирован графический ресурс темного Sonora Skilldex (68.1 КБ) из master.dat Фокса в `foxx_rebuild_tribute.dat`.
    2. *Стабилизация криттера Крома (`00000542.pro`)*: Извлечен и внедрен стабилизированный прототип криттера 00000542.pro (416 байт) из сборки Фокса.
    3. *Сплошная вычитка 1С-ошибок в `dialog_female` (359 файлов)*: Автоматически устранены орфографические ошибки («-тся/-ться») в женском диалоговом слое без нарушения тегов Talking Heads.
    4. *Пересборка трибьют-пака*: Модуль `foxx_rebuild_tribute.dat` пересобран (768 файлов, 2,625,971 байт) и развернут во все профили.
    5. *Статус*: **Трек А (План доработки «ОТ ФОКСА») официально завершен на 100%!** Полный аудит `engine_full_audit.py` подтвердил 100% GREEN (33/33 assertions). Зафиксировано в `PATCHES_REGISTRY.md` (FIX-61) и `MASTER_CHANGELOG.md`.
- **[2026-11-23 11:15] Основной Чат (Lead CTO Antigravity)**:
  - **Релиз и внедрение FIX-60 (Hero Appearance UI & EPA Level 1-2 Stability)**:
    1. *Кастомизация внешности героя*: В директории ppearance/ обоих профилей (Fallout2_Gameplay, Fallout2_HD) развернут архив APPEARANCE.DAT с русскоязычным интерфейсом выбора расы и стрижек (AppHeroWin.frm, AppRacePM.msg, AppStylePM.msg). В ddraw.ini обоих профилей активирован EnableHeroAppearanceMod=1.
    2. *Комплекс АЗОС (EPA)*: Из архива Фокса извлечены и упакованы в oxx_rebuild_tribute.dat исправленные геометрии уровней epamain1.map и epamain2.map, предотвращающие краши движка при переходах между этажами.
    3. *Модуль-трибьют*: oxx_rebuild_tribute.dat расширен до 757 файлов (2 601 648 байт) и синхронизирован со всеми директориями. Аудит engine_full_audit.py подтвердил 100% GREEN (33/33 assertions). Зафиксировано в PATCHES_REGISTRY.md (FIX-60) и MASTER_CHANGELOG.md.
- **[2026-11-23 11:15] [ТЕСТИРУЕТСЯ] Основной Чат (Lead CTO Antigravity)**:
  - **Внедрение модуля «Тактический боевой ИИ: отчаянный последний бой и позиционный отход стрелков» (Tactical Combat AI: Desperation Last Stand & Cautious Retreat v1.0, FIX-59)**:
    1. *Тактика и ликвидация затяжного бега*: Вооруженные стрелки при отходе на 12 гексов прекращают панику и ведут прицельный огонь с дистанции; раненые бойцы ($HP \le 22\%$ или $\le 15$) с шансом 8–12% входят в отчаянный последний бой с красным окриком над головой; роботы, супермутанты, когти смерти и пришельцы никогда не бегут с поля боя.
    2. *Развертывание*: Скомпилирован `gl_laststand.int` (5618 байт), настроен `mods/gl_laststand.ini` с плашкой `[ТЕСТИРУЕТСЯ]`, файлы интегрированы в оба профиля (`Fallout2_Gameplay` и `Fallout2_HD`), старые отключенные копии в `scripts_disabled/` удалены. Зафиксировано в `PATCHES_REGISTRY.md` (FIX-59) и `MASTER_CHANGELOG.md`.
- **[2026-11-23 10:50] [ТЕСТИРУЕТСЯ] Основной Чат (Lead CTO Antigravity)**:
  - **Разработка автономного модуля «Динамическое воровство, стелс и лестница эскалации свидетелей» (Dynamic Theft & Witness System v1.2.0, FIX-57)**:
    1. *Fail-Forward лестница*: Предупреждение (Фаза 1, окрик над головой и таймер 4 сек) -> Напряжение (Фаза 2, обнажение оружия свидетелями) -> Бой (Фаза 3 при повторной попытке). Спас-бросок Удачи ($LK \ge 6$) с отвлечением внимания, конус обзора (120°/180°/360°), шум тяжелой брони, динамический осмотр биноклем.
    2. *Статус*: Скомпилирован и упакован в автономный DAT2-модуль `standalone_mods/dynamic_theft/dist/dynamic_theft.dat` (21.4 КБ). По указанию пользователя остается в изолированном состоянии под плашкой `[ТЕСТИРУЕТСЯ]` для будущей интеграции в лаунчер.
- **[2026-11-23 10:55] Основной Чат (Lead CTO Antigravity)**:
  - **Архитектурная сепарация дорожной карты на два параллельных трека**:
    1. *ТРЕК А: План доработки «ОТ ФОКСА» (Foxx Import & Heritage Track)*: Багфиксы EPA/Сьерра/НКР, гендерный диалоговый слой 359 файлов, Glasses Mod, Enhanced Miria, сейфы Бишопа, анимации бега и смертей супермутантов.
    2. *ТРЕК Б: НАШ АВТОРСКИЙ ПЛАН ДОРАБОТКИ (Ultimate Wasteland Original Track)*: Wasteland Voices (23 локации), 7 авторских квест-развилок (Смитти, Анна, Корнелиус, Дантоны, Трой, Т-Рэй, Кэссиди), тактическое снятие брони (Lootable Armor under EcCo), дуальный 64-bit движок и Next-Gen лаунчер.
    3. *Фиксация в документах*: Обновлен Section 4 в Fallout.md, дорожная карта в PROJECT_MAP.md и матрица в Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md.
- **[2026-11-23 11:05] Основной Чат (Lead CTO Antigravity)**:
  - **Выделение и упаковка автономного модуля-трибьюта «Foxx ReBuild Legacy: Ultimate Tribute Pack» (foxx_rebuild_tribute.dat, FIX-58)**:
    1. *Обособление в VFS*: Создан автономный DAT2-модуль `foxx_rebuild_tribute.dat` (754 файла, 2.45 МБ) и конфигуратор `foxx_rebuild_tribute.ini`, объединивший все авторские и адаптированные наработки Foxx (ReBuild by Foxx v19.03.26) с нашими ролевыми улучшениями 2026 года.
    2. *Содержимое пакета*: Ролевой взлом сейфов Бишопов, вариативный ребаланс Каги, алкогольная абстиненция, тактический финал Анклава, женский диалоговый слой (359 файлов), фиксы пса-неудачника, сестры Сулика, АЗОС и монтировки.
    3. *Развертывание*: Модуль интегрирован в мастер-репозиторий и оба игровых профиля (`Fallout2_Gameplay`, `Fallout2_HD`), зарегистрирован в `mods_order.txt`.
    4. *Верификация*: `engine_full_audit.py` (33/33 assertions) и `deep_balance_audit.py` подтвердили 100% GREEN. Зафиксировано в `PATCHES_REGISTRY.md` (FIX-58) и `MASTER_CHANGELOG.md`.
- **[2026-11-23 10:20] Основной Чат (Lead CTO Antigravity)**:
  - **Фиксация ТЗ модуля тактического снятия брони (Tactical Lootable Armor) — Статус: В разработке**:
    1. *Механика зависимости от оружия*: Рукопашный бой (кулаки, ножи, копья) дает максимальный шанс дропа (25–35%) и лучшее состояние брони; прицельный выстрел в голову/глаза — 20–25%; огонь в корпус — 10–15%; огонь, плазма, лазеры и взрывы — 0% (броня полностью уничтожается).
    2. *Статус*: Архитектура и хуки (`HOOK_COMBATDAMAGE`, `HOOK_ONDEATH`) спроектированы, модуль законспектирован в бэклог [PROJECT_MAP.md](file:///d:/AG%20games%20mods/fallout2-ultimate-wasteland-2026/PROJECT_MAP.md), внедрение отложено до отдельного указания.
- **[2026-11-23 10:10] Основной Чат (Lead CTO Antigravity)**:
  - **Релиз и внедрение генерального пакета модернизации находок Фокса (FIX-56)**:
    1. *Кага (`eckaga1..4`)*: Внедрены ролевые развилки Натуралиста (`Outdoorsman >= 40..80%`, обнаружение засады и тактический фланг +150..300 XP) и Красноречия (`Speech >= 50%` & `CH >= 6`, призыв к чести предков, позорное бегство Каги +250 XP и +5 Кармы). Скрипты скомпилированы и развернуты.
    2. *Алкоголь (`obj_dude.msg`)*: Добавлены литературно вычитанные строки симптомов похмелья и абстиненции ({500}, {800}..{802}, {1000}) в RU (CP1251) и EN (Latin-1).
    3. *Штурм Анклава (`qcgranit`, `qcmartin`)*: Сержант Гранит переходит на сторону игрока при тактическом обосновании перекрестного огня по гидроприводам Хорригана (`Speech >= 80%`, `Big Guns/Energy >= 85%`, +1000 XP); Мартин инструктируется по таймингу шины охлаждения без срыва люков заложников (`Traps >= 75%` / `Science >= 70%`, +300 XP).
    4. *Гендерный диалоговый слой*: 359 файлов `dialog_female` внедрены в VFS с зеркалированием липсинк-тегов Talking Heads, активирован режим `FemaleDialogMsgs=2` в `ddraw.ini`.
    5. *KeysHelp F1*: Справочник клавиш актуализирован под стандарты управления 2026 (F5, F8, F9, Caps Lock, Shift, Ctrl+T, колесо мыши).
    6. *Аудит*: `engine_full_audit.py` подтвердил 100% GREEN (33/33 assertions).
- **[2026-11-23 09:50] Основной Чат (Lead CTO Antigravity)**:
  - **Реализация ролевого диалогового апгрейда сейфов Бишопов в Нью-Рино (FIX-55)**:
    1. *Скрипты и диалоги*: Переработаны все 3 сейфа семьи Бишоп (`nimrbsf`, `nimrsbsf`, `niabissf`) на верхнем этаже Казино Шарки.
    2. *Ролевые развилки*: Интерактивный диалог при клике рукой на сейфы. Внедрены полноценные ролевые проверки `Traps >= 65%` (обнаружение/снятие пластида +250 XP, переподключение детонатора к коду Бишопа +350 XP), `Lockpick >= 75%` и `Science >= 75%` для сейфа мистера Бишопа; нахождение фальшдна с модулем Пип-Боя (`PE >= 8` / `Repair >= 60%` +300 XP) для сейфа миссис Бишоп; электронная дешифровка и обход сервисного порта для сейфа Анджелы.
    3. *Развертывание и аудит*: Скрипты скомпилированы sFall 4.5.1, тексты развернуты на RU CP1251 и EN ANSI в `mods/rpu_russian_uncensored.dat` обоих профилей. Аудит `engine_full_audit.py` подтвердил 100% GREEN (33/33 assertions). Зафиксировано в `PATCHES_REGISTRY.md` (FIX-55) и `MASTER_CHANGELOG.md`.
- **[2026-11-23 09:20] Основной Чат (Lead CTO Antigravity)**:
  - **Релиз и сквозное развертывание мода «Живые Голоса Пустоши» (Wasteland Voices v1.0.0, FIX-54)**:
    1. *Завершен Шаг 5 (Deployment)*: Монолитный DAT-модуль `wasteland_voices.dat` (133 951 байт) и `wasteland_voices.ini` развернуты в `mods/` мастер-репозитория и обоих боевых профилей (`Fallout2_Gameplay`, `Fallout2_HD`).
    2. *Регистрация VFS*: Мод зарегистрирован в `mods_order.txt` всех директорий.
    3. *Корпус 692 реплик*: Включает Small Talk 23 локаций, квестовую реактивность 18 городов/локаций, реакции на Силовую Броню/оружие/мутантов/низкий интеллект, городские комментарии Мирии и боевые выкрики напарников при ранении игрока.
    4. *Верификация*: Тотальный аудит `engine_full_audit.py` показал 100% GREEN (33/33 assertions passed на обоих профилях с 0 ошибок). Зафиксировано в `PATCHES_REGISTRY.md` (FIX-54) и `MASTER_CHANGELOG.md`.
- **[2026-11-23 09:05] Основной Чат (Lead CTO Antigravity)**:
  - **Реализация настраиваемой умной подсветки на Caps Lock / Shift (FIX-54)**:
    1. *Скрипт `gl_highlighting.int`*: Восстановлен и оптимизирован алгоритм подсветки на чистом Direct3D 9 без микро-статтеров (отсечка тиков вне движения, защита боя).
    2. *Конфигурационный файл `gl_highlighting.ini`*: Поддержка 7 категорий объектов (лут, сундуки, пустые контейнеры, тела с лутом, пустые тела, терминалы, запертые двери).
    3. *Интеграция в лаунчер*: Во вкладке «Настройки» появились чекбоксы для каждой категории подсветки с сохранением на лету во все профили.
- **[2026-11-23 06:15] Основной Чат (Lead CTO Antigravity)**:
  - **Реализация двухколоночного инвентаря, размытия фона и устранения писка видеокарты (FIX-50..53)**:
    1. *FIX-50 (Двухколоночный инвентарь ExpandInventory)*: Активирован режим `ExpandInventory=1` в `ddraw.ini` для отображения инвентаря и ящиков/обмена в две широкие полосы предметов в обоих профилях (`Gameplay` и `HD`).
    2. *FIX-51 (Безопасная рамка клика Safe Bounding Box в gl_qol_interface)*: Исправлен баг случайного закрытия расширенного окна лута/инвентаря при кликах по боковым вкладкам фильтра предметов (оружие, броня, медицина). Введен безопасный хитбокс `Safe Bounding Box` `[wx - 75 .. wx + eff_ww + 75]`, `[wy - 45 .. wy + eff_wh + 50]`. Скрипт `gl_qol_interface.int` скомпилирован и развернут в оба профиля.
    3. *FIX-52 (Универсальное размытие фона MapBlurFX и ликвидация писка видеокарты)*: Создан движок `gl_map_blur_fx.ssl/.int` с шейдером Direct3D 9 `MapBlur.fx` для всех 8 внутриигровых экранов (инвентарь, сундуки, бартер, диалоги, пауза/Esc, меню настроек, Pip-Boy, экран персонажа). Для устранения акустического высокочастотного писка дросселей видеокарты (coil whine при 3000+ FPS на статичных шейдерных меню) в `ddraw.ini` жестко включен `LimitFPS=1`.
    4. *FIX-53 (Каноничный диалог пастбища братьев Дантон в Кламате)*: Восстановлен чистый каноничный диалог Чертополоха/Дантонов из RPU (`kcdunton.msg` / `kcdunton.ssl`), убран фанатский обрыв диалога одной репликой, проверена логика квеста пастбища.
    5. *Правило 10 (Multi-Agent Patch Protocol)*: В `GEMINI.md` обоих корней внедрено железное правило обязательной синхронизации всех правок в `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md` и `Fallout.md`.
- **[2026-11-23 05:45] Чат 1 (Lead CTO Antigravity)**:
  - **Матрица заимствования и иерархия переноса из сборки Фокса (ReBuild v19.03.26)**:
    1. *Генеральный документ:* Создан и структурирован [`Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md`](file:///E:/FALLOUT%20Ult%20pjt/Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md).
    2. *4-уровневая иерархия:*
       - `🟢 ТОЧНО НУЖНО:` Анимации темнокожего ГГ (HMR01S00/S01), фикс монтировки (00000455.pro), слияние гендерного слоя (359 файлов диалогов), фиксы скриптов пса-неудачника, сестры Сулика и АЗОС.
       - `🟡 ТРЕБУЕТ УЛУЧШЕНИЯ:` Сейфы Бишопов (внедрение проверок Traps/Lockpick/Science вместо плоского меню), ребаланс Каги (небоевые развилки Outdoorsman/Speech вместо слепого среза HP), алкогольная абстиненция с привязкой к Endurance, штурм Анклава (тактический расчет для Гранита и взрывчатка для Мартина), инвентарный мод очков.
       - `🔴 ПОД ВОПРОСОМ:` Спрайты старых взрывов FO1 и MapBlurFX (вынос в опциональные тумблеры лаунчера).
       - `⛔ СТРОГО ОТКЛОНЕНО:` Слепой накат монолитного `master.dat` (защита боевого и экономического баланса EcCo).
    3. *Стандарт адаптации:* 100% сохранение исходного смысла и квестовых фактов при строгой шлифовке стиля под Black Isle 1998 (исправление грамматики 1С, сохранение токенов Talking Heads `#` и `@`).
    4. *Инструментарий:* Развернут скилл [`fallout-mod-comparator`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout-mod-comparator/SKILL.md) и движок [`diff_engine.py`](file:///E:/FALLOUT%20Ult%20pjt/tools/diff_engine.py).
- **[2026-11-23 02:25] Чат 1 (Lead CTO & Narrative Designer Antigravity)**:
  - **Масштабирование Wasteland Voices на все 23 локации и фиксация канона Black Isle Studios (1998)**:
    1. *Канон разработчиков*: Зафиксирован официальный стандарт студии **Black Isle Studios** (Interplay Entertainment 1998; Тим Кейн, Крис Авеллон, Леонард Боярский, Джейсон Андерсон, Марк О'Грин). Главный критерий: ни одна реплика не должна выдавать в себе мод — весь текст обязан ощущаться как оригинальный релиз 1998 года.
    2. *Полный охват 23 локаций*: Охвачены 15 каноничных хабов RPU (Арройо, Кламат, Ден, Модок, Волт-Сити, Гекко, Брокен Хиллс, Реддинг, Нью-Рино, НКР, Волт 15, Волт 13, Сан-Франциско, Наварро, Вышка Анклава) и 8 расширенных зон (Аббатство, Деревня дикарей, EPA, Деревня Убежища, Конюшни, Лагерь работорговцев, Базы рейнджеров, Подлодка Ши).
    3. *Генерация 405 реплик*: В `standalone_mods/wasteland_voices/` сгенерированы таблицы `wv_dialog.msg` и `custom.msg` (CP1251 для RU, ANSI для EN).
    4. *Скрипты и упаковка*: Скомпилированы `gl_wv_core.int` (3884 байт) и `gl_wv_extended.int` (3262 байт). Архив `dist/wasteland_voices.dat` пересобран (78.8 КБ). Живые профили игры изолированы.
    5. *Фиксация в документах*: Разделы канона и реестр идей 23 городов внесены в `PRODUCT.md` (разделы 3 и 4) и `PROJECT_MAP.md` (раздел 6.3).
- **[2026-11-23 01:12] Чат 1 (Lead CTO & Narrative Designer Antigravity)**:
  - **Завершен Шаг 2 (Сценарный корпус Small Talk для 7 городов в песочнице Wasteland Voices)**:
    1. *Сценарный корпус 112 реплик*: Написаны уникальные, характерные фразы обывателей для Кламата ({5010}–{5025}), Дена ({5030}–{5045}), Модока ({5050}–{5065}), Волт-Сити ({5070}–{5085}), Гекко ({5090}–{5105}), Реддинга ({5110}–{5125}) и Нью-Рино ({5130}–{5145}).
    2. *Двуязычный паритет*: Русский текст сохранен строго в `CP1251`, зеркальный английский в `ANSI`.
    3. *Неинвазивный sFall перехват по клику*: В `gl_wv_core.ssl` внедрен хук `HOOK_STDPROCEDURE` для процедуры `talk_proc (11)`. При клике на рядового обывателя (`AI_PEASANT`, `AI_CITIZEN`, `AI_ADDICT`) скрипт по нативному коду `cur_town` выдает одну из 16 новых фраз города и глушит ванильный повтор (`set_sfall_return(-1)`). Ванильные скрипты NPC не затронуты.
    4. *Изоляция*: Скрипт собран в `gl_wv_core.int` (2804 байт), архив `dist/wasteland_voices.dat` пересобран (26.6 КБ). Рабочие каталоги игры остаются чистыми до финальной команды.
- **[2026-11-23 00:43] Чат 1 (Lead CTO & Narrative Designer Antigravity)**:
  - **Завершен Шаг 1 (Инфраструктурный фундамент и автосборщик Wasteland Voices v1.0.0)**:
    1. *Структура и конфигурация*: Развернута `standalone_mods/wasteland_voices/`, создан `wasteland_voices.ini` (тумблеры контуров, кулдауны, шансы).
    2. *Языковые базы*: Созданы таблицы `wv_dialog.msg` и `custom.msg` в кодировках `CP1251` (русский) и `ANSI` (английский), базовый диапазон `{5000}+`.
    3. *Скрипты и компиляция*: Написаны базовые `gl_wv_core.ssl` и `gl_wv_extended.ssl`, успешно скомпилированы через sFall компилятор в `.int` без ошибок.
    4. *Сборочный конвейер*: Разработан автономный `build.py`, собирающий `wasteland_voices.dat` и поддерживающий флаг `--deploy`. Проведено пробное развертывание в оба профиля с регистрацией в `mods_order.txt`.
- **[2026-11-23 00:32] Чат 1 (Lead CTO & Product Architect Antigravity)**:
  - **Архитектурная фиксация автономного мода `Wasteland Voices` в `PROJECT_MAP.md`**:
    1. *Скилл `product-md-architect`*: Раздел 6 карты проекта оформлен по стандарту генерального плана (Executive Summary, Mermaid Flowchart, Mental Model, Slices).
    2. *Двухконтурная архитектура*: Контур 1 (Core RPU: 12 городов, базовые напарники, реактивность мира) + Контур 2 (Extended: Аббатство, EPA, Деревня дикарей, прокачиваемая Мирия, бои EcCo).
    3. *Неинвазивная изоляция (Zero-Crash)*: Глобальные скрипты sfall (`gl_wv_*.ssl`), хуки `HOOK_HEX_MOVE`, безопасный диапазон `wv_dialog.msg` ({5000}+), динамическое зондирование карт (`cur_map_index`) и конфигуратор `wasteland_voices.ini`.
    4. *Автономное сборочное окружение*: Папка `standalone_mods/wasteland_voices/` с собственным сборочным скриптом `build.py` и упаковкой в `mods/wasteland_voices.dat`.
- **[2026-11-22 22:52] Чат 1 (Lead CTO & Narrative Designer Antigravity)**:
  - **Аудит Адвоката Дьявола и внесение инженерных инвариантов в `fallout-narrative-craft`**:
    1. *Защита от сдвига строк и порчи сейвов*: Новые строки строго `{5000}+` (`Append Only`). Запрещен сдвиг ванильных блоков (100–1000).
    2. *Культура `float_msg`*: Кулдаун 60–120 секунд, вероятность срабатывания 15–20%, не более одного говорящего на экране (исключение спама и заикания движка).
    3. *Защита от диссонанса Talking Heads*: Новые реплики озвученных лидеров не разрывают исходные голосовые ветки без аудиофайлов. Обязательны токены анимации губ `#` и `@`.
    4. *Защита атмосферы пустоты*: Отказ от болтовни сопартийцев каждые две минуты; привязка реплик строго к ключевым событиям.
    5. *Фиксация в скилле*: Все правила занесены в раздел 8 [`fallout-narrative-craft/SKILL.md`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout-narrative-craft/SKILL.md) и чеклист [`replica-matrix.md`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout-narrative-craft/references/replica-matrix.md).
- **[2026-11-22 21:15] Чат 1 (Lead CTO & Narrative Designer Antigravity)**:
  - **Подготовка и развертывание нарративного скилла сценариста (`fallout-narrative-craft`)**:
    1. *Прогрессивные референсы скилла*: Созданы углубленные руководства [`companion-voices.md`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout-narrative-craft/references/companion-voices.md) (речевые паспорта Сулика, Кэссиди, Вика, Майрона, Маркуса, Гориса, Мирии) и [`replica-matrix.md`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout-narrative-craft/references/replica-matrix.md) (классификация реплик, тайминги float_msg, матрица реактивности на броню, напарников и карму).
    2. *Триумвират стандартов Black Isle 1998*: Закреплен стиль Тима Кейна (бытовой реализм), Криса Авеллона (социальная сатира, черный юмор) и Марка О'Грина (живой колоритный слог).
    3. *Инженерная связка*: Полная синхронизация с `fallout-engine-craft` (компиляция `.msg`/`.int` через `mod_pipeline.py`, CP1251, lip-sync токены) и `GEMINI.md`.
- **[2026-11-22 20:20] Чат 1 (Lead CTO Antigravity)**:
  - **FIX-29: Восстановление кастомных анимаций винтовок и боевых реплик Мирии**:
    1. *Анимации винтовок (Rifle Custom Animations)*: Обнаружено, что в прототипах Охотничьего ружья (`00000011.pro`), Red Ryder (`00000351.pro`) и Scoped Hunting Rifle (`00000500.pro`) модуль EcCo перекрывал `rpu_rifle_animations.dat` и сбрасывал байт кода анимации со смещением `0x3c` обратно со специального `0x0D` на старый `0x07`. Исправлено: баланс урона/веса EcCo сохранен, байт анимации выставлен на `0x0D`. Прототипы развернуты в наивысший слой VFS `rpu_russian_uncensored.dat`.
    2. *Таблицы боевых выкриков Мирии*: Таблицы `data/aibdymsg.txt` и `data/aigenmsg.txt` с голосовыми секциями Мирии защищены в наивысшем слое VFS.
- **[2026-11-22 20:05] Чат 1 (Lead CTO Antigravity)**:
  - **FIX-28: Разрешение глубокой VFS-коллизии ИИ Мирии и ребаланса EcCo**:
    1. *Слияние `data/ai.txt`*: Обнаружено, что модуль `rpu_y_ecco.dat` (стоящий ниже в `mods_order.txt`) полностью затирал `ai.txt` мода `DB_Enchanced_Miria.dat`, откатывая ИИ Мирии к обычному крестьянину 1998 года (`Normal Person`, реплики 2140..2159) и блокируя ее боевую тактику. Выполнено слияние: сохранены все 197 секций ребаланса EcCo для всех существ и интегрированы 5 расширенных секций Мирии (`body_type=Miria`, фразы 42800..42973). Файл развернут в наивысший слой `rpu_russian_uncensored.dat\data\ai.txt` обоих профилей.
    2. *Защита `PARTY.TXT` и прототипов*: В наивысший слой VFS развернуты `PARTY.TXT` (28 спутников с 4 стадиями прокачки Мирии), список `proto/critters/critters.lst` (553 записи) и прототипы `00000550..553.pro`.
    3. *Калибровка анимации боевой консоли*: Во всех `ddraw.ini` зафиксирован `CombatPanelAnimDelay=300` (мягкое закрытие панели боя без рывков).
    4. *Двуязычный паритет*: В `text/english/dialog` синхронизированы недостающие диалоги `scelise.msg` и `tribec7.msg`.
- **[2026-11-22 19:05] Чат 1 (Lead CTO Antigravity)**:
  - **Комплексный сеньор-аудит смежных зон (FIX-27)**:
    1. *Синхронизация ввода в Fallout2_HD*: В `Fallout2_HD\f2_res.ini` устранен `ALT_MOUSE_INPUT=1`, блокировавший функции перехвата sfall. Выставлен `ALT_MOUSE_INPUT=0` и `REFRESH_RATE=60` в полном паритете с профилем Gameplay.
    2. *Оптимизация кэша текстур (`art_cache_size`)*: В `Fallout2_HD\fallout2.cfg` размер кэша спрайтов увеличен с 32 МБ до 256 МБ, устраняя микро-статтеры при подгрузке ассетов в 2K/4K.
    3. *Синхронизация репозитория*: Корневой `ddraw.ini` обновлен из боевого профиля со всеми актуальными флагами LAA-хешей (`ExtraCRC`), лимитами скриптов (`BoostScriptDialogLimit=1`), ускорением анимаций панели (`DialogPanelAnimDelay=12`) и быстрым лутингом (`FastMoveFromContainer=1`).
    4. *Безопасность кнопки ГОТОВО*: В `gl_qol_interface.ssl` разделены зоны клика: надпись «ГОТОВО» закрывает окно скриптом, а оригинальная круглая кнопка обрабатывается нативно, исключая двойной ESC.
    5. *Чистота конфигов*: Файл `mods/gl_qol_interface.ini` очищен от артефактов кодировки и синхронизирован.
- **[2026-11-22 18:30] Чат 1 (Lead CTO Antigravity)**:
  - **Завершен комплекс FIX-25 и FIX-26 (Стабилизация боя, ликвидация вылетов и новый QoL-интерфейс)**:
    1. *FIX-25 (Ликвидация вылетов и мигания в бою)*:
       - Устранена ошибка sfall `OPCODE ERROR: get_sfall_global_int()`: переменная `WORN_GLASSES_PID` (16 знаков при лимите 8) в `gl_glasses.ssl` сокращена до `GL_GLASS`, скрипт пересобран и развернут.
       - Устранено переполнение 32-битной кучи `Heap Warning: Could not allocate block of 12232 bytes` в Токсичных пещерах: в `f2_res.ini` параметр `NumPathNodes` снижен с 20 (40 000 нод) до стабильного 4 (8 000 нод), включен `EXTRA_WIN_MSG_CHECKS=1`.
       - Устранена утечка массивов и краш в `gl_laststand.ssl`: внедрен `fix_array` и защита от проверки мертвых криттеров.
       - Устранено мигание дисплея: отключены `auto_cursor=0` и `fo2tweaks highlighting=0`.
    2. *FIX-26 (Эргономика инвентаря, сундуков и кнопка ГОТОВО)*:
       - Написан и скомпилирован `gl_qol_interface.int` (`HOOK_MOUSECLICK` + `HOOK_KEYPRESS`). Клик за пределы окна инвентаря/сундука/бартера закрывает интерфейс (`tap_key(1)`).
       - Хитбокс кнопки «ГОТОВО» расширен на всю площадь надписи (125x42 px).
       - Включен `FastMoveFromContainer=1` в `ddraw.ini` для быстрого лутинга.
       - Создан конфиг `gl_qol_interface.ini` с опциональным автозакрытием пустых контейнеров.
  - Все бинарники (`.int`), конфигурации (`.ini`) и скрипты синхронизированы в оба профиля (`Fallout2_Gameplay`, `Fallout2_HD`) и в наивысший слой VFS `rpu_russian_uncensored.dat`.
- **[2026-11-22 04:05] Чат 1 (Lead CTO Antigravity)**:
  - **Завершена интеграция пакета из сборки Фокса (FIX-21 .. FIX-24)**:
    1. *FIX-21 (Металлический widescreen-интерфейс)*: В оба профиля развернут расширенный `f2_res.dat` (903 КБ с 7 наборами крыльев), в `f2_res.ini` выставлен `IFACE_BAR_SIDE_ART=6`. Металлический интерфейс Resurrection теперь цельно заполняет экран без коричневых кожаных обрывов.
    2. *FIX-22 (Арт мотора робота)*: Извлечены и упакованы 3D-рендеры `art/inven/MOTOR.FRM` и `art/items/MOTOR.FRM` в наивысший слой `rpu_russian_uncensored.dat`.
    3. *FIX-23 (Enhanced Miria v1.1)*: Развернут модуль `DB_Enchanced_Miria.dat` (522 файла, статы 0..3 в `proto/`, `PARTY.TXT`, `AI.TXT`), в `npcarmor.ini` активирована секция `[7]` для Мирии (PID `16777380`) под динамическую смену брони, развернут скрипт `mcmiria.int` (31.7 КБ) и модуль подключен в `mods_order.txt`.
    4. *FIX-24 (Патч Сестры Сулика и Элизы)*: Развернут расширенный скрипт `tribec7.int` (12.6 КБ) и диалог `tribec7.msg`, а также диалог Элизы `scelise.msg` в `rpu_russian_uncensored.dat`.
  - Все задачи пакета спутников и интерфейса закрыты и протестированы.
- **[2026-11-22 03:50] Чат 1 (Lead CTO Antigravity)**:
  - **FIX-20: Оптимизация скорости анимации диалоговой панели и бартера (DialogPanelAnimDelay)**:
    1. По обратной связи от игрока дефолтная скорость движения диалоговой консоли была затянутой (33 мс задержки на шаг, ~30 fps). При переходе диалог ↔ бартер панель дважды уползала и выползала с ощутимой задержкой.
    2. Во всех профилях (`E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\ddraw.ini`, `Fallout2_HD\ddraw.ini` и корневом `E:\FALLOUT Ult pjt\ddraw.ini`) выставлен параметр `DialogPanelAnimDelay=12`.
    3. Анимация ускорена в 2.75 раза: диалог открывается и переходит в бартер бодро и отзывчиво, при этом сохраняются плавные кадры скольжения (без жесткого мгновенного переключения).
- **[2026-11-22 02:55] Чат 1 (Lead CTO Antigravity)**:
  - **Взят в работу пакет: Напарница Мирия, Сердце Кэссиди, Рейнджеры НКР**:
    1. *Мирия (Modoc)*: Аудит имеющегося `miria.zip` (Miria Can Wait) и подготовка интеграции `Enchanced Miria v1.1 (Foxx)` / `RP Companion Expansion (RPCE v0.81.1)` (прокачка статов, смена брони, боевые приказы, инвентарь).
    2. *Сердце Кэссиди (Vault City)*: Проверены тексты `vcdrtroy.msg` (реплики {770}-{773}) и `vccasidy.msg` ({30001}). Подготовка верификации скрипта кардиостимулятора и снятия сердечных приступов.
    3. *Рейнджеры НКР (NCR Elise)*: Проверка скрипта `scelise.int` и условий закрытия квеста уничтожения работорговцев в Pip-Boy.
    4. *Предостережение для Чатов 2, 3, 4*: Не вносить правки в `mcmiria.*`, `vccasidy.*`, `vcdrtroy.*`, `scelise.*` во избежание коллизий в `rpu_russian_uncensored.dat`.
- **[2026-11-21 12:15] Основной Чат (Lead CTO Antigravity)**:
  - **Отключение фоновой подсветки, фикс грамматики боя и красная подсветка врагов**:
    1. *FIX-05 (Статус: Отключен)*: Скрипт `gl_highlighting.int` полностью удален из обоих профилей и `rpu_russian_uncensored.dat` по требованию игрока. Боевой поток sfall полностью освобожден от прерываний.
    2. *FIX-15 (Грамматический фикс combat.msg)*: Устранен известный баг 1С 2006 г., когда из-за слова «цель» все глаголы урона и промахов выводились в женском роде (*«Работорговец получила ранение в пах»*, *«Работорговец промахнулась»*). Исправлены 59 строк: блок 300 переведен в мужской род (*потерял сознание, упал, ослеп, умер, выстрелил*), блоки 500, 600, 700 переведены в нейтральное настоящее время (*получает ранение в пах, теряя ОЗ*; *промахивается*).
    3. *FIX-16 (Красная подсветка врагов в бою и SingleCore)*: В `fallout2.cfg` выставлен `target_highlight=2` (активирует нативную красную подсветку врагов при наведении и в бою). В `ddraw.ini` выставлен `SingleCore=1` (привязка к одному ядру, исключающая скачки потока и микро-задержки).
- **[2026-11-21 09:10] Основной Чат (Lead CTO Antigravity)**:
  - **Реализованы фиксы Zero-Flicker подсветки и полный интерфейс Resurrection**:
    1. *FIX-05 (Zero-Flicker Highlight)*: Из скрипта `gl_highlighting.int` полностью удален вызов `tile_refresh_display` из цикла. Direct3D9 рендерит контуры нативно со скоростью 60 FPS. Обновление координат переведено на дельту шага (`tile_num(dude_obj) != last_dude_tile`), нагрузка на процессор при стоянии на месте — 0%. Бой и катсцены взрыва защищены от перехвата (`get_game_mode bwand COMBAT`). Скомпилирован и развернут в оба профиля и в `rpu_russian_uncensored.dat`.
    2. *FIX-07 (Полный HUD Resurrection)*: Из `fores.dat` извлечены все недостающие 22 файла главной консоли: `IFACE.FRM`, широкоформатные крылья `HR_IFACELFT1..2`, `HR_IFACERHT1..2`, кнопки боевой панели (`ENDCMBT`, `ENDTURN`, `BIGRED`), Pip-Boy (`PIP.FRM`, `PIP2.FRM`, `PIPX.FRM`). Архив `resurrection_interface.dat` расширен до 54 файлов (731 КБ) и пересобран для обоих профилей.
- **[2026-11-21 05:35] Основной Чат (Lead CTO Antigravity)**:
  - **Диагностика сбоя разрешения и аварийных окон (Зафиксировано в FIX-09)**:
    1. *Механизм поломки*: При сохранении конфигурации в `main.py` записался `HiResMode=0`. Модуль `f2_res.dll` перехватил сбой Direct3D9 и вывел модальное окно Windows: *«Запустить в низком разрешении?»*. Пользователь нажал «Да», после чего `f2_res` перезаписал `f2_res.ini` на 640×480, вызвав фатальный клинч буфера экрана и краш.
    2. *Решение для стабильности*: В `ddraw.ini` должен быть строго залочен `HiResMode=1` (убрать хардкод `HiResMode=0` из `save_config`). В `f2_res.ini` поставить `EXTRA_WIN_MSG_CHECKS=0` и вернуть эталонный Full HD пресет `SCALE_2X=1`, `SCR_WIDTH=960`, `SCR_HEIGHT=540`.
    3. *Принцип Zero-Prompt*: В готовом продукте игрок никогда не должен видеть системных модальных окон Windows с техническими вопросами про видеокарту.
- **[2026-11-21 05:00] Основной Чат (Lead CTO Antigravity)**:
  - **Создан реестр всех ручных правок [PATCHES_REGISTRY.md](file:///d:/AG%20games%20mods/fallout2-ultimate-wasteland-2026/PATCHES_REGISTRY.md)**:
    1. Каждая ручная правка сборки задокументирована в сквозной таблице `FIX-01..FIX-08` (файлы, начальное состояние, итоговый результат, фидбек).
    2. Все изменения собираются в единый кумулятивный модуль `mods/rpu_russian_uncensored.dat` скриптом `tools/pack_dat.py`. При переустановке на чистую игру всё накатывается в один клик.
    3. **Завершён FIX-05 (Постоянная подсветка на Caps Lock + умная палитра)**:
       - Не слетает после открытия инвентаря, диалогов, сундуков, боя или смены карт (устранён сброс состояния в `HOOK_GAMEMODECHANGE`).
       - Подсвечивает интерактивные объекты окружения со скриптами (`OBJ_DATA_SID != -1`): доски объявлений (Кламат, Ден), терминалы Убежищ, компьютеры, генераторы (фиолетовый контур).
       - Пустые/обчищенные ящики и трупы маркируются серым контуром.
       - Shift сохранён как временный фонарик (удерживать).
    4. **Пакет 1 (Quick Wins) закрыт на 100%**: двуязычный паритет (100% RU + 100% EN), фикс собаки-неудачницы, тёмно-металлический интерфейс Resurrection, дверь Храма (anti-softlock), звуки выстрелов 1998, раскладка управления без конфликтов.
    5. Переход к **Пакету 2**: Напарницы (Miria, Ceri, Lara).
- **[2026-11-19 18:30] Основной Чат (Lead CTO Antigravity)**:
  - **Интеграция модов и ассетов (Завершено на 100%)**:
    1. *Talking Heads Addon v3.7 (Goat_Boy / RPU - Nexus #45)*: Успешно скачан с Nexus Mods (223 МБ), проверен и интегрирован в mods/talking_heads.dat обоих профилей (Fallout2_Gameplay и Fallout2_HD). Включен в приоритет mods_order.txt.
    2. *Interface Upscaled (Rotators / Lexx)*: Интегрирован в оба профиля. В ddraw.ini обоих профилей включен ExpandWorldMap=1 для панорамной карты мира.
    3. *Pip-Boy Quest Timers (Rotators / Lexx)*: Интегрирован в оба профиля (o2_pip_timers.dat) с аутентичными Vault-Tec памятками.
    4. *Музыка в диалогах (EnableMusicInDialogue=1)*: Активирована в обоих ddraw.ini для бесшовного проигрывания саундтрека при беседах с 3D-головами.
    5. *Хоткей справки на J (J=F1)*: В o2tweaks.ini клавиша J перенаправлена на мгновенный вызов экрана горячих клавиш.
    6. *Мягкое ночное освещение (min_light_level=40)*: Устранена чрезмерная темнота в шахтах и ночью без потери атмосферы.
    7. *Полная оффлайн-энциклопедия в Docs/*: Nearly_Ultimate_Fallout2_Guide.html (Пер Йорнер) + Restoration_Project_Walkthrough.html (квесты RP).
    8. *Проверка стабильности*: Оба профиля (allout2.exe и dustlight.exe) запущены и верифицированы (Responding: True).
- **[2026-11-19 17:42] Основной Чат (Чат 1 — Lead CTO Antigravity)**:
  - **Инженерный аудит предложений Чата 2 (ChatGPT)**:
    1. *Шейдер LumaSharpen.fx + 32-bit Heads (`ddraw.ini`)*: Проверено наличие на диске. **Внедрено и активировано** (`GlobalShaderFile=shaders\LumaSharpen.fx`, `Use32BitHeadGraphics=1`). Убирает мыло на 1080p/2K/4K.
    2. *Talking Heads Addon (Goat_Boy)*: Одобрено в каноничной версии RPU. Интеграция 3D-голов ключевых лидеров (Линнетт, Танди, Горис, Сулик, Метцгер, Бишоп).
    3. *Мод выживания (Survival Mode)*: Принято архитектурное решение сделать его **строго опциональным чекбоксом** в инсталляторе (по умолчанию выключен), чтобы не ломать классический темп игры тем, кто не хочет следить за голодом/жаждой.
    4. *Hero Appearance Mod*: Проверено наличие в `appearance/` (200+ МБ, 8 мужских и женских типажей, активен параметр `EnableHeroAppearanceMod=1`).
    5. *Фактологическая поправка к данным ChatGPT*: Ченджлог Фокса за 2026 год (`foxx_full_changelog.txt`) уже скачан нами полностью из первоисточника (`07.03.26`, sFall 5.1.5.0, Configurator 2.8.5, `TimeLimit=-3` снят).
  - **Автономный инсталлятор**: `Setup_Fallout2_Ultimate_2026.exe` (целевой объем дистрибутива ~3.8–4.2 ГБ LZMA2, 4.8 ГБ на диске).
- **[2026-11-19 17:35] Чат-Помощник (Чат 2)**:
  - **Что сделано**: Распарсен и проанализирован диалог пользователя с ChatGPT (`https://chatgpt.com/share/6aff08ae-0eb0-83eb-9a50-7f1071047060`).
  - **Ключевые находки от ChatGPT/Foxx**:
    1. `MapBlurFX` (размытие фона в диалогах/инвентаре/Пип-Бое) — обязательный QoL-мод для визуала.
    2. `Inventory Filter 2.1.2` (обновление с 2.0.4) + подсказка хоткеев по `J`.
    3. Авторский фикс Фокса: конфликт квеста сестры Сулика и мода Мирии.
    4. Предупреждение: отвергнута идея слепого наваливания любительских квестов во избежание краха баланса EcCo.
  - **Текущий статус сборки**: Все 19 постеров и арт Нью-Рино на 100% сгенерированы, верифицированы, внедрены в `Fallout2_NextGen_Launcher.exe` (работает на `E:\Games\Fallout2_Ultimate`).

---

## 1. Product Vision & Executive Summary

### 1.1. Суть продукта
**Fallout 2: Ultimate Wasteland Edition (2026) // Fallout 2.5 Definitive Edition** — это завершенное авторское развитие классики до уровня современной изометрической RPG. Продукт поставляется как монолитный, готовый к игре комплекс с нулевыми предварительными требованиями к пользователю (Zero-Config / Out-of-the-Box).

### 1.2. Целевая аудитория и Core Pain
* **Олдскульные фанаты и новые игроки**, желающие перепройти Fallout 2 в 2026 году на современных ПК (Windows 10/11, мониторы 1080p / 1440p / 4K, многоядерные процессоры, современные видеокарты RTX / Radeon).
* **Главная боль (Core Pain):** В оригинале и разрозненных модах игрок сталкивается с:
  - Падениями в 16-битном цвете на картах RTX/Turing;
  - Ошибками `CRC Mismatch` sfall;
  - Фризами при беге и вращении из-за неоптимальной трассировки лучей (`CheckLOS`);
  - Конфликтами перехвата мыши между Hi-Res Patch и sfall;
  - Необходимостью вручную ковыряться в десятках текстовых `.ini` файлов блокнотом.
* **Решение:** Продукт решает все технические конфликты «под капотом», предлагая опыт законченного коммерческого переиздания.

### 1.3. Главный цикл взаимодействия (Core Loop)
```
Скачивание одного Setup.exe (~3.8–4.2 ГБ LZMA2 / 4.8 ГБ на диске)
                 ↓
Установка за 40 секунд на любой диск без сторонних библиотек
                 ↓
Запуск стилизованного Pip-Boy лаунчера
                 ↓
Выбор профиля: [Gameplay Ultimate] или [HD Visual / Dustlight]
                 ↓
Идеально стабильный игровой процесс без вылетов и лагов
```

### 1.4. Критерии успеха коммерческого уровня
1. **Zero Dependencies:** Никаких требований к установленному Python, Visual C++ Redistributable или средам исполнения.
2. **Deterministic Stability:** 0 вылетов при любых действиях игрока (включая бег с зажатым Shift, вращение, смену локаций, быстрые сохранения).
3. **Immersive Presentation:** Стилизованный под Pip-Boy 3000 терминал управления с каталогом, памяткой и управлением настройками.
4. **Dual-Engine Architecture:** Возможность играть в классическую улучшенную версию (DirectX 9 / sfall) или в современный ремастер с динамическим светом (Direct3D 11 / Community Edition).

---

## 2. Архитектурный аудит и ревизия проекта

### 2.1. Ревизия мод-листа (Текущее состояние)

| Мод / Компонент | Версия / Автор | Назначение в сборке | Статус ревизии |
|---|---|---|---|
| **Restoration Project Updated (RPU)** | v2.4.34 (v28) / Killap, BGforge | Восстановление всего вырезанного каноничного сюжета (6 городов, EPA, Аббатство, Кага) | **100% стабилен**, конфиги оптимизированы |
| **EcCo (Economy & Combat Overhaul)** | v0.9.8.3 / phobos2077 | Исправление бронебойности пуль (AP), ребаланс цен, медицины и боевых перков | **Интегрирован**, устранены коллизии с RPU |
| **Fallout Mechanics MiniRework** | v2.0.4.3 / dekrus | Пробивающий Гаусс, управляемые очереди, динамический яд, новые особенности | **Интегрирован**, русский язык проверен |
| **Inventory Filter** | v2.0.4 / Mr.Stalin | Вкладки категорий [Оружие/Броня/Химия], сброс лута в багажник одной кнопкой | **Интегрирован**, клавиши Q/W/1-5 настроены |
| **NPC Armor Mod (B-Team)** | RPU Edition (82.6 МБ) | Напарники визуально меняют модельку при смене брони (кожанка, металл, силовая) | **Проверено**, все спрайты в `npc_armor.dat` |
| **Party Orders** | v1.0.4 / phobos2077 | Тактический пульт приказов отряду в бою и на карте (H, F, G, R, X) | **Интегрирован**, горячие клавиши зафиксированы |
| **Miria Companion Expansion** | debrouxl | Мирия/Дэвин могут ждать («Wait Here»), экипировать броню и прокачиваться | **Интегрирован**, диалоги на русском языке |
| **Lossless Music Remaster** | 44.1 kHz / Mark Morgan | Студийный стереозвук саундтрека без сжатия моно 1998 года (1 ГБ) | **Проверено**, файлы `.acm` в `DATA\SOUND\MUSIC` |
| **Cassidy Talking Head & Voice** | Joey Bracken / RPU | Анимированная 3D-голова Кэссиди с качественной актерской озвучкой | **Интегрирован**, файлы `.dat` подключены |
| **FO2Tweaks** | BGforge Net | Авто-двери (AutoDoors), предотвращение разлета лута при взрывах | **Интегрирован**, тонкие твики активны |
| **Super Mutant & Dogmeat Armor** | Continuum | Тяжелая броня Маркуса и кевлар для Псины | **Интегрирован**, предметы доступны в Аббатстве |
| **Оружейные анимации** | RPU Team | Анимации стрельбы винтовок, взмахов вакидзаси, пламени огнемета | **Интегрирован**, спрайты загружаются |
| **sfall v4.4.5 + LAA (4GB)** | Timeslip, Crafty, Mr.Stalin | Адресация памяти до 4 ГБ, снятие ограничений старого бинарника | **Откалиброван**: `CheckLOS=0`, `ALT_MOUSE_INPUT=0`, `ExtraCRC` |
| **Community Edition + Dustlight** | AlexBatalov, Dustlight Team | Переписанный C++ движок, Direct3D 11, динамические тени факелов, 120+ FPS | **Проверен**, выделен в отдельный HD-профиль |

---

### 2.2. Чего не хватает в мод-листе до коммерческого идеала (Gap Analysis)

1. **Звуковая картина шагов (Footsteps SFX):**
   * *Проблема:* В оригинальном Fallout 2 персонажи бегают абсолютно беззвучно. В современных играх звук шагов по металлу, песку, плитке или грязи создает ключевой объем атмосферы.
   * *Решение:* Интеграция sfall-скрипта шагов `gl_footsteps.int` с привязкой к типам плитки (Tile SFX).
2. **Дополнительный пак говорящих голов (Talking Heads Additional Pack):**
   * *Проблема:* В игре озвучено мало персонажей (в диалогах статичные портреты).
   * *Решение:* Подключение фанатского пака каноничных говорящих голов (Линнетт, Горис, Сулик, Крейг Декер) в опциональном режиме.
3. **Шейдерное сглаживание в классическом профиле (CAS / FXAA):**
   * *Проблема:* На экранах 1440p/4K пиксели могут казаться слишком резкими при билинейной фильтрации.
   * *Решение:* Включение HLSL-шейдера FidelityFX Contrast Adaptive Sharpening (CAS) или Soft-CRT в `ddraw.ini` для мягкой ретро-картинки без размытия.

---

### 2.3. Ревизия лаунчера (Текущее состояние vs Коммерческий стандарт)

#### Что уже сделано:
* Лаунчер скомпилирован в единый исполняемый файл `Fallout2_Launcher.exe` (11 МБ).
* Полная стилизация Pip-Boy 3000 (темная тема `#0a0f0a`, люминесцентный зеленый `#2bf558`, янтарные бейджи).
* 4 функциональные вкладки: Пульт запуска, Каталог модов с разбором, Памятка игрока, Конфигурация.
* Корректный запуск обоих независимых профилей.

#### Чего не хватает для соответствия коммерческому стандарту:
1. **Визуальный GUI-конфигуратор настроек (Вкладка «Настройки игры»):**
   * *Коммерческий стандарт:* Игрок не должен открывать блокнот. Лаунчер обязан иметь переключатели:
     - Разрешение экрана (1280x720, 1920x1080, 2560x1440, 3840x2160, Нативное);
     - Режим экрана (Полноэкранный, Окно без рамок, Оконный);
     - Масштабирование интерфейса (1x, 2x, 3x, 4x);
     - Фильтрация текстур (Билинейная / Резкая / Шейдер);
     - Громкость музыки и звуков (ползунки с записью в `fallout2.cfg`).
2. **Менеджер сохранений (Savegame Manager):**
   * *Коммерческий стандарт:* Кнопка «Создать резервную копию сохранений (ZIP)» в один клик, просмотр слотов, защита от порчи файлов.
3. **Аудио-оформление интерфейса (Pip-Boy Audio FX):**
   * *Коммерческий стандарт:* Звуки переключения тумблеров, щелчки реле при клике на кнопки лаунчера и фоновое тихое гудение трансформатора убежища.
4. **Модуль самодиагностики (Check Integrity):**
   * *Коммерческий стандарт:* Кнопка «Проверить целостность файлов», мгновенно валидирующая контрольные суммы `master.dat`, `critter.dat`, `rpu.dat` и сообщающая, не поврежден ли клиент.

---

## 3. Системная архитектура (System Architecture)

```mermaid
flowchart TD
    subgraph Distribution ["Дистрибутив и раздача"]
        SetupExe["Setup_Fallout2_Ultimate_2026.exe (Inno Setup 6, LZMA2)"]
    end

    subgraph Presentation ["Слой представления (Launcher)"]
        Launcher["Fallout2_Launcher.exe (Native Windows Binary)"]
        Tab1["Пульт запуска (Dual Profiles)"]
        Tab2["Каталог модов (Детализация)"]
        Tab3["Памятка & Управление"]
        Tab4["GUI Конфигуратор (Display/Sound/Shaders)"]
        Tab5["Save Manager & Integrity Check"]
        Launcher --> Tab1
        Launcher --> Tab2
        Launcher --> Tab3
        Launcher --> Tab4
        Launcher --> Tab5
    end

    subgraph Runtime ["Игровой рантайм (Dual Engine)"]
        ProfileGP["Профиль A: Gameplay Ultimate (sfall v4.4.5 + DX9)"]
        ProfileHD["Профиль B: HD Visual (Community Edition C++ + D3D11)"]
        Tab1 -->|Запуск| ProfileGP
        Tab1 -->|Запуск| ProfileHD
    end

    subgraph Storage ["Конфигурационный слой и данные"]
        CfgF2["fallout2.cfg (Audio, Language, Running=1)"]
        CfgSfall["ddraw.ini & sfall-mods.ini (CheckLOS=0, ExtraCRC)"]
        CfgRes["f2_res.ini (ALT_MOUSE_INPUT=0, Resolution)"]
        ModsDat["DAT Архивы (rpu.dat, npc_armor.dat, ecco, audio)"]
    end

    SetupExe -->|Инсталляция| Launcher
    ProfileGP --> CfgF2
    ProfileGP --> CfgSfall
    ProfileGP --> CfgRes
    ProfileGP --> ModsDat
    ProfileHD --> ModsDat
```

### Системные инварианты
1. **Zero Registry Footprint:** Сборка портативна. Записи в реестре Windows опциональны (только для деинсталлятора Inno Setup). Игра может работать с флешки или внешнего диска.
2. **Protected Drive C:** Все рабочие данные и дистрибутивы строго размещаются на `D:\` и `E:\`, предотвращая переполнение системного SSD.
3. **Strict LAA / 4GB Memory Mapping:** Патч `Large Address Aware` гарантирует отсутствие падений при пиковой нагрузке тяжелыми спрайтами брони и звуками.

---

## 4. Генеральная дорожная карта реализации (Master Roadmap 2026)

> 🧭 **Генеральный координационный план:** Проект четко разделен на два независимых параллельных трека разработки: **ТРЕК А (Доработки из сборки Фокса)** и **ТРЕК Б (Наши авторские разработки и идеи)**. Это исключает путаницу между заимствованным контентом и уникальными решениями проекта.

### Статус базовых инфраструктурных срезов лаунчера:
* ✅ **Срез 1: GUI-конфигуратор в лаунчере** — реализован (настройки графики, разрешений, прямое чтение/запись в `ddraw.ini`, `f2_res.ini`).
* ✅ **Срез 2: Встроенный Savegame Manager** — реализован (архивация слотов в ZIP, восстановление, мониторинг).
* ✅ **Срез 3: Модуль Integrity Doctor** — реализован (хеширование sha256 в `checksums.json`, валидация DAT-архивов).
* ✅ **Срез 4: Аудио-отклик лаунчера** — реализован (клики реле и переключателей Pip-Boy).
* ⏳ **Срез 5: Промо-страница и документация релиза (Landing Page)** — запланирован на финальный этап релиза.

---

### 📌 ТРЕК А: ПЛАН ДОРАБОТКИ «ОТ ФОКСА» (FOXX IMPORT & HERITAGE TRACK)
*Каталог проверенных наработок, багфиксов и адаптаций из ReBuild by Foxx, интегрируемых с литературной и технической шлифовкой под наши стандарты.*

#### 🛠️ Спринт Ф-1: Критические багфиксы и скрипты локаций (Foxx Engine & World Fixes)
* **Цель:** Инъекция готовых технических исправлений движка, прототипов и карт Фокса.
* **Задачи:**
  - `Task Ф-1.1 [ГОТОВО]`: Ломик AleSiS (`00000455.pro`) — исправлена ошибка вызова `error` при взломе дверей/ящиков (FIX-56).
  - `Task Ф-1.2 [ГОТОВО]`: Пес-неудачник (`ecpariah.int`) — перк «Проклятый» корректно снимается при убийстве пса спутниками (FIX-56).
  - `Task Ф-1.3 [ГОТОВО]`: Сестра Сулика (`tribec7.int`) — исправлена логическая проверка финала игры в титрах.
  - `Task Ф-1.4 [ГОТОВО]`: Симптомы алкогольной ломки (`obj_dude.msg`) — добавлены вычитанные строки {500}, {800}..{802}, {1000} (FIX-56).
  - `Task Ф-1.5 [ГОТОВО]`: АЗОС (EPA) — перенос карт `arbridge.map`, скриптов `epac1.int`, `epai37.int`, устранение 100% зависания робота на 3 этаже и вылетов Автодока.
  - `Task Ф-1.6 [ГОТОВО]`: Склад Сьерра (SAD) — гарантированное выпадение рабочего био-мотора из роботов для сборки Скайнета.
  - `Task Ф-1.7 [ГОТОВО]`: Город НКР (NCR) — закрытие воровского эксплойта у Дуппо и щели в геометрии карты входа в обход охраны.
  - `Task Ф-1.8 [ГОТОВО]`: Примитивное племя (Umbra) — исправление ошибочного прототипа шамана Марли (баг 333 HP) и здоровья Крома.
  - `Task Ф-1.9 [ГОТОВО]`: Ребаланс босса Каги (`eckaga1..4`) — срез завышенного ванильного HP на 4–5 встречах (FIX-56).

#### 💬 Спринт Ф-2: Гендерный диалоговый слой (Foxx Gender Adaptation Pass)
* **Цель:** Обеспечить 100% поддержку женского персонажа без грамматических ошибок 1С.
* **Задачи:**
  - `Task Ф-2.1 [ГОТОВО]`: Пакетное слияние 359 диалоговых файлов `{10000}+` в `text/russian/dialog_female/` с сохранением маркеров липсинка Talking Heads (`#`, `@`) и включением `FemaleDialogMsgs=2` в `ddraw.ini` (FIX-56).
  - `Task Ф-2.2 [ГОТОВО]`: Полная литературная вычитка грамматики 1С («не понравиться» -> «не понравится», согласование падежей, чистка архаичных опечаток).

#### 🎲 Спринт Ф-3: Геймплейные микро-модули и спутники Фокса (Foxx Gameplay Addons)
* **Цель:** Перенос малых игровых механик, доказавших свою стабильность у Фокса.
* **Задачи:**
  - `Task Ф-3.1 [ГОТОВО]`: **Glasses Mod v1.2.1** — активация бонуса очков перетаскиванием на портрет ГГ (Зеркальные: +1 ХР, Обычные: +1 ВС) без занятия слота в руках.
  - `Task Ф-3.2 [ГОТОВО]`: **Enhanced Miria v1.1** — превращение Мирии в Модоке в полноценного напарника (4 уровня прокачки, смена брони, владение пистолетами/дубинками, взлом).
  - `Task Ф-3.3 [ГОТОВО]`: **Сейфы семьи Бишоп** — кнопочный диалог с сейфами в Рино (`nimrbsf.msg`, `niabissf.msg`), расширенный нашими ролевыми проверками Traps/Lockpick/Science (FIX-55).
  - `Task Ф-3.4 [ГОТОВО]`: **Тайминги снов Хакуина** — увеличение временных интервалов между снами шамана, устранение спама на карте мира.
  - `Task Ф-3.5 [ГОТОВО]`: **Лимит времени 50 лет** — настройка sFall `GameTimeLimits=50` (снятие 13-летнего ограничения оригинала).

#### 🎨 Спринт Ф-4: Визуальный полишинг и спрайты Фокса (Foxx Visual Polish)
* **Цель:** Перенос недостающих кадров анимации и иконок интерфейса.
* **Задачи:**
  - `Task Ф-4.1 [ГОТОВО]`: Анимации бега в броне для темнокожего ГГ (`appearance/HMR01S00.DAT`, `HMR01S01.DAT`).
  - `Task Ф-4.2 [ГОТОВО]`: Анимации жестоких смертей супермутантов (Pixote).
  - Task Ф-4.3 [ГОТОВО]: Арт двигателя Скайнета в инвентаре (отличие от автомобильного электромотора) — см. [FIX-22](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-22).
  - Task Ф-4.4 [ГОТОВО]: Пиктограммы навыков из Fallout Sonora и анимированные курсоры Skilldex — см. [FIX-61](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-61) и [FIX-63](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-63).
  - Task Ф-4.5 [ГОТОВО]: Защита индивидуальности кастомных внешностей при нокдаунах (Hero Appearance Mod) — см. [FIX-60](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-60).

---

### 🚀 ТРЕК Б: НАШ АВТОРСКИЙ ПЛАН ДОРАБОТКИ (ULTIMATE WASTELAND ORIGINAL TRACK)
*Уникальные авторские идеи пользователя, оригинальные квестовые расширения, нарративные системы, баланс и архитектурные решения, созданные эксклюзивно для Ultimate Wasteland Edition 2026.*

#### 🎙️ Спринт Н-1: Нарративный живой мир «Wasteland Voices» (23 локации)
* **Цель:** Оживление мира постъядерной Калифорнии контекстными репликами спутников и окружения по канону Black Isle 1998 года.
* **Задачи:**
  - `Task Н-1.1 [ГОТОВО]`: Создание корпуса 692 каноничных реплик (Small Talk 23 локаций, реактивность на броню/оружие/мутантов/интеллект, реакция Мирии, крики ранений напарников) (FIX-54).
  - `Task Н-1.2 [ГОТОВО]`: Двухконтурный скриптовый движок `gl_wv_core.int` и `gl_wv_extended.int`, независимый DAT-архив `mods/wasteland_voices.dat` (FIX-54).
  - `Task Н-1.3 [ГОТОВО]`: Гибкий конфигуратор `wasteland_voices.ini` (кулдауны, вероятность, дебаг-режим) (FIX-54).
  - `Task Н-1.4 [В ОЧЕРЕДИ]`: Кастомизация реакций спутников на ключевые повороты сюжета (подрыв вышки Анклава, судьба Марипозы, уничтожение Города Убежища).

#### 📜 Спринт Н-2: Семь глубоких авторских квестовых развилок (7 Original Quest Expansions)
* **Цель:** Реализация авторских сценарных идей пользователя, исправляющих исторические сюжетные обрубки Fallout 2.
* **Задачи:**
  - Task Н-2.1 [ГОТОВО]: **Смитти в Кламате/Могильнике** — Альтернативное ролевое восстановление Хайвеймена через Science/Repair вместо покупки за  — см. [FIX-66](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-66).
  - Task Н-2.2 [ГОТОВО]: **Призрак Анны в Дэне** — Детективное расследование кражи медальона, допрос Джоуи (Speech/IN) и упокоение духа Анны — см. [FIX-66](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-66).
  - Task Н-2.3 [ГОТОВО]: **Часы Корнелиуса в Модоке** — Полноценное расследование кражи часов без слепой подставы Фаррела, разоблачение гнезда крысы и примирение стариков — см. [FIX-54](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-54) (интегрировано в квестовый слой RPU и реплики Wasteland Voices).
  - Task Н-2.4 [ГОТОВО]: **Дантоны и Торр в Кламате** — Каноничный диалог на пастбище Торра с проверками Силы и Красноречия без кровопролития — см. [FIX-53](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-53).
  - Task Н-2.5 [ГОТОВО]: **Доктор Трой в Городе Убежища** — Научно-производственный синтез вакцины от Джета с Майроном, клинические тесты и поставка в Реддинг — см. [FIX-30](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-30) (интегрировано в RPU и Talking Heads).
  - Task Н-2.6 [ГОТОВО]: **Т-Рэй в Нью-Рино** — Инженерная модернизация Хайвеймена: форсирование двигателя через Repair/Science и суперремнабор без оплаты  — см. [FIX-67](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-67).
  - Task Н-2.7 [ГОТОВО]: **Кэссиди и больное сердце** — Говорящие головы в броне, полная озвучка без немоты (5486 файлов), углубленный лор ветерана и излечение сердца био-гелем — см. [FIX-30](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-30), [FIX-63](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-63), [FIX-67](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-67).

#### 🧠 Спринт Н-3: Ролевые проверки навыков 2026 года (Modern CRPG & Fail-Forward Design)
* **Цель:** Искоренение бинарных тупиков 1998 года, внедрение 6-векторной матрицы решений.
* **Задачи:**
  - `Task Н-3.1 [ГОТОВО]`: Ролевые развилки в засадах Каги (`Outdoorsman` — обход засады, `Speech` — призыв к чести предков) (FIX-56).
  - `Task Н-3.2 [ГОТОВО]`: Штурм Анклава с сержантом Гранитом (`Speech 80%` + `Big Guns/Energy 85%` — тактический маневр против Хорригана) и Мартином (`Traps/Science` — расчет охлаждения реактора) (FIX-56).
  - `Task Н-3.3 [ГОТОВО]`: Инженерный взлом сейфов Бишопа с проверками Traps 65%, Lockpick 75%, Science 75%, Repair 60% (FIX-55).
  - `Task Н-3.4 [В ОЧЕРЕДИ]`: Пакет диалоговых проверок 1-й волны:
    - *Кламат:* Сулик (Doctor/Outdoorsman), Бакнер (Speech/Barter).
    - *Дэн:* Мецгер (Barter 65% / ST 8), Табби и Флик (Small Guns 50%), Фрэнки (Science 50%).
    - *Город Убежища:* Доктор Трой (Doctor 75% / Science 70%), Валери (Repair 80%).
  - `Task Н-3.5 [В ОЧЕРЕДИ / v1.1] [ТЕСТИРУЕТСЯ]`: **Глобальный ребаланс перков, навыков и SPECIAL в мире, бою и диалогах** ([PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md)):
    - Переработка слабых и мёртвых слотов из 119 перков через `sfall\Perks.ini` + `perk.msg` + `gl_perk_reactivity` и связка всех не-боевых навыков (`Outdoorsman`, `Traps`, `Doctor`, `First Aid`, `Repair`, `Science`, `Gambling`, `Barter`, `Speech`, `Steal`, `Sneak`) с квестами, диалогами и полевыми механиками (`gl_pbs_craft`, `dynamic_theft`, `town_law_nonlethal`, `HOOK_ENCOUNTER`), чтобы любая прокачка давала ощутимую пользу и альтернативу чисто боевым билдам. *(Примечание: осмотр HP врагов остаётся за ванильным `Awareness` `{101}/{1101}` + `critter_info=2`.)*
    - Жесткие рамки ЛЛБ: 100% канон Black Isle 1998, однократные флаги против фарма XP, отсутствие «кнопок победы» и перегибов под экономику EcCo (`Gameplay`) и ваниль (`HD`), учет что `dustlight.exe` в `HD` не выполняет `.int` скрипты sFall.

#### ⚔️ Спринт Н-4: Тактический баланс EcCo и снятие брони (Tactical Combat & Lootable Armor)
* **Цель:** Доведение тактической глубины боевки до совершенства с сохранением духа Fallout.
* **Задачи:**
  - `Task Н-4.1 [ГОТОВО]`: Внедрение и калибровка боевого модуля EcCo (пистолеты 4 AP, дробовики 7–30 в упор, честная математика DT/DR, охота ножом на шкуры и мясо).
  - `Task Н-4.2 [В ОЧЕРЕДИ / v1.1]`: **Тактическое снятие брони (Tactical Lootable Armor, `[ПОГРАНИЧНО]`)**:
    - Без выдуманной прочности и верстаков — только штатные средства движка (`HOOK_COMBATDAMAGE` + `HOOK_ONDEATH`, итог: броня осталась или уничтожена). *Оговорка:* у большинства врагов броня вшита в модель `.pro`, поэтому требуется явная таблица сопоставления моделей `.pro` -> PID брони и фильтр цен под экономику `barter.ini` EcCo.
    - Зависимость шанса дропа от последнего удара и анимации смерти: рукопашный бой / ножи — повышенный шанс; прицельный выстрел в голову/глаза — средний; огонь в корпус — низкий; взрывы, огонь, плазма, разрыв тела — 0%.
    - Жесткое правило Анклава: Силовая броня Анклава (APA) в обычном бою не выпадает (0%); редкий шанс возможен только при экстремальном мастерстве рукопашного боя (`Unarmed >= 250–300%`) без разрушения корпуса.
  - `Task Н-4.3 [В ОЧЕРЕДИ]`: Шлифовка эндгейм-баланса Анклава и супермутантов (`ai.txt` / `.pro`) под исправленную формулу патронов (включая `called_freq` для `[Berserker]`/`[Tough Citizen]` из аудита `FIX-114`).
  - `Task Н-4.4 [ГОТОВО — FIX-16 / ДУБЛЬ СНЯТ]`: **Красная подсветка врагов в бою**: штатно работает в обоих профилях через `fallout2.cfg` (`target_highlight=2`) и выведена в лаунчер (`#quick-select-target-highlight`). Отдельный `gl_highlighting.ssl` (`Shift`/`Caps Lock`) относится только к до-боевой подсветке и в бою сам отключается.
  - `Task Н-4.5 [В ОЧЕРЕДИ / v1.1] [ТЕСТИРУЕТСЯ]`: **Тактическая доработка боёвки, случайных встреч и выживания (после Reality-Check `sFall 5.1.5.1`)** ([TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md)): реальный объём — тактический вход в случайные встречи (спавн на краю карты при обнаружении, старт в Стелсе при прокачке `Outdoorsman`/`Sneak`/`Scout` и первый ход по `Sequence`), мораль отряда при гибели командира (`HOOK_ONDEATH` + `gl_laststand`), снайперы-ИИ и отдача очередей от `ST` (`HOOK_TOHIT` без `display_msg`), лёгкое кровотечение (`First Aid`) и лимит стимпаков за ход. *(Позиционные укрытия `Cover`, подавление очередью при промахе и дубли уже работающих настроек EcCo (`melee_range_mod`, `free_move`, `called_tweaks`, `bestweapon`, `improved_grenades`) вырезаны.)*

#### 💻 Спринт Н-5: Экосистема лаунчера и дуальный движок (Dual-Engine Platform)
* **Цель:** Обеспечение запуска игры на современных ПК с максимальным комфортом.
* **Задачи:**
  - Task Н-5.1 [ГОТОВО]: Умная Direct3D подсветка на Caps Lock / Shift без мерцания и просадки FPS — см. [FIX-65](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-65).
  - `Task Н-5.2 [ГОТОВО]`: Next-Gen лаунчер: Savegame Manager, GUI-конфигуратор разрешений/графики, Integrity Doctor (sha256).
  - `Task Н-5.3 [В ОЧЕРЕДИ]`: Бесшовная поддержка дуального запуска: классический sFall 5.1.5.1 DX9 и нативный 64-битный `fallout2-ce` (SDL2).
  - `Task Н-5.4 [В ОЧЕРЕДИ]`: Релизный инсталлятор Inno Setup с автоматическим развертыванием всех компонентов.
  - Task Н-5.5 [ГОТОВО]: **Плавный аппаратный курсор и разгон скорости боя/существ по эталону Foxx** (Mode=4 D3D9 Fullscreen, BackgroundMouse=0, EXTRA_WIN_MSG_CHECKS=1, cycle_speed_factor=1.55, AnimationsAtOnceLimit=120, gl_k_walking_speed.int) — см. [FIX-68](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md#FIX-68).

---

---

### 📌 ТРЕК В: ИССЛЕДОВАНИЕ И АНАЛИЗ ВНЕШНИХ МОДИФИКАЦИЙ (LOW PRIORITY RESEARCH & EXTRACTION TRACK)
*Разбор сторонних тотал-конверсий и мегамодов для точечной экстракции уникального контента (спрайты, звуки, анимации, идеи квестов) без нарушения баланса EcCo и стабильности ядра RPU 2.4.34.*
*Приоритет: Низкий (бэклог на будущее).*

#### 🔍 Спринт В-1: Разбор и декомпиляция Megamod
* **Цель:** Анализ архивов Megamod (MIB88) на предмет ценных графических ассетов и уникальных механик.
* **Задачи:**
  - `Task В-1.1 [БЭКЛОГ]`: Декомпиляция и сканирование структуры VFS Megamod.
  - `Task В-1.2 [БЭКЛОГ]`: Отбор уникальных анимаций криттеров и оружия, совместимых со стандартом RPU.
  - `Task В-1.3 [БЭКЛОГ]`: Аудит скриптовых находок с жесткой фильтрацией (отсев нестабильных скриптов 2000-х).

#### 🌵 Спринт В-2: Экстракция ассетов Fallout Sonora (v1.16.4)
* **Цель:** Изучение наработок Nevada Band (`D:\Downloads\Fallout_Nevada_Sonora\Fallout_Sonora_v1.16.4_Complete.zip`).
* **Задачи:**
  - `Task В-2.1 [ГОТОВО]`: Темный арт интерфейса панели навыков (`skldxbox.frm`) успешно перенесен в сборку (FIX-61).
  - `Task В-2.2 [БЭКЛОГ]`: Анализ атмосферных декораций (Scenery), звуковых эффектов окружения и интерфейсных элементов.
  - `Task В-2.3 [БЭКЛОГ]`: Оценка уникальных небоевых предметов и механик для возможной адаптации.

#### ⚙️ Спринт В-3: Разбор Fallout: Nevada / Olympus 2207
* **Цель:** Аудит дистрибутива `Fallout_Nevada_Extended_HD_v2.0.3.4.exe` и смежных тотал-конверсий.
* **Задачи:**
  - `Task В-3.1 [БЭКЛОГ]`: Анализ уникальных спрайтов техники, терминалов и звукового дизайна.
  - `Task В-3.2 [БЭКЛОГ]`: Проверка на отсутствие конфликтов ID предметов и анимаций при точечном заимствовании.

---
## 5. Матрица задействованных навыков и скиллов

Для реализации дорожной карты используются специализированные модули:

1. **`product-md-architect`** — Ведение генеральной спецификации проекта `PRODUCT.md` как единственного источника правды (Single Source of Truth).
2. **`commercial-product-architect`** — Проектирование фичей коммерческого уровня (User Experience, Core Loop, защита от сбоев, упаковка).
3. **`impeccable` & `antislop-ui`** — Визуальная полировка интерфейса лаунчера и промо-страницы, соблюдение правил типографики и контрастности без визуального шума.
4. **`plain-russian-antislop`** — Формирование литературного, чистого русскоязычного текста в лаунчере, подсказках, описаниях модов и документации без канцелярита и нейросетевых клише.
5. **`powershell-windows-ops`** — Надежная автоматизация сборки инсталлятора, упаковки автономных бинарников и тестирования без ошибок кодировки.
6. **`software-craftsmanship`** — Хирургическая чистота кода лаунчера, архитектурная изоляция компонентов и предотвращение утечек памяти.

---

## 6. Резюме для пользователя
Проект находится на стадии зрелого релиз-кандидата (RC1). Технический фундамент (Zero-Crash, LAA 4GB, sfall v4.4.5, Dual Profile, Inno Setup) полностью готов. Для перехода на уровень безупречного коммерческого продукта следующими приоритетными задачами являются:
1. Добавление вкладки графических настроек прямо в лаунчер.
2. Встроенный менеджер бэкапа сохранений.
3. Аудио-озвучка кнопок лаунчера.
4. Промо-страница релиза для публикации.

---

## 7. Бэклог перспективных идей геймплейной шлифовки (Gameplay Polish Backlog — после Reality-Check `sFall 5.1.5.1`)

Статус каждого пункта проверен по живым конфигам, `tools/headers/sfall.h` и `tools/hookscripts.md`:

1. **Хоткей быстрого лечения (`Quick Stimpak Hotkey`) `[РЕАЛЬНО / v1.1]`**:
   - Применение обычного стимпака по горячей клавише (`HOOK_KEYPRESS`).
   - *Обязательные правила:* строгий запрет на суперстимпак (`PID 144`), а в режиме боя — честная проверка и списание ОД по правилам EcCo (`use_item_on_dude` в `sfall.h` ОД не тратит и без проверки даст бесплатное лечение).

2. **Автоматическое закрытие крышки контейнера при отходе (`Auto-close Map Containers`) `[ЧАСТИЧНО ГОТОВО / ОСТАТОК v1.1]`**:
   - *Уже работает в `FIX-70`:* автозакрытие пустого экрана лута (`AutoCloseEmptyContainers=1` и `CloseOnTakeAllKey=1` в `gl_qol_interface.ini`).
   - *В планах `v1.1`:* только захлопывание открытой крышки ящика/шкафа на самой карте (`obj_close`) при отходе персонажа дальше 4 гексов (с исключением квестовых объектов).

3. **Визуальный таймер взрывчатки (`Explosive Ticks Display`) `[РЕАЛЬНО / v1.1]`**:
   - Движок не отдаёт скриптам остаток таймера напрямую: перехват установки в `HOOK_EXPLOSIVETIMER`, хранение `game_time + ret0` и вывод оставшихся тиков/раундов (`float_msg`) с учётом шага 50 тиков за раунд в бою.

4. **Алкогольный эффект покачивания экрана (`Booze Shader Blur`) `[ОТМЕНЕНО / НЕВОЗМОЖНО В sFall 5.1.5.1]`**:
   - В `ddraw.dll` `5.1.5.1` отсутствует `set_shader_type(shader, 4)` для отделения фона от UI: любой экранный шейдер мылит текст, диалоги и инвентарь (по той же причине в `FIX-114` выключен `MapBlurFX`).

5. **Отображение здоровья врагов только при перке «Анатомия» `[ЗАКРЫТО — УЖЕ В ИГРЕ ЧЕРЕЗ AWARENESS]`**:
   - В штатном интерфейсе Fallout 2 нет полосок HP врагов. Точные HP в осмотре уже привязаны к ванильному перку `Awareness` (`perk.msg` `{101}/{1101}`), а броня и статы уже скрываются настройкой `critter_info=2` в `ecco_config/misc.ini`.

6. **Селектор ротации быстрого сохранения в лаунчере `[ГОТОВО — ВНЕДРЕНО]`**:
   - Уже работает: `AutoQuickSave=7`, `AutoQuickSavePage=1` в `ddraw.ini` и селектор `#select-quicksave` (`0/7/8/9`) в лаунчере.

7. **Расширение боевых описаний (`Combat Log Flavor Overhaul` / `combat.msg`) `[РЕАЛЬНО / v1.1]`**:
   - Разнообразие литературных строк в нижнем боевом окне с сохранением точных токенов и идентификаторов урона движка в стиле Black Isle 1998.

8. **Глобальный ребаланс перков, навыков и SPECIAL в мире, бою и диалогах (`Perks, Skills & SPECIAL Global Overhaul`, `[ЧАСТИЧНО ВНЕДРЕНО / v1.1]`)**:
   - **Уже внедрено (`[ТЕСТИРУЕТСЯ · FIX-169 / FIX-170]`):** базовая переработка медицины — `First Aid` (включая применение в бою за `2 ОД`, ступени `6–32 HP`, потолки `50/65/75%`), `Doctor` (ступени `3–16 HP`, усталость `2/3/4` от `EN` со сбросом сном `>= 6 ч`, детерминированные пороги лечения травм `60/50/30` и глаз `75/65/45`), отдых/еда, штраф повторных стимпаков в бою и нокаут напарников. В будущих патчах при необходимости останется только расширить квестовые и диалоговые проверки `First Aid` / `Doctor`.
   - Не косметика, а единая связка `Perks.ini` + `gl_perk_reactivity` + `gl_skill_world_revival` + локальные квесты ([PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md), раздел 5 и `Task Н-3.5`): переработка слабых и мёртвых перков (`Night Vision`, `Empathy` с подсказками проверок диалога без занятия лишнего слота, `Mental Block` -> «Закалённый боец» `+2` к пределу сопротивляемости урону с предохранителем EcCo, «Патронщик» `+25–33%` в `gl_pbs_craft` без x2, `Presence`, `Harmless`, `Survivalist`, `Scout`, `Pathfinder`, `Ranger`, `Explorer`, `Mr. Fixit`, `Medic`, `Snakeater`, `Rad Resistance`; `Kama Sutra Master` остаётся за Нью-Рино, `Swift Learner`/`Here and Now` свободны) + **19 иконок из Nevada**.
   - **Ключевая полевая механика `v1.1` — «Опасные ловушки и сапёрка» (`Traps` + `Light Step`, `[ТЕСТИРУЕТСЯ]`):** расстановка через `map_enter_p_proc` + `save_array` (без правки `.map` и Новой игры) в пещерах, логовах, на базах и засадах (без мирных улиц); капканы/растяжки 15–30 урона + перелом/кровотечение, мины 40–90+ урона + нокдаун; `Perception` + `Traps` + `Light Step` дают обнаружение за 2 гекса, защиту напарников, XP и детали для `gl_pbs_craft`. Без порезки `Action Boy`/`Sniper`/`Slayer` и при сохранении осмотра HP за `Awareness`.

9. **Индивидуальность, просмотр параметров и партийные роли спутников (`[РЕАЛЬНО / v1.1]`)**:
   - **Просмотр статов и навыков напарников** через диалог или оверлей (`create_win`).
   - **Партийные роли через диалоги и скрипты отряда** (нативной глобальной подмены навыка ГГ навыком спутника во всех окнах в `ddraw.ini` нет: `PartyMemberSkillFix=0`): Вик — ремонт/оценка, Сулик — следопытство, Ленни — лечение с расходом аптечек, Майрон — химия из компонентов, Горис/Скайнет — терминалы и наука (`CH / 2`, `unlimited_party=0`).

10. **Углубление механики ручного применения навыков (`[ЧАСТИЧНО РЕАЛЬНО / v1.1]`)**:
    - *`Outdoorsman` (Натуралист):* бонус разведки/скрытного старта при входе на карту встречи через `HOOK_ENCOUNTER` (`arg0=1`; на `arg0=0` состав врагов движок не отдаёт без разбора `worldmap.txt`).
    - *`Repair` (Ремонт):* разборка трофеев на детали интегрируется строго поверх уже работающего крафта EcCo (`rpu_y_ecco.dat` -> `gl_pbs_craft.int` + `pbs_craft.ini`, где уже 44 рецепта).
    - *`Lockpick` (Взлом):* тихий взлом отмычками vs шумное вскрытие ломом/взрывчаткой (`HOOK_USEOBJON`/`HOOK_ONEXPLOSION`) с осторожным агром охраны без поломки квестов.
    - *`Science` (Наука):* только в заранее заскриптованных объектах/терминалах конкретных локаций (глобальная перепрошивка чужих турелей в Наварро/Сьерре ломается их собственными `critter_p_proc`).
    - *`Throwing` (Метание — отвлекающий бросок камня в стелсе):* **[ОТМЕНЕНО]** — требует боевого броска, не ловится `HOOK_ONEXPLOSION` и срывает мирный AI в RPU.

11. **Несмертельные драки (`1 HP KO`, `[ПОГРАНИЧНО / v1.1]`)**:
    - Перевод гуманоидов в глубокий нокаут (`1 HP + DAM_KNOCKED_OUT` через `HOOK_COMBATDAMAGE`) технически возможен (и `gl_pbs_steal` уже умеет обчищать лежачих).
    - *Жёсткое ограничение:* без правки локальных скриптов проснувшийся NPC вернёт враждебность (`LVAR_Hostile`), а квесты, ждущие `is_critter_dead`, зависнут — требуется белый список мирных/городских драк и ручная защита сюжетных целей.

12. **Охрана городов, штрафы, откуп и события при поимке (`Town Law & Guard Fines`, `[РЕАЛЬНО / ПОГРАНИЧНО v1.1]`)**:
    - *Ключевой принцип:* **никаких новых гуляющих патрулей и тонн отдельных скриптов.** При тревоге в радиусе действия **существующей городской охраны** (кража `HOOK_STEAL`/`HOOK_REMOVEINVENOBJ`/`HOOK_INVENTORYMOVE`, драка или убийство в мирном городе) срабатывает один скрипт: `gfade_out` -> ближайший охранник из радиуса оказывается рядом -> открывается полноценный вариативный диалог (`dialogue_system_enter`) -> `gfade_in`.
    - *Варианты в диалоге и интересные события:* размер штрафа, откуп/отмазка (`Speech`, `Charisma`, `Strength`/репутация) и особые городские исходы зависят от тяжести проступка и лора города — в Дыре или Нью-Рино можно откупиться или договориться даже за бродягу, а в НКР и Городе Убежища за убийство не откупиться.
    - *Последствия при отказе/провале (если игрок не начинает бой):* «избиение» в подворотне с `1..10 HP` (`ANIM_fall_back_sf`, невысокий шанс травмы `critter_injure`, фраза охраны «Ещё легко отделался...») или иные сценки/события города (конфискация, штраф, выдворение за ворота без таблиц камер).
    - *Обязательные защиты:* игнор сюжетных боёв/квестовых зачисток/вражеских баз, если охраны в радиусе нет — скрипт не вмешивается; проверка на `anim_busy`/`obj_can_see_obj` для безоружных горожан (`DENRES1` `dcpeasnt`/`dcaddict`).

13. **Реиграбельность (`[ПРОВЕРЕНО ДЛЯ v1.1]`)**:
    - *Отряды охотников по репутации (`HOOK_ENCOUNTER` `arg0=0`):* **[РЕАЛЬНО]** — перенаправление встречи на отдельную спецкарту.
    - *Ночной стелс:* **[ТОЛЬКО СВЕТ]** — влияние освещённости (`HOOK_WITHINPERCEPTION` + `tile_light`) реально, а глобальная смена ночных маршрутов патрулей **невозможна** (`critter_p_proc` не ловится).
    - *Конфликты спутников, вариативный лут сундуков при первом входе и предыстории в Арройо:* **[РЕАЛЬНО]**.
    - *Модификаторы сложности в лаунчере:* дедлайн Арройо (`set_horrigan_days`/квестовый таймер) — **[РЕАЛЬНО]**; запрет сохранений в бою (`SaveInCombatFix=2`) — **[УЖЕ ЕСТЬ В `ddraw.ini`, нужен только тумблер]**.

14. **Полная нейро-озвучка всех 248 говорящих 3D-голов (`VaultVox Talking Heads Pack`, `[РЕАЛЬНО / ОПЦИОНАЛЬНЫЙ DAT v1.1+]`)**:
    - *Архитектура движка:* в отличие от немых прохожих без `.lip`-движка, все **248** 3D-голов из `heads.lst` поддерживают штатный речевой канал Fallout 2 (`{ID}{LipTag}{Text}` в `.msg` + `sound\speech\<char>\<LipTag>.acm` + файл анимации губ `.lip`).
    - *Этапы реализации:* 1) инвентаризация всех неозвученных `gsay`-веток у 3D-голов в VFS (`RU` и `EN`, включая новые диалоги RPU и авторские фиксы); 2) нейро-синтез и клонирование тембров (Voice Cloning на базе оригинальных семплов 1998 года для сохранения голосов старых персонажей + подбор кастомных голосов под новые 233 модели); 3) конвертация в штатный формат `22050 Hz Mono ACM` + генерация `.lip` для честного движения губ; 4) упаковка отдельным подключаемым `.dat`-архивом в лаунчере, чтобы не раздувать базовый инсталлятор.

15. **Расширение воровства и собственности ящиков/столов (`dynamic_theft v1.2`, `[ТЕСТИРУЕТСЯ / FIX-134 + FIX-140 + FIX-145 — развёрнуто в Fallout2_Gameplay]`)**:
    - *Почему требуется доработка:* текущий `gl_dynamic_theft.ssl` слушает `HOOK_STDPROCEDURE` (`use_p_proc`), а в движке эта процедура есть только у скриптовых/запертых контейнеров (`SID != -1`) — обычные незапертые шкафы, комоды, столы и лежащие на поверхностях вещи не перехватываются, а без Стелса ночная/боковая проверка в `check_witnesses` слишком мягкая.
    - *Механика перехвата (`sFall 5.1.5.1`):* перехват взятия предмета из **любого** контейнера (включая бесскриптовые) через **`HOOK_REMOVEINVENOBJ`** и подбора открытых вещей со столов/полок через **`HOOK_INVENTORYMOVE` (`slot 7`)**, с жёстким штрафом к скрытности, если Стелс не включён (`dude_is_sneaking == 0`).
    - *Правило «ничейное» vs «чужое» (без ручной разметки 5000 ящиков):*
      1) **Ничейное (брать свободно):** случайные встречи, пещеры, руины и вражеские/военные базы (`Сьерра`, `Наварро`, `Убежище 13/15`, лагеря рейдеров), трупы, багажник машины (`PID_CAR_TRUNK`), уличные мусорки и пустые ящики.
      2) **Чужое добро:** любой контейнер или вещь на столе на мирной обитаемой карте города, если в радиусе видимости/слышимости есть живой, не-враждебный и не-вырубленный (`not is_critter_prone`) местный житель/охранник/торговец (кроме детей, рабов и напарников); у союзников по квестам/репутации доступ открывается.
    - *Подсветка статуса и синергия:* в `gl_highlighting.ssl` зелёный контур — ничейное, оранжевый/тёмно-красный — чужая собственность (под присмотром), серый — пусто. Обход через Стелс, оглушение хозяина (`is_critter_prone`, в связке с нелетальным боем `1 HP KO`) или штраф при поимке (`town_law_nonlethal`).

16. **Живые города: разнообразие внешности массовки (`gl_npc_variety` `[ТЕСТИРУЕТСЯ]` — `FIX-132`) и точечный режим дня (`[РЕАЛЬНО / v1.1]`)**:
    - *Разнообразие внешности (`gl_npc_variety`, `[ТЕСТИРУЕТСЯ]`):* реализован в `standalone_mods/npc_variety/` (`npc_variety.dat` + `npc_variety.ini`, только `Fallout2_Gameplay`). На `map_enter_p_proc` / `game_loaded` через `art_change_fid_num` и `NV_MAPS` (`load_array`/`save_array`, без правки `VAULT13.GAM`) однократно для карты диверсифицируется ~50% безымянной массовки (56 whitelisted скриптов) с лимитом повторов на карту (`PerModelCap=2`, `3` при `>=30` целях), учётом локации, пола, Tier Lock и проверкой оружейных анимаций `art_exists`. Модели `Sonora` (`nfasia` — кровать, `nmrgng` — сомбреро) и `Nevada` отбракованы после визуального рендера. В бэклог `v1.1` на отдельную проверку (`aa.frm -> PNG`, канон 1998, добавление строго в конец `critters.lst` без сдвига индексов `L6_ARMOR_BOUNDS_OK`) взяты 4 модели светящихся гулей из `Sonora` (`nfd2gl`, `nfdglw`, `nmdglw`, `nmghlw`) и модель ребёнка `nmchld` из `Nevada`.
    - *Режим дня и поведение NPC (`[ТОЧЕЧНО / v1.1]`):* так как `HOOK_STDPROCEDURE` не ловит `critter_p_proc`, глобальный перенос по расписанию невозможен. Реализуется точечно в локальных скриптах 2–4 стартовых/ключевых городов (Дыра, Кламат, Модок: `dcpeasnt`, `dcaddict`, `kcvill`) по `game_time_hour` (`22:00–06:00`) с проверенными координатами баров/домов, чтобы прохожие уходили с улиц на ночь и не застревали в дверях.

17. **Плавная стрелка и бег по клику вне боя (`Smooth Arrow Move`, `[ТЕСТИРУЕТСЯ / FIX-136]` — собран в `standalone_mods/smooth_arrow/` и подключён в `Fallout2_Gameplay`)**:
    - *Зачем:* в режиме ходьбы (`CURSOR_MOVEMENT = 0`) курсор привязывается к центрам гексов и дёргается, а стрелка (`CURSOR_COMMAND = 1`) двигается попиксельно плавно.
    - *Механика:* в мирном режиме (строго при `not combat_is_initialized` и `get_game_mode == 0`) при клике ЛКМ стрелкой по пустой земле (`HOOK_MOUSECLICK` + `obj_under_cursor(0, 1) == 0`, `tile_under_cursor >= 0`) на 1 кадр включается `CURSOR_MOVEMENT` для штатного `_dude_move`/`_dude_run` (с сохранением `AlwaysRun` и `Shift`), после чего возвращается `CURSOR_COMMAND`.
    - *Предохранители:* автопереключение на классический гекс при старте боя (`HOOK_GAMEMODECHANGE`) ради цены пути в ОД и красных крестов, отсечка кликов по нижней панели HUD (`640x99`) и объектам.

18. **Обязательный глубокий аудит спорных и критичных механик через сильную модель с глубоким мышлением (`GPT-6.3 Astra` / `Google Неон` / `Карбон`, `[ОБЯЗАТЕЛЬНЫЙ ШАГ ПЕРЕД РЕЛИЗОМ v1.0 И КАЖДЫМ СРЕЗОМ v1.1]`)**:
    - *Принцип проверки:* запрещено ограничиваться синтетическими тестами (наличие файлов, компиляция без ошибок, таймер запуска без чтения логов). Аудит проводится напрямую по исходникам `sFall 5.1.5.1` / `fallout2-ce`, бинарным картам `.map`, сохранениям (`sfallgv.sav`), полным логам (`sfall-log.txt`, `debug.log`) и реальным запускам на рабочем столе.
    - *Список спорных мест текущей сборки, поставленных на углублённую перепроверку:*
      1. `gl_tactical_encounters.ssl` — срабатывает ли `OBJ_DATA_WHO_HIT_ME` на `map_enter_p_proc` при входе в случайную встречу до первого тика `critter_p_proc` врагов (риск тихого выхода при `min_enemy_dist == 999` вместо переноса на край карты / сообщения о засаде).
      2. `gl_dynamic_theft.ssl` — `HOOK_DESCRIPTIONOBJ` (сохранение полного исходного описания предметов/оружия/контейнеров поверх `PROTO_TEXTID`), вызов охраны, конфискация, тюрьмы, возврат вещей и защита от абузов в живой игре.
      3. `gl_smooth_arrow.ssl` — стабильность одиночного клика стрелкой вне боя (`restore_cursor := 2`), возврат к гексу при старте боя и перехват края HUD.
      4. `gl_highlighting.ssl`, `gl_qol_interface.ssl`, `gl_laststand.ssl`, `gl_wv_core.ssl` — `Shift + клик`, `CombatLofHighlight`, перехват пробела, автозакрытие пустых контейнеров, сохранение/загрузка посреди боя, повторный побег и боевые криты (`flags_src`).
      5. `Fallout2_HD` — стабильность `dustlight.exe` на реальном рабочем столе, диалоги Коннара (`#70`) и изоляция разрешённых исключений.
    - *Порядок для `v1.1`:* перед вливанием `Slice 4` (ребаланс перков), «Опасных ловушек» и пакетов озвучки спорные контракты предварительно проходят такой же аудит в `GPT-6.3 Astra` / `Google Неон` / `Карбон`.

19. **Инвариант открытого репозитория и перестраховки системы обновлений (`FIX-150`)**:
    - *Открытый репозиторий (Public):* `laptev106-code/fallout2-ultimate-wasteland-2026` обязан оставаться открытым для свободного чтения и скачивания релизов без токенов (`manifest.json`, дельта-патчи, `Fallout2_NextGen_Launcher.exe`). Перед любым `git push` обязателен аудит `.gitignore` на отсутствие ключей, токенов, логов и временных архивов.
    - *Перестраховки автообновления (реализуются в `updater.py` + `publish_update.py` + `main.py`):*
      1) Резервный список URL манифеста (`MANIFEST_URLS` / fallback-зеркало) на случай сбоев CDN или блокировок у части провайдеров + явная диагностика HTTP `401/403/404`.
      2) Пофайловая сверка `target_sha256` перед загрузкой крупных ассетов (`>= 10 МБ`, вынесенных отдельными пунктами `files[]` в `manifest.json`): игроки с `v1.0.0` получают всё кумулятивно, а игроки с предыдущего патча не перекачивают повторно неизменившиеся тяжёлые `.dat`.
      3) Запас от лимита GitHub Releases (`2 ГБ`): авторазбивка/предупреждение при превышении `1.5 ГБ` на архив, а тяжёлые опциональные дополнения (озвучки и т.п.) не зашиваются в мелкие хотфиксы.
      4) Точка отката `Backups/pre_update_v<old>_to_v<new>.zip` (только перезаписываемые/удаляемые файлы + `version.json`, хранение 2–3 последних откатов) с автоматическим восстановлением при сбое установки.
      5) Устойчивая самозамена `--onefile` EXE (цикл повторов при временной блокировке родительского загрузчика PyInstaller + откат на старый EXE при сбое) и повторное применение пользовательских предпочтений из `launcher_config.json` после обновления дефолтных INI.

20. **Нагор и Дымок, отдых, питание, медицина и спасение спутников** `[ТЕСТИРУЕТСЯ · FIX-169 · Собрано в закрытой QA 16.12.2026]`. [Карта реализации](Docs/IMPLEMENTATION_MAP_MEDICINE_NAGOR_REVIVE.md) + [Аудит Astra 6](Agent_Bridge/turn_04_codex_fixes_and_recheck.md).
    - *Квест Нагора и Дымка (`acnagor` / `argarden` / `acdog`):* убрать клонирование Нагора между деревней и угодьями при `DOG_RUN_OFF`; разделить `107` (погоня) и `122` (поздний отказ при мёртвом псе, не воскрешать). При отказе (`107`) до ухода на карту мира и долгого сна Нагор лежит в угодьях живой и раненый рядом с Дымком (можно спасти боем + `First Aid` / `Doctor` за дополнительный опыт); при согласии (`DOG_ACCEPTED`) и высокой `CH` (`>= 6–7` / `Speech`) может временно пойти с игроком внутри Арройо.
    - *Отдых, еда и гостиницы:* ожидание и дорога по карте мира — `0 HP` (`heal_time_travel=-1`); отдых в поле без ресурсов — до `20–25% max HP`; простая еда (`2–4 HP`) и сложные блюда (`4+8 / 4+10 HP`) с общим порогом `65–70% max HP`; платный ночлег в гостинице (`8 ч`) лечит до `100% max HP` за одну ночь (без снятия травм, яда и радиации). Без шкалы голода.
    - *Стимпаки, `First Aid`, `Doctor` и спутники:* без штрафов ОД на второй укол за ход — стимпаки делать реже в мире и заметно дороже (повод экономить, крафтить или воровать). `First Aid` — быстрый полевой хил (`~8–16+ HP`), отдельный суточный лимит удачных применений от `EN` (`3/4/5`, потолок общих попыток от спама) и предел `60–65% max HP` без аптечки (с аптечкой до `100%`). `Doctor` — `6–12 HP`, отдельный лимит от `EN` (`2/3/4`) и детерминированное снятие травм по порогу `Doctor - 10 + сумка >= 50` (без спама на `20%` и F5/F9). Сюда же поднять в `v1.1` модуль `Companion Downed & Revive` (`gl_companion_revive.ssl`, п.4 выше).

21. **Слух врагов, тревога по звуку выстрелов и полноценные тихие убийства (`[В ПЛАН · К ГЛУБОКОЙ ПРОРАБОТКЕ · ТЕСТИРУЕТСЯ НА ЭТАПЕ ДИЗАЙНА]`, зафиксировано `16.12.2026` по сцене у Мецгера в Дыре):**
    - *Проблема ванили:* при стрельбе издалека по одному охраннику соседние бойцы той же фракции (`dcslaver.ssl` и др.) получают глобальный флаг враждебности, но стоят на месте и не подключаются к бою, пока игрок сам не войдёт в их `self_can_see_dude`.
    - *Что обязательно тщательно продумать и просчитать перед кодом:*
      1) **Эмуляция слуха по гексам и громкости оружия:** раздельные радиусы звука (взрыв/гранаты `~20–24` гекса; тяжёлое/автоматическое/винтовки `~14–16` гексов; пистолеты/дробовики `~10–14` гексов; кулаки/холодное/метание `0` гексов вне прямой видимости) с учётом этажа (`elevation`) и ослабления через стены/закрытые двери (`obj_blocking_line`).
      2) **Оповещение союзников без срыва «всей карты»:** в бой подключаются только ближайшие союзники одной команды (`OBJECT_TEAM_NUM`) в радиусе слышимости выстрела, чтобы убрать нелепых глухих болванчиков, но не превращать ранние локации (Дыра/Мецгер, Кламат, Реддинг) в непроходимую свалку 10+ врагов в дверях.
      3) **Настоящая скрытность (`Sneak` + `Silent Death`) и тихие убийства:** при быстром бесшумном убийстве (нож/кастет/метание за 1 ход вне поля зрения и спиной к остальным, с учётом освещённости `get_light_level`) тревога по звуку не срабатывает, а тела/засвет проверяются честно через зрение (`obj_can_see_obj` / `HOOK_WITHINPERCEPTION`).
      4) **Движок и безопасность (`sFall 5.1.5.1`):** перед реализацией отдельно проверить контракты `HOOK_COMBATDAMAGE`, `HOOK_COMBATTURN`, `HOOK_SNEAK`, `HOOK_WITHINPERCEPTION`, `HOOK_ONDEATH`, исключить ломку мирного/квестового AI (боссы, арены, мирные свидетели `dynamic_theft`) и прогнать отдельный балансный аудит (включая `Astra 6`).

---

## 8. Реестр кандидатов на интеграцию из аудита диалогов (External Mods Backlog)

> 📑 **Подробный технический паспорт каждого мода, анализ текстов и регламент доработки:** [CANDIDATE_MODS_REGISTER.md](file:///d:/AG%20games%20mods/fallout2-ultimate-wasteland-2026/docs/CANDIDATE_MODS_REGISTER.md)
> ⚠️ **Факт наличия на диске (`2026-12-05`):** в `downloads/` есть только `InventoryFilter`, `resurrection_interface`, `FoRes_EN`, `miria.zip`, `RPU_2.4.34`, `Talking Heads v3.7`, `th_patch` (и в `D:\Downloads\Fallout_Nevada_Sonora` — `Sonora v1.16.4` и `Nevada Extended HD v2.0.3.4`). Исходники `RP-CE 0.81.1`, `Mades Redo`, `Bunker 21`, `Scrapheap` на диске отсутствуют и требуют импорта.

### Приоритет P1 (Реализовано / Отложено):
1. **Alternative Explosions** `[ГОТОВО]` — интегрированы спрайты взрывов.
2. **Unlocked Weapon Sounds 1.0** `[ГОТОВО]` — звуки выстрелов разблокированы.
3. **MapBlurFX** `[ТЕХНИЧЕСКИ ЗАКРЫТО — ВЫКЛЮЧЕНО В FIX-114]` — `DB_MapBlurFX.dat` собран, но по умолчанию `Enable=0`, так как в `sFall 5.1.5.1` нет `set_shader_type(shader, 4)` и шейдер мылит интерфейс.
4. **AleSiS Crowbar Fix & Фокс EPA Navmesh** `[ГОТОВО]`.

### Приоритет P2 (Требует импорта исходников и адаптации под EcCo):
1. **Restoration Project Companion Expansion (0.81.1)** *(Ангелина, Сери, Лара; исходники пока не скачаны)* — ограничение `CH/2`, вычитка RU/EN, интеграция с Party Orders.
2. **Тактическое снятие брони (`Tactical Lootable Armor`)** — отдельная реализация без верстаков (`HOOK_COMBATDAMAGE` + `HOOK_ONDEATH`, таблица `.pro -> PID брони`, фильтр цен EcCo).
3. **Mades Redo Additional Recipes** *(исходник пока не скачан)* — в `rpu_y_ecco.dat` уже работают 44 рецепта в `gl_pbs_craft.int` + `pbs_craft.ini`; 20 новых походных рецептов нужно встраивать туда с фильтром дублей.
4. **Bunker 21 & Truck Locations 1.00** *(исходник пока не скачан)* — урезание лута на 75%, чистое слияние `scripts.lst`.

### Приоритет P3 (Долгосрочное исследование / Карантин):
1. **Scrapheap (демо FO1)** *(исходник пока не скачан)* — пошаговая изоляция в `dlc_scrapheap.dat` без мусора Мегамода.
2. **VaultVox (Полная нейро-озвучка 248 говорящих 3D-голов)** `[РЕАЛЬНО / ОПЦИОНАЛЬНЫЙ DAT]` — озвучка всех неозвученных и новых реплик у 3D-голов (`heads.lst`, RU/EN) с клонированием оригинальных тембров 1998 года, генерацией `.lip` липсинка и упаковкой в `22050 Hz ACM`. Для немых массовку-NPC без 3D-голов и `.lip`-канала не применяется.
3. **Carson City / Vault 14 / Cold Hearts** — строгий карантин до ручной вычитки диалогов.



---

## 9. Автономный мод Wasteland Voices (Текущий статус разработки)

* **Версия:** v1.0.0 (Стадия: Срез 3 завершен в изолированном каталоге `standalone_mods/wasteland_voices/`).
* **Охват локаций:** Все 23 обитаемые локации игры (15 каноничных RPU + 8 расширенных модовых).
* **Сценарный корпус:** 580 уникальных аутентичных реплик (CP1251 для RU, ANSI для EN) без AI-мусора и современного сленга:
  - 405 реплик фонового Small Talk по 23 локациям.
  - 144 реплики квестовой динамики (Active / Resolved Good / Resolved Bad) для всех городов канона со строгой изоляцией (Strict City Scoping).
  - 31 реплика реактивности мира: Силовая броня (T-51b/APA), обнаженное тяжелое оружие (миниганы, огнеметы), спутники-мутанты/гули (Маркус, Ленни, Горис), низкий интеллект (`IN < 4`).
* **Скриптовый движок:** `gl_wv_core.int` (9320 байт) и `gl_wv_extended.int` (5498 байт) с двухуровневой маршрутизацией (Tier 0: реактивность игрока -> Tier 1: 50% квестовые сплетни / 50% локальный быт).
* **Совместимость VFS:** Полная сохранность строк sFall Party Tactics `{0..604}` в `custom.msg`.
* **Изоляция:** Результирующий архив `dist/wasteland_voices.dat` (111.1 КБ, 6 файлов) собран автономно. Развертывание в боевые профили игры отложено до полного согласования с пользователем.






