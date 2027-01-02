# Полный 8-уровневый чек-лист QA, рантайм-логи и маркировка

## 1. Команды обязательной автоматической проверки

```powershell
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; $OutputEncoding = [System.Text.Encoding]::UTF8

# 1. Полный 8-уровневый аудит обоих профилей (VFS, скрипты, CP1251, липсинк, головы, хоткеи, границы, EcCo)
py "E:\FALLOUT Ult pjt\tools\engine_full_audit.py"

# 2. Баланс оружия, брони, EcCo-прототипов и кривых проверок (запускать при правке предметов/NPC/баланса)
py "E:\FALLOUT Ult pjt\tools\deep_balance_audit.py"

# 3. Smoke-тест запуска движка (ТОЛЬКО с явного разрешения владельца!)
py "E:\FALLOUT Ult pjt\tools\verify_engine_launch.py"

# 4. Проверка координационной доски патчей (без запуска игры)
py -B "E:\FALLOUT Ult pjt\tools\check_patch_board.py"
```

---

## 2. Матрица 8 уровней инженерного аудита (Levels 0..7)

### Уровень 0: Инфраструктура и термозащита GPU
- `fallout2.exe` и `dustlight.exe` имеют флаг **LAA (4GB)** — иначе краши OOM при 248 говорящих головах.
- `ddraw.ini`: `Mode=6` (или `5` оконный), `LimitFPS=0`, `GPUSync=0`, `ProcessorIdle=1` (в паре с NVIDIA DRS `120 FPS`, исключение перегрева RTX 2060 Super), `TimeLimit=-3`, `AllowUnsafeScripting=2`, `EnableMusicInDialogue=1`, `ElevatorsFile` активен (EPA 24..28 не падают), `FemaleDialogMsgs=2`, `ExtraCRC=0xffd65e6d,0xe1680293,0xf18aa577`.
- `f2_res.ini`: `SCALE_2X=1`, `SCR_WIDTH >= 1280`, `SCR_HEIGHT >= 720`, `WINDOWED=1`, `WINDOWED_FULLSCREEN=1`, `EXTRA_WIN_MSG_CHECKS=1`, `CPU_USAGE_FIX=0`.
- Ни один ключ не дублируется в разных секциях `ddraw.ini`.

### Уровень 1: VFS (`mods/mods_order.txt`) и вотчдоги
- Загрузка строго сверху вниз: `rpu.dat` сверху (индекс 0), `talking_heads_that_rpu_map_update_patch.dat` строго ниже `rpu_russian.dat`, `rpu_russian_uncensored.dat` внизу.
- Отсутствует опасный скрипт `gl_iu_warning.int` (вызывал падения CE и ложные окна).

### Уровень 2: Реестр скриптов (`data/scripts.lst`)
- Файл парсится без ошибок, все вызываемые скрипты зарегистрированы, индексы не сдвинуты.

### Уровень 3: Диалоги, CP1251 и Lip-Sync
- 100% русских `.msg` в VFS декодируются как чистый **CP1251**, скобки `{}{}{}` парные.
- У персонажей с 3D-головами (`dcsmitty`, `vcdrtroy`, `mcmiria`, `acklint`, `gcfestus`, `vcmclure`, `ccdoctor`, `vccasidy` и др.) во втором поле сохранены валидные теги `{SMIT...}`, `{TROY...}`, `{MIRIA...}` и т.д.

### Уровень 4: Реестр говорящих голов (`art/heads/heads.lst`)
- Индексы `0..14` строго соответствуют ванили (`reser`..`haku3`).
- Общее число голов 248+, арт-наборы (`gp`/`np`/`bp`/`nf1` и FRM) физически присутствуют в VFS.

### Уровень 5: Матрица сканкодов (Горячие клавиши)
- `worldmap_key=0` и `townmap_key=0` в `fo2tweaks.ini` (`W` остаётся у `InventoryFilter`).
- `highlighting=0` в `fo2tweaks.ini` (радар отдан `gl_highlighting.int`).
- `PickUpKey=20` в `party_orders.ini` работает только через модификатор `Ctrl+T`.

### Уровень 6: Границы массивов, гигиена и куча (Deep Linter)
- `art/critters/critters.lst`: база `157` строк (`0..156`) в `HD`; в `Gameplay` после `FIX-197` (NPC Variety v2.0) — `189` строк (`0..188`, добавлены в конец без сдвига индексов). Все FID в `mods/npcarmor.ini` укладываются в границы.
- Папки `DATA/scripts/` и `data/text/` в обоих профилях **абсолютно пусты** (ноль loose `.int`/`.msg`, теневое перекрытие DAT запрещено).
- `f2_res.ini` `NumPathNodes <= 4` (защита кучи в Токсичных пещерах и тяжелых картах).
- Все рецепты `config/pbs_craft.ini` и ловушки `config/traps.ini` ссылаются на валидные прототипы и строки.

### Уровень 7: Лингвистика и механики EcCo / Мирии
- 0 английских утечек в строках `7700+` Talking Heads русских диалогов.
- Все ветки EcCo (`gcskeetr`, `dcvic`, `dcmom`, `schenry`, `mcbaltha`, `vcmainwk`, `kctrapr`, `rcascort`, `sckarl`, `slvcc1`, `vcconnar`, `fccrocke` с `%d`) на месте и в русском слое.
- `pro_scen.msg` без английских реликтов; `scrnset.msg` строка 57 без реликтов *Fallout: Nevada*.
- Боевые выкрики Мирии (139 реплик `42800..42973` в `combatai.msg`) и уровни `pro_crit.msg` (`55000..55301`) на месте; в `npcarmor.ini` прописана огненная броня гекко (PID `652`).

---

## 3. Обязательный разбор рантайм-логов (НЕ ограничиваться exit code 0!)

После запуска `fallout2.exe` или `verify_engine_launch.py` обязательно проверять в `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` и `Fallout2_HD\`:
1. **`sfall-log.txt`:**
   - Убедиться, что строка инициализации DX9 закончилась `Creating D3D9 Device... Done` (а НЕ `Failed!`!).
   - Проверить список `Add mods from mods_order.txt file:` сверху вниз и убедиться, что нужные `.dat` и `rpu_russian_uncensored.dat` реально смонтировались.
   - Убедиться, что `LimitFPS` / `DialogPanelAnimDelay` / `MovieTimer_artimer*` применились как ожидалось.
2. **`debug.log`:**
   - Искать `Script Error:`, `OPCODE ERROR:`, `op_obj_pid: obj is NULL`, `Error opening base mod`, `Error: [text not found]`, `Out of bounds`. Наличие хотя бы одной ошибки означает, что фикс **НЕ ПРИНЯТ**.
3. **`crash.dmp`:** любое появление файла в корне профиля — мгновенный СТОП.

---

## 4. Маркировка крупных геймплейных модулей (`[ТЕСТИРУЕТСЯ]`)

Все новые крупные авторские модули, меняющие механику игры (стелс, воровство, боевой ИИ, переработка статов), до финальной обкатки обязаны иметь статус **`[ТЕСТИРУЕТСЯ]`**:
1. В `README.md` / документации модуля: `[ТЕСТИРУЕТСЯ] Название Модуля`.
2. В `.ini` файле модуля: строка `; [ТЕСТИРУЕТСЯ] ...` в шапке.
3. В `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md` и `Fallout.md`: префикс `[ТЕСТИРУЕТСЯ]`.
4. В карточках и переключателях `Fallout2_NextGen_Launcher`: плашка `(ТЕСТИРУЕТСЯ)`.
5. Авторство новых модулей указывать строго как `genix106`.

---

## 5. Протокол синхронизации с другими чатами (`Multi-Agent Sync`)

После прохождения всех проверок сразу обновить в `E:\FALLOUT Ult pjt\` (и синхронизировать в зеркало `d:\AG games mods\fallout2-ultimate-wasteland-2026\`):
1. `PATCHES_REGISTRY.md` -> новая уникальная строка `FIX-XX` (проверив последний занятый номер!).
2. `MASTER_CHANGELOG.md` -> техническое описание, затронутые файлы и результат теста.
3. `Fallout.md` (Section 0 Live Sync Log) -> запись сверху с таймстемпом `[YYYY-MM-DD HH:MM]`.
4. Зафиксировать атомарный коммит через `git status -s` -> `git commit` (не выполнять `git push` без явной команды Геннадия).
