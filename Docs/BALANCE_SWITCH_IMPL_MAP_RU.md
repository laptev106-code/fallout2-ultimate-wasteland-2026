# Карта реализации переключателя баланса `A+` (UWE ↔ Классический EcCo)

> **Статус:** `[ПЛАН РЕАЛИЗАЦИИ · БЕЗ ПРАВОК КОДА]`  
> **Основание:** [BALANCE_SWITCH_DESIGN_RU.md](BALANCE_SWITCH_DESIGN_RU.md) (независимый аудит Dot, 6 агентов, `80/80` защищённых файлов без изменений).  
> **Целевая версия:** **`1.1.4`** (не задерживать и не ломать текущую `1.1.3` / `FIX-198-JOINT`).  
> **Профиль:** только `Fallout2_Gameplay` (`Fallout2_HD` не затрагивается).

---

## 0. Коротко: что именно делаем

Игрок сохраняется вне боя, выходит, переключает режим в лаунчере («Баланс UWE» ↔ «Классический EcCo») и заходит обратно в то же сохранение.

- В режиме **«Баланс UWE»** включён `combat_ballistics.dat` и боевые бонусы `CH`/`EN` в `gl_rpg26`.
- В режиме **«Классический EcCo»** комментируется строка `combat_ballistics.dat` в `mods_order.txt` (архив остаётся на диске) и отключаются только боевые хуки `CH`/`EN` в `gl_rpg26` (книги не трогаются).
- Всё остальное (`ecco_top_compat.dat`, `qa_balance_phase3.dat`, `qa_ecCo_apcost_fix.dat`, квесты, лечение, напарники, экономика, NPC, массовка `V2.0`, `FIX-199`) **остаётся активным в обоих режимах**.
- Старые пресеты `balance_presets\baseline_verified\` и `rework_2026\` **не используются и не копируются**.

---

## 1. Пошаговая карта реализации (7 фаз)

### Фаза 1 — Предстартовый стоп-гейт и бэкапы
- **Условие старта:** `NEXT_PATCH.md` переведён на `1.1.4` (либо владелец явно разрешил открыть ветку `1.1.4`), рабочие файлы `1.1.3` зафиксированы.
- Прочитать `AGENTS.md`, `NEXT_PATCH.md`, `Fallout.md` §0, `BALANCE_SWITCH_DESIGN_RU.md`.
- Сделать транзакционный бэкап всех целевых файлов (`ecco_top_compat.dat`, `combat_ballistics.dat`, `rpu_russian_uncensored.dat`, `mods_order.txt`, `rpg_balance_2026.ini`, `checksums.json`, `launcher_config.json` при наличии).

### Фаза 2 — Вынести 12 общих текстовых исправлений из `combat_ballistics.dat`
**Зачем:** чтобы при отключении `combat_ballistics.dat` не возвращались старые баги требований Силы и не откатывались русские строки боя.
- `text/english/game/pro_item.msg` и `text/russian/game/pro_item.msg` (в `ecco_top_compat.dat`): перенести ровно 3 правки требований `Min ST` — ключи `2201` (`4→5`), `35301` (`5→4`), `39701` (`3→6`) с сохранением `CP1251` (RU) / `Latin-1` (EN), без перезаписи всего файла целиком.
- `text/russian/game/combat.msg` (в `rpu_russian_uncensored.dat`): перенести ровно 6 замен «лапу → руку» — ключи `1111, 1112, 1211, 1212, 1271, 1272` (`CP1251`, сверить 802 ключа и `LipTag`).
- Удалить эти 3 перенесённых `.msg` из `combat_ballistics.dat` (внутри останутся 9 `.pro`, 3 `.int`, 2 `combat_ballistics.msg`).
- **Готово, когда:** побайтная сверка VFS в обоих режимах показывает одинаковые `pro_item.msg` и `combat.msg`; `engine_full_audit.py` без новых ошибок.

### Фаза 3 — Добавить тихий выключатель `CH`/`EN` в `gl_rpg26`
**Зачем:** в режиме «Классический EcCo» убрать боевой бонус Харизмы и стойкость Выносливости, **не трогая** пользовательские настройки и счётчики прочитанных книг (`RPG_BK_A`/`RPG_BK_B`).
- Файл: `tools/gl_rpg26.ssl` (строки `93–105` и `406–417`).
- Добавить чтение `[BalanceMode] ClassicCombat` из `mods\rpg_balance_2026.ini` (по умолчанию `0`, если ключа нет).
- При `ClassicCombat == 1`: не регистрировать `HOOK_TOHIT` (`CH`) и `HOOK_COMBATDAMAGE` (`EN`); `HOOK_USEOBJ` (`BooksLimit`) оставить без изменений.
- При `ClassicCombat == 0`: прежнее поведение из `[CharismaLeadership]` / `[EnduranceResilience]` целиком сохраняется.
- Скомпилировать `compile.exe -p -q -s -Iheaders -O2`, упаковать в `ecco_top_compat.dat` (не затронув остальные 42 записи!).
- Добавить `[BalanceMode]` / `ClassicCombat=0` в `installer/release_defaults/Fallout2_Gameplay/mods/rpg_balance_2026.ini` (и проверить, что `rpg_balance_2026.ini` учтён в `GAMEPLAY_DEFAULTS` / `.spec` / миграции INI!).
- **Готово, когда:** скомпилированный `INT` проходит проверку обоих режимов (`0` и `1`) и не теряет `AG-01` (`2620/2620`) и счётчики книг.

### Фаза 4 — Единый рендерер `mods_order.txt` и API лаунчера (`main.py`)
**Зачем:** безопасное атомарное переключение без гонок с переключателем озвучки `RU/EN`.
- Вынести **одну чистую функцию** формирования `mods_order.txt` для `(voice, balance_mode)` (использовать и для голоса, и для баланса вместо двух отдельных замен!).
  - Строго одно управляемое вхождение `combat_ballistics.dat` ↔ `; combat_ballistics.dat` на своей позиции (комментарий `;`, не `#`).
  - Сохранять порядок, комментарии, `BOM`/`CRLF` (без `CRCRLF`).
  - **Fail closed:** блокировать переключение при наличии `mods_order.ini`, активного `PatchFileXX` на тот же DAT, пустого/дублированного `mods_order.txt`, запущенной игры/лаунчера или отсутствия `combat_ballistics.dat`.
- Новый ключ `gameplayBalance` (`"uwe"` | `"classic_ecco"`) в `launcher_config.json` (если ключа нет и список канонический — `"uwe"`).
- Добавить отдельные API (не через общий `save_config()`!):
  - `get_gameplay_balance()` → `available, mode, persistedMode, effectiveMode, reason`.
  - `set_gameplay_balance(mode)` → межпроцессный lock, `_when_idle()`, recheck процессов, сверка SHA до записи, единая транзакция (бэкап + запись `rpg_balance_2026.ini` + `mods_order.txt` + `launcher_config.json` + readback + откат при ошибке).
- При старте/перед `Play`: синхронизировать `voice + balance` без затирания пользовательского (`custom`) порядка.
- **Готово, когда:** матрица `2 voice × 2 balance` даёт точный byte-for-byte roundtrip, а тесты отказа доступа / дубликатов / запущенного процесса чисто откатывают без порчи файлов.

### Фаза 5 — Контроль целостности (`checksums.json`) и доставка (`update_scope`, `updater`, `staging`, `Inno Setup`, `manual ZIP`)
**Зачем:** чтобы лаунчер не ругался на «битый файл» и следующие обновления `1.1.x` не сбрасывали выбор игрока.
- **`checksums.json`:** сохранить `sha256` + `size` (`UWE RU`) и `voice_variants` для совместимости со старыми клиентами; добавить карту `order_variants` (`mode`, `voice`, `sha256`, `size`) для 4 штатных состояний `Gameplay` (`RU/EN × uwe/classic_ecco`). Нестандартный список помечать как `custom` («пользовательский порядок»), а не «повреждён».
- **`installer/release_defaults/Fallout2_Gameplay/mods/mods_order.txt`:** создать канонический эталон в проекте и встроить его в подписанный EXE (в `Fallout2_NextGen_Launcher.spec`).
- **`launcher_nextgen/update_scope.py`:** отделить изменяемый живой `Fallout2_Gameplay/mods/mods_order.txt` от обычного `delta()` (не исключая все `.txt`).
- **`launcher_nextgen/updater.py`:**
  - добавить версионированное слияние `mods_order.txt` (old canonical + live + new canonical): сохраняет `voice`, `balance` и сторонние строки, вставляет новые обязательные слои на свои места;
  - включить `rpg_balance_2026.ini` в `config_targets` и транзакционный откат;
  - вызывать слияние в `main.py` после `enlist_config()`, до готовности UI/`Play` (только для `Gameplay`, не трогая `HD`).
- **`tools/release_staging.py` и `tools/publish_update.py`:** брать канонический `mods_order.txt` из `release_defaults`, проверять наличие `combat_ballistics.dat` и всех 4 допустимых хэшей; в `apply_patch.ps1` и `files.iss` не затирать живой `mods_order.txt` при обновлении (для свежей установки — канонический `UWE`, для апгрейда — `onlyifdoesntexist` + слияние при первом старте нового лаунчера).
- **Готово, когда:** все тесты (`test_release_stage`, `test_update_signatures`, `test_updater_resume`, `test_update_self_swap`, `test_update_loopback` + новый тест миграции `1.1.3 → 1.1.4` с выбранным `classic_ecco`) зелёные.

### Фаза 6 — Интерфейс лаунчера (`index.html`, `app.js`, `i18n.js`, `mods_data.js`)
- В секции `Gameplay` (`index.html` около `:499–535`, отдельно от переключателя языка) добавить компактный переключатель:
  - **«Баланс UWE»** — полная боевая система UWE.
  - **«Классический EcCo»** — честная подпись: *«Боевые правила EcCo. Исправления квестов, лечения, экономики, массовки и напарников сохраняются»*.
- Короткое предупреждение с подтверждением: *«Сохранитесь вне боя и закройте игру. Уровень, инвентарь и квесты сохраняются. Боевые сейвы после смены режима пока не поддерживаются»*.
- В профиле `HD` панель скрыта/недоступна с подписью *«Классический RPU (без EcCo)»*.
- В `app.js`: загрузка состояния, блокировка двойного клика, показ фактического результата (успех только после подтверждения записи с диска), понятные сообщения об ошибке (`custom`, запущенная игра, отказ доступа).
- Полный перевод RU/EN в `i18n.js`. Проверить `antislop-ui` / `impeccable` (без цветных боковых рамок, градиентов, блюра и лишних плашек).

### Фаза 7 — Полный прогон проверок, пересборка EXE и живая приёмка
1. **Автоматические:**
   - `node --check` для всех изменённых `.js`.
   - `py -m unittest` по новым тестам рендерера `2×2`, `order_variants`, транзакций/отката, слияния при обновлении и прежним 43 проверкам апдейтера.
   - `engine_full_audit.py` (оба профиля, `44/44` без новых ошибок) и режим-зависимый `deep_balance_audit.py` (убедиться, что ожидание PID `242` в `classic_ecco` проверяет `15/30/16` из EcCo, а в `uwe` — `14/26/26`!).
   - `audit_gvar_strict.py`.
2. **Живая игра (только с разрешения владельца, строго на КОПИЯХ сохранений!):**
   - Ранний / средний / поздний сейвы **вне боя**: `UWE → classic_ecco → UWE` и `classic_ecco → UWE → classic_ecco`.
   - Проверить все 9 предметов/патронов (`45, 94, 95, 242, 268, 350, 354, 385, 639`) в руках/рюкзаке/ящике/на земле и у напарника: полные/полупустые/пустые магазины, смену патрона, вес, переход на другую карту, сохранение и перезагрузку.
   - Проверить квесты/тексты (Смитти `$750`/инструмент, Вегейр, Бальтас, `Min ST`, «руку» в бою), работу книг `gl_rpg26`, лечение, экипировку напарников и отсутствие `combat_ballistics` в `classic_ecco` (`B4`, укрытия, ночь, «Стойка и манёвр» выключены).
   - Отдельный тест на безопасной копии боевого сейва (начало хода) — если будет хотя бы малейший сбой, оставить предупреждение о запрете боевых сейвов.
3. **Учёт:** обновить `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `NEXT_PATCH.md`, `Docs/PATCH_INPUTS.json`, `Fallout.md` §0; пересобрать `Fallout2_NextGen_Launcher.exe` (`excludes=['System']`). Ничего не подписывать и не публиковать без отдельной команды владельца.

---

## 2. Готовый детальный промпт для запуска реализации (в новом чате)

```markdown
# Задача: реализовать переключатель боевого баланса A+ (`Баланс UWE` ↔ `Классический EcCo`) для UWE v1.1.4

Сначала прочитай:
1. E:\FALLOUT Ult pjt\AGENTS.md
2. E:\FALLOUT Ult pjt\GEMINI.md
3. E:\FALLOUT Ult pjt\NEXT_PATCH.md
4. E:\FALLOUT Ult pjt\Fallout.md (§0, строки 1–45)
5. E:\FALLOUT Ult pjt\Docs\BALANCE_SWITCH_DESIGN_RU.md (обязательный утверждённый проект)
6. E:\FALLOUT Ult pjt\Docs\BALANCE_SWITCH_IMPL_MAP_RU.md (пошаговая карта реализации)

Перед любыми правками UI загрузи скиллы: `impeccable`, `apple-design`, `antislop-ui`, `plain-russian-antislop`.
Для модулей игры и sFall 5.1.5.1 загрузи: `fallout2-modder`.

## Стоп-гейт до начала правок
1. Проверь `git status --short --branch` и `NEXT_PATCH.md`: убедись, что работа идёт в ветке `1.1.4` и мы не перезаписываем незавершённую чужую работу в `1.1.3`. Если `NEXT_PATCH.md` ещё на `1.1.3` с `RELEASE_HOLD: YES` — сначала остановись и спроси владельца, переводим ли окно в `1.1.4` или работаем в изолированной копии/ветке.
2. Запрещено накатывать старые пресеты `balance_presets\baseline_verified\` и `rework_2026\`.
3. Запрещено запускать игру, лаунчер, `verify_engine_launch.py`, подписывать/публиковать релизы или делать `git push` без явного разрешения владельца.
4. `Fallout2_HD` не изменять. Сейвы владельца не читать и не перезаписывать (живые тесты только на отдельных копиях).

## Что реализовать строго по варианту A+
Выполняй строго по порядку фаз 1–7 из `Docs/BALANCE_SWITCH_IMPL_MAP_RU.md`:

1. **Фаза 1 (бэкап):** сохранить исходные копии всех изменяемых DAT/INI/конфигов в `Backups/pre_balance_switch_Aplus_<date>/`.
2. **Фаза 2 (12 общих текстов):**
   - перенести `pro_item.msg` (ключи `2201, 35301, 39701` RU/EN, `Min ST 5/4/6`) в `ecco_top_compat.dat` с сохранением кодировок (`CP1251` RU / `Latin-1` EN) и неизменённых строк;
   - перенести `text/russian/game/combat.msg` (6 ключей `1111, 1112, 1211, 1212, 1271, 1272`: «лапу» → «руку», `CP1251`) в `rpu_russian_uncensored.dat`;
   - убрать эти 3 `.msg` из `combat_ballistics.dat` (оставить 9 `.pro`, 3 `.int`, 2 `combat_ballistics.msg`).
3. **Фаза 3 (`gl_rpg26`):**
   - в `tools/gl_rpg26.ssl` добавить чтение `[BalanceMode] ClassicCombat` из `mods\rpg_balance_2026.ini` (отсутствует = `0`);
   - при `ClassicCombat == 1` не регистрировать `HOOK_TOHIT` (`CH`) и `HOOK_COMBATDAMAGE` (`EN`); `HOOK_USEOBJ` (`BooksLimit`) оставить без изменений;
   - скомпилировать `compile.exe -p -q -s -Iheaders -O2`, обновить `gl_rpg26.int` в `ecco_top_compat.dat`, сохранить все остальные 42 записи и `AG-01` (`2620/2620`);
   - добавить `[BalanceMode]` / `ClassicCombat=0` в `installer/release_defaults/Fallout2_Gameplay/mods/rpg_balance_2026.ini`, `GAMEPLAY_DEFAULTS` и `.spec`.
4. **Фаза 4 (рендерер + API лаунчера):**
   - в `launcher_nextgen/main.py` вынести единый чистый рендерер `mods_order.txt` для `(voice, balance_mode)` (строго `;`, сохранение порядка/комментариев/BOM/CRLF, fail closed при `mods_order.ini`, `PatchFileXX`, дублях, пустом TXT, отсутствии `combat_ballistics.dat` или запущенной игре);
   - реализовать `get_gameplay_balance()` и `set_gameplay_balance(mode)` с ключом `gameplayBalance` в `launcher_config.json`, межпроцессным lock, `_when_idle()`, compare-before-commit по SHA, атомарной записью (`rpg_balance_2026.ini` + `mods_order.txt` + `launcher_config.json`), readback и откатом.
5. **Фаза 5 (`checksums.json`, доставка и миграция):**
   - сохранить legacy `sha256` и `voice_variants` в `checksums.json`, добавить `order_variants` для 4 штатных состояний Gameplay (`RU/EN × uwe/classic_ecco`); сторонний порядок маркировать `custom`, не `corrupted`;
   - создать канонический `installer/release_defaults/Fallout2_Gameplay/mods/mods_order.txt` и встроить его в `.spec`;
   - обновить `update_scope.py`, `updater.py` (версионированный merge `mods_order.txt` + `rpg_balance_2026.ini` в `config_targets` и откате + вызов до готовности UI/`Play` только для Gameplay), `release_staging.py`, `publish_update.py` (ручной `apply_patch.ps1` не затирает выбранный `mods_order.txt`, в `files.iss` `onlyifdoesntexist` для апгрейда).
6. **Фаза 6 (UI лаунчера):**
   - добавить компактный переключатель «Баланс UWE / Классический EcCo» в секции `Gameplay` (`index.html`, `app.js`, `i18n.js`, уточнить описание в `mods_data.js`), с честной подписью и предупреждением о сохранении вне боя; в `HD` — скрыто/недоступно («Классический RPU, без EcCo»).
   - Соблюдать `plain-russian-antislop` (живой русский, без длинных/средних тире в текстах для игроков).
7. **Фаза 7 (проверка):**
   - `node --check` для всех `.js`;
   - юнит-тесты матрицы `2×2`, roundtrip, fail-closed, транзакций/отката, `order_variants`, миграции `1.1.3 → 1.1.4` с сохранением `classic_ecco` + все существующие тесты `test_release_stage.py`, `test_update_signatures.py`, `test_updater_resume.py`, `test_update_self_swap.py`, `test_update_loopback.py`;
   - `engine_full_audit.py` (оба профиля), режим-зависимый `deep_balance_audit.py` (PID `242`: `15/30/16` в `classic_ecco`, `14/26/26` в `uwe`), `audit_gvar_strict.py`;
   - пересобрать `Fallout2_NextGen_Launcher.exe` (`excludes=['System']`) и пройти `verify_bundle()`.
   - Подготовить короткий чек-лист живого теста на копиях сейвов для владельца.

## Обязательная синхронизация
- Обновить `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `NEXT_PATCH.md`, `Docs/PATCH_INPUTS.json` и `Fallout.md` §0 (точные входные/выходные SHA-256, результаты всех проверок, явно отделить проверенное статически от непроверенного вживую).
- В конце кратко отчитаться владельцу простым языком (без простыни хэшей) и остановиться перед запуском игры, подписью и публикацией.
```
