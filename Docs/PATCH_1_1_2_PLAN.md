# План выпуска патча `v1.1.2` (по результатам аудита `RC195` от `2026-12-27`)

> **Статус:** ГОТОВО К СБОРКЕ И ЖИВОЙ ПРИЁМКЕ ДОМА (игровые файлы на рабочем ПК не менялись).  
> **База сравнения:** чистая установка `UWE 1.1.1 RC195` (`C:\AI\Fallout2_Ultimate\Fallout2_Gameplay`, `version.json: 1.1.1`).  
> **Цель:** доставить лёгкий дельта-патч **`v1.1.2`** всем игрокам с `v1.1.1` через штатное автообновление лаунчера (без перекачки 3 ГБ).

---

## 0. Главный вывод по автообновлениям (`launcher_nextgen/updater.py`)

Механизм автообновлений **уже рабочий** — менять его архитектуру у текущих игроков `v1.1.1` не требуется:
- Лаунчер стучится на `https://github.com/laptev106-code/fallout2-ultimate-wasteland-2026/releases/latest/download/manifest.json`.
- В `launcher_nextgen/update_trust.py` вшит боевой публичный ключ **Ed25519** (`TEST_ONLY = False`, `aa048e5c815caf17a14a0a199518ba1752faa1b3c28533fcb1167d9f434411c6`).
- **Причина текущего `HTTP 404`:** единственный релиз на GitHub сейчас — **Pre-release** (`v1.1.1-rc195-mod-beta`, в нём нет `manifest.json`, только `README_RU.md`, `Setup_UWE_RC195_MOD_Beta.exe`, `Setup_UWE_RC195_MOD_Locale.exe`, `SHA256SUMS.txt`). GitHub `/releases/latest` игнорирует pre-release.
- **Решение:** опубликовать **обычный (НЕ pre-release)** релиз **`v1.1.2`** на GitHub Releases с `manifest.json`, подписанным домашним приватным ключом Ed25519 (срок действия ≤ 180 дней). Все игроки с `v1.1.1` увидят `1.1.2 > 1.1.1` и обновятся автоматически с бэкапом и сохранением сейвов.

### Важное ограничение `updater.py` (функция `managed_mod`)
Напрямую через `manifest.json` обновляются только `.dat`, `.int`, `.msg`, `.lip` в `mods/` и сам `Fallout2_NextGen_Launcher.exe`.  
Поэтому перенос WAV, правки `.ini` и чистку устаревшего `qa_dyn_blk.dat` должна выполнить **одноразовая миграция внутри обновлённого `Fallout2_NextGen_Launcher.exe`** при первом запуске `v1.1.2` (с бэкапом и без сброса разрешения/мыши/пользовательских настроек).

---

## 1. Боевая система и баланс (`Fallout2_Gameplay`, дельта-архивы `.dat`)

В `RC195` лежат старые хэши:
- `combat_ballistics.dat`: `5b3062fd8d46`
- `ecco_top_compat.dat`: `3d1f37b88171`
- `party_equip.dat`: `daba93fbb0c3`
- `combat_ballistics.ini`: `76651fc61081` (нет секции `[ProneEyes]`)

В **`v1.1.2`** включаем:
1. **`FIX-195` (`tools/_uwe_1_1_2_build/candidate_1_1_2/artifact_map.json`):**
   - `ecco_top_compat.dat` ← `scripts\gl_rpg26.int` (`f1415f2fa6c1`, `AG-01`: порядок хуков Харизмы, `2620/2620` проверенных пар);
   - `party_equip.dat` ← `scripts\gl_party_equip.int` (`5b4d180a71b9`, `G03`: выбор оружия напарником);
   - `combat_ballistics.dat` ← `scripts\gl_pbs_critical_table.int` (`a712e20f00ed`, кандидат `B4` — *см. решение №2 ниже*).
2. **`FIX-196` (поверх `FIX-195`):**
   - `combat_ballistics.dat` ← `scripts\gl_combat_ballistics.int` (`cb2e57227369` — не-ноль в глаза по органике даже в темноте/на дистанции + резкий бонус по цели с `CRITTER_IS_PRONE`);
   - в `mods\combat_ballistics.ini` дописать секцию `[ProneEyes]` (*см. решение №1 ниже про `EyeMinClose=5` vs `3`*).
3. **Заметка по `qa_medicine_nagor_revive.dat`:** в `RC195` стоит `2d45959e7026` (чистая база), в `E:` — `9ed82557a259` (`AG-09`/`AG-15`). Решить отдельно перед сборкой `1.1.2`, входит ли в релиз.

---

## 2. Критический баг: музыка 44.1 кГц (998.7 МБ мёртвым грузом)

Найдено на чистой установке `RC195` (`C:\AI\Fallout2_Ultimate\Fallout2_Gameplay`):
- **31 файл `.wav`** (`44100 Hz, 2ch, 16-bit`, суммарно **998.7 МБ**, например `01hub.wav` = `42 937 856` B) лежат **в корне `Fallout2_Gameplay\`**, а НЕ в `data\sound\music\`.
- В `data\sound\music\` лежат только **31 сжатый `.acm`**.
- В `fallout2.cfg` указано `music_path1=data\sound\music\`, `music_path2=data\sound\music\`.
- В `ddraw.ini` стоит **`[Sound] AllowDShowSound=0`**.
- **Итог:** игра крутит старые `.acm`, а гигабайт студийных `.wav` не используется.

**Что сделать в `v1.1.2`:**
- В одноразовой миграции `Fallout2_NextGen_Launcher.exe`: перенести `*.wav` из корня `Fallout2_Gameplay\` в `data\sound\music\` (0 МБ лишнего трафика в патче!) и выставить `[Sound] AllowDShowSound=1` в `ddraw.ini`.
- В `installer/setup_script.iss` (для новых загрузок): исправить путь распаковки WAV сразу в `data\sound\music\` и `AllowDShowSound=1`.

---

## 3. Миграция INI и чистка мусора в `Fallout2_NextGen_Launcher.exe`

- `mods\combat_ballistics.ini`: безопасно добавить секцию `[ProneEyes]` без сброса пользовательских параметров.
- `mods\gl_highlighting.ini`: сейчас в `RC195` стоят **`Doors=0`**, **`Scenery=0`**, **`EmptyContainers=1`**, **`EmptyCorpses=1`**, **`SkipEmpty=0`** — привести в соответствие с описанием (*см. решение №3 ниже*).
- `mods\tactical_encounters.ini` и `mods\smooth_arrow.ini`: исправить побитую кодировку комментариев (UTF-8 → кракозябры).
- Удалить неиспользуемый `mods\qa_dyn_blk.dat` (уже выведен из `mods_order.txt` в `FIX-188`).
- Обновить `checksums.json` под новые хэши `v1.1.2`, чтобы кнопка «Проверка целостности» не ругалась на патч.

---

## 4. Обновление текстов, цифр и описаний в лаунчере и чейнджлоге

Точные найденные места на `RC195` (`launcher_nextgen/ui/`):
- **`js/mods_data.js`:**
  - `L12–L13`: `v1.1.1` → `v1.1.2`;
  - `L396, L400`: проверить и выровнять **`44 рецепт`** — в `rpu_y_ecco.dat` → `config\pbs_craft.ini` фактически **42 секции (`[Main]` + 41 `[Recipe ...]`)**; сверить, есть ли ещё 3 рецепта в других `.dat`;
  - `L492`: исправить обрыв строки **`sFall .`** (выпал номер версии);
  - `L582–L583`: `v1.1.0` → актуальный статус/версия;
  - `L700, L704`: обновить *«глаза ограничен 1–3 гексами» / «глаза 1–3 гекса»* под **`FIX-196`** (минимальный шанс в глаза даже в темноте/на дистанции + резкий бонус по сбитой с ног / вырубленной цели);
  - `L890, L1004, L1008`: обновить пометки `[В ПЛАНАХ v1.1]` (перенести актуальное в `v1.2`).
- **`index.html`:**
  - `L119`: `<span id="update-version-badge">v1.1.1</span>` → `v1.1.2`;
  - `L157`: сверить `44 рецепт` с фактическим числом в `pbs_craft.ini`;
  - `L226`: выровнять комментарий и описание подсветки под фактический `gl_highlighting.ini`.
- **Чейнджлог `README_RU.md` / описание релиза:**
  - Убрать прямое противоречие про лечение в дороге: в `mods/survival_rest.ini` активно **`[TravelRecovery] Enabled=1, CapPct=50, HoursPerTick=6, HpPerTick=2`** (`+2 HP / 6 ч` до `50%`), а в Разделе II п.3 осталась устаревшая строка *«переходы по карте больше не лечат (0 HP)»*.
  - Сверить версию `EcCo` (`0.9.9` в чейнджлоге vs `1.0.0 hf1` в `README.md`).
  - Отметить, что `NumPathNodes=4` **реально присутствует** (в `f2_res.ini:119`), а `fallout2.exe` имеет флаг `LAA (0x0020)`, `ddraw.dll` = `sFall 5.1.5.1`, `TimeLimit=-3`, `armored_talking_heads_speech.dat` = `5 486` записей.
  - Уточнить, что `Fallout2_Gameplay` по умолчанию использует `ddraw.ini [Graphics] Mode=6` (windowed borderless `1280×720`), а не эксклюзивный `Mode=4`.

---

## 5. Три решения владельца перед финальной сборкой `v1.1.2` дома

1. **`EyeMinClose` в `combat_ballistics.ini`:** оставить `5%` (как сейчас в коде `FIX-196`) или выставить `3%`?
2. **`B4` (`gl_pbs_critical_table.int` `a712e20f00ed`):** включать в релиз `v1.1.2` или оставить чистую модель `A` из `RC195`?
3. **Подсветка `gl_highlighting.ini`:** включить `Doors=1, Scenery=1` (как обещано в описании) или оставить `0` и поправить описание?

---

## 6. Чеклист сборки и выпуска `v1.1.2` дома

1. Закрыть 3 решения выше, внести правки в лаунчер (миграция WAV/INI + тексты `mods_data.js` / `index.html`) и инсталлятор (`setup_script.iss`).
2. Пересобрать `Fallout2_NextGen_Launcher.exe` и `.dat`-архивы (`FIX-195` + `FIX-196`).
3. Прогнать `engine_full_audit.py` (`44/44`), `deep_balance_audit.py`, `verify_1_1_2.py` + **живой бой в игре** (`FIX-196`, перенос WAV / реальное звучание музыки 44.1 кГц, проверка `checksums.json`).
4. Подписать `manifest.json` (`game_version: "1.1.2"`) **офлайн приватным ключом Ed25519**.
5. Опубликовать **обычный релиз `v1.1.2`** (НЕ `Pre-release`!) на GitHub Releases с `manifest.json` и патч-файлами.
6. Проверить обновление с чистой копии `v1.1.1` в один клик (убедиться, что сейвы и личные настройки не тронуты, музыка WAV переехала и играет).

---

## 7. Что НЕ входит в `v1.1.2` (отложено в `v1.2`)

См. `PR #1` (`Docs/CANDIDATE_MODS_REGISTER.md` §2.4):
- **Немагическое улучшение оружия** через физические модули/детали (приоритет №1 для `v1.2`);
- лестница навыков Ремонт/Наука для `Lootable Armor`;
- открытие рецептов крафта через NPC-учителей (`Mr. Fixit`);
- компактные RPG-сценки под навыки.

---

## 8. ХЭНДОФФ ДЛЯ ДОМАШНЕГО ЧАТА (Antigravity / GPT-Dots) — статус на 2026-12-27 вечер

### Что уже СДЕЛАНО с рабочего ПК
1. **Опубликован ручной хотфикс-патч (GitHub Pre-release, НЕ `latest`, автообновление не сломано):**
   - Релиз: https://github.com/laptev106-code/fallout2-ultimate-wasteland-2026/releases/tag/v1.1.2-manual-hotfix-2026-12-27
   - Прямая ссылка (`HTTP 200`): https://github.com/laptev106-code/fallout2-ultimate-wasteland-2026/releases/download/v1.1.2-manual-hotfix-2026-12-27/Patch_UWE_1_1_2_Manual_Hotfix.zip
   - Размер: `381 778` B · SHA-256: `47089ac16327d74fa5cdaa8e8108aac91102fe6ca2ecbb05d0cd494be3237ac5`
   - Внутри (`payload/` + `Apply_Patch.bat` + `apply_patch.ps1`):
     - `combat_ballistics.dat`: `62d321bac98f` (`FIX-195 B4` `a712e20f00ed` + `FIX-196` `cb2e57227369`);
     - `combat_ballistics.ini`: с секцией `[ProneEyes]` (`8e6bf2678471`, CRLF);
     - `ecco_top_compat.dat`: `2f0440523b2e` (совпадает с `artifact_map.json`);
     - `party_equip.dat`: `96b5fb5f991f` (совпадает с `artifact_map.json`);
     - перенос 31 `.wav` (`998.7 МБ`) из корня `Fallout2_Gameplay\` в `data\sound\music\` + `AllowDShowSound=1` в `ddraw.ini`;
     - карантин `mods\qa_dyn_blk.dat` в `Backups\`.
   - `Fallout2_NextGen_Launcher.exe` и `version.json` **специально оставлены `1.1.1`**, чтобы официальный релиз `v1.1.2` прилетел сверху через автообновление.
2. **Этот же патч УЖЕ установлен локально на рабочем ПК** (`C:\AI\Fallout2_Ultimate`, бэкап: `Backups\pre_hotfix_195_196_20261227_201357`).
3. **Готова обложка для Boosty** (в стиле Fallout 2, Убежище 13, `PATCH 1.1.2 / HOTFIX` на ЭЛТ-мониторе) — сохранена на рабочем ПК в `C:\AI\boosty_patch_1_1_2.jpg`.

### Что НУЖНО СДЕЛАТЬ ДОМА (Antigravity / GPT-Dots)
1. Смержить **PR #1** (идеи на `v1.2` из Megamod, в `v1.1.2` НЕ включать!) и **PR #2** (этот план).
2. Закрыть 3 решения из §5 (`EyeMinClose=5` vs `3`, оставить ли `B4` в финале `v1.1.2`, `Doors=1/Scenery=1` в `gl_highlighting.ini`).
3. Обновить тексты и цифры в `launcher_nextgen/ui/js/mods_data.js` и `index.html` (см. §4), встроить одноразовую миграцию в `Fallout2_NextGen_Launcher.exe` (перенос 31 `.wav` → `data\sound\music\`, `AllowDShowSound=1`, `[ProneEyes]`, чистка `qa_dyn_blk.dat`, кодировка комментов в `tactical_encounters.ini`/`smooth_arrow.ini`).
4. Пересобрать `Fallout2_NextGen_Launcher.exe` + `checksums.json` + `.dat` (с учётом решения по `B4`/`EyeMinClose`), поправить путь WAV в `installer/setup_script.iss`.
5. Прогнать `tools/release_staging.py`, `engine_full_audit.py` (`44/44`), `deep_balance_audit.py` + **живой бой**.
6. Подписать `manifest.json` (`game_version: "1.1.2"`) через **`tools/sign_update_manifest.py`** офлайн приватным ключом Ed25519 (пара к `aa048e5c...`).
7. Выложить **обычный релиз `v1.1.2`** (НЕ `Pre-release`!) через **`tools/publish_update.py`** — тогда у всех игроков с `v1.1.1` **сразу заработает автообновление в лаунчере**. При желании прикрепить и ручной `Patch_UWE_1_1_2.exe`.