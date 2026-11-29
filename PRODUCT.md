# PRODUCT.md — Карта продукта Fallout 2: Ultimate Wasteland Edition (2026)

> **Статус:** Единый источник правды (Single Source of Truth) для разработки, баланса, лора и автономных срезов `/goal`  
> **Таймлайн и канон:** 2241 год, Северная Калифорния (стандарт Black Isle Studios 1998)  
> **Зафиксированный базис:** `v1.0` + **`FIX-01 .. FIX-80`**  
> **Связанные документы:** [PROJECT_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/PROJECT_MAP.md) · [FALLOUT_LORE_CANON.md](file:///E:/FALLOUT%20Ult%20pjt/FALLOUT_LORE_CANON.md) · [PATCHES_REGISTRY.md](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md) · [MASTER_CHANGELOG.md](file:///E:/FALLOUT%20Ult%20pjt/MASTER_CHANGELOG.md) · [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md) · [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md)

---

## 1. Product Vision & Executive Summary

- **Суть продукта:** Переиздание классического Fallout 2 (1998) на двухдвижковой платформе (**sFall 5.1.5.1 DX9** + **SDL2 Dustlight CE**), объединяющее восстановленный контент RPU, экономико-боевой ребаланс EcCo, 3D говорящие головы с полным русским липсинком, доработанные авторские механики и современный Next-Gen лаунчер «из коробки».
- **Целевая аудитория и решаемая боль:** Игроки в классические CRPG, которые хотят пройти Fallout 2 на Windows 10/11 в 1080p/2K/4K без ручной возни с INI, без кракозябр и цензуры 1С, без софтлоков оригинальных скриптов, без «свалки» несовместимых модов уровня Megamod и с осмысленным отыгрышем любого билда.
- **Главный игровой поток (Core Loop):** Выбор профиля в лаунчере (`Ultimate / Expanded` или `Canon / Clean`) -> Настройка графики/QoL в 1 клик с аппаратной термозащитой -> Исследование Пустошей с вариативным отыгрышем по системе **ЛЛБ (Лор · Логика · Баланс)** -> Детерминированное сохранение и диагностика через встроенный аудит/бот.
- **Критерии успеха (Success Metrics):**
  - `engine_full_audit.py`: **42/42 PASS** на обоих профилях (Level 0–8).
  - `deep_balance_audit.py`: **100% PASS** (0 утечек EcCo в `Canon`, 100% загрузка EcCo в `Ultimate`).
  - `verify_engine_launch.py` + логи `sfall-log.txt` / `debug.log`: 0 `Script Error`, 0 `OPCODE ERROR`, 0 `crash.dmp`.

---

## 2. Architecture & Mental Model

### Двухпрофильная модель (Dual-Profile Architecture)

| Профиль | Режим в лаунчере | Движок | Баланс и моды |
|---|---|---|---|
| `Fallout2_Gameplay` | **Ultimate / Expanded** | `fallout2.exe` + `sFall 5.1.5.1` (DX9) | Полный **EcCo Overhaul** (`rpu_y_ecco.dat` + 5 `sfall/*.ini` + `ecco_config/misc.ini`), `foxx_rebuild_tribute.dat`, `DB_Enchanced_Miria.dat`, `npc_armor.dat`, `party_orders.dat`, `fo2tweaks.dat`, `InventoryFilter.dat`, `dynamic_theft.dat` `[ТЕСТИРУЕТСЯ]`, `wasteland_voices.dat` `[ТЕСТИРУЕТСЯ]`, `gl_laststand.int` `[ТЕСТИРУЕТСЯ]`. |
| `Fallout2_HD` | **Canon / Clean** | `fallout2.exe` (DX9) / `dustlight.exe` (SDL2 CE) | Чистый **RPU v2.4.34** + 3D Talking Heads + русский нецензурированный перевод и фиксы квестов. **Без EcCo** и без экспериментальных геймплейных надстроек (`enforce_canon_isolation()`). |

### Схема потоков данных и приоритетов VFS

```mermaid
flowchart TD
    L["Fallout2_NextGen_Launcher.exe"] -->|"enforce_hardware_thermal_guards()"| CFG["INI/CFG: ddraw.ini, f2_res.ini, fallout2.cfg, fo2tweaks.ini"]
    L -->|"enforce_canon_isolation() для HD"| HD_ISO["Отключение EcCo и [ТЕСТИРУЕТСЯ] в Fallout2_HD"]
    CFG --> EXE["fallout2.exe (sFall 5.1.5.1) / dustlight.exe (CE)"]
    VFS_BASE["1. База: rpu.dat -> анимации -> Talking Heads -> npc_armor -> Miria"] --> VFS_MID["2. Тактика/QoL: party_orders -> fo2tweaks -> InventoryFilter"]
    VFS_MID --> VFS_ECCO["3. Баланс (только Gameplay): rpu_y_ecco.dat + sfall/*.ini"]
    VFS_ECCO --> VFS_RU["4. Локализация: rpu_russian -> upu_russian_sound -> th_map_patch"]
    VFS_RU --> VFS_TOP["5. Верхний слой: foxx_rebuild_tribute -> rpu_russian_uncensored -> KeysHelp -> wasteland_voices -> dynamic_theft"]
    VFS_TOP --> EXE
    EXE -->|"Логи и аудит"| QA["sfall-log.txt / debug.log / engine_full_audit.py / deep_balance_audit.py"]
```

### Системные инварианты (Жесткие законы)
1. **Запрет loose-файлов в `DATA/scripts/` и `DATA/text/`:** все `.int` и `.msg` живут строго внутри слоев `mods/`.
2. **Порядок `mods/mods_order.txt` сверху вниз:** нижние строки перезаписывают верхние; `talking_heads_that_rpu_map_update_patch.dat` всегда ниже `rpu_russian.dat`.
3. **Launcher-First Lock:** любые правки системных INI дублируются в `launcher_nextgen/main.py` и пересобираются в `Fallout2_NextGen_Launcher.exe`.
4. **Dual-Engine Safety:** запрещена прямая запись в x86-память процесса (`write_byte`/`write_int` по `0x400000+`) для полной совместимости с `dustlight.exe`.
5. **Обязательная маркировка `[ТЕСТИРУЕТСЯ]`:** все крупные авторские геймплейные модули помечаются `[ТЕСТИРУЕТСЯ]` в документации, INI, реестрах и лаунчере.

---

## 3. Data Architecture & Storage Schema

| Слой данных | Формат / Лимиты | Ключевые правила |
|---|---|---|
| **Архивы и моды** | Fallout 2 `DAT2` + `zlib` (`mods/*.dat`) | Упаковка через `pack_dat.py` / `build_foxx_tribute_pack.py`. Профиль `Gameplay`: 29 816 файлов VFS (28 слоев). Профиль `HD`: 29 424 файла VFS. |
| **Глобальные переменные** | `data/vault13.gam` (`GVAR 0..790`) + `set_sfall_global` | Имена `sfall_global` строго **<= 8 ASCII-символов** (`GL_GLASS`, `GL_GLBON`, `GL_PHIGH`). Новые `GVAR` > 790 запрещены для совместимости с `SAVE.DAT`. |
| **Прототипы (`.pro`)** | Бинарный формат **Big-Endian** | Общий заголовок `0x00..0x38` (`SoundID` @ `0x38`); оружейные/броневые/контейнерные поля начинаются с `0x39` (оружие: `AnimCode` @ `0x3c`, `min_dmg` @ `0x3d`, `max_dmg` @ `0x41`, `range1` @ `0x49`, `ap1` @ `0x59`; броня AC / емкость контейнера @ `0x39`). |
| **Тексты и озвучка (`.msg`)** | Русский: **Windows-1251 (CP1251)**, Английский: **ANSI/Latin-1** | Формат `{ID}{LipTag}{Text}`. Запрещен UTF-8, запрещено удалять `{LipTag}` (`TROY`, `SMIT`, `MIRIA`, `SHAM`, `MOM` и др.). Новые реплики добавляются в резервы `{5000}+` / `{40000}+` с паритетом `RU`, `RU dialog_female` (359 файлов) и `EN`. |
| **Конфигурация EcCo (`Gameplay`)** | `sfall/stats.ini`, `skills.ini`, `perks.ini`, `books.ini`, `drugs.ini` + `ecco_config/misc.ini` | Подключаются через `ddraw.ini` (`DamageFormula=0`) исключительно в профиле с EcCo (`_sync_ecco_ddraw_inis()`). |
| **Конфиг лаунчера** | `launcher_config.json` + `checksums.json` | Атомарная запись через `.tmp` + `os.replace`, автовосстановление битых INI из `Backups/golden_configs/`. |

---

## 4. UI/UX Design System & Ergonomics

- **Next-Gen Лаунчер (`launcher_nextgen/`):** WebView2-интерфейс в эстетике RobCo Pip-Boy (3 режима CRT-эффекта, WebAudio-клики, карточки `Ultimate / Expanded` и `Canon / Clean`, менеджер сохранений, Integrity Doctor по SHA-256, отправка баг-репортов с паспортом модов в `@fallout2_ult_support_bot`).
- **Внутриигровой UI и QoL:**
  - Масштабирование 1080p/2K/4K (`f2_res.ini`: `SCALE_2X=1`, `NumPathNodes=4`, `ALT_MOUSE_INPUT=0`, `MouseSensitivity=65`).
  - Размытие фона окон (`DB_MapBlurFX.dat`), апскейл интерфейса (`fo2_interface_upscaled.dat`), таймеры в Pip-Boy (`fo2_pip_timers.dat`), фильтр рюкзака (`InventoryFilter.dat`, клавиша `W`).
  - Постоянная подсветка без мерцания (`gl_highlighting.int`: `Caps Lock` — тумблер, `Shift` — удержание; `fo2tweaks highlighting=0`).
  - Удобный инвентарь (`gl_qol_interface.int`: закрытие кликом вне окна, расширенная кнопка «ГОТОВО», автозакрытие пустых контейнеров, безопасная изоляция экрана `BARTER`).
  - Аппаратная защита RTX 2060S (`LimitFPS=1`, `GPUSync=0`, `ProcessorIdle=1`, `InstantWeaponEquip=0`, `CombatPanelAnimDelay=300`/`DialogPanelAnimDelay=12`).

---

## 5. Что сделано и спецификации фичей (`FIX-01 .. FIX-80`)

### 5.1. Система ЛЛБ (Лор · Логика · Баланс) — Базовый контракт каждой фичи
Каждая игровая механика и квестовая доработка в проекте оценивается и проверяется по трем опорам:
1. **Лор (Канон 2241 г.):** Северная Калифорния, валюта — доллары НКР / золотые монеты (без крышек), Винт изобретен Майроном около 2240 г., силовая броня на реакторе TX-28 работает 100+ лет без батареек, супермутанты стерильны, Братство Стали в упадке, стиль текста — гибрид 1С + Фаргус без цензуры и современных мемов.
2. **Логика (От конкретной сцены и движка):** никаких «волшебных сканеров» и абстрактных кнопок. Каждый навык, стат или перк применяется к реальному объекту, NPC или тактической ситуации, с логичной ценой (время, расходник, риск провала / тревоги) и развилкой Fail-Forward без софтлоков.
3. **Баланс (Anti-Snowball & Dual-Profile):** однократные флаги (`LVAR` / `sfall_global <= 8` симв.) на XP и награды; строгие потолки XP (ранняя игра `50–250`, мидгейм `150–500`, лейтгейм `300–1000`); уважение дефицита EcCo в `Gameplay` и сохранение чистоты в `HD`.

### 5.2. Реализованные подсистемы (Done up to `FIX-80`)

| Подсистема | Что сделано | Edge Cases / Приемка (Acceptance) |
|---|---|---|
| **Ядро RPU + Наследие Foxx** (`foxx_rebuild_tribute.dat`) | Внедрены ролевые сейфы Бишопов (`nimrbsf`, `nimrsbsf`, `niabissf` с проверками `Lockpick/Traps/Repair/Science/PE`), тактические ветки Каги (`eckaga1..4`: `Outdoorsman 40–80%`, `Speech 50–75%`), тактика финала на Вышке (`qcgranit`: `Speech 80 + Big/Energy 85`, +1000 XP; `qcmartin`: `Traps 75 / Science 70`, +300 XP), фиксы EPA/АЗОС, пса-неудачника (`gl_pariah_fix.int`) и сестры Сулика (`tribec7.int`). | `FIX-77` и `FIX-80` закрыли повторный фарм XP в `nimrbsf` (`get_boomw`, `unlock_xp_given`), удалили ошибочный `00000455.pro` (вернув багажник `300` в EcCo). `qcgranit` защищен через `GVAR_ENCLAVE_GRANITE_JOINED`. |
| **Сюжетные фиксы 1998** (`rpu_russian_uncensored.dat`) | Убраны софтлоки и дыры: дверь Храма (`AIBKDOR`, 4 пути), Торр и Дантоны (`kctorr`, `kcdunton`, ветки `IN <= 3`), Смитти и Джоуи в Дыре (`dcsmitty`, `dcjoey`), часы Корнелиуса (`mccornel`, `mcfarrel`), багажник Т-Рея (`nctray`), лечение сердца Кэссиди у Троя (`vccasidy` + `vcdrtroy` `PID_HEART_PILLS` / меднабор при `Doctor >= 75`). | `FIX-80` закрыл бесконечный фарм `+500 XP / +5` кармы у Троя (`Node021a` по флагу `LVAR_Flags bwand 512`). В `upu.ini` отключен фарм перегона браминов (`repeatable_brahmin_drive=0`). |
| **Боевой и экономический баланс EcCo** (`Gameplay`) | Активна полная схема EcCo: `rpu_y_ecco.dat` (44 рецепта крафта, ловушки, 27 глобальных скриптов `gl_pbs_*`), все 5 конфигов `sfall/*.ini` (`Stats`, `Skills`, `Perks`, `Books`, `Drugs`), `ecco_config/misc.ini`, `DamageFormula=0`, `no_drop_items_on_death=0`, `no_scope_penalty=0`. | В `Gameplay` восстановлены EcCo-скрипты `vcharry.int` (`loot_trim_inventory`) и `vcconnar.int` (`Node026a`); убран мертвый `Traits Plus` (`mods/Perks.ini`); в `sfall-log.txt` грузятся `3/3 books` и `4/4 drugs`. |
| **Скрытность и свидетели (`dynamic_theft.dat`, `[ТЕСТИРУЕТСЯ]`)** | Динамическая система воровства и взлома сундуков с фазами подозрения (`0 -> 1 -> 2`), учетом конуса зрения, освещения, шума брони (`+15` металл / `+30` силовая), Стелс-Боя (`+40`), `Harmless`/`Master Thief`/`Thief`/`Sex Appeal` и спас-броска Удачи (5–25%, кулдаун 60с). | Исключены дети, рабы, наркоманы и неразумные существа (`critter_kill_type`); есть защита от боя (`combat_is_initialized`) и окно отступления `30s`. Совместима с `gl_pbs_steal.int`. |
| **Тактика ИИ в бою (`gl_laststand.ssl`, `[ТЕСТИРУЕТСЯ]`)** | Бесстрашие супермутантов/роботов/когтей/чужих, «Последний рубеж» (8–12%), прекращение бегства стрелков на дистанции `12+`, сдача раненых бандитов (`SurrenderBaseChance=25`, сброс оружия на землю и `AI_COWARD`) и побег с края карты на случайках за 50% XP. | `FIX-80` ограничил бросок сдачи и Last Stand **1 проверкой на врага за бой** (`surrender_rolled_list`, `laststand_rolled_list`), исключив кумулятивный абуз дропа стволов. |
| **Озвучка, музыка и напарники** | Русский нецензурированный перевод (1039 диалогов в CP1251, 359 `dialog_female`, 0 английских утечек в `7700+`), 248 голов с липсинком, `DB_Enchanced_Miria.dat` (4 стадии), `npc_armor.dat` (включая броню огненного геккона `PID 652`), `party_orders.dat` (`Ctrl+T`), музыка `data\sound\music\` (`OverrideMusicDir=2`), `wasteland_voices.dat` `[ТЕСТИРУЕТСЯ]` (90с, 20%), надеваемые очки `gl_glasses.int` (`GL_GLASS`/`GL_GLBON`). | `FIX-79` удалил сломанный `gl_g_auto_reload.int` (`op_obj_pid: obj is NULL`); `FIX-80` очистил `Fallout2_HD` от 27 артефактов EcCo и `gl_molotov.int`. |

---

## 6. Security, Privacy & Integrity

- **Изоляция профилей:** `enforce_canon_isolation()` и замок `L8_CANON_ISOLATION` гарантируют, что `Canon / Clean` (`Fallout2_HD`) не содержит скриптов `gl_pbs_*`, `rpu_y_ecco.dat`, `wasteland_voices.dat`, `dynamic_theft.dat`, `gl_laststand` и EcCo `sfall/*.ini`.
- **Защита целостности и сейвов:** SHA-256 проверка файлов через `checksums.json` в лаунчере; деинсталлятор не удаляет сохранения игрока; в репозитории ключи бота (`tools/bug_reporter_bot/config.json`) и `.env` закрыты в `.gitignore`.
- **Анти-регрессионная защита:** 8-уровневый аудит `engine_full_audit.py` (42 проверки) + `deep_balance_audit.py` (Big-Endian `.pro`, конфиги EcCo и изоляция).

---

## 7. Implementation Roadmap & Autonomous Slices (Для `/goal`)

### Срез 1: Фундамент баланса и изоляция профилей — **[ГОТОВО, `FIX-78 .. FIX-80`]**
- Разделение `Ultimate / Expanded` и `Canon / Clean`, активация `sfall/*.ini` EcCo, закрытие эксплойтов `vcdrtroy`/`nimrbsf`/`gl_laststand`/`upu.ini`, восстановление `vcharry`/`vcconnar`/`00000455.pro`, `42/42` в `engine_full_audit.py` и `100%` в `deep_balance_audit.py`.

### Срез 2: Релизная упаковка `v1.0` — **[В ОЧЕРЕДИ, `Task Н-5.3 / Н-5.4`]**
- **Цель:** Сборка автономного установщика «под ключ».
- **Объем:** Актуализация `installer/setup_script.iss` под все фиксы до `FIX-80`, перегенерация `checksums.json`, сборка `Setup_Fallout2_Ultimate_2026.exe`, чистая установка в тестовую папку и сквозной прогон `engine_full_audit.py --profile ...` + плейтест DX9 и CE.
- **Definition of Done:** Установленный с нуля клиент проходит 42/42 аудит без правки рук и запускает оба профиля.

### Срез 3: Оживление навыков, перков и SPECIAL в мире и диалогах (`v1.1`, `[ТЕСТИРУЕТСЯ]`) — **[В ОЧЕРЕДИ, `Task Н-3.4 / Н-3.5`]**
- **Цель:** Максимальная системная вариативность отыгрыша и взаимосвязей в диалогах/квестах по карте [PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md) и правилам `fallout2-balance-lore-director`.
- **Объем:**
  1. Волна диалоговых проверок `Н-3.4` (Кламат, Дэн, Город Убежища) с двуязычным паритетом `RU`/`RU dialog_female`/`EN` и сохранением `{LipTag}`.
  2. Глобальные модули `gl_skill_world_revival.ssl` (`Outdoorsman` на встречах, `Traps`/`PE` предупреждения, `Doctor`/`First Aid`/`Living Anatomy` осмотр тел и раненых) и `gl_perk_reactivity.ssl` (`Empathy`, `Presence`, `Night Vision`, `Survivalist`, `Snakeater`, `Rad Resistance`, `Heave Ho!`, `Mr. Fixit`, `Medic`, `Light Step`).
  3. Расширение проверок по тирам локаций (Модок/Реддинг -> Брокен-Хиллс/Нью-Рино -> НКР/СФ/Наварро) по принципу «единый финал — разные маршруты».
- **Definition of Done:** Каждая проверка однократна (`LVAR`/`sfall_global <= 8`), соблюдает потолки XP и экономику EcCo, прошла `quest_designer_audit.py`, `engine_full_audit.py` (42/42), `deep_balance_audit.py` (100%) и живой лог-тест в обоих профилях; модуль промаркирован `[ТЕСТИРУЕТСЯ]`.

### Срез 4: Тактическое снятие брони и боевая эргономика (`v1.1`, `[ТЕСТИРУЕТСЯ]`) — **[В ОЧЕРЕДИ, `Task Н-4.2 / Н-4.4`]**
- **Цель:** Реализация `Tactical Lootable Armor` строго штатными средствами движка (`HOOK_COMBATDAMAGE` + `HOOK_ONDEATH`) и безопасной авто-подсветки врагов в бою.
- **Ограничения ЛЛБ:** никаких выдуманных верстаков/прочности; броня зависит от типа финального удара (взрыв/огонь/плазма = `0%`, рукопашная/нож = повышенный шанс); силовая броня Анклава (APA) в обычном бою `0%` (исключение только `Unarmed >= 250–300%` без разрушения корпуса).
- **Definition of Done:** Скрипт Dual-Engine совместим (без прямой записи в память), отключен в `Canon / Clean`, проходит аудит и не ломает экономику EcCo.

### Срез 5: Долгосрочный бэклог (`Post-v1.1`, `[ТЕСТИРУЕТСЯ]`) — **[В ДАЛЬНЕМ ЯЩИКЕ]**
- Завершение `wasteland_voices` Slice 4 (реакции на финал, Марипозу, Город Убежища), опциональная реанимация напарников `gl_companion_revive.ssl` (`DAM_KNOCKED_OUT` + `EN` таймер + `First Aid/Doctor/Repair`), адаптация отобранных локаций/квестов Трека В (Sonora/Nevada/Megamod) через фильтр ЛЛБ.
