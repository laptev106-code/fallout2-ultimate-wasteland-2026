# Финальная независимая проверка спорных позиций `AG-01`, `AG-02/G02` и `AG-03` (Antigravity)

- **Основание:** [02_REVIEW_GPT.md](file:///E:/FALLOUT%20Ult%20pjt/Agent_Bridge/Balance_Master_2026/02_REVIEW_GPT.md), [03_MASTER_BALANCE_SPEC.md](file:///E:/FALLOUT%20Ult%20pjt/Agent_Bridge/Balance_Master_2026/03_MASTER_BALANCE_SPEC.md)
- **Скрипт и данные расчёта:** [verify_final_review.py](file:///E:/FALLOUT%20Ult%20pjt/Agent_Bridge/Balance_Master_2026/ANTIGRAVITY/verify_final_review.py) -> [final_review_data.json](file:///E:/FALLOUT%20Ult%20pjt/Agent_Bridge/Balance_Master_2026/ANTIGRAVITY/final_review_data.json)
- **Ограничения соблюдены:** игра не запускалась; игровые файлы и документы координатора `00–03` не изменялись; повторный полный аудит не проводился.

---

## Краткий вердикт

| Позиция | Вердикт | Итог проверки по исходникам и расчётам |
|---|---|---|
| **`AG-01`** (`gl_rpg26` + `CB` на `HOOK_TOHIT`) | **Полное согласие с GPT** | Инверсия `CH 5 -> 8` (`77% -> 71%`) доказана для порядка `EcCo -> rpg26 -> CB`, но не для обратного (`83%`). Реальный порядок двух обычных хуков зависит от `db_get_file_list` (`ScriptExtender.cpp:538`) и требует проверки в логе. |
| **`AG-02`** (обход спада 12ga на критах Model A) | **Опровержение GPT ПРИНЯТО — отзыв `AG-02`** | Моя претензия этапа 1/2 была ошибочной. И `gl_pbs_critical_table.ssl:401-407`, и `gl_pbs_damage_mod.ssl:317-327` синхронно обновляют и `arg`, и `ret`. Автоматического отката спада 12ga (`×5/×10`) на критах Model A нет. |
| **`G02`** (порядок `spec`-хуков `CB` vs `companion_revive`) | **Полное согласие с GPT** | Оба скрипта регистрируются через `register_hook_proc_spec(HOOK_COMBATDAMAGE)` в `start()`. По `HookScripts.cpp:173-177` и `Common.cpp:139` `spec`-хуки исполняются в порядке регистрации; порядок загрузки `db_get_file_list` без лога `UNKNOWN`. Риск `14 HP` vs `KO 1 HP` реален. |
| **`AG-03`** (криты Головы Model A vs Торса и гипотеза Model B) | **Частичное согласие + ключевое уточнение по `Finesse`** | GPT верно исправил отсутствие `DAM_BYPASS` в строке `sev=5` Торса (`combat.cc:226`: `55.17` вместо `67.40`, `2.57×` вместо `3.14×`). Но при учёте реального `Finesse` (`+30 DR` без обхода, `damage_mod.h:71-82`) **живая `Model A` ломает Голову ещё сильнее** (`9.77` vs `51.70`, `5.29×`!). Расчёт подтверждает преимущество **гипотезы GPT `Model B` (`DAM_BYPASS` на `sev 3–5` без `DAM_DEAD`)** — она даёт чистую тактическую развилку и не делает Голову имбой. |

---

## 1. `AG-01` — Аура Харизмы (`gl_rpg26`) vs CQB (`gl_combat_ballistics`)

### Проверка строк исходников
- [gl_pbs_hitchance_mod.ssl](file:///E:/Projects/Fallout2_DevKit/repos/fo2_ecco/scripts_src/_pbs_main/gl_pbs_hitchance_mod.ssl#L85-L91): обновляет только `ret0` и `arg0` (`math_clamp(hitChanceRaw + tohitMod, -100, 95)`), **не меняет `arg7`**.
- [gl_rpg26.ssl](file:///E:/FALLOUT%20Ult%20pjt/tools/gl_rpg26.ssl#L134-L143): вычисляет `base_chance = hit_chance` (если `hit_chance < 95 && raw_chance != hit_chance`), затем записывает `updated_raw = base_chance + delta` и в `arg0`, и в `arg7` — тем самым вшивая `near_mod (-20)` в `arg7`.
- [ScriptExtender.cpp](file:///E:/Projects/Fallout2_DevKit/repos/sfall/sfall/Modules/ScriptExtender.cpp#L534-L556): глобальные скрипты собираются через `fo::func::db_get_file_list("scripts\\gl*.int", &filenames)` без явной сортировки в C++ коде. По [HookScripts.cpp](file:///E:/Projects/Fallout2_DevKit/repos/sfall/sfall/Modules/HookScripts.cpp#L172-L177) и [Common.cpp](file:///E:/Projects/Fallout2_DevKit/repos/sfall/sfall/Modules/HookScripts/Common.cpp#L139) обычные хуки выполняются **в обратном порядке регистрации**.

### Воспроизводимый расчёт (`verify_final_review.py`)
Вход: `PID 23`, `d = 1`, `R = 85`, `EcCo NPC N = -20`, `PartyLongD1 = 8`.

| Случай | После 1-го `(arg0, arg7)` | После 2-го `(arg0, arg7)` | `CB expect` | `CB pass` | Итог |
|---|---:|---:|---:|---:|---:|
| `CH 5`, `EcCo -> rpg26 -> CB` | `(65, 85)` | `(65, 85)` | `65` | `1` | `77` |
| `CH 8`, `EcCo -> rpg26 -> CB` (оригинал) | `(65, 85)` | `(71, 71)` | `51` | **`0`** | **`71`** |
| `CH 8`, `rpg26 -> EcCo -> CB` (оригинал) | `(91, 91)` | `(71, 91)` | `71` | `1` | `83` |
| `CH 2`, `EcCo -> rpg26 -> CB` (оригинал) | `(65, 85)` | `(62, 62)` | `42` | **`0`** | **`62`** |
| `CH 8`, `EcCo -> rpg26 -> CB` (разделённый `arg7 = raw + A`) | `(65, 85)` | `(71, 91)` | `71` | `1` | `83` |
| `CH 8`, `rpg26 -> EcCo -> CB` (разделённый `arg7 = raw + A`) | `(91, 91)` | `(71, 91)` | `71` | `1` | `83` |
| `CH 8`, `R = 105`, `EcCo -> rpg26 -> CB` (разделённый `arg7`) | `(85, 105)` | `(91, 111)` | `91` | `1` | `87` |
| `CH 2`, `R = 25`, `EcCo -> rpg26 -> CB` (разделённый `arg7`) | `(5, 25)` | `(5, 22)` | `2` | **`0`** | `5` *(срабатывает пол `min_cap=5` — безопасный отказ)* |

### Вывод по `AG-01`
**Согласен с формулировкой GPT в `02_REVIEW_GPT.md` и `03_MASTER_BALANCE_SPEC.md` (тест `H`):**
- Утверждать 100% воспроизведение инверсии на EXE до чтения порядка из лога действительно преждевременно.
- Защиту `cb_unknown` отключать нельзя.
- Если тест `H` подтвердит порядок `EcCo -> rpg26`, разделение `arg7 = raw_chance + delta` закрывает оба порядка на нормальных входах, но для краевого случая `delta < 0` + `min_cap = 5` (строка `CH 2, R = 25`) нужно явно учитывать потолки и полы, как требует `03_MASTER_BALANCE_SPEC.md`.

---

## 2. `AG-02` и `G02` — `HOOK_COMBATDAMAGE` (12ga, Model A и `companion_revive`)

### Опровержение `AG-02`: подтверждаю правоту GPT
Повторное построчное чтение показало, что мой вывод на этапах 1–2 был **ошибкой**:
1. [gl_pbs_critical_table.ssl](file:///E:/FALLOUT%20Ult%20pjt/standalone_mods/combat_ballistics/scripts/gl_pbs_critical_table.ssl#L327-L330): `combatdamage_handler` регистрируется при первой фазе `#55`, то есть **после** всех стартовых регистраций; как обычный хук `#5` он выполняется раньше `gl_pbs_damage_mod`.
2. [gl_pbs_critical_table.ssl](file:///E:/FALLOUT%20Ult%20pjt/standalone_mods/combat_ballistics/scripts/gl_pbs_critical_table.ssl#L401-L407): обновляет одновременно и аргументы (`set_sfall_arg(4, targetFlags)`, `set_sfall_arg(5, attackerFlags)`, `set_sfall_arg(8, attackMult)`), и возвраты (`set_sfall_return(amount..attackerFlags)`).
3. [gl_pbs_damage_mod.ssl](file:///E:/Projects/QA_Archive_20261216/Fallout2_QA_Three_20261215/phase3_combat/candidate/gl_pbs_damage_mod.ssl#L317-L327): синхронизирует `ret0..ret4` с `arg2/3/4/5/10`.
4. [gl_combat_ballistics.ssl](file:///E:/FALLOUT%20Ult%20pjt/standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl#L1177-L1192): проверяет **равенство** `ret` и `arg` (`effective_t != flagsTarget`, `ret0 != amountTarget` и т.д.), а не сам факт `prior_count > 0`.

Следовательно, добавление `DAM_CRITICAL` в `Model A` не вызывает автоматического обхода спада `12ga` (`×5/×10`). **`AG-02` в формулировке «обязательный обход ×5» официально снимаю.**

> [!WARNING]
> **Прозрачное примечание о рабочей копии `E:`:** в локальном патче `E:` (выполненном ранее по прямой просьбе владельца, `tools/_e_live_patch_20261225/apply_e_patch.py`) ветка `AG-02` переведена на чтение `cur_dmg = ret0` с эвристической защитой `revive_ko`. При сборке будущего единого патча после утверждения спецификации эту правку в `CB:1177-1192` следует **откатить** к чистому исходнику RC195 (равенство `ret` и `arg`), как справедливо требует GPT. `D:` и `RC195` этой правкой не затронуты.

### `G02`: подтверждаю актуальность проверки
- `gl_combat_ballistics.ssl:1925` и `gl_companion_revive.ssl:1023` оба регистрируют `register_hook_proc_spec(HOOK_COMBATDAMAGE, ...)` в `start()`.
- По `HookScripts.cpp:173-177` и `Common.cpp:139` `spec`-хуки идут **в порядке регистрации**. Порядок `db_get_file_list("scripts\\gl*.int")` в `ScriptExtender.cpp:538` не гарантируется именами DAT.
- Поэтому сценарий `D2` (`20 HP`, вход `30` картечью на `d=13`: `14 HP` vs `KO 1 HP`) остаётся корректным открытым **P0-тестом** до живого замера порядка `#5`.

---

## 3. `AG-03` — Инверсия критов Головы vs Торса и альтернативная формула `Model B`

### 3.1. Проверка фактологии и источников
1. **Таблица `KILL_TYPE_MAN` в [combat.cc](file:///E:/Projects/Fallout2_DevKit/repos/fallout2-ce/src/combat.cc#L189-L273):**
   - `HIT_LOCATION_TORSO` (строки `220–226`):
     - `sev 0`: `{3, 0}`
     - `sev 1`: `{3, DAM_BYPASS}`
     - `sev 2`: `{4, DAM_KNOCKED_DOWN | DAM_BYPASS}`
     - `sev 3`: `{4, DAM_KNOCKED_DOWN | DAM_BYPASS}`
     - `sev 4`: `{6, DAM_KNOCKED_OUT | DAM_BYPASS}`
     - `sev 5` (**строка `226`, ID сообщения `5021`**): `{6, DAM_DEAD}` — **`DAM_BYPASS` отсутствует** *(мелкое уточнение к тексту GPT: `5021` — это ID сообщения, а не номер строки)*.
   - `HIT_LOCATION_UNCALLED` (строки `265–272`) после патча `sfall` [Criticals.cpp:284](file:///E:/Projects/Fallout2_DevKit/repos/sfall/sfall/Modules/Criticals.cpp#L284) совпадает с `TORSO` (в `sev 5` также нет `DAM_BYPASS`).
   - `HIT_LOCATION_HEAD` (строки `193–199`): в ваниле `DAM_BYPASS` есть на `sev 1, 2, 3, 4` (`sev 5` — `DAM_DEAD` без `DAM_BYPASS`).
   - **Признаю ошибку этапа 1:** моя функция `roll_crit_vanilla_human` ошибочно ставила `DAM_BYPASS` на `sev 5`. GPT прав: при корректной строке `sev 5` без обхода среднее `143/363` (`no Finesse`, `BC+20`) равно **`55.174`** (а не `67.397`), отношение к `Head Model A` (`21.495`) равно **`2.57×`** (а не `3.14×`).
2. **Проверка `DT_MODE_ADD` и `Finesse` в [damage_mod.h](file:///E:/Projects/Fallout2_DevKit/repos/fo2_ecco/scripts_src/_pbs_headers/damage_mod.h#L4-L5) и [L41-L85](file:///E:/Projects/Fallout2_DevKit/repos/fo2_ecco/scripts_src/_pbs_headers/damage_mod.h#L41-L85):**
   - `DT_MODE_ADD = 1`, поэтому `ecco_config/combat.ini dt_mode_negative=1, dt_mult_negative=1.3` даёт `DT' = 15 + 0.1 * (-10) * 1.3 = 13.7` (и `1.7` при обходе) — **расчёт GPT полностью точен**.
   - **Строки `71–82`:** штраф черты `Finesse` (`targetDR += 30`) применяется **строго в ветке `else` (когда `bypassArmor == false`)**.

### 3.2. Сводная таблица крита `Sniper Rifle (143)` против `PID 250` (`HP 150, EN 8, DT 15, DR 55, art 71`)

Все числа получены [verify_final_review.py](file:///E:/FALLOUT%20Ult%20pjt/Agent_Bridge/Balance_Master_2026/ANTIGRAVITY/verify_final_review.py) при броске `raw = 33`, `BC+20` (веса `0/25/25/20/10/20%`). Сравнены:
- **`Torso CE`**: `combat.cc:220-226` (`sev 5`: `DAM_DEAD` без `DAM_BYPASS`).
- **`Head ModA`**: живой `gl_pbs_critical_table.ssl:249-262` (нет `DAM_BYPASS`, `m = 3/3/4/4/5/5`).
- **`Head ModB`** *(гипотеза GPT из `03_MASTER_BALANCE_SPEC.md`)*: `Model A` + `DAM_BYPASS` только на **`sev 3–5`**.
- **`Head ModC`** *(контроль)*: `Model A` + `DAM_BYPASS` на **`sev 2–5`**.

| Патрон / `Finesse` | `Torso CE` (`IK 20%`, `CC 10%`) | `Head ModA` live (`CC 46%`) | **`Head ModB` (`sev 3–5`)** | `Head ModC` (`sev 2–5`) | `Head Van CE` (`IK 20%`) |
|---|---:|---:|---:|---:|---:|
| `363 FMJ`, без `Finesse` | **`55.17`** | **`21.50`** | **`44.92`** | `55.11` | `66.02` |
| **`363 FMJ`, с `Finesse` (+30 DR!)** | **`51.70`** | **`9.77` (`5.29×` ниже!)** | **`39.86`** | `52.94` | `62.55` |
| `642 AP`, без `Finesse` | `52.75` | `37.71` | `46.65` | `50.54` | `61.99` |
| `642 AP`, с `Finesse` (+30 DR!) | `49.22` | `25.80` | `41.51` | `48.34` | `58.46` |

### 3.3. Полное сравнение на выстрел и на ОД (`BC+20`, `Torso: 95% / 6 AP`, `Head: 88% / 7 AP`, учёт `AimedNormalBonus +30% cap 12`)

Сравнение учитывает шанс попадания, шанс крита (`L18` без `Sniper`: `LK 9%`, с `Finesse` `+10%`; `L24` с `Sniper`: `90%`), обычный и критический урон, `6 vs 7 AP` и вероятность нейтрализации угрозы за выстрел (`IK` или `KO/LOSE_TURN`, с учётом реального `EN 8` у `PID 250`).

| Патрон / `Finesse` / Уровень | `Torso CE (6 AP)` урон (урон/AP, нейтр.) | `Head ModA (7 AP)` live | **`Head ModB (7 AP)` (`sev 3–5`)** | `Head ModC (7 AP)` (`sev 2–5`) |
|---|---|---|---|---|
| `363 FMJ`, без Fin, `L18` | `13.89` (`2.32/AP`, `2.6%`) | `15.38` (`2.20/AP`, `19.8%`) | **`25.48` (`3.64/AP`)** | `29.87` (`4.27/AP`) |
| `363 FMJ`, без Fin, `L24` | `48.56` (`8.09/AP`, `25.9%`) | `18.56` (`2.65/AP`, `38.4%`) | **`38.13` (`5.45/AP`)** | `46.63` (`6.66/AP`) |
| **`363 FMJ`, с Fin, `L18`** | `13.04` (`2.17/AP`, `5.4%`) | **`7.17` (`1.02/AP`, `23.9%`)** | **`22.80` (`3.26/AP`)** | `29.59` (`4.23/AP`) |
| **`363 FMJ`, с Fin, `L24`** | `45.51` (`7.58/AP`, `26.2%`) | **`8.46` (`1.21/AP`, `38.8%`)** | **`33.85` (`4.84/AP`)** | `44.89` (`6.41/AP`) |
| `642 AP`, без Fin, `L18` | `20.61` (`3.43/AP`, `2.6%`) | `27.31` (`3.90/AP`, `19.8%`) | **`31.17` (`4.45/AP`)** | `32.84` (`4.69/AP`) |
| `642 AP`, без Fin, `L24` | `47.16` (`7.86/AP`, `25.9%`) | `32.59` (`4.66/AP`, `38.4%`) | **`40.07` (`5.72/AP`)** | `43.31` (`6.19/AP`) |
| `642 AP`, с Fin, `L18` | `18.69` (`3.11/AP`, `5.4%`) | `19.43` (`2.78/AP`, `23.9%`) | **`27.59` (`3.94/AP`)** | `31.14` (`4.45/AP`) |
| `642 AP`, с Fin, `L24` | `43.96` (`7.33/AP`, `26.2%`) | `22.38` (`3.20/AP`, `38.8%`) | **`35.63` (`5.09/AP`)** | `41.40` (`5.91/AP`) |

### Вывод по `AG-03` и альтернативе `Model B`
1. **GPT прав по методу оценки:** нельзя судить по одному условному криту без `DAM_DEAD`, `6 vs 7 AP`, `Finesse`, `642 AP` и `CC`. При `642 AP` без `Finesse` на `L18` даже живая `Head ModA` уже обгоняет `Torso` (`3.90` vs `3.43/AP`, `19.8%` vs `2.6%` контроля).
2. **Однако на базовом `363 FMJ` и особенно со снайперской чертой `Finesse` живая `Model A` действительно провальна по урону:**
   - С `Finesse` `Head ModA` бьёт **`7.17` (`1.02/AP`)** на `L18` и **`8.46` (`1.21/AP`)** на `L24` — в **2.1–6.3 раза слабее Торса по урону на ОД**! (Критический провал возникает из-за того, что `Finesse +30 DR` наказывает непробивающие криты, а `Torso` с `DAM_BYPASS` этот штраф игнорирует.)
   - Даже без `Finesse` на `363 FMJ` `Head ModA` уступает `Torso` по `dmg/AP` и на `L18` (`2.20` vs `2.32`), и на `L24` (`2.65` vs `8.09`).
3. **Поддерживаю гипотезу GPT `Model B` (`DAM_BYPASS` только на `Head sev 3–5`, без `DAM_DEAD`, без расширения Глаз):**
   - На **`L18`** `Head ModB` уверенно выигрывает у `Torso` во **всех 4** комбинациях патронов/Finesse (`3.26–4.45/AP` против `2.17–3.43/AP`) и даёт `20–24%` контроля.
   - На **`L24`** сохраняется здоровая тактическая развилка: **`Torso`** даёт выше чистый `dmg/AP` (`7.33–8.09` против `4.84–5.72`) и `~17%` мгновенной смерти (`DAM_DEAD`), а **`Head ModB`** даёт **`38–39%` контроля (KO/LOSE_TURN)** и надёжное пробитие тяжёлой брони даже с `Finesse`.
   - **`Head ModC` (`sev 2–5`)** приближается к `Torso` слишком близко (`6.41–6.66/AP` на `L24` + `38%` контроля) — его брать не стоит, `Model B` сбалансирована заметно лучше.

---

## 4. Итоговая позиция для утверждения `03_MASTER_BALANCE_SPEC.md`

- Согласен с планом `03_MASTER_BALANCE_SPEC.md` (версия `0.1`):
  1. **Утвердить сразу:** `G01` (стенд v1.2), `AG-12` (документация), `G03` (`gl_party_equip`).
  2. **Провести узкие живые тесты `H` (`AG-01`) и `D2` (`G02`)** для фиксации фактического порядка хуков в sFall 5.1.5.1.
  3. **`AG-02` считать закрытым** (опровергнут кодом; временную правку `CB:1177-1192` на `E:` откатить при сборке единого патча).
  4. **По `AG-03` рекомендовать владельцу к утверждению именно `Model B` (`DAM_BYPASS` на `Head sev 3–5`)** после проверки реальной таблицы `TORSO` в EXE — это исправляет обвал урона `Finesse` (`9.77 -> 39.86`) без возврата ванильных ваншотов и без расширения `Eyes`.
