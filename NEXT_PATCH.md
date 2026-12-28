# NEXT_PATCH.md | Общий журнал UWE

```ini
PATCH_STATUS: OPEN
TARGET_VERSION: 1.1.3
BASE_RELEASE_BASELINE: 1.1.0
PREVIOUS_RELEASE: 1.1.2 (ручной pre-release)
BRANCH: main
RELEASE_OWNER: UNASSIGNED
RELEASE_HOLD: YES
LAST_UPDATED: 2026-12-28
UPDATED_BY: GPT-Dots
```

**Выпуск остановлен.** Актуальный Gameplay: FIX-198-R2 + FIX-198-NIGHT (DAT 359e63b29ff2). На 28.12.2026 независимая сверка выявила 5 расхождений stage: DAT, INI, EXE, MASTER_CHANGELOG и checksums. Stage содержит R2 DAT 9a226f3fbd79, не NIGHT; старый ZIP/EXE не утверждены. Не запускать подпись или публикацию. Исторические записи о готовности R1 отменены этой доской.

## 1. Кто за что отвечает

Таблица определяет статус. Подробности ниже описывают факты прошлых сборок. Ветка GitHub содержит журнал, локальные рабочие файлы могут опережать Git. Текущий коммит журнала не подтверждает наличие в Git игровых файлов 1.1.3.

| ID | Статус | Исполнитель | Что осталось |
|---|---|---|---|
| BASE | READY | Antigravity | Накопленные изменения до 1.1.2. Проверить перенос в оба канала при сборке. |
| FIX-197 | TESTING | Antigravity | NPC Variety v2.0 установлен. Проверить города и гулей в Гекко. |
| FIX-198-R2 | TESTING | Codex | Установлено; независимое офлайн-ревью PASS. Владелец начал живую проверку, KD/KO по всем зонам требует разбора. |
| FIX-198-NIGHT | TESTING | GPT-Dots | Gameplay DAT 359e63b29ff2; overlay/live 44/44, balance PASS, 10,751,512 model checks; Antigravity offline review complete; confirmed P2 hook conflict needs resolution; runtime test open. |
| FIX-198-P2 | TESTING | Antigravity | Изолированный P2-кандидат не внедрён; подтвердить порядок HOOK_TOHIT и закрыть cap-неоднозначность. |
| FIX-198-KD-REVIEW | PLANNED | UNASSIGNED | Фидбэк владельца: голова 60→68, глаза около 35 после падения. Проверить KD/KO по зонам до READY R2; не вносить правки без доказательств. |
| COMPANION-AI | PLANNED | UNASSIGNED | Сулик/Вик: выбор дистанции, перемещения, трата ОД. Отдельная ветка вне 1.1.3 без согласования. |
| DELIVERY | TESTING | UNASSIGNED | Назначить одного сборщика. Пересобрать метаданные, лаунчер, stage и оба пакета после приёмки. |
| SKILLS | PLANNED | UNASSIGNED | Навыки, перки, BleedoutV3 + Doctor. Вне состава 1.1.3. |

**FIX-198-R2**. [Эталон и результаты](Agent_Bridge/Balance_Master_2026/GPT/V32_Rev2/RESULTS_RU.md) и [задание на проверку](Agent_Bridge/Balance_Master_2026/GPT/V32_Rev2/ANTIGRAVITY.md). Gameplay DAT 9a226f3fbd79, внешние checksums.json 4cd1783dc15d. INI без новых ключей. До пересборки проверка --stage должна показать расхождение.

**FIX-198-NIGHT**: [candidate and audit](Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/). R2 is the historical baseline (DAT 9a226f3fbd79); current Gameplay DAT 359e63b29ff2, INT ea90c925449f, INI 6fd292e8a45c, checksums 821e33565052. Stage/ZIP/EXE remain stale. R2 acceptance is a required dependency, not automatically closed when ownership moves to NIGHT. TESTING: offline gates passed; see [RESULTS_RU.md](Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/RESULTS_RU.md), [independent review assignment](Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/ANTIGRAVITY.md) and [reproducible model](Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/independent_model.py). Antigravity offline review completed; see [REVIEW_ANTIGRAVITY.md](Agent_Bridge/Balance_Master_2026/GPT/V32_Night_Dot/REVIEW_ANTIGRAVITY.md). P2 not deployed; in-game verification still open.

**Новая передача 28.12.2026:** [единый отчёт и задание для Astra / Antigravity](Docs/PLAYTEST_20261228_HANDOFF.md). Сохранять текущую оптику по решению владельца. KD/KO и companion AI — отдельные наблюдения игрока, не подтверждённые дефекты. HOLD=YES.

## 2. Правила работы из нескольких чатов

1. Сначала прочитать этот файл и §0 Fallout.md. Проверить `git status --short --branch`, `git fetch origin main`, `git rev-list --left-right --count HEAD...origin/main`. При расхождении изучить diff. На чистой ветке при отставании допустим `git merge --ff-only origin/main`. На общей грязной копии не применять pull, reset, clean, stash или force-push. Если связи нет, отметить локальный статус.
2. Перед изменением указать ID, исполнителя и область файлов. Один автор на модуль. Перечитать запись перед сохранением. При занятом пути согласовать передачу, при изменившемся исходнике остановить перезапись. Проверяющий читает и сообщает выводы. Только сборщик меняет общие release-метаданные при выпуске.
3. Статусы идут от PLANNED через IMPLEMENTING и TESTING к READY. Для READY нужны проверенный артефакт, результаты тестов и приёмка владельца для игровых правок. При изменении артефакта вернуть TESTING. RELEASED ставится после подтверждённой доставки. Отложенное без файлов не блокирует выпуск. Уже установленное нельзя исключить одной сменой статуса.
4. После работы обновить свою строку, §0 Fallout.md, новые пути, ключи INI и текст для игроков. Для игровых правок также PATCHES_REGISTRY.md и MASTER_CHANGELOG.md. В [PATCH_INPUTS.json](Docs/PATCH_INPUTS.json) зафиксировать ID и SHA-256 изменённых входов относительно release_baseline.json. null означает отсутствие в составе установщика. Не принимать хэши автоматически. Для общих файлов согласовать всех затронутых владельцев.
5. Синхронизация Git только в разрешённой области. Сверить точный список и diff, коммитить по явным путям, не добавлять чужие изменения. Перед push перечитать удалённую ветку, после проверить SHA. Не переносить ключи, сейвы, бэкапы, локальные сборки. Другие ветки не сливать автоматически.

### 2.1 Межчатовая передача и GitHub

- Общий источник статуса для Astra/Codex, Dot и Antigravity: NEXT_PATCH.md + Docs/PATCH_INPUTS.json, далее §0 Fallout.md и реестры. Не заводить отдельный конкурирующий план в чате. Перед задачей проверить актуальный удалённый коммит, локальные изменения, владельца/пути и предшествующие FIX. При offline пометить LOCAL_ONLY и не обещать синхронизацию.
- После каждого значимого изменения: ID, агент, дата/UTC, входные и выходные SHA-256, артефакты и тесты, что осталось, статус приёмки. Синхронизировать разрешённые журналы и собственные доказательства одним проверенным коммитом; прочитать удалённый коммит после push. Игра и бинарные пакеты хранятся локально; запись в Git не подтверждает наличие DAT/EXE на сервере. Не загружать ключи, сейвы, оригинальные игровые данные, бэкапы или несогласованные изменения.
- Переход владения файлом между FIX не закрывает предыдущую задачу. Все IMPLEMENTING/TESTING задачи текущего окна блокируют выпуск до READY; PLANNED вне состава (например SKILLS) не блокирует. R2 и NIGHT принимаются отдельно, приёмка совокупного DAT обязательна.
- Только один сборщик по явной команде владельца сводит все входы, сверяет дельту от BASE_RELEASE_BASELINE, собирает оба канала из одного stage, проверяет изменения и обратную совместимость. Никакого автоматического снятия HOLD; публикация только после согласования владельцем.
- Важно: publish_update.py и старый CMD пока не вызывают check_patch_board.py --release автоматически. Запускать их до всех гейтов запрещено. --stage сравнивает метаданные; физические staged files проверяет отдельный release_staging.py verify. Встроить fail-closed вызов до подписи при следующей работе над DELIVERY.

## 3. Проверка и выпуск

- `py -B tools/check_patch_board.py` проверяет журнал и список входов без игры. `--stage` сверяет с локальным allowlist и manifest. На машине без локального кандидата расхождение означает, что stage нельзя использовать для выпуска.
- `--release` дополнительно требует OPEN, снятого HOLD, назначенного сборщика и READY для каждого входа. Это обязательная отдельная проверка регламента. Она не перехватывает команды подписи и не доказывает совпадение бинарников с исходниками.
- «Собери» означает локальную подготовку. Публикация, подпись, запуск игры и лаунчера требуют отдельного разрешения. Пока HOLD=YES, выпуск запрещён. После согласования состава назначить RELEASE_OWNER, проверить изменения относительно эталона и смежные файлы в одном DAT. При нерешённых задачах оставить HOLD.
- Сверить CHANGELOG_2026.txt, карточки и переводы, version.json, checksums.json, setup_script.iss, release_defaults, GAMEPLAY_DEFAULTS, spec, ручную миграцию INI. Пересобрать EXE при изменении встроенных данных. Выполнить release_staging.py review, prepare, verify, engine_full_audit.py, deep_balance_audit.py, test_update_signatures.py, test_updater_resume.py и test_release_stage.py. При обновлении входов повторить проверку журнала.
- После приёмки снять HOLD, выполнить `py -B tools/check_patch_board.py --release`. Ненулевой код блокирует выпуск. Для FULL сверить онлайн manifest.json, patch_core, EXE и ручной ZIP из одного stage через tools/publish_update.py. Проверить обновление и откат с сохранением пользовательских INI. Для отдельного MOD проверить структуру каталогов отдельно. Ручной ZIP FULL ожидает Fallout2_Gameplay или Fallout2_HD.
- Записать версию, дату, подтверждение каждого канала, SHA артефактов и известные ограничения в [архив](Docs/PATCH_ARCHIVE.md). При частичной доставке сохранить OPEN и отметить каналы. После завершения сохранить снимок входов и отметить RELEASED. Для новой задачи открыть следующую версию с HOLD=YES, перенести незавершённое и учесть накопленные входы. Базу не менять при каждом патче.

## 4. Состояние до Revision 2

- **Накопленные правки `v1.1.2` (`E:\Games\Fallout2_Ultimate`, `launcher_nextgen`):** индикатор версии в лаунчере, `Music 44.1 kHz`, `AG-01` / `AG-16` / `G03` / `B4` / `FIX-196` (были включены в предварительный `v1.1.3`).
- **`FIX-197` · NPC Variety v2.0 (`Antigravity`, 2026-12-28, собрано и проверено):**
  - Перенесено `27` спрайтов Black Isle (`2004` `.FRM`, `critters.lst = 189` строк `0..188`) из `Mutants Rising v1.0.1` (`nfchld -> nfchl2`), исправлена утечка человеческих спрайтов Соноры на гулях Гекко, расширено покрытие до `100+` скриптов массовки по `40+` картам (`NV_MAPS6`), удалён теневой дубль `gl_npc_variety.int` из `turn07_gameplay_fixes.dat` (`67087e9f07ff`), включён `AdaptiveCap=1`, `KeepClassicPct=20`, `VarietyKeepPct=20`.
  - Проверки: `test_npc_variety_pools.py PASS` (82 FID, 11 карт), `engine_full_audit.py 44/44`.
- **`FIX-198` · Баллистика V3.2 Final (`Antigravity`, по модели `GPT V32_Final`, 2026-12-28, собрано и проверено):**
  - В `gl_combat_ballistics.ssl` внедрён переключаемый `[AimedV32]` (`Enabled=1`, откат `0` -> `FIX-196`): 10 профилей классов (`melee/throw/hand/smg/buck/slug/long/scope/heavy/bozar`), `G11/G11E -> long`, `Bozar -> bozar`, рампа `Scope Range (perk 64)` на `d <= 16` без скачка `7->8`, единый `HAND` без наложения `near_mod`/`f193_hit`, независимые потолки головы/конечностей, `DAM_KNOCKED_OUT` vs `DAM_KNOCKED_DOWN`, `tile_light`, честный `legal`-гейт до `1–2%`.
  - Сверка: `173` строки `catalog.csv` и `16 074/16 074` строк `comparison.csv` (`0` расхождений).
- **Старый кандидат `v1.1.3`, подпись приостановлена:**
  - `version.json`, `checksums.json`, `mods_data.js`, `CHANGELOG_2026.txt` и все 3 копии `Fallout2_NextGen_Launcher.exe` (`25c0c187196f`) обновлены; `release_staging.py review/prepare/verify` (`2868` файлов) и `publish_update.preflight()` пройдены.
  - Ручной накопительный патч `E:\Projects\Fallout2_Dist\Patch_UWE_v1.1.3_Manual.zip` (`196 395 383` Б) собран и проверен (`ParseFile`: `0` ошибок `apply_patch.ps1`).

## 5. [NEW FILES & INI] Новые файлы, ассеты и миграции INI (обязательно для сборки патча)
- `mods\combat_ballistics.ini` (`[AimedV32]`): добавлены `Enabled=1`, `CurveScalePct=100` (обновлено в `mods/`, `E:\Games\...\mods\` и `installer\release_defaults\Fallout2_Gameplay\mods\`).
- `mods\npc_variety.ini` (`[General]`): добавлены `AdaptiveCap=1`, `VarietyKeepPct=20`, обновлены `KeepClassicPct=20`, `PerModelCap=0`; `npc_variety.ini` добавлен в `GAMEPLAY_DEFAULTS` (`updater.py`, `.spec`, `publish_update.py`) и `installer\release_defaults\Fallout2_Gameplay\mods\`.
- `Fallout2_Gameplay/mods/npc_variety.dat`: добавлены 2004 `.FRM` (27 моделей Black Isle из `Mutants Rising`, строки `162..188` в `critters.lst`).

---

## 6. [PLAYER CHANGELOG DRAFT] Заготовки текста для игроков (`CHANGELOG_2026.txt` / лаунчер)
- Оптика помогает точнее стрелять вдаль. По противнику без сознания попасть проще. На предельной дистанции у пистолетов и пулемётов шанс попасть в глаза снижается плавнее. Убраны лишние 2% при прицеливании.
- Разнообразие массовки V2.0: добавлены 27 моделей персонажей из Mutants Rising, расширено покрытие до 100+ скриптов жителей, охраны и банд на 40+ городских картах, исправлены человеческие модели у гулей Гекко и включён равномерный подбор без толп одинаковых клонов.
- Исправлено подключение архивов модификаций в mods_order.txt: все DAT-модули игры загружаются полностью и без пропусков.
