# Карта реализации: пакет исправлений UWE 1.1.5 (`UWE-1.1.5-BUGFIX-PACK`)

> **Дата:** 2026-12-30  
> **Эталон:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` (`RELEASE_HOLD: YES`, `HD` отложен, `ClassicCombat=1` и `fallout2.cfg combat_difficulty=2` не меняем).  
> **Основание:** [UWE_115_REPAIRS_AND_THROWING_RU.md](UWE_115_REPAIRS_AND_THROWING_RU.md), живой `sfall-log.txt` (`674` строки), бинарный разбор победителей VFS.  
> **Граница пакета:** только технические исправления и проверки (пункты 1–7 очереди). Переработка метания `FIX-211..213` и полиция Реддинга идут следующими отдельными этапами после закрытия этого пакета.

---

## Этап 1. Подтверждённые скриптовые баги (делаем в этом пакете)

### 1.1. Двери: `zimtldor.int` (`110x obj_unlock - obj is NULL`)
- **Победитель VFS:** `mods/rpu_y_ecco.dat::scripts\zimtldor.int` (`12 952` Б, SHA-256 `6a52738268cd...`, перекрывает `master.dat` и `rpu.dat`).
- **Доказательство (байткод):**
  - `map_enter_p_proc` (`0x0C4E..0x0C75`): без проверки `self_obj != 0` читает `local_var(0)` и вызывает `obj_lock(self_obj)` (`0x0C68`) либо `obj_unlock(self_obj)` (`0x0C74`).
  - `map_update_p_proc` (`0x0C90..0x0CB7`): идентичный блок (`0x0CAA` / `0x0CB6`).
  - Ошибка `sfall-log.txt:L222..L667` (`109` чистых + `1` склеенная строка на `L241`).
- **Решение (минимальная адаптация):**
  - Не перекомпилировать весь скрипт (чтобы не сбить логику EcCo `door_damage_proc` / `check_tamper`).
  - Вставить проверенный заглушечный переход в конец `zimtldor.int` для обоих обработчиков (`map_enter_p_proc` и `map_update_p_proc`): если `self_obj == 0`, сразу прыгать в эпилог (`0x0C76` / `0x0CB8`), не вызывая `local_var` / `obj_lock` / `obj_unlock`. При `self_obj != 0` поведение на 100% прежнее.
  - Положить пропатченный `scripts\zimtldor.int` в `mods/ecco_top_compat.dat` (грузится строго ниже `rpu_y_ecco.dat`, только в `Fallout2_Gameplay`).
- **Проверка:** стековый симулятор VM по всем веткам (`self_obj == 0`, `self_obj != 0` + `local_var(0)==0/1`, стек `[0]`), сохранение остальных `43` файлов `ecco_top_compat.dat`.
- **Заметка по соседним дверям:** `ziwoddor.int`, `zilckdor.int`, `didoor.int`, `nidoor.int` имеют похожую структуру, но в живом логе ошибок по ним `0` — в этот пакет их не трогаем, фиксируем как наблюдение.

### 1.2. Нью-Рино: `ncprosti.int` (`9x obj_can_see_obj - obj is NULL`)
- **Победитель VFS:** `mods/rpu.dat::scripts\ncprosti.int` (`14 284` Б, SHA-256 `e6ff829dad2d...`).
- **Доказательство (байткод):**
  - `critter_p_proc` (`0x08A0..0x08AB`): вызывает `obj_can_see_obj(new_reno_cats_paw_obj, dude_obj)` без проверки `new_reno_cats_paw_obj != 0` (в таблице идентификаторов `0x0228: new_reno_cats_paw_obj`).
  - `talk_p_proc` (`0x0B7E..0x0B95`, `0x0BC0..0x0BCB`, `0x0BF4..0x0BFF`), `timed_event_p_proc` (`0x1B4C, 0x1B58, 0x1B8E, 0x1BC2`) и `Node009` (`0x2F28..0x2F33`, `0x2F64..0x2F6F`): напрямую передают `party_member_obj(PID)` в `obj_can_see_obj(self_obj, ...)` для `Robobrain (0x0100004F)`, `Marcus (0x010000A1)`, `Myron (0x010000A0)` и `Sulik (0x01000061)`. Когда спутника нет в отряде, возвращается `0` (`NULL`).
  - Ошибка `sfall-log.txt:L370..L378` (`9` записей подряд).
- **Решение (минимальная адаптация):**
  - Добавить безопасные байткод-заглушки в конец `ncprosti.int` (возвращают `0`, то есть `false`, если любой из передаваемых объектов равен `0`; при живых объектах вызывают штатный `obj_can_see_obj` без изменения логики реакций, диалогов и бокса).
  - Перекрыть все `11` опасных вызовов (`critter_p_proc` + `talk_p_proc` + `timed_event_p_proc` + `Node009`).
  - Положить `scripts\ncprosti.int` в `mods/turn07_gameplay_fixes.dat` (только `Fallout2_Gameplay`, ниже `rpu.dat`, сохранив все остальные `55` записей).
- **Проверка:** стековый симулятор VM по всем `11` точкам (`NULL` и не-`NULL` комбинации, стек на выходе равен ожидаемому).

---

## Этап 2. Диагностика и оценка пунктов 3–7 (разделение: настоящий баг / норма / без правок)

| Пункт | Проверка по факту | Решение в пакете `1.1.5-BUGFIX-PACK` |
| --- | --- | --- |
| **3a. Мисс Китти (`COMBATAI.MSG #4`)** | В `ecco_top_compat.dat::data\ai.txt` пакет `[Tough Citizen]` (`packet_num=24`) имеет **0** пропусков в `combatai.msg` (`1200..1299`, `2200..2272` все на месте). Движок выдал `said message 4` и `couldn't find message #4` — это **не** отсутствие реплик пакета, а сбой индекса `4` в логике выкрика движка. | Не выдумывать фиктивную строку `{4}` в `combatai.msg` (загрязнит базу). Оставить под точечную трассировку при следующей живой сцене. |
| **3b. Пропуски в `data\ai.txt` vs `combatai.msg`** | Найдены **реальные** пропуски в `EN` и `RU`: `Khan`/`Tough Khan` (`hit_head 1707..1709`), 9 пакетов SF (`move 32127/32227/32427/32827/33027/33127`), `Crazed Robot`/`Rat God` (`10000/10060/10100/10160` — намеренно пустые). | Пометить к вычистке `ai.txt` отдельным проходом (менять границы `*_end` только после сверки с ванилью RPU). В этот пакет не смешивать. |
| **3c. Музыка карты (`L273`)** | Все `18` треков из `maps.txt` есть в `data\sound\music\`; `19reno.wav` исправен (`2ch, 44100 Hz, 16 bit, 194.6 s`). Ошибка случилась строго внутри загрузки сейва (`LOADSAVE #25 -> #26`). | Ложное срабатывание тайминга загрузки / DShow (файлы целы). Править аудио не требуется. |
| **3d. Курсор (`Mouse set shape is null`)** | `L179` при инициализации, `L673–L674` при выходе. Внутри игры `0` ошибок. | Безвредное сообщение старта/завершения движка. Правки не нужны. |
| **3e. Память (`Heap Warning: 9115 bytes`, 3x)** | `Total free size: 13963` в `4` блоках — фрагментация старого аллокатора FO2, не падение и не доказанная утечка. `OverrideArtCacheSize=1` и `NumPathNodes=4` уже выставлены. | Отслеживать на длинных сессиях; ничего наугад не отключать. |
| **4. Проверка Wave 2/3** | Проверить статически (`engine_full_audit`, `deep_balance_audit`, `audit_gvar_strict`, `checksums.json`). | Живая проверка в игре остаётся отдельно (владелец проведёт после патча). |
| **5. Перекрытия Мирия / головы / торговля** | `mcmiria.int`: `DB_Enchanced_Miria.dat` (`52` proc) vs `talking_heads_that_rpu_map_update_patch.dat` (`52` proc) — `0` потерянных процедур. `dcvic.int`: `77/77`, `0` расхождений. `vcdrtroy.int`: `99` vs `96`, `0` потерянных процедур EcCo. `gl_pbs_barter.int`: победитель `qa_medicine_nagor_revive.dat` (`621b0f991aac`, с `ECO-BAG`/`ECO-Q0`). | Потери поведения не подтверждены. Ничего не менять. |
| **6. `AllowUnsafeScripting=2`** | Сканер опкодов `write_byte`/`write_short`/`write_int` нашёл потенциальные обращения к памяти в `mcdavin.int` (`talking_heads_that_rpu_map_update_patch.dat`) и `gl_invenfilter.int` (`turn07_gameplay_fixes.dat`). | **Не понижать** `AllowUnsafeScripting=2` без полной декомпиляции и проверки обоих скриптов. |
| **7. Настройки, `checksums.json` и совместимость** | `combat_difficulty=2`, `game_difficulty=2`, `AllowDShowSound=1`, `ItemInstantMoveKey=29`, `LimitFPS=0`, `ProcessorIdle=1`, `SCR_WIDTH=1280`, `SCR_HEIGHT=720`, `DATA/scripts/` и `data/text/` пусты. | После патча `zimtldor.int` и `ncprosti.int` обновить `checksums.json` (обе копии) и прогнать все аудиты. |

---

## Этап 3. Порядок реализации и приёмки этого пакета

1. Резервная копия `ecco_top_compat.dat`, `turn07_gameplay_fixes.dat` и обеих `checksums.json` в `Backups/pre_v115_bugfix_pack_20261230/`.
2. Патч байткода `zimtldor.int` -> проверка VM-симулятором (`self_obj == 0`, `self_obj != 0`, обе ветки `local_var(0)`) -> упаковка в `mods/ecco_top_compat.dat` (с проверкой, что все остальные `42` записи побайтно неизменны).
3. Патч байткода `ncprosti.int` -> проверка VM-симулятором по всем `11` точкам (`NULL` / не-`NULL`, `0` / `1`, баланс стека) -> упаковка в `mods/turn07_gameplay_fixes.dat` (с проверкой, что все остальные `55` записей побайтно неизменны).
4. Обновление обеих копий `checksums.json` (`repo` + `E:\Games\Fallout2_Ultimate\`).
5. Проверка: `engine_full_audit.py`, `deep_balance_audit.py`, `audit_gvar_strict.py`, `test_balance_switch.py`, `check_patch_board.py`.
6. Запись в `PATCHES_REGISTRY.md` (`UWE-1.1.5-BUGFIX-PACK`), `MASTER_CHANGELOG.md`, `NEXT_PATCH.md`, `Fallout.md §0`.

---

## Этап 4. Следующие пакеты (после закрытия этого)

1. **Пакет метания и подбора (`FIX-211`–`FIX-213`):** кривая дальности копья (сила `1..10`, навык `60..180%`, `3 010` пар без инверсий), кол до `14`, заточенное копьё до `16`, метание обычных ножей, запрет NPC бросать последнее оружие, автосбор и удобный ручной подбор своих предметов, скрытность и баланс критов.
2. **Единая пересборка 4 каналов `1.1.5`:** автообновление, ручной патч, модпак без лаунчера и установщик из актуального `E:`.
3. **После `1.1.5`:** полиция, драки, преступления и тюрьмы (пилот в Реддинге), затем небоевые навыки, перки и экономика.
