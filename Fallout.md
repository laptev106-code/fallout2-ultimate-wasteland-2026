# PRODUCT BLUEPRINT & MASTER ROADMAP
# Fallout 2: Ultimate Wasteland Edition (2026)

> 🧭 **ГЕНЕРАЛЬНАЯ КАРТА ПРОЕКТА И ФИЛОСОФИЯ СБОРКИ:** [PROJECT_MAP.md](PROJECT_MAP.md)  
> ⚡ **АРХИТЕКТУРНЫЙ СТАНДАРТ И ДИЗАЙН-КОДЕКС ЛАУНЧЕРА:** [LAUNCHER_ARCHITECTURE_MAP.md](Docs/LAUNCHER_ARCHITECTURE_MAP.md)  
> ☢️ **ГЕНЕРАЛЬНЫЙ КОДЕКС ЛОРА И КАНОНА 2241 ГОДА:** [FALLOUT_LORE_CANON.md](FALLOUT_LORE_CANON.md)  
> 📋 **РЕЕСТР РУЧНЫХ ПРАВОК И МОД-ФИКСОВ (FIX-01..FIX-170+):** [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md)  
> 📜 **ПОЛНЫЙ ПОДРОБНЫЙ ЧЕНДЖЛОГ (ДОБАВЛЕНО / ИСПРАВЛЕНО):** [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md)  
> 🏛️ **АРХИТЕКТУРНЫЙ АУДИТ И ДЕРЕВО СКИЛЛОВ:** [AUDIT_FALLOUT_MODDING_ARCHITECTURE.md](Docs/AUDIT_FALLOUT_MODDING_ARCHITECTURE.md)  
> 🔬 **МАТРИЦА ЗАИМСТВОВАНИЯ И РАСШИРЕНИЯ КОНТЕНТА ФОКСА:** [FOXX_PORTING_AND_EXPANSION_MATRIX.md](Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md)  
> ⚠️ **ОБЯЗАТЕЛЬНАЯ ДИРЕКТИВА АГЕНТА:** При любой разработке, добавлении модов, правке диалогов, скриптов и сборке инсталлятора агент ОБЯЗАН строго ссылаться и руководствоваться принципами и каталогом из [PROJECT_MAP.md](PROJECT_MAP.md). Никакого наваливания мусора, строгий канон, баланс и закрытый цикл проверки.

> **MASTER INDEX (English, Start Here):** [DOCS_INDEX.md](DOCS_INDEX.md) | **IDEAS LEDGER:** [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) | **PATCH BOARD:** [NEXT_PATCH.md](NEXT_PATCH.md) | **ARCHIVE:** [ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md)

---

## 0. Inter-Agent Communication Bridge (Мост синхронизации всех чатов)

> 📡 **ПРАВИЛО СИНХРОНИЗАЦИИ (Antigravity ↔ ChatGPT / Codex / Dots):** Перед началом работы **каждый** агент (Antigravity, ChatGPT/Dots, любой параллельный чат) ОБЯЗАН прочитать этот журнал (только §0, строки 1–65) и свериться с [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md). После любого изменения, фикса, сборки или упаковки агент ОБЯЗАН добавить свежую запись с датой, тегом `[Antigravity]` или `[GPT-Dots]`, списком изменённых путей, статусом проверки и следующим шагом! (Правило также закреплено для ChatGPT/Dots в `AGENTS.md`.)

**Обязательное правило для всех чатов. Сначала изучить оригинал, затем предлагать изменения.**

Перед переносом или доработкой механики проверить её в исходной версии по коду или исполняемым скриптам, активным настройкам и данным. Проследить условия, формулы, исключения, связанные системы и последствия для игрока. Сравнить с фактической реализацией UWE. Отделить подтверждённое поведение от предполагаемого замысла, собственных предложений и непроверенного в игре. Если источник недоступен, прямо назвать пробел. Не выдавать пересказ, описание или догадку за проверку.

Сохранять удачные решения. Для каждой правки указать конкретную причину, минимальный объём адаптации и ожидаемую разницу в игре. Не объявлять оригинал сломанным без доказательств. В существующей записи задачи дать ссылки на источники и короткую проверку результата. Один содержательный разбор, затем реализация по согласованию и целевой игровой тест с разрешения владельца. Повторять анализ при новых данных, изменении входов или расхождении с игрой.

### Журнал обмена статусами (Live Sync Log):
- **2027-01-02 02:40 UTC · [Antigravity (Home PC)] · `COORD-UNIFY-AND-GEMINI-AUDIT-20270102` (устранение рассинхрона обоих ПК, ротация `§0`, перенос скиллов в репо и полный сводный разбор двух документов Gemini) · `[SYNCED · DOCS & SKILLS ONLY]`**
  1. `2027-01-02 02:40 UTC` | `COORD-UNIFY-AND-GEMINI-AUDIT-20270102` | `Antigravity, Home PC, Lead` | `DONE (docs/skills/tests)` | `Владелец (выбор следующего шага: финал 1.1.5 или FIX-221/Волна 1)`
  2. Основа | `main 8aad26c` + этот проход | живая `E:\Games\Fallout2_Ultimate\` не менялась; сверены реальные `rpu_y_ecco.dat` (`EcCo v1.0.0`), `fo2tweaks.ini`, `status_hud_bleeding.ini`, `gl_status_bleeding.ssl`
  3. Изменено или обнаружено | (a) создан полный без потерь каталог [Docs/GEMINI_TWO_DOCS_FULL_AUDIT_RU.md](Docs/GEMINI_TWO_DOCS_FULL_AUDIT_RU.md) по обоим документам (`Agent_Bridge/Gemini_Ideas_Audit_20270102/`), обновлены [DOCS_INDEX.md](DOCS_INDEX.md), [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md) (`DEC-025..029`), [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) (`IDEA-018..024`), [Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md](Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md) (`FIX-221`: доказан баг скрытия плашек `БОМБА`/`КРОВЬ`/`ЯД` в ход игрока из-за отсутствия `PCOMBAT=0x800` в `gl_status_bleeding.ssl:606`); (b) ротированы `57 714` Б старых записей `Fallout.md §0` в [FALLOUT_SYNC_LOG_2026_12_30_TO_31_EARLY.md](Docs/_archive_unused/2026-12/sync_logs/FALLOUT_SYNC_LOG_2026_12_30_TO_31_EARLY.md) (`ARCHIVE_INDEX.md`); (c) переведены последние 3 теста (`test_115_range.py`, `test_audit3d_bytecode_and_msg.py`, `test_audit3d_med_hud.py`) на `tools/_uwe_paths.py`; (d) синхронизирован глобальный `GEMINI.md` (§10, `14 821/24 000` Б) и оба профильных скилла (`fallout2-modder` с `SCALE_2X=0`, `fallout2-balance-lore-director`), их переносимые копии добавлены в `.gemini/skills/` внутри репо; (e) зафиксирован `DEC-025` по оставшемуся на рабочем ПК файлу Codex `Docs/UWE_WASTELAND_LAW_CONCEPT_RU.md` | смежные системы: `check_docs_health.py`, `status_hud_bleeding.dat`, `rpu_y_ecco.dat` (`v1.0.0`) | `DEC-025..029`, `IDEA-018..024`, `FIX-221`
  4. Проверено | `check_docs_health.py --strict` (`0 ERRORS`, `SECTION0_NEAR_LIMIT` снят), `test_check_docs_health.py` (`10/10`), `check_patch_board.py` (`exit 0`), 3 обновлённых переносимых теста (`PASS`) | игровые файлы, `.dat`, лаунчер, релизы и подпись не менялись; игра не запускалась | `RELEASE_HOLD: YES`
  5. Дальше | по выбору владельца: (а) починить `FIX-221` (таймер `БОМБА`) / закрыть финал `1.1.5` на Google Диске и GitHub по `HOME_PC_ANTIGRAVITY_TASK_115_FINAL_RU.md`, (б) допушить с рабочего ПК пропавший `Docs/UWE_WASTELAND_LAW_CONCEPT_RU.md` (`DEC-025`), (в) начать Волну 0/1 (`UWE Balance Lab`, `DeadEye`, пост-1.0.0 `EcCo`, разбор `F2MMR`/`Auto Loot`) | активных захватов нет
- 1. 2027-01-02 01:03 UTC | HOME-WORK-PARITY | Astra, Home PC | VERIFIED LOCAL + WORKSYNC | Work PC
  2. Основа | main 8aad26c, tracked clean, локальные ресурсы и временные сборки вне индекса | Gameplay 1.1.5, GitHub Draft v1.1.5-rc2-work-sync, Patch_UWE_v1.1.5_WorkSync_20261231.zip SHA-256 0e64dcdc59af465d83ae2457f2a9e90028efb1588e4fe55921b1445dc4efa930
  3. Изменено | launcher_nextgen/checksums.json и домашний checksums.json приведены к WorkSync f0bc30494653 для qa_phase4_input.dat 4a27fcda03df. Старый RC2 и встроенный EXE не пересобирались.
  4. Проверено | SHA GitHub совпал с ZIP, 171/171 payload совпали с домом. Все 2004 неиндексированные FRM доступны в npc_variety.dat под art/critters. Сверка файлов, без запуска. Отдельная проверка рабочего ПК после pull ещё нужна.
  5. Дальше | git pull --ff-only на работе, сохранить локальный QHD EXE, сверить [состояние](Docs/SYSTEM_MAP_AND_STATE.md). Перед выпуском перепроверить FIX-219b — pending_orig_ids записывается без увеличения массива, отсутствующий ключ thrown_orig_map может привести к записи ID 0, автозамена привязана к границе хода. Не считать тест подбора доказательством этих сценариев. Блокировки сняты.
- **2026-12-31 13:42 UTC · [Antigravity (Work PC)] · `WORKPC-DRIVE-AND-GH-115-LIVE` (публикация `1.1.5` патча, PDF и инструкций на Google Диске + GitHub Release `v1.1.5` pre-release) · `[UPLOADED · HOME PC FINAL: FULL INSTALLER + ED25519 SIGN]`**
  1. `2026-12-31 13:42 UTC` | `WORKPC-DRIVE-AND-GH-115-LIVE` | `Antigravity, Work PC, 2nd dev` | `UPLOADED (Drive + GH pre-release)` | `Домашний ПК (подпись Ed25519 + пересборка полного установщика 4.9 ГБ)`
  2. Основа | `main f3b89ea` + этот паспорт | Google Диск `bboygenix@gmail.com` (`1gN7yytTzJigFZbeRVnTQLg7kRpRVydLA`) + GitHub `v1.1.5` (`--prerelease`, `Latest=v1.1.3` сохранён до подписи `manifest.json.sig`)
  3. Изменено или обнаружено | на Google Диске обновлены на месте (ссылки сохранены): `3. ПАТЧ 1.1.5 (ВСЕ ВКЛЮЧЕНО...).zip` (`1I6-YzTuD3Mr3ZTlyjuDsP9CyDotkRZIh`, `114 120 166` Б, SHA `aff30d281836`, с QHD EXE `e87cd0a6c049`, `checksums.json f62356339e6b`, `CHANGELOG_2026.txt` и PDF), `Fallout2_UWE_vs_RPU_Guide_RU.pdf` (`1cesteBxndC9f0PWROWlfm8wV-aOquVBb`, `9` стр., `39f8b48a29e4`), `1. ПРОЧТИ ПЕРЕД УСТАНОВКОЙ.txt` (`1YqMIVlGy-VlhRHLJB5x-dQodwiAaMUgW`) и `6. Проверка файлов (SHA256).txt` (`1xV7jF7hgUZ_tAziDGzL4gm66kuHDz0bs`); скачивание базы `4.6 ГБ` остановлено из-за канала `0.82 МБ/с` на рабочем ПК и перенесено на домашний ПК | смежные системы: GitHub Releases `v1.1.5`, `updater.py` (`Latest` не тронут) | `DEC-019`, `DEC-022`, `DEC-024`
  4. Проверено | все `gdrive mutate update/rename` `exit 0`; `Patch_UWE_v1.1.5_Manual.zip` (`186` записей, `0` запрещённых файлов); `check_docs_health.py --strict` (`0 ERRORS`) | пересборка полного установщика `Setup_Fallout2_Ultimate_2026-1.bin` (`4.9 ГБ`) и подпись `manifest.json` приватным ключом `D:\Fallout2_Release_Keys\release_signer_ed25519.pem` перенесены на домашний ПК | `RELEASE_HOLD: YES` для `Latest` до подписи
  5. Дальше | на домашнем ПК: (1) `git pull --ff-only`; (2) собрать полный установщик `1.1.5` с `E:\Games\Fallout2_Ultimate\` (`Gameplay` + `HD`) и загрузить в папку `2. СКАЧАТЬ ИГРУ` на Google Диске; (3) подписать `manifest.json` ключом `D:\Fallout2_Release_Keys\release_signer_ed25519.pem`, доложить `manifest.json` + `manifest.json.sig` в релиз `v1.1.5` и перевести `v1.1.5` в `Latest` | активных захватов нет
- 1. 2026-12-31 13:37 UTC | Q-OWNER-1-CONCEPT | Codex, рабочий ПК | CONCEPT | Владелец
  2. Основа | main 641ba61, чисто до правок | Gameplay 1.1.5, без изменений пакетов
  3. [Доступная карта «Закон Пустоши»](Docs/UWE_LAW_AND_PRISON_DESIGN_RU.md) | исходная ссылка UWE_WASTELAND_LAW_CONCEPT_RU.md и DEC-025 не найдены в main, сверить на Work PC | кража, полиция, тюрьма, потасовки, ИИ
  4. Сверено с [исследованием](Docs/UWE_LAW_AND_PRISON_DESIGN_RU.md) | расчёты кандидата не приняты, игра не запускалась
  5. Далее | согласовать границы пилота по §12, отдельно проверить выход из камеры | захватов нет, RELEASE_HOLD сохранён

- **2026-12-31 12:50 UTC · [Antigravity (Work PC)] · `WORKPC-RELEASE-PREP-COMPLETE` (инструментарий, чистый QHD EXE, PDF 9 стр., комплект текстов выпуска, шаблоны `DEC-022` и локальный модпак `Gameplay`) · `[SYNCED · READY FOR HOME PC FINAL SIGN & PUBLISH · RELEASE_HOLD: YES]`**
  1. `2026-12-31 12:50 UTC` | `WORKPC-RELEASE-PREP-COMPLETE` | `Antigravity, Work PC, 2nd dev` | `READY FOR HOME PC FINAL` | `Домашний ПК (подпись Ed25519 + Fallout2_HD + публикация)`
  2. Основа | `main 7a811df` + коммит подготовки выпуска | рабочий ПК: изолированный `uv`-venv (`PyInstaller 6.22.3`, `pywebview 6.2.1`, `Pillow 13.0.0`, `cryptography 51.0.1`) + `Inno Setup 6.7.3` (`ISCC.exe`); локальные артефакты вне Git в `C:\AG Projekt\Fallout2_Dist_WorkPC\v1.1.5_prep\`
  3. Изменено или обнаружено | в репо добавлены: канонический `launcher_nextgen/Fallout2_NextGen_Launcher.spec` (разблокирован в `.gitignore`), пересобранный PDF [Docs/Fallout2_UWE_vs_RPU_Guide_RU.pdf](Docs/Fallout2_UWE_vs_RPU_Guide_RU.pdf) (`1 969 248` Б, `9` стр., SHA `39f8b48a29e4`) + HTML, комплект из 7 текстов выпуска `installer/release_kit/` (`00_С_ЧЕГО_НАЧАТЬ_RU.md`, 4 README, `GITHUB_RELEASE_BODY_RU.md`, `PLAYER_ANNOUNCEMENT_RU.md`), обновлён `CHANGELOG_2026.txt` (`FIX-219b` + `LAUNCHER-QHD`), закрыт `DEC-022` (выровнены `mods/gl_qol_interface.ini`, `mods/companion_revive.ini`, удалён дубль `WorldMapSlots=21` в `installer/release_defaults/Fallout2_Gameplay/ddraw.ini`); вне Git собраны и проверены чистый QHD `Fallout2_NextGen_Launcher.exe` (`25 510 830` Б, `e87cd0a6c049`), `UWE_v1.1.5_Gameplay_Modpack_NoLauncher.zip` (`2 861 420 858` Б, `1 415` файлов, `001930c71b54`), `UWE_v1.1.5_Launcher_PDF_ReleaseKit.zip` (`27 161 078` Б, `afc4e2f2a5eb`) | смежные системы: `launcher_nextgen`, `installer/`, `Docs/DECISIONS_AND_QUESTIONS.md`, `NEXT_PATCH.md`, `Agent_Bridge/HOME_PC_START_MESSAGE_20261231_RU.md` | `DEC-019`, `DEC-022` (`ACCEPTED`), `DEC-024`
  4. Проверено | `CArchiveReader` по новому EXE (`ini=8, cfg=2, ord=2, webp=58, toc=198`, подтверждены `fitQhdLauncher`/`ИГРА:`/`GAME:`/`--uwe-width`), `test_update_signatures.py` (`21/21 OK`), `test_updater_resume.py` (`8/8 OK`), `test_balance_switch.py` (`PASS`), `test_quick_pickup.py` (`PASS`), `test_check_docs_health.py` (`10/10 OK`), `check_docs_health.py --strict` (`0 ERRORS`, `INI_TEMPLATE_DRIFT` снят), `check_patch_board.py` (`exit 0`), проверка ZIP на 0 запрещённых файлов (`master.dat`/`critter.dat`/`fallout2.exe`/`patch098`/`patch099`/`UWE_Analytics`/`savegame`) | не делалось на рабочем ПК по объективным границам: профиль `Fallout2_HD`, подпись `manifest.json` приватным ключом `D:\Fallout2_Release_Keys\release_signer_ed25519.pem`, публикация на GitHub Releases и Google Диск | `RELEASE_HOLD: YES`, `.exe`/`.zip` в Git не включены
  5. Дальше | на домашнем ПК выполнить `git pull --ff-only`, подтвердить у владельца номер версии (`1.1.5` vs `1.1.6`) и формат полного установщика (§2 п. 6 ТЗ), пересобрать 4 канала с `Fallout2_HD` и `ISCC.exe`, подписать `manifest.json` приватным ключом и опубликовать на GitHub Releases + Google Диск | активных захватов нет
- **2026-12-31 12:38 UTC · [Antigravity (Work PC)] · `PUBLIC-RELEASE-PREP-BLOCKED-WORKPC` (проверка готовности публичного выпуска на рабочем ПК + независимая подготовка для домашнего ПК) · `[BLOCKED ON WORK PC · HANDOFF TO HOME PC · RELEASE_HOLD: YES]`**
  1. `2026-12-31 12:38 UTC` | `PUBLIC-RELEASE-PREP-BLOCKED-WORKPC` | `Antigravity, Work PC, 2nd dev` | `BLOCKED ON WORK PC (среда)` | `Домашний ПК (E: + ISCC + PyInstaller + ключ + gdrive)`
  2. Основа | `main a99b61c` | рабочий ПК: только `Fallout2_Gameplay` `1.1.5 WorkSync`; нет диска `E:`, `Fallout2_HD`, `ISCC.exe`, `PyInstaller`, `cryptography`, ключа `D:\Fallout2_Release_Keys\release_signer_ed25519.pem` и входа `gdrive`
  3. Изменено или обнаружено | скопировано ТЗ Codex в [Agent_Bridge/UWE_PUBLIC_RELEASE_BRIEF_20261231_RU.md](Agent_Bridge/UWE_PUBLIC_RELEASE_BRIEF_20261231_RU.md), обновлён [Docs/UWE_VS_RPU_GUIDE_RU.md](Docs/UWE_VS_RPU_GUIDE_RU.md) (раздел быстрого подбора: радиус `20`, автоэкипировка, `Hotkey=0` без конфликта `G`, часть `DEC-022`), добавлено готовое послание запуска релиза в [Agent_Bridge/HOME_PC_START_MESSAGE_20261231_RU.md](Agent_Bridge/HOME_PC_START_MESSAGE_20261231_RU.md) | смежные системы: PDF-генератор `tools/build_uwe_vs_rpu_pdf.py`, GitHub Releases (`Latest=v1.1.3`, `Pre=v1.1.4-manual`, `Draft=v1.1.5-rc2-work-sync`) | `DEC-019`, `DEC-020`, `DEC-022`, `DEC-024`
  4. Проверено | среда рабочего ПК, `gh release list` (`HTTP 200`), `check_docs_health.py --strict` (`0 ERRORS`), `check_patch_board.py` (`exit 0`) | сборка 4 каналов, пересборка EXE/PDF, подпись, Google Drive и публикация невозможны на рабочем ПК | `RELEASE_HOLD: YES`, публичные релизы не менялись
  5. Дальше | **ИНСТРУКЦИЯ НОВОМУ ЧАТУ НА ДОМАШНЕМ ПК:** сразу после `git pull` сам напомни владельцу и спроси: «С рабочего ПК передано готовое ТЗ на публичный выпуск (`Agent_Bridge/UWE_PUBLIC_RELEASE_BRIEF_20261231_RU.md`). Делаем сейчас обновление (уточни версию `1.1.5` или `1.1.6` и формат полного установщика по §2 п. 6) или берём другую задачу?» После подтверждения выполнить выпуск в 4 каналах по ТЗ (пересобрать EXE с `fb77a38`, пересобрать PDF из обновлённого `Docs/UWE_VS_RPU_GUIDE_RU.md`, закрыть `DEC-019`/`DEC-020`) | активных захватов нет
- **2026-12-31 12:18 UTC · [Antigravity (Work PC)] · `WORK-TO-HOME-SYNC-20261231` (полная синхронизация рабочего ПК с `origin/main` для продолжения на домашнем ПК) · `[SYNCED · RELEASE_HOLD: YES]`**
  1. `2026-12-31 12:18 UTC` | `WORK-TO-HOME-SYNC-20261231` | `Antigravity, Work PC, 2nd dev` | `SYNCED` | `Новый чат на домашнем ПК (Home PC)`
  2. Основа | `main` коммиты `0afd8c5` (`COORD-OS-P1P2-R2`) + `fb77a38` (`LAUNCHER-QHD`) + этот handoff | `Fallout2_Gameplay` UWE `1.1.5 WorkSync` (`qa_phase4_input.dat 4a27fcda03df`, локальный QHD EXE `938e288e3ea9` вне Git; релизный EXE `921944acbbcb` и `checksums.json` не менялись)
  3. Изменено или обнаружено | на рабочем ПК внедрены единая система координации (`GEMINI.md`, `AGENTS.md`, `DOCS_INDEX.md`, `NEXT_PATCH.md`, `Docs/DECISIONS_AND_QUESTIONS.md` `DEC-001..024`, `Docs/SYSTEM_MAP_AND_STATE.md`), утверждена политика баланса/тестирования [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) (`DEC-023`), добавлены `tools/check_docs_health.py` + `tools/test_check_docs_health.py` (`10/10`) + переносимые пути `tools/_uwe_paths.py` в 7 тестах, ротирован `§0`, интегрирован патч Codex QHD-масштабирования лаунчера (`fb77a38`, `LAUNCHER-QHD`, `DEC-024`) | смежные системы: `check_patch_board.py`, VFS-тесты метания/подбора, UI лаунчера (`index.html`, `app.js`, 4 CSS) | открытые/активные: `FIX-219b` (`TESTING`), `LAUNCHER-QHD` (`TESTING`), `FIX-214` (Арройо, Этап 3), `FIX-220` (стеллаж Дантонов, очередь плейтеста), `DEC-015..022` (в т.ч. `DEC-018` живая проверка `R01-R04`, `DEC-019` WorkSync vs RC2 `companion_revive.ini`/3 `ui/*`, `DEC-020` отдельная ротация `1.1.3 -> 1.1.5`, `DEC-021` лимит `§0`, `DEC-022` гайд `6/G` и шаблоны INI)
  4. Проверено | автотесты: `check_docs_health.py --strict` (`0 ERRORS`), `test_check_docs_health.py` (`10/10 OK`), `check_patch_board.py` (`exit 0`, `--stage` прежний `allowlist drift 309`), `node --check launcher_nextgen/ui/js/app.js` (`exit 0`), `test_quick_pickup.py`, `test_throwing_crit_day1.py`, `test_npc_variety_pools.py`, `test_initiative_curve.py`, `test_throwing_pro_pack.py` (base+active) `PASS`, `test_throwing_ballistics.py` (живой DAT `628c346196cf` OK, честный отказ по отсутствующему локальному `dist/`), `git diff --check` | живые проверки не запускались: `FIX-219b` (2 копья, вторая рука, ОД, стопки), `LAUNCHER-QHD` (визуальная приёмка на домашнем ТВ 2560x1440 / 1920x1080), `R01-R04` | игра, лаунчер, релизы, теги и подпись не тронуты; `RELEASE_HOLD: YES`
  5. Дальше | на домашнем ПК выполнить `git fetch origin main` и `git merge --ff-only origin/main`; перенести QHD-правку в домашнюю сборку (пересобрать `Fallout2_NextGen_Launcher.exe` из `fb77a38` при следующей сборке лаунчера); при желании проверить права/чистоту и перенести скиллы `fallout2-modder`/`fallout2-balance-lore-director` в репо; приоритеты: живая игра `1.1.5 WorkSync` (`FIX-219b`, `LAUNCHER-QHD`, `DEC-018`) -> `FIX-214`/`FIX-220` и пилот Реддинга (`TOWN-LAW`) -> отдельный проход ротации доски `1.1.3 -> 1.1.5` (`DEC-020`) и шаблонов INI/гайда (`DEC-022`) | активных захватов нет
- **2026-12-31 12:05 UTC · [Antigravity (Work PC)] · `COORD-OS-P1P2-R2` (встроена политика баланса/тестирования `DEC-023` + закрыты 2 пропуска валидатора блокировок по приёмке Codex) · `[READY FOR CODEX REVIEW · RELEASE_HOLD: YES]`**
  1. `2026-12-31 12:05 UTC` | `COORD-OS-P1P2-R2` | `Antigravity, Work PC, 2nd dev` | `READY FOR CODEX REVIEW` | `Codex (финальная приёмка)`
  2. Основа | `main 3f6eae8` + локальные правки оргпрохода (только доки, инструменты и тесты) | `Fallout2_Gameplay` UWE `1.1.5 WorkSync` (`qa_phase4_input.dat 4a27fcda03df`, `version.json 1.1.5`, игровые файлы и INI не тронуты)
  3. Изменено или обнаружено | добавлен [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) (`ED20769654B0`), зарегистрировано `DEC-023` в [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md), ссылки встроены в `GEMINI.md`, `AGENTS.md`, `DOCS_INDEX.md` без дублирования текста; в `tools/check_docs_health.py` добавлены нормализация путей (`./`, `\`, `..`, регистр Windows) и проверка обязательных полей `lock[pc,base,paths,utc]` для `IMPLEMENTING` (`IMPLEMENTING_MISSING_LOCK` / `IMPLEMENTING_INCOMPLETE_LOCK`, пассивный `TESTING` не требует захвата) + `4` новых юнит-теста в `tools/test_check_docs_health.py` | смежные системы: `check_patch_board.py`, порядок входа всех ИИ | `DEC-023`
  4. Проверено | автотесты: `check_docs_health.py --strict` (`0 ERRORS`), `test_check_docs_health.py` (`10/10 OK`), `check_patch_board.py` (`exit 0`, `--stage` прежний `allowlist drift 309`) | игра, лаунчер, подпись, публикация и `git push` не запускались | `LOCAL_ONLY`, `RELEASE_HOLD: YES`
  5. Дальше | приёмка Codex (включая сценарный тест нового чата на задачу по урону метательного оружия); затем по команде владельца отдельный проход ротации `1.1.3 -> 1.1.5` (`DEC-020`) | активных захватов нет
- **2026-12-31 11:45 UTC · [Antigravity (Work PC)] · `COORD-OS-P1P2` (внедрение системы координации ИИ, Проходы 1-2 по ТЗ Codex) · `[READY FOR CODEX REVIEW · RELEASE_HOLD: YES]`**
  1. `2026-12-31 11:45 UTC` | `COORD-OS-P1P2` | `Antigravity, Work PC, 2nd dev` | `READY FOR CODEX REVIEW` | `Codex (независимая приёмка)`
  2. Основа | `main 3f6eae8` + локальные правки оргпрохода (только доки, инструменты и тесты) | `Fallout2_Gameplay` UWE `1.1.5 WorkSync` (`qa_phase4_input.dat 4a27fcda03df`, `version.json 1.1.5`, игровые файлы и INI не тронуты)
  3. Изменено или обнаружено | созданы [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md), [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md), [standalone_mods/combat_ballistics/README.md](standalone_mods/combat_ballistics/README.md), [tools/_uwe_paths.py](tools/_uwe_paths.py), [tools/check_docs_health.py](tools/check_docs_health.py), [tools/test_check_docs_health.py](tools/test_check_docs_health.py); обновлены `GEMINI.md`, `AGENTS.md`, `DOCS_INDEX.md`, `NEXT_PATCH.md` (`FIX-219b` + баннер WorkSync без 2-й таблицы), ротирован `Fallout.md §0` в [FALLOUT_SYNC_LOG_2026_12_27_TO_29.md](Docs/_archive_unused/2026-12/sync_logs/FALLOUT_SYNC_LOG_2026_12_27_TO_29.md), починены битые ссылки и переносимость `tools/test_*.py` | смежные системы: `check_patch_board.py`, VFS-тесты метания и подбора | `DEC-001..DEC-022`
  4. Проверено | `check_patch_board.py` (обычный `exit 0`, `--stage` прежний `allowlist drift 309`), `check_docs_health.py --strict` (`0 ERRORS`), `test_check_docs_health.py` (`6/6 OK`), переносимые `tools/test_*.py` (см. отчёт) | игра, лаунчер, подпись, публикация и `git push` не запускались | `LOCAL_ONLY`, `RELEASE_HOLD: YES`
  5. Дальше | независимая приёмка Codex по `UWE_ANTIGRAVITY_IMPLEMENTATION_RU.md`, затем по команде владельца отдельный проход ротации `1.1.3 -> 1.1.5` (`DEC-020`) и выравнивание шаблонов INI/гайда (`DEC-022`) | активных захватов нет
- **2026-12-31 · [Antigravity / Codex WorkSync] · `FIX-219b` (подъём в верх `§0` из конца `Fallout.md` + сверка `1.1.5 WorkSync`) · `[TESTING · RELEASE_HOLD: YES]`**
  1. `2026-12-31` | `FIX-219b` | `Antigravity (Home PC) -> Codex (Work PC audit)` | `TESTING` | исполнитель плейтеста не назначен
  2. Основа | `main 3f6eae8` | `Fallout2_Gameplay` UWE, сборка `1.1.5 WorkSync` (`qa_phase4_input.dat 4a27fcda03df`, отличается от `1.1.5 RC2 eb6d13dc4ec3`)
  3. Изменено или обнаружено | оригинал записи в [Fallout.md §9 (`FIX-219b`)](#fix-219b-тестируется--стопки-метательного-оружия-и-бесплатное-возвращение-в-руку-2026-12-31) и [NEXT_PATCH.md](NEXT_PATCH.md), скомпилирован `gl_quick_pickup.int 59679acb4555` | смежные системы: `qa_phase4_input.dat`, `gl_highlighting`, `party_orders` (`G`), `dynamic_theft`, `combat_ballistics` | `DEC-006`, `DEC-015`, `DEC-019`
  4. Проверено | `test_quick_pickup.py PASS` (включая границы, стены, перегруз, занятые руки, стопки) | живой бой, сохранение и слияние двух одинаковых копий копья в движке не проверены | `RELEASE_HOLD: YES`
  5. Дальше | после разрешения владельца проверить в игре два одинаковых копья, занятую вторую руку, расход ОД и объединение стопок после подбора | активных захватов нет
- **2026-12-31 07:57 UTC · [Antigravity (Home PC)] · `WORKSYNC-PATCH-20261231` (готовый накопительный патч `Home E: -> Work PC` залит на GitHub как Draft Release) · `[UPLOADED · DRAFT · RELEASE_HOLD: YES]`** — Собран и проверен [Patch_UWE_v1.1.5_WorkSync_20261231.zip](file:///E:/Projects/Fallout2_Dist/Candidates/v1.1.5_WorkSync/Patch_UWE_v1.1.5_WorkSync_20261231.zip) (`111 637 233` Б, SHA-256 `0e64dcdc59af465d83ae2457f2a9e90028efb1588e4fe55921b1445dc4efa930`, `185` записей, `170/170` файлов `payload/` побайтово совпадают с `E:\Games\Fallout2_Ultimate\`, включая актуальный `qa_phase4_input.dat 4a27fcda03df` + обновлённый `checksums.json`, `gl_qol_interface.ini`, `combat_ballistics.ini`, `ecco_config/combat.ini`, `ddraw.ini`, `mods_order.txt`, `rpg_balance_2026.ini`, `balance_presets/rework_2026/`, без `patch098/099.dat`, `UWE_Analytics/`, сейвов и ключей). Залит в GitHub **Draft Release** `v1.1.5-rc2-work-sync` (виден только владельцу, публичный `Latest v1.1.3` не затронут).
- **2026-12-31 07:55 UTC · [Antigravity (Home PC)] · `GITHUB-SYNC-20261231` (полная синхронизация всех правок 30-31.12 с GitHub `origin/main` для продолжения с рабочего ПК) · `[SYNCED]`** — Закоммичены и отправлены в `origin/main` все `122` файла за 30-31.12 (`UWE-1.1.5-WAVE2/WAVE3`, `UWE-1.1.5-BUGFIX-PACK`, `UWE-1.1.5-THROWING-PACK`, `STAGE1/STAGE2`, `FIX-216..FIX-219`, `MR-DEEP-TECH-PART1`, `AUDIT-3DAYS`, `Docs/Fallout2_UWE_vs_RPU_Guide_RU.{md,html,pdf}` + `guide_assets/`, `standalone_mods/quick_pickup/`, обновлённые `launcher_nextgen/`, конфиги, тесты, `PATCH_INPUTS_1_1_5.json`, архив `PATCH_INPUTS_1_1_4*.json` и `PATCH_INPUTS_1_1_5_AI.json`). Исключены локальные артефакты (`_tmp_114_rc2/`, `Agent_Bridge/qpk_rebuild*/`, `2004` донорских `.frm` в `npc_variety/art/critters/`, `*.dat`, `*.exe`, `*.zip`, `*.bin`, `patch098/099.dat`, `UWE_Analytics/`, `Backups/`, ключи, сейвы). `check_patch_board.py exit 0`, секретов в диффе нет. Игру/лаунчер не запускали, релиз не подписывали (`RELEASE_HOLD: YES`).
- **2026-12-31 02:26 UTC · [Antigravity (Home PC)] · `FIX-219` + `UWE-1.1.5-RC2` (финал быстрого подбора, Day-1 криты метания, пересборка лаунчера и 4 локальных канала `1.1.5 RC2`) · `[TESTING · RELEASE_HOLD: YES]`** — Выполнено задание [Docs/ANTIGRAVITY_115_FINAL_PICKUP_RELEASE_RU.md](Docs/ANTIGRAVITY_115_FINAL_PICKUP_RELEASE_RU.md). **(1) Быстрый подбор (`standalone_mods/quick_pickup/scripts/gl_quick_pickup.ssl` -> `.int 260f7e3bc398`, `20 798` Б; `mods/qa_phase4_input.dat 71d71da6c401 -> eb6d13dc4ec3`, `5` записей):** `AutoThrownRadius=20` (диапазон `1..25`), `CollectAllGroundItems=1` в чистых шаблонах (`gl_qol_interface.ini b00f9a7df50a`, 4 копии), `Hotkey=0`, fail-closed белый список диких/боевых карт `is_safe_collect_all_map` (города, сюжетные, охраняемые и незнакомые карты строго только своё физическое метательное), защита от слияния стека во вторую руку (`other_item`), защита от повторного события конца боя (`combat_seen`), `path_find_to` с запасом `+4` гекса; `test_quick_pickup PASS`. **(2) Day-1 криты метания (`tools/_pbs_fork/gl_throwing_bonus.ssl` -> `.int aa323777e259`, `6 454` Б; `mods/ecco_top_compat.dat cca061c68de5 -> 96de1d7eb825`, `45` записей):** доказан обход `RemoveCriticalTimelimits=0` в `rpu_y_ecco::gl_throwing_bonus.int` на 1-й день (`random.cc:122` + `MiscHs.cpp:738-740`), добавлен гард `ini_remove_crit_timelimits != 1 and game_time < ONE_GAME_DAY`, `test_throwing_crit_day1 PASS` (`Day1=0%`, `Day2+=35%`). **(3) Лаунчер и 4 канала `v1.1.5 RC2`:** добавлен эталонный `mods_order_prev.txt` (`e4ad712974ad` из `v1.1.4`) в `Fallout2_NextGen_Launcher.spec`, обновлены `CHANGELOG_2026.txt` (`f2754d71eaf6`), обе `checksums.json` (`74615f0b49b4`), пересобран и проверен через `CArchiveReader` `Fallout2_NextGen_Launcher.exe` (`24 873 074` Б, `921944acbbcb`, `ini=8/cfg=2/ord+prev=2/57webp`, бэкап `Backups/pre_fix219_exe_20261231/`). Из единого среза (`2 914` файлов, дифф к `1.1.4`: `new=0, replaced=29, migrated=4`) собраны 4 канала в `E:\Projects\Fallout2_Dist\Candidates\v1.1.5_RC2\` (`SHA256SUMS.txt`, [Docs/PATCH_INPUTS_1_1_5.json](Docs/PATCH_INPUTS_1_1_5.json)): `auto_update/` (`manifest.unsigned.json` без подписи), `manual_patch/Patch_UWE_v1.1.5_Manual.zip` (`111 592 297` Б, `e6c4c189cdac`), `modpack_no_launcher/UWE_v1.1.5_Modpack_NoLauncher.zip` (`2 965 753 459` Б, `c129b17625e3`), `installer/Setup_Fallout2_Ultimate_2026_v1.1.5_RC2.exe` (`5 484 901` Б, `2fba0f338d1b`) + `-1.bin` (`4 903 875 817` Б, `4b5407958007`, `innounp -v PASS`). Все автотесты и аудиты (`engine_full_audit 44/44`, `deep_balance_audit PASS`, `audit_gvar_strict 1807/0`, `test_balance_switch 21/21`, `test_updat* 31/31`, `test_report* 42/42`) `PASS`. Игру, лаунчер и установщик не запускали, ничего не подписывали и не публиковали.
- **2026-12-31 01:48 UTC · [Antigravity (Home PC)] · `FIX-218` (автоэкипировка подобранного метательного в пустую активную руку + разбор предела `3*ST`) · `[TESTING · RELEASE_HOLD: YES]`** — Бэкап: `Backups/pre_quick_pickup_autoequip_20261231/`. **(1) Разъяснение предела копья (`FIX-211`):** по исходнику движка `fallout2-ce/src/item.cc:1611-1628` и `sfall 5.1.5.1` (`Perks.cpp:808-836`) физический предел броска жёстко зашит в движке как `3 * min(ST + 2 * HeaveHo, 10)`, хука на `item_w_range` в `sFall 5.1.5.1` нет. Согласованная плавная кривая `tv1_spear_b/h` уже активно считает точность и урон в `tv1_eval`, а внешний предел намеренно оставлен родным движковым (без x86-правок и без искусственного урезания `ST=4..7` до `11..15` при невозможности поднять `ST=1..2` с `3/6` до `5/7`). **(2) Автоэкипировка при подборе (`standalone_mods/quick_pickup/scripts/gl_quick_pickup.ssl` -> `.int 5062b648bd5c`, `20 518` Б):** добавлена `try_equip_into_empty_active_hand` с ключом `AutoEquipThrown=1` в `[QuickPickup]` (`gl_qol_interface.ini`, все 4 копии, `GP/presets/defaults 12f1068c8ab1`, `E:\Games\Fallout2_Ultimate\balance_presets 7d60cd2354bc`). Если активная рука пуста (`critter_inven_obj2` по `active_hand`: `0=LEFT`, `1=RIGHT`), после `add_obj_to_inven` берётся живой указатель из инвентаря (`obj_carrying_pid_obj`, приоритет у своего отслеженного броска) и метательное оружие с обычным типом урона (`ATTACK_MODE_THROW` + `DMG_normal_dam`, без гранат/взрывчатки) автоматически берётся в руку (`wield_obj_critter`). Не переключает вторую руку (в `interface.cc:1172-1192` `toggle_active_hand` вызывает анимацию смены рук). Перепакован `mods/qa_phase4_input.dat` (`8c7adf434163 -> 71d71da6c401`, `5` записей, футер проверен `read_dat2_directory`), обе `checksums.json` обновлены (`db83ce5edbc2 -> 8ff52b03b15d`). Проверки: `test_quick_pickup PASS`, `engine_full_audit PASS`, `deep_balance_audit PASS`, `test_balance_switch 21/21`, `check_patch_board exit 0`. Игру и лаунчер не запускали.
- **Архив 2026-12-30..2026-12-31 01:39 UTC (`FIX-217` и ранее):** перенесено дословно в [Docs/_archive_unused/2026-12/sync_logs/FALLOUT_SYNC_LOG_2026_12_30_TO_31_EARLY.md](Docs/_archive_unused/2026-12/sync_logs/FALLOUT_SYNC_LOG_2026_12_30_TO_31_EARLY.md).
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

> **Актуальная очередь** — [PRODUCT.md §4](PRODUCT.md). Сначала карта воровства, охраны и заключения, затем навыки и перки отдельно для игровой системы и квестов. [Общий аудит Дота](Agent_Bridge/DOT_UWE_FULL_SYSTEM_AUDIT_RU.md) подготовлен к передаче, без разрешения на изменение игры.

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
  - `Task Н-3.5 [В ОЧЕРЕДИ / v1.1] [ТЕСТИРУЕТСЯ]`: **Глобальный ребаланс перков, навыков и SPECIAL в мире, бою и диалогах** ([PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md)):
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
  - `Task Н-4.5 [В ОЧЕРЕДИ / v1.1] [ТЕСТИРУЕТСЯ]`: **Тактическая доработка боёвки, случайных встреч и выживания (после Reality-Check `sFall 5.1.5.1`)** ([TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md](Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md)): реальный объём — тактический вход в случайные встречи (спавн на краю карты при обнаружении, старт в Стелсе при прокачке `Outdoorsman`/`Sneak`/`Scout` и первый ход по `Sequence`), мораль отряда при гибели командира (`HOOK_ONDEATH` + `gl_laststand`), снайперы-ИИ и отдача очередей от `ST` (`HOOK_TOHIT` без `display_msg`), лёгкое кровотечение (`First Aid`) и лимит стимпаков за ход. *(Позиционные укрытия `Cover`, подавление очередью при промахе и дубли уже работающих настроек EcCo (`melee_range_mod`, `free_move`, `called_tweaks`, `bestweapon`, `improved_grenades`) вырезаны.)*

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

> **Актуальная сверка по живым файлам (`2026-12-25`):**
> - **P0 (в работе перед релизом):** интеграция 12 `.dat`-слоёв локализации `4×4` (текст + озвучка `EN / 1С / Фаргус / Левша`) в `setup_script.iss` и лаунчер + ручная приёмка уже установленных `[ТЕСТИРУЕТСЯ]` модулей (`FIX-183..193`).
> - **P1 (первая волна `v1.1`):** п.21 (слух врагов и тихие убийства), п.12 (охрана городов/штрафы/откуп), п.8 (оставшиеся перки и «Опасные ловушки»).
> - **P2 (вторая волна `v1.1`):** п.9 (партийные роли), п.10 (углубление навыков в мире), п.1/2/3/7 (хоткей стимпака, автозакрытие крышки, таймер взрывчатки, `combat.msg`), п.13 (реиграбельность), п.16 (режим дня NPC), п.22 (полировка сленга `wasteland_voices`).
> - **P3 (опционально `v1.1+`):** п.14 (`VaultVox` — озвучка 248 голов отдельным `.dat`).
> - **Уже сделано / закрыто:** п.5 (`Awareness` / `critter_info=2`), п.6 (селектор в лаунчере исправлен, по умолчанию `AutoQuickSave=0`), п.15 (`dynamic_theft v1.3` — `[ТЕСТИРУЕТСЯ]`), п.16 часть (`gl_npc_variety` — `[ТЕСТИРУЕТСЯ]`), п.17 (`Smooth Arrow` — `[ТЕСТИРУЕТСЯ]`), п.20 (Нагор/Дымок + Медицина V3 — `[ТЕСТИРУЕТСЯ]`), п.19 (база репо/обновлений — работает, подпись Ed25519 отложена).

Статус каждого пункта проверен по живым конфигам, `tools/headers/sfall.h` и `tools/hookscripts.md`:

1. **Хоткей быстрого лечения (`Quick Stimpak Hotkey`) `[НЕ СДЕЛАНО · P2 · v1.1]`**:
   - Применение обычного стимпака по горячей клавише (`HOOK_KEYPRESS`).
   - *Обязательные правила:* строгий запрет на суперстимпак (`PID 144`), а в режиме боя — честная проверка и списание ОД по правилам EcCo (`use_item_on_dude` в `sfall.h` ОД не тратит и без проверки даст бесплатное лечение).

2. **Автоматическое закрытие крышки контейнера при отходе (`Auto-close Map Containers`) `[ЧАСТИЧНО ГОТОВО · ОСТАТОК P2 · v1.1]`**:
   - *Уже работает в `FIX-70`:* автозакрытие пустого экрана лута (`AutoCloseEmptyContainers=1` и `CloseOnTakeAllKey=1` в `gl_qol_interface.ini`).
   - *В планах `v1.1`:* только захлопывание открытой крышки ящика/шкафа на самой карте (`obj_close`) при отходе персонажа дальше 4 гексов (с исключением квестовых объектов).

3. **Визуальный таймер взрывчатки (`Explosive Ticks Display`) `[НЕ СДЕЛАНО · P2 · v1.1]`**:
   - Движок не отдаёт скриптам остаток таймера напрямую: перехват установки в `HOOK_EXPLOSIVETIMER`, хранение `game_time + ret0` и вывод оставшихся тиков/раундов (`float_msg`) с учётом шага 50 тиков за раунд в бою.

4. **Алкогольный эффект покачивания экрана (`Booze Shader Blur`) `[ОТМЕНЕНО / НЕВОЗМОЖНО В sFall 5.1.5.1]`**:
   - В `ddraw.dll` `5.1.5.1` отсутствует `set_shader_type(shader, 4)` для отделения фона от UI: любой экранный шейдер мылит текст, диалоги и инвентарь (по той же причине в `FIX-114` выключен `MapBlurFX`).

5. **Отображение здоровья врагов только при перке «Анатомия» `[ЗАКРЫТО — УЖЕ В ИГРЕ ЧЕРЕЗ AWARENESS]`**:
   - В штатном интерфейсе Fallout 2 нет полосок HP врагов. Точные HP в осмотре уже привязаны к ванильному перку `Awareness` (`perk.msg` `{101}/{1101}`), а броня и статы уже скрываются настройкой `critter_info=2` в `ecco_config/misc.ini`.

6. **Селектор ротации быстрого сохранения в лаунчере `[ГОТОВО В КОДЕ · НУЖЕН ТЕСТ F6]`**:
   - Исправлено в `launcher_nextgen\main.py` и `ui\js\app.js` (выбор `7/8/9` ставит `AutoQuickSave=1` и `AutoQuickSavePage=7/8/9`, а `0` выключает). В живом `Fallout2_Gameplay\ddraw.ini` по умолчанию стоит `AutoQuickSave=0`, `AutoQuickSavePage=1`. Живой прогон ротации (`F6`) в игре ещё не подтверждён.

7. **Расширение боевых описаний (`Combat Log Flavor Overhaul` / `combat.msg`) `[НЕ СДЕЛАНО · P2 · v1.1]`**:
   - Разнообразие литературных строк в нижнем боевом окне с сохранением точных токенов и идентификаторов урона движка в стиле Black Isle 1998.

8. **Глобальный ребаланс перков, навыков и SPECIAL в мире, бою и диалогах (`Perks, Skills & SPECIAL Global Overhaul`, `[ЧАСТИЧНО ВНЕДРЕНО · ОСТАТОК P1 · v1.1]`)**:
   - **Уже внедрено (`[ТЕСТИРУЕТСЯ · FIX-169 / FIX-170]`):** базовая переработка медицины — `First Aid` (включая применение в бою за `2 ОД`, ступени `6–32 HP`, потолки `50/65/75%`), `Doctor` (ступени `3–16 HP`, усталость `2/3/4` от `EN` со сбросом сном `>= 6 ч`, детерминированные пороги лечения травм `60/50/30` и глаз `75/65/45`), отдых/еда, штраф повторных стимпаков в бою и нокаут напарников. В будущих патчах при необходимости останется только расширить квестовые и диалоговые проверки `First Aid` / `Doctor`.
   - Не косметика, а единая связка `Perks.ini` + `gl_perk_reactivity` + `gl_skill_world_revival` + локальные квесты ([PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md), раздел 5 и `Task Н-3.5`): переработка слабых и мёртвых перков (`Night Vision`, `Empathy` с подсказками проверок диалога без занятия лишнего слота, `Mental Block` -> «Закалённый боец» `+2` к пределу сопротивляемости урону с предохранителем EcCo, «Патронщик» `+25–33%` в `gl_pbs_craft` без x2, `Presence`, `Harmless`, `Survivalist`, `Scout`, `Pathfinder`, `Ranger`, `Explorer`, `Mr. Fixit`, `Medic`, `Snakeater`, `Rad Resistance`; `Kama Sutra Master` остаётся за Нью-Рино, `Swift Learner`/`Here and Now` свободны) + **19 иконок из Nevada**.
   - **Ключевая полевая механика `v1.1` — «Опасные ловушки и сапёрка» (`Traps` + `Light Step`, `[ТЕСТИРУЕТСЯ]`):** расстановка через `map_enter_p_proc` + `save_array` (без правки `.map` и Новой игры) в пещерах, логовах, на базах и засадах (без мирных улиц); капканы/растяжки 15–30 урона + перелом/кровотечение, мины 40–90+ урона + нокдаун; `Perception` + `Traps` + `Light Step` дают обнаружение за 2 гекса, защиту напарников, XP и детали для `gl_pbs_craft`. Без порезки `Action Boy`/`Sniper`/`Slayer` и при сохранении осмотра HP за `Awareness`.
   - **Дополнение 2026-12-26 (подробности в [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md)):** ввести ступени мастерства `150/200/250/300%` для всех небоевых навыков (устранить потолок `125%` у `First Aid`/`Doctor`), расширить окно `BleedoutV3` (сейчас `Critical` `~10–11` ходов / `80` сек при `EN=6`, `CombatDoctorRevives=0`) и дать `Doctor 200–300%` с инструментами лечение двух травм за раз и вытягивание напарника из тяжёлого `Critical` (без отмены мгновенных летальных смертей и без дисбаланса).

9. **Индивидуальность, просмотр параметров и партийные роли спутников (`[НЕ СДЕЛАНО · P2 · v1.1]`)**:
   - **Просмотр статов и навыков напарников** через диалог или оверлей (`create_win`).
   - **Партийные роли через диалоги и скрипты отряда** (нативной глобальной подмены навыка ГГ навыком спутника во всех окнах в `ddraw.ini` нет: `PartyMemberSkillFix=0`): Вик — ремонт/оценка, Сулик — следопытство, Ленни — лечение с расходом аптечек, Майрон — химия из компонентов, Горис/Скайнет — терминалы и наука (`CH / 2`, `unlimited_party=0`).

10. **Углубление механики ручного применения навыков (`[НЕ СДЕЛАНО · P2 · v1.1]`)**:
    - *`Outdoorsman` (Натуралист):* бонус разведки/скрытного старта при входе на карту встречи через `HOOK_ENCOUNTER` (`arg0=1`; на `arg0=0` состав врагов движок не отдаёт без разбора `worldmap.txt`).
    - *`Repair` (Ремонт):* разборка трофеев на детали интегрируется строго поверх уже работающего крафта EcCo (`rpu_y_ecco.dat` -> `gl_pbs_craft.int` + `pbs_craft.ini`, где уже 44 рецепта).
    - *`Lockpick` (Взлом):* тихий взлом отмычками vs шумное вскрытие ломом/взрывчаткой (`HOOK_USEOBJON`/`HOOK_ONEXPLOSION`) с осторожным агром охраны без поломки квестов.
    - *`Science` (Наука):* только в заранее заскриптованных объектах/терминалах конкретных локаций (глобальная перепрошивка чужих турелей в Наварро/Сьерре ломается их собственными `critter_p_proc`).
    - *`Throwing` (Метание — отвлекающий бросок камня в стелсе):* **[ОТМЕНЕНО]** — требует боевого броска, не ловится `HOOK_ONEXPLOSION` и срывает мирный AI в RPU.

11. **Несмертельные драки (`1 HP KO`, `[НЕ СДЕЛАНО · P2 / ПОГРАНИЧНО · v1.1]`)**:
    - Перевод гуманоидов в глубокий нокаут (`1 HP + DAM_KNOCKED_OUT` через `HOOK_COMBATDAMAGE`) технически возможен (и `gl_pbs_steal` уже умеет обчищать лежачих).
    - *Жёсткое ограничение:* без правки локальных скриптов проснувшийся NPC вернёт враждебность (`LVAR_Hostile`), а квесты, ждущие `is_critter_dead`, зависнут — требуется белый список мирных/городских драк и ручная защита сюжетных целей.

12. **Охрана городов, штрафы, откуп и события при поимке (`Town Law & Guard Fines`, `[НЕ СДЕЛАНО · P1 · v1.1]`)**:
    - *Ключевой принцип:* **никаких новых гуляющих патрулей и тонн отдельных скриптов.** При тревоге в радиусе действия **существующей городской охраны** (кража `HOOK_STEAL`/`HOOK_REMOVEINVENOBJ`/`HOOK_INVENTORYMOVE`, драка или убийство в мирном городе) срабатывает один скрипт: `gfade_out` -> ближайший охранник из радиуса оказывается рядом -> открывается полноценный вариативный диалог (`dialogue_system_enter`) -> `gfade_in`.
    - *Варианты в диалоге и интересные события:* размер штрафа, откуп/отмазка (`Speech`, `Charisma`, `Strength`/репутация) и особые городские исходы зависят от тяжести проступка и лора города — в Дыре или Нью-Рино можно откупиться или договориться даже за бродягу, а в НКР и Городе Убежища за убийство не откупиться.
    - *Последствия при отказе/провале (если игрок не начинает бой):* «избиение» в подворотне с `1..10 HP` (`ANIM_fall_back_sf`, невысокий шанс травмы `critter_injure`, фраза охраны «Ещё легко отделался...») или иные сценки/события города (конфискация, штраф, выдворение за ворота без таблиц камер).
    - *Обязательные защиты:* игнор сюжетных боёв/квестовых зачисток/вражеских баз, если охраны в радиусе нет — скрипт не вмешивается; проверка на `anim_busy`/`obj_can_see_obj` для безоружных горожан (`DENRES1` `dcpeasnt`/`dcaddict`).

13. **Реиграбельность (`[НЕ СДЕЛАНО · P2 · v1.1]`)**:
    - *Отряды охотников по репутации (`HOOK_ENCOUNTER` `arg0=0`):* **[РЕАЛЬНО]** — перенаправление встречи на отдельную спецкарту.
    - *Ночной стелс:* **[ТОЛЬКО СВЕТ]** — влияние освещённости (`HOOK_WITHINPERCEPTION` + `tile_light`) реально, а глобальная смена ночных маршрутов патрулей **невозможна** (`critter_p_proc` не ловится).
    - *Конфликты спутников, вариативный лут сундуков при первом входе и предыстории в Арройо:* **[РЕАЛЬНО]**.
    - *Модификаторы сложности в лаунчере:* дедлайн Арройо (`set_horrigan_days`/квестовый таймер) — **[РЕАЛЬНО]**; запрет сохранений в бою (`SaveInCombatFix=2`) — **[УЖЕ ЕСТЬ В `ddraw.ini`, нужен только тумблер]**.

14. **Полная нейро-озвучка всех 248 говорящих 3D-голов (`VaultVox Talking Heads Pack`, `[НЕ СДЕЛАНО · P3 · ОПЦИОНАЛЬНЫЙ DAT v1.1+]`)**:
    - *Архитектура движка:* в отличие от немых прохожих без `.lip`-движка, все **248** 3D-голов из `heads.lst` поддерживают штатный речевой канал Fallout 2 (`{ID}{LipTag}{Text}` в `.msg` + `sound\speech\<char>\<LipTag>.acm` + файл анимации губ `.lip`).
    - *Этапы реализации:* 1) инвентаризация всех неозвученных `gsay`-веток у 3D-голов в VFS (`RU` и `EN`, включая новые диалоги RPU и авторские фиксы); 2) нейро-синтез и клонирование тембров (Voice Cloning на базе оригинальных семплов 1998 года для сохранения голосов старых персонажей + подбор кастомных голосов под новые 233 модели); 3) конвертация в штатный формат `22050 Hz Mono ACM` + генерация `.lip` для честного движения губ; 4) упаковка отдельным подключаемым `.dat`-архивом в лаунчере, чтобы не раздувать базовый инсталлятор.

15. **Расширение воровства и собственности ящиков/столов (`dynamic_theft v1.2` -> `v1.3`, `[ТЕСТИРУЕТСЯ · НЕДОДЕЛАНО В ЧАСТИ КАРМАННОЙ КРАЖИ И СВИДЕТЕЛЕЙ — В ПЛАН ПАТЧА v1.1]`)**: [Подробная карта реализации v1.3](Docs/IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md).
    - **Текущий статус, 17.12.2026: FIX-188 `[ТЕСТИРУЕТСЯ]`, установлен в Gameplay.** `DYN_WPEN` и другие каналы синхронизированы; станция запуска и статические проверки пройдены, живая приёмка остаётся. Исторический план и наблюдения ниже сохранены.
    - *Что уже работает:* контейнеры/столы через `HOOK_REMOVEINVENOBJ` + `HOOK_INVENTORYMOVE` и запрет кражи крупных вещей/оружия из рук без навыка или нокаута цели в `gl_pbs_steal.ssl`.
    - *Что сейчас недоделано (подтверждено тестом и разбором кода):* стоящие рядом с целью NPC почти не влияют на карманную кражу (`SKILL_STEAL`). В [gl_pbs_steal.ssl](file:///E:/FALLOUT%20Ult%20pjt/tools/gl_pbs_steal.ssl) учитываются только жертва и размер предмета (окружение даёт `0%` штрафа); в [gl_dynamic_theft.ssl](file:///E:/FALLOUT%20Ult%20pjt/standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl) берётся только 1 максимальный свидетель без суммирования толпы, а боковые/спиновые наблюдатели при `armor_noise == 0` отбрасываются даже в упор (`angle_diff >= 2`). Плюс исходники (`DYN_BLK`) рассинхронизированы с `qa_dyn_blk.dat` (`DYN_BLK1`).
    - *Что и как дорабатываем в `v1.3` (детали — в [IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md](Docs/IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md), проверено по `fallout2-ce` и `sFall 5.1.5.1`):*
      1) **Связка `gl_dynamic_theft -> gl_pbs_steal` (`DYN_BLK1`, `DYN_WPEN`, `DYN_WCNT`, `DYN_CAUG`):** при `SKILL_STEAL`, даже без тревоги Фазы `1–3`, `gl_dynamic_theft` передаёт число свидетелей и штраф толпы (до `45%`) в `gl_pbs_steal` без двойного удара в `catchChance` (40% на успех / 100% на провал, скидка `Sneak`/`Stealth Boy`/`Карманник`); при поимке на лежачей цели (`isProne`) флаг `DYN_CAUG` передаёт реакцию живому свидетелю.
      2) **Движковый фикс видимости и света:** замена `obj_can_see_obj` (которая в движке дважды режет Стелс и стопорится о тело самой жертвы) на геометрический **`obj_blocking_line(..., BLOCKING_TYPE_SHOOT)`**, замена `game_time_hour` на реальный **`tile_light()`** (без «ночной темноты» под лампами казино), снятие слепой зоны `angle_diff >= 2` в упор (`<= 3` гексов) без Стелса и бонус толпы `CrowdDetectionStep`.
      3) **UX в модальном `INTFACELOOT` и чистка VFS:** сводка `[Окружение: рядом N свидетелей (-X%)]` сразу при открытии кармана (`HOOK_USESKILLON`), имя свидетеля в мониторе, автозакрытие окна на Фазе 3 через **`tap_key(DIK_ESCAPE)`**; сведение исходников на `DYN_BLK1` и вывод временного `qa_dyn_blk.dat`.
    - *Базовые правила `v1.2` (сохраняются):* «ничейное» (случайные встречи, пещеры, базы врагов, трупы, багажник `PID_CAR_TRUNK`, пустые/уличные ящики) vs «чужое добро» (контейнеры/столы мирных городов на глазах у живых не-враждебных NPC кроме детей/рабов/напарников) и цветовая подсветка в `gl_highlighting.ssl`.
    - *Открытый пробел на `v1.1+` (`2026-12-26`):* при `witness == 0` (`gl_dynamic_theft.ssl:1782`) пустой дом NPC сейчас можно обчистить безнаказанно. План: точечный список частных домов/лавок, замки (`Lockpick`/ключ), шум взлома ломом и реакция живого хозяина на пропажу.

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

20. **Нагор и Дымок, отдых, питание, медицина и спасение спутников** `[ТЕСТИРУЕТСЯ · ОБНОВЛЕНО ДО МЕДИЦИНЫ V3 (FIX-190/191)]`. [Карта реализации](Docs/_archive_unused/2026-12/designs_superseded/IMPLEMENTATION_MAP_MEDICINE_NAGOR_REVIVE.md) + [Аудит Astra 6](Agent_Bridge/turn_04_codex_fixes_and_recheck.md).
    - *Квест Нагора и Дымка (`acnagor` / `argarden` / `acdog`):* убрать клонирование Нагора между деревней и угодьями при `DOG_RUN_OFF`; разделить `107` (погоня) и `122` (поздний отказ при мёртвом псе, не воскрешать). При отказе (`107`) до ухода на карту мира и долгого сна Нагор лежит в угодьях живой и раненый рядом с Дымком (можно спасти боем + `First Aid` / `Doctor` за дополнительный опыт); при согласии (`DOG_ACCEPTED`) и высокой `CH` (`>= 6–7` / `Speech`) может временно пойти с игроком внутри Арройо.
    - *Отдых, еда и гостиницы:* ожидание и дорога по карте мира — `0 HP` (`heal_time_travel=-1`); отдых в поле без ресурсов — до `20–25% max HP`; простая еда (`2–4 HP`) и сложные блюда (`4+8 / 4+10 HP`) с общим порогом `65–70% max HP`; платный ночлег в гостинице (`8 ч`) лечит до `100% max HP` за одну ночь (без снятия травм, яда и радиации). Без шкалы голода.
    - *Стимпаки, `First Aid`, `Doctor` и спутники:* без штрафов ОД на второй укол за ход — стимпаки делать реже в мире и заметно дороже (повод экономить, крафтить или воровать). `First Aid` — быстрый полевой хил (`~8–16+ HP`), отдельный суточный лимит удачных применений от `EN` (`3/4/5`, потолок общих попыток от спама) и предел `60–65% max HP` без аптечки (с аптечкой до `100%`). `Doctor` — `6–12 HP`, отдельный лимит от `EN` (`2/3/4`) и детерминированное снятие травм по порогу `Doctor - 10 + сумка >= 50` (без спама на `20%` и F5/F9). Сюда же поднять в `v1.1` модуль `Companion Downed & Revive` (`gl_companion_revive.ssl`, п.4 выше).

21. **Слух врагов, тревога по звуку выстрелов и полноценные тихие убийства (`[НЕ СДЕЛАНО · P1 · К ГЛУБОКОЙ ПРОРАБОТКЕ]`, зафиксировано `16.12.2026` по сцене у Мецгера в Дыре):**
    - *Проблема ванили:* при стрельбе издалека по одному охраннику соседние бойцы той же фракции (`dcslaver.ssl` и др.) получают глобальный флаг враждебности, но стоят на месте и не подключаются к бою, пока игрок сам не войдёт в их `self_can_see_dude`.
    - *Что обязательно тщательно продумать и просчитать перед кодом:*
      1) **Эмуляция слуха по гексам и громкости оружия:** раздельные радиусы звука (взрыв/гранаты `~20–24` гекса; тяжёлое/автоматическое/винтовки `~14–16` гексов; пистолеты/дробовики `~10–14` гексов; кулаки/холодное/метание `0` гексов вне прямой видимости) с учётом этажа (`elevation`) и ослабления через стены/закрытые двери (`obj_blocking_line`).
      2) **Оповещение союзников без срыва «всей карты»:** в бой подключаются только ближайшие союзники одной команды (`OBJECT_TEAM_NUM`) в радиусе слышимости выстрела, чтобы убрать нелепых глухих болванчиков, но не превращать ранние локации (Дыра/Мецгер, Кламат, Реддинг) в непроходимую свалку 10+ врагов в дверях.
      3) **Настоящая скрытность (`Sneak` + `Silent Death`) и тихие убийства:** при быстром бесшумном убийстве (нож/кастет/метание за 1 ход вне поля зрения и спиной к остальным, с учётом освещённости `get_light_level`) тревога по звуку не срабатывает, а тела/засвет проверяются честно через зрение (`obj_can_see_obj` / `HOOK_WITHINPERCEPTION`).
      4) **Движок и безопасность (`sFall 5.1.5.1`):** перед реализацией отдельно проверить контракты `HOOK_COMBATDAMAGE`, `HOOK_COMBATTURN`, `HOOK_SNEAK`, `HOOK_WITHINPERCEPTION`, `HOOK_ONDEATH`, исключить ломку мирного/квестового AI (боссы, арены, мирные свидетели `dynamic_theft`) и прогнать отдельный балансный аудит (включая `Astra 6`).

22. **Бесцензурная полировка перевода (`1С -> Фаргус / живой уличный сленг`) и правка массовки `wasteland_voices` (`[ЧАСТИЧНО / P2 · v1.1+]`, зафиксировано `17.12.2026` — база Фаргуса уже извлечена 25.12):**
    - *Факт-чекинг текущей сборки:* нейросеть не накладывала цензуру на ванильный `18+` контент (в `ncprosti`, `dcmetzge`, `dcjoey`, `ncangbis`, `combatai` `42806/42809` и `7700+` `ncliljes`/`ncmason` жёсткая лексика на месте), но база `rpu_russian.dat` (`1С+RPU`) местами заметно смягчена (`nhmyron [378]` `Fuck -> Блин`, `ncfluffe [300]` `shit -> Блин`, `cck9 [2700]` `asshole -> козел`, `bcgengrd [109]` `Shit -> Черт`), а `rpu_russian_uncensored.dat` реально отличается от `1С` на ванильных строках `< 5000` только в `18` диалогах. В авторских репликах `wasteland_voices.dat` (`wv_dialog.msg`) для рейдеров и Нью-Рино сленг излишне аккуратный (`к чертям`, `мясо`, `сушеная репа`).
    - *Что сделать:* (1) при необходимости извлечь текстовый слой Фаргуса из `E:\Games\FALLOUT_2\DATA-1..6.BIN` во временную папку на `D:\` для построчного сравнения стиля; (2) точечно прочесать смягчённые строки в `rpu_russian.dat` (Майрон, банды Дыры/Нью-Рино, охранники, Кэссиди) и боевые/уличные реплики `wv_dialog.msg`, вернув живой, жёсткий каноничный сленг пустошей (без перебора в сторону школьного мата, с паритетом `dialog_female/` и `CP1251`).

---

## 8. Реестр кандидатов на интеграцию из аудита диалогов (External Mods Backlog)

> 📑 **Подробный технический паспорт каждого мода, анализ текстов и регламент доработки:** [CANDIDATE_MODS_REGISTER.md](Docs/CANDIDATE_MODS_REGISTER.md)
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








### FIX-194 [ТЕСТИРУЕТСЯ] — спасение напарников и заживление в пути (2026-12-17)
- Только Fallout2_Gameplay. Окно спасения в бою увеличено на 50%, без ослабления мгновенно смертельных попаданий. При выборе цели преимущество получает стоящая видимая угроза в дальности оружия.
- В движении на глобальной карте ГГ восстанавливает 2 HP за 6 игровых часов, до 50% максимума. Стоянка и ожидание не засчитываются; еда до 70% и полноценное лечение сохранены. Урон и меткость без изменений.
- Компиляция и статические аудиты пройдены; живой бой и поход не запускались. Точечный откат: Backups/FIX-194_travel_and_rescue/rollback.py.

### FIX-219b [ТЕСТИРУЕТСЯ] — стопки метательного оружия и бесплатное возвращение в руку (2026-12-31)
- Исправлен `gl_quick_pickup.ssl`: уникальный идентификатор используется только для отслеживания предмета на земле. Перед переносом в инвентарь восстанавливается обычный идентификатор, чтобы одинаковые копья и ножи объединялись штатно в одну стопку.
- После броска в бою добавлено отложенное автоэкипирование следующего такого оружия в пустую активную руку. Занятая рука, вторая рука, гранаты и взрывчатка не затрагиваются. Автоматическое действие не открывает инвентарь и не расходует ОД.
- Пересобран `mods/qa_phase4_input.dat` на E:. SHA-256 `4a27fcda03df5fbd495215501d297efb23b6df867a081f94f23a47aa226dc0da`, `gl_quick_pickup.int` `59679acb45551092e82446195a67BAE44018377F7C0A14323D4FD12304B52409`. Резервная копия: `Agent_Bridge/Backups/qpk_stack_fix_20261231/`.
- `test_quick_pickup.py` прошёл полностью, включая границы подбора, стены, перегруз, занятые руки, сохранение количества и проверку архива. Живой бой после правки не запускался. RELEASE_HOLD сохраняется.
