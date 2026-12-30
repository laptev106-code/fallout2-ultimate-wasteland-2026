# Генеральная карта релиза: Перевод QA-сборки в основную, автообновление и сборка инсталлятора

> Дата: `2026-12-16` · Статус: `УТВЕРЖДЕНО К РЕАЛИЗАЦИИ`  
> Источник новой основной сборки: `E:\Games\Fallout2_QA_Recheck_20261215` -> становится `E:\Games\Fallout2_Ultimate`  
> Мастер-репозиторий исходников и скриптов сборки: `E:\FALLOUT Ult pjt`  
> Выходной дистрибутив: `E:\Projects\Fallout2_Dist\Setup_Fallout2_Ultimate_2026.exe` (+ `.bin`)

---

## 0. Инженерная проверка решения: почему прямой переход на QA-сборку верен

1. **Оба профиля полноценны и автономны:** в `E:\Games\Fallout2_QA_Recheck_20261215` лежат полные независимые папки `Fallout2_Gameplay` и `Fallout2_HD` (без симлинков и junction-связей). Оба профиля уже проходят `tools/engine_full_audit.py` на **46/46 GREEN** (включая `L8_CANON_ISOLATION` в `HD`).
2. **Все последние фиксы уже собраны в одном месте:**
   - `FIX-169` + **Медицина V2** (`qa_medicine_nagor_revive.dat` `50 025` Б, `qa_ecCo_apcost_fix.dat` `3 449` Б, `companion_revive.ini`, `survival_rest.ini`);
   - **NPC Variety NV5** (`npc_variety.dat` `4 786 310` Б — убраны жители Убежища 13/8 из Дыры, добавлена однократная миграция сейвов);
   - **Модок и Ферма Призраков** (`FIX-151` / `FIX-159` в `ecco_top_compat.dat` `268 157` Б);
   - **Фаза 3 и Фаза 4 баланса/интерфейса/голов** (`qa_balance_phase3.dat`, `qa_dyn_blk.dat`, `qa_phase4_fidgets.dat`, `qa_phase4_input.dat`, `tray_head_fix.dat`);
   - **Английские оверлеи** (`english_female_dialog_fix.dat`, `english_intro_captions_fix.dat`);
   - **Все 57 слотов личных сохранений** уже находятся в `Fallout2_Gameplay\DATA\SAVEGAME` (останутся в рабочей игре и автоматически исключаются из инсталлятора и патчей).
3. **Запас места на дисках:** на `E:\` свободно **`138.92 ГБ`** (диск `C:` не затрагивается). Переименование папок на одном томе `E:\` выполняется мгновенно и атомарно, а прежняя `Fallout2_Ultimate` сохраняется целиком как `E:\Games\Fallout2_Ultimate_Legacy_20261216` на случай любого отката.

---

## Этап 1. Синхронизация исходников и реестров в `E:\FALLOUT Ult pjt`

1. **Распаковка исходников Медицины V2 в `tools\`:**
   - Перенести из `Agent_Bridge\MedicineV2_QA_20261216\MedicineV2-QA-source-and-verification.zip` в `E:\FALLOUT Ult pjt\tools\`:
     - `tools\gl_companion_revive.ssl`
     - `tools\gl_survival_rest.ssl`
     - `tools\_pbs_fork\gl_pbs_healing_skills.ssl`
     - `tools\_pbs_fork\gl_pbs_apcost.ssl`
     - `tools\medicine_v2_messages.py`
     - `tools\pack_qa_medicine_revive.py`
   - Контрольная перекомпиляция через `tools\compile.exe`: убедиться в 100% побайтном совпадении всех 4 `.int` с файлами в `qa_medicine_nagor_revive.dat` и `qa_ecCo_apcost_fix.dat`.
2. **Проверка микро-рывка нокаута (`EVENT_TYPE_KNOCKOUT` в движке):**
   - Из-за `KnockoutTime=35` в `ddraw.ini` внутренний таймер движка через `5–20` сек после короткого боя вызывает `_dude_standup`. Проверить в коротком тесте (или включить в `gl_companion_revive.ssl` частоту `set_global_script_repeat(1)` только на время, пока на карте есть лежащий напарник, с возвратом на `10` в обычном режиме), чтобы исключить секундный рывок анимации.
3. **Актуализация документации и журналов:**
   - Перенести запись Медицины V2 из конца `Fallout.md` (строка 1283) в **Секцию 0 (Live Sync Log)**, обновить `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md` и сгенерировать свежий `CHANGELOG_2026.txt`.

---

## Этап 2. Доработка лаунчера и включение подписанных автообновлений

1. **Фикс критического бага путей Windows `8.3` / кириллицы в [updater.py](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/updater.py):**
   - В `LauncherUpdater.__init__` и в начале `install(up, root, stage, m)` нормализовать `root = Path(root).resolve()` и `stage = Path(stage).resolve()`.
   - Это закрывает падение `ValueError: '...Геннадий...' is not in the subpath of '...6A9E~1...'` на строке `backup.relative_to(root)` у пользователей с русскими именами папок/учётных записей.
2. **Обновление списков конфигов и изоляции профилей:**
   - В [updater.py](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/updater.py#L637-L641) добавить `"mods/survival_rest.ini"` и `"mods/companion_revive.ini"` в список бэкапа настроек перед обновлением лаунчера.
   - В [main.py](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/main.py#L185) дополнить `canon_excluded` геймплейными пакетами (`qa_ecco_apcost_fix.dat`, `qa_balance_phase3.dat`, `qa_dyn_blk.dat`, `qa_phase4_input.dat`, `tray_head_fix.dat`), оставив `qa_phase4_fidgets.dat` разрешённым для `Fallout2_HD` (фикс анимации головы Хакунина).
   - Прогнать `py tools/test_update_signatures.py` (**20/20 PASS**) и `py tools/test_updater_resume.py` (**8/8 PASS**).
3. **Выпуск и привязка криптографического ключа автообновлений (Ed25519):**
   - Сейчас в [update_trust.py](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/update_trust.py) стоит `PUBLIC_KEYS_HEX = ()`, из-за чего сетевые обновления отключены.
   - Сгенерировать закрытый ключ владельца `Ed25519` в формате зашифрованного `PKCS#8 PEM` (с паролем владельца) и сохранить его **строго вне папок проекта и игры** (например, `D:\Fallout2_Release_Keys\release_signer_ed25519.pem`).
   - Вписать его 32-байтный публичный ключ (`64` hex-символа) в `PUBLIC_KEYS_HEX` в [update_trust.py](file:///E:/FALLOUT%20Ult%20pjt/launcher_nextgen/update_trust.py).
4. **Сборка чистового `Fallout2_NextGen_Launcher.exe`:**
   - Собрать через `Fallout2_NextGen_Launcher.spec` (`excludes=['System']`, иконка `assets/vault13_icon.ico`, вшитый публичный ключ Ed25519, 6 иллюстрированных ТВ-каналов Pip-Boy `FIX-166..168`, карточка и тумблер `[ТЕСТИРУЕТСЯ]` для `survival_medicine_revive`).

---

## Этап 3. Перевод QA-сборки в основную `E:\Games\Fallout2_Ultimate`

1. **Очистка корня QA от временных артефактов полигона:**
   - Переместить из `E:\Games\Fallout2_QA_Recheck_20261215` в отдельный архив `E:\Games\Fallout2_QA_Artifacts_20261216\`:
     `MedicineV2_Runtime\`, `staging\`, `Backups\MedicineV2_*`, `baseline_sha256.json`, `hd_baseline_sha256.json`, `PHASE4_*`, `PROMPT_*`, `qa_runtime_delta.json`, `QA_TECHNICAL_RECHECK_RESULTS.json`.
   - Удалить временные `*.bak` (`ddraw.ini.bak`, `f2_res.ini.bak`, `fallout2.cfg.bak`) внутри `Fallout2_Gameplay` и `Fallout2_HD`.
2. **Атомарная ротация папок на диске `E:\` (при закрытой игре и лаунчере):**
   - `E:\Games\Fallout2_Ultimate` -> `E:\Games\Fallout2_Ultimate_Legacy_20261216`
   - `E:\Games\Fallout2_QA_Recheck_20261215` -> `E:\Games\Fallout2_Ultimate`
3. **Комплектация корневой инфраструктуры `E:\Games\Fallout2_Ultimate\`:**
   - Установить свежесобранный `Fallout2_NextGen_Launcher.exe` и чистую папку `launcher_nextgen\ui\*` (+ пресеты ReShade, без исходников `main.py`/`*.spec`).
   - Перенести и **актуализировать `balance_presets\`**: обновить `balance_presets\rework_2026\` конфигами и `ecco_top_compat.dat` из новой `Fallout2_Gameplay`, чтобы переключение пресета баланса никогда не откатывало Медицину V2 и Модок.
   - Разложить актуальную корневую документацию (`README.md`, `CREDITS.md`, `MASTER_CHANGELOG.md`, `PATCHES_REGISTRY.md`, `ENGINE_AUDIT_PROTOCOL.md`, `FALLOUT_LORE_CANON.md`, `PROJECT_MAP.md`, `PRODUCT.md`, `Fallout.md`, `LAUNCHER_ARCHITECTURE_MAP.md`, `CHANGELOG_2026.txt`, `Docs\*`) и ярлык/батник запуска.
   - Пересчитать и синхронизировать `checksums.json` (в корне `E:\Games\Fallout2_Ultimate\checksums.json` и в `E:\FALLOUT Ult pjt\launcher_nextgen\checksums.json`) по всем актуальным файлам обоих профилей.
   - Записать базовый релизный `version.json` (например, `1.1.0`) и инициализировать эталонный снимок `release_baseline.json` через `tools/publish_update.py --init-baseline`, от которого будут строиться все будущие дельта-обновления.

---

## Этап 4. Сквозная проверка сборки и боевая репетиция автообновления

1. **Инженерный аудит обоих профилей новой `E:\Games\Fallout2_Ultimate`:**
   - `py tools/engine_full_audit.py --root "E:\Games\Fallout2_Ultimate"` -> **46/46 GREEN** в `Fallout2_Gameplay` и **46/46 GREEN** в `Fallout2_HD`.
   - `py tools/test_npc_variety_pools.py --profile "E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"` -> **PASS**.
   - `py tools/verify_engine_launch.py` на обоих профилях + запуск `Fallout2_NextGen_Launcher.exe` (проверка Integrity Doctor = `OK`, переключения профилей `Gameplay`/`HD`, языков `RU`/`EN` и сохранности всех 57 сейвов).
2. **Обязательный живой тест автообновления (End-to-End на тестовой копии):**
   - Поднять локальный HTTP-стенд (`127.0.0.1`) и тестовую клиентскую копию версии `1.1.0`.
   - Сформировать и подписать закрытым ключом Ed25519 тестовое обновление `1.1.1` (включающее патч `.dat`/`.msg` и обновление самого `Fallout2_NextGen_Launcher.exe`) через `publish_update.py` + `sign_update_manifest.py`.
   - Проверить в реальном процессе лаунчера: обнаружение `1.1.1` -> докачка -> проверка подписи Ed25519 -> создание `Backups/pre_update_v1.1.0_to_v1.1.1.zip` -> атомарная установка файлов и самозамена `.exe` -> сохранение `SAVEGAME` и `launcher_config.json` -> переход `version.json` на `1.1.1`.
   - Отдельно проверить отказ при поддельном/неподписанном манифесте.

---

## Этап 5. Сборка релизного инсталлятора `Setup_Fallout2_Ultimate_2026.exe`

1. **Обновление [setup_script.iss](file:///E:/FALLOUT%20Ult%20pjt/installer/setup_script.iss):**
   - Обновить версию (`MyAppVersion`, `VersionInfoVersion`, `VersionInfoProductVersion`) под актуальный релиз `v1.1.0` (`FIX-169 / Medicine V2`).
   - Проверить фильтры `Excludes`: гарантировать, что ни один из 57 слотов `DATA\SAVEGAME\SLOT*`, `slotdat.ini`, `launcher_config.json`, `Backups\*`, `*.log`, `*.bak` не попадает внутрь инсталлятора.
2. **Компиляция через Inno Setup 6 (`ISCC.exe`):**
   - Собрать `E:\Projects\Fallout2_Dist\Setup_Fallout2_Ultimate_2026.exe` (+ `.bin`-том).
3. **Финальная проверка распакованного дистрибутива:**
   - Выполнить чистую тестовую распаковку/установку на `E:\` в пустую директорию.
   - Сверить `100%` контрольных сумм `checksums.json`, отсутствие пользовательских сейвов, холодный старт лаунчера и обоих профилей игры (`Gameplay` и `HD`).
