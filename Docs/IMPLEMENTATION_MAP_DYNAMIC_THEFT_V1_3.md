# Карта реализации: доработка динамического воровства и влияния свидетелей (`dynamic_theft v1.3` + `gl_pbs_steal`)

> **Следующая доработка №1** — надёжность кражи, полномочий, сдачи и камеры. [Очередь](../PRODUCT.md) · [Карта «Закон Пустоши»](WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md) · [Обоснование S12](UWE_115_SYSTEMS_RU.md). Ниже сохранена история v1.3.

> **Статус:** `[НЕДОДЕЛАНО / ПРОШЛО ДВИЖКОВЫЙ АУДИТ — В ПЛАН ПАТЧА v1.1]` · **Профиль:** строго `Fallout2_Gameplay` (`Fallout2_HD` не затрагивается).  
> **Проверено по исходникам движка и sFall 5.1.5.1:** `fallout2-ce/src/{interpreter_extra.cc, combat_ai.cc, skill.cc, inventory.cc, actions.cc}`, `sfall opcode list.md`, `sfall function notes.md`, `tools/hookscripts.md`, `tools/compile.exe`.  
> **Связанные файлы:** [Fallout.md §7 п.15](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md), [gl_dynamic_theft.ssl](file:///E:/FALLOUT%20Ult%20pjt/standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl), [gl_pbs_steal.ssl](file:///E:/FALLOUT%20Ult%20pjt/tools/gl_pbs_steal.ssl), [dynamic_theft.ini](file:///E:/Games/Fallout2_Ultimate/Fallout2_Gameplay/mods/dynamic_theft.ini), [ecco_config/misc.ini](file:///E:/Games/Fallout2_Ultimate/Fallout2_Gameplay/ecco_config/misc.ini).

---

## 1. Почему текущая система недоделана (факты аудита кода и движка)

В игре уже работают две заметные части воровства:
- ограничение на габаритные вещи в [gl_pbs_steal.ssl](file:///E:/FALLOUT%20Ult%20pjt/tools/gl_pbs_steal.ssl#L379-L399) (крупный предмет у бодрствующего NPC не вытащить при низком `Steal`, оружие из рук снимается только у оглушённой/лежащей цели);
- базовый перехват сундуков, столов и карманной кражи в [gl_dynamic_theft.ssl](file:///E:/FALLOUT%20Ult%20pjt/standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl).

Однако при карманной краже рядом с другими NPC система фактически ломается из-за **шести конкретных проблем** (4 в скриптах и 2 скрытых ограничения самого движка Fallout 2):

1. **Математика `gl_pbs_steal.ssl` не знает об окружающих NPC.**  
   В `steal_hook` ([строки 371–469](file:///E:/FALLOUT%20Ult%20pjt/tools/gl_pbs_steal.ssl#L371-L469)) шанс успеха (`stealChance`) и поимки (`catchChance`) зависят только от `rawSize`, цены безразмерных вещей, `steal_count`, лица **самой жертвы** (`is_in_front(thief, target)`), `isProne` и `AG/PE` **одной жертвы**. Стоят рядом 0 или 10 человек — на бросок `gl_pbs_steal` это даёт `0%` влияния.

2. **Разорванный стык `gl_dynamic_theft` -> `gl_pbs_steal`.**  
   По [hookscripts.md](file:///E:/FALLOUT%20Ult%20pjt/tools/hookscripts.md#L56-L64) `register_hook_proc` (`gl_dynamic_theft`) всегда выполняется раньше `register_hook_proc_spec` (`gl_pbs_steal`). Сейчас работают только два крайних исхода: либо жёсткая отмена `DYN_BLK` (`set_sfall_return(2)`), либо `0` — и тогда `gl_pbs_steal` бросает кубик как в пустой комнате.

3. **Скрытая ловушка движка №1 — `obj_can_see_obj` «ослепляет» свидетелей в толпе и в Стелсе.**  
   По исходникам движка (`interpreter_extra.cc:1783`, `combat_ai.cc:3499`):
   - `obj_can_see_obj(cr, dude_obj)` внутри сначала вызывает `isWithinPerception(cr, dude_obj)`, который при активном `Sneak` режет дистанцию видимости в 4 раза (`(PE * 5) / 4`, под Стелс-боем ещё в 2 раза — до `2–3` гексов). Получается **двойной штраф Стелса**: сначала движок отбрасывает свидетеля в `obj_can_see_obj`, а потом скрипт ещё раз вычитает `eff_sneak` и `StealthBoyBonus`.
   - Далее `obj_can_see_obj` вызывает `_make_straight_path(..., 16)` и требует `obstacle == object2`. Если между свидетелем и вором стоит **сама жертва** (классическая поза «вор за спиной жертвы») или любой другой NPC в толпе — `obj_can_see_obj` возвращает `false`!
   - **Обходной путь в `sFall 5.1.5.1`:** использовать встроенный опкод **`obj_blocking_line(cr, tile_num(dude_obj), BLOCKING_TYPE_SHOOT)`** (проверен в `tools/compile.exe` и `sfall opcode list.md` `0x826E`, `BLOCKING_TYPE_SHOOT = 1` в `sfall.h:250`). Он проверяет честную геометрию стен/дверей без ванильной обрезки `isWithinPerception`, а если на линии стоит другой криттер (`obj_type(blocker) == OBJ_TYPE_CRITTER`), можно трактовать это как частичное перекрытие, а не глухую стену.

4. **Скрытая ловушка движка №2 — модальное окно `INTFACELOOT` прячет реакции и ломает поимку на лежачей жертве.**  
   По `inventory.cc:4430-4502`:
   - Во время карманной кражи игра сидит в модальном цикле `INTFACELOOT`. Все `float_msg` и повороты `anim(witness_obj, 1000, ...)` при `set_sfall_return(2)` происходят **под окном инвентаря** — игрок их просто не видит, пока сам не закроет окно.
   - На Фазе 3 (арест) скрипт тоже возвращает `set_sfall_return(2)` и ждёт `get_game_mode == 0` через `set_global_script_repeat(1)` — арест не начинается, пока игрок сам не нажмёт ESC/Готово.
   - Если же `gl_pbs_steal` возвращает `ret0 = 0` (поймали), движок закрывает окно и вызывает `pickup_p_proc` строго у **`target`** (`inventory.cc:4494`), а не у стороннего свидетеля. Если жертва лежит в нокауте (`isProne`) или не имеет боевого `pickup_p_proc`, поимка свидетелем может остаться без реакции.
   - **Обходной путь в `sFall 5.1.5.1`:**
     - при перехвате свидетелем в Фазе 1–2 печатать явную строку в монитор сообщений с **именем свидетеля** (`obj_name(witness)`);
     - на Фазе 3 (арест) закрывать модальное окно `INTFACELOOT` принудительно через **`tap_key(DIK_ESCAPE)`** (проверен в `tools/compile.exe` и `sfall opcode list.md` `0x8162`) сразу после выставления `pending_arrest_witness`, чтобы диалог ареста стартовал мгновенно без зависания в окне кармана;
     - если `gl_pbs_steal` поймал вора (`result == 0`) на лежачей жертве (`isProne`) при наличии сторонних свидетелей (`DYN_WCNT > 0`), передавать флаг `DYN_CAUG` в `gl_dynamic_theft`, чтобы после закрытия `INTFACELOOT` среагировал ближайший свидетель, а не оглушённая жертва.

5. **Слепая зона и отсутствие эффекта толпы в `check_witnesses` + фальшивый ночной свет.**  
   - Строка `1488` (`if (action_type == SKILL_STEAL and (armor_noise == 0)) then continue;`) полностью выкидывает всех боковых/спиновых свидетелей (`angle_diff >= 2`), даже в 1–2 гексах без Стелса.
   - Цикл берёт только **одного** `best_witness`, поэтому толпа из 6 человек давит точно так же, как 1 прохожий.
   - Освещение сейчас проверяется по часам (`game_time_hour >= 1900`), из-за чего в ярко освещённом казино Нью-Рино ночью даётся бесплатный бонус `-25` к скрытности. В `sFall 5.1.5.1` есть нативный **`tile_light(elevation(dude_obj), tile_num(dude_obj))`** (`0..65536`, проверен в `compile.exe` и `sfall function notes.md`), который меряет реальный свет на гексе игрока.

6. **Рассинхрон исходников и `qa_dyn_blk.dat`.**  
   Проверено побайтово: `qa_dyn_blk.dat` содержит ровно 2 файла (`gl_dynamic_theft.int` `53 242` Б и `gl_pbs_steal.int` `17 586` Б) с ключом `DYN_BLK1`, тогда как в `.ssl` исходниках до сих пор `DYN_BLK`. После синхронизации и перепаковки `qa_dyn_blk.dat` можно безопасно вывести из `mods_order.txt`.

---

## 2. Цели и баланс доработки `v1.3` (по ЛЛБ)

- **Ощутимое давление толпы без «глухой стены»:** В баре Дыры, казино Нью-Рино или рядом со стражей НКР карманная кража становится заметно сложнее и опаснее, чем 1х1 в тёмном углу.
- **Прозрачность для игрока (UX):** В момент открытия чужого кармана (`HOOK_USESKILLON` на криттере) игрок сразу получает короткую сводку в монитор, если рядом есть глаза (`[Окружение: рядом 3 свидетелей (-24% к шансу кражи)]`), а не гадает вслепую.
- **Честная математика без двойного штрафа:** В `gl_pbs_steal.ssl` строка `467` (`catchChance -= stealModifier`) **уже** автоматически переводит каждый `-1%` из `stealModifier` в `+1%` к `catchChance` (причём даже на `ROLL_SUCCESS`!). Поэтому штраф толпы нельзя дублировать второй раз в `catchChance` — иначе при `-40%` шанс поимки взлетит до `70–85%` даже при удачном броске.

---

## 3. Архитектура и контракт между скриптами (`sFall 5.1.5.1`)

### 3.1. Порядок выполнения хуков
1. `gl_dynamic_theft.ssl` (`register_hook_proc` на `HOOK_USESKILLON` и `HOOK_STEAL`) выполняется **первым**.
2. `gl_pbs_steal.ssl` (`register_hook_proc` на `HOOK_USESKILLON`, `register_hook_proc_spec` на `HOOK_STEAL`) выполняется **после** него.
3. При закрытии `INTFACELOOT` оба скрипта корректно отрабатывают `HOOK_GAMEMODECHANGE` (`gl_pbs_steal` возвращает нетронутое оружие в руки цели через `restore_stashed_target`, `gl_dynamic_theft` сбрасывает сессию и запускает `pending_arrest_witness` / реакцию на поимку).

### 3.2. Таблица `sFall` global-ключей (все строго `<= 8` ASCII, `VAULT13.GAM` не меняется)

| Ключ | Тип / диапазон | Кто пишет | Кто читает и обнуляет | Назначение |
|---|---|---|---|---|
| `"DYN_BLK1"` | `0` / `1` | `gl_dynamic_theft` (`steal_proc_handler`) | `gl_pbs_steal` (`steal_hook`, в самом начале) | `1` — кража уже перехвачена Фазой `1–3`, `gl_pbs_steal` выходит без дублирования |
| `"DYN_WPEN"` | `0..45` (`%`) | `gl_dynamic_theft` (`steal_proc_handler` при `witness == 0` или после Удачи) | `gl_pbs_steal` (`steal_hook`, до любых `return`!) | Суммарный штраф толпы свидетелей к шансу карманной кражи |
| `"DYN_WCNT"` | `0..10` | `gl_dynamic_theft` (`steal_proc_handler`) | `gl_pbs_steal` (`steal_hook`, до любых `return`!) | Количество сторонних зрячих свидетелей рядом с целью |
| `"DYN_CAUG"` | `0` / `1` | `gl_pbs_steal` (`steal_hook`, если `result == 0`, `isProne == 1` и `dyn_wcnt > 0`) | `gl_dynamic_theft` (`game_mode_change_handler` при выходе из `INTFACELOOT`) | Передача поимки от лежачей жертвы ближайшему стороннему свидетелю |

> **Инвариант сброса:** Все 4 ключа принудительно обнуляются при `game_loaded`, при `LOADGAME` в `gamemodechange_hook` и сразу после чтения в `steal_hook` (строго **до** веток `isStandingLarge` / `return`).

---

## 4. Детальная логика и математика изменений

### 4.1. Слой А — `gl_dynamic_theft.ssl`

#### Шаг А1. Геометрический LOS через `obj_blocking_line` вместо двойного `obj_can_see_obj`
В новой вспомогательной функции `has_witness_los(variable cr, variable targ)`:
1. Проверяем `elevation(cr) == elevation(dude_obj)` и `cur_dist <= max_radius`.
2. Вызываем `blocker := obj_blocking_line(cr, tile_num(dude_obj), BLOCKING_TYPE_SHOOT)`.
   - Если `blocker == 0` или `blocker == dude_obj` или `blocker == targ` -> **чистая прямая видимость (`2`)** (жертва между вором и свидетелем больше не делает вора невидимкой!).
   - Если `obj_type(blocker) == OBJ_TYPE_CRITTER` (в толпе кто-то стоит на линии) -> проверяем ещё `obj_blocking_line(cr, tile_num(targ), BLOCKING_TYPE_SHOOT)`: если путь к жертве чист (`0`/`targ`/`dude_obj`) -> **частичная видимость (`1`, штраф дистанции/сектора мягче)**; если путь перекрыт стеной/дверью (`OBJ_TYPE_WALL` / `OBJ_TYPE_SCENERY`) -> **не видит (`0`)**.
3. Это гарантирует:
   - сквозь стены и закрытые двери свидетели **никогда** не видят;
   - `Sneak` и `Stealth Boy` учитываются **ровно один раз** по прозрачной формуле, без скрытой обрезки `isWithinPerception`.

#### Шаг А2. Реальное освещение через `tile_light`
Вместо жёсткой привязки к `game_time_hour >= 1900`:
- Читаем `cur_light := tile_light(elevation(dude_obj), tile_num(dude_obj))` (`0..65536`):
  - `cur_light <= 26214` (темнота / тёмный угол, `<= 40%`): `light_mod = 25` (+`10` за `PERK_night_vision`, +`5` за `PERK_ghost` в Стелсе);
  - `26215..42598` (полумрак / сумерки, `40–65%`): `light_mod = 12` (+`5` за `PERK_night_vision`);
  - `> 42598` (яркий день или освещённое казино/бар): `light_mod = 0`.
- Если игрок не в Стелсе и без Стелс-боя — `light_mod` делится на 2 (как сейчас).

#### Шаг А3. Учёт толпы, ближнего радиуса и разделение жертвы (`check_witnesses`)
1. **Жертва (`cr == targ`) vs сторонние наблюдатели (`cr != targ`):**
   - При `action_type == SKILL_STEAL` саму жертву (`cr == targ`) **не включаем** в `witness_count` (`DYN_WCNT`) и `crowd_steal_pen` (`DYN_WPEN`), если `cfg_excl_target_crowd == 1` — жертва уже проверяется по `facing`, `AG` и `PE` в `gl_pbs_steal`.
   - Для всех сторонних не-иммунных NPC (`cr != targ`) в радиусе `cfg_steal_scan_radius` (`7` гексов) с `los > 0`:
     - `angle_diff == 0` (смотрит прямо): `sector_mod = +35`, вес в `DYN_WPEN` = `12` (`dist <= 3`) / `8` (`dist 4..5`) / `4` (`dist 6..7`);
     - `angle_diff == 1` (под углом 60°): `sector_mod = +5`, вес в `DYN_WPEN` = `8` (`dist <= 3`) / `5` (`dist 4..5`) / `2` (`dist 6..7`);
     - `angle_diff >= 2` (боком/спиной):
       - убираем безусловный `continue` со строки `1488`;
       - без Стелса на `dist <= cfg_steal_close_radius` (`3` гекса): `sector_mod = -10` (`dist <= 2`) или `-25` (`dist == 3`), вес в `DYN_WPEN` = `5` (`dist <= 2`) / `3` (`dist == 3`);
       - в Стелсе при `armor_noise == 0`: тревогу в спину не поднимает (`sector_mod = -65`), но на `dist <= 2` без Стелс-боя добавляет `2%` суеты в `DYN_WPEN`;
       - при частичном перекрытии другим криттером (`los == 1`): вес данного наблюдателя в `DYN_WPEN` режется вдвое.
2. **Коллективная бдительность толпы (`crowd_det_bonus`):**
   - Если `near_watchers > 1`: к `best_detection` добавляется `min((near_watchers - 1) * cfg_crowd_det_step, cfg_crowd_det_max)` (`+6` за каждого дополнительного наблюдателя, потолок `+24`; для контейнеров/столов `+5`, потолок `+20`).
3. **Итоговый `DYN_WPEN`:**
   - При активном `Sneak`: `crowd_pen = crowd_pen * 65 / 100`.
   - При активном `Stealth Boy`: `crowd_pen = crowd_pen * 30 / 100`.
   - При `armor_noise > 0` (металл/силовая броня): `crowd_pen += armor_noise / 3`.
   - Ограничение сверху: `if (crowd_pen > cfg_steal_crowd_max_pen) then crowd_pen := cfg_steal_crowd_max_pen;` (по умолчанию `45%`).
   - Если сработал спасбросок по Удаче в Фазе 0: тревога отменяется, но `DYN_WPEN` передаётся в половинном размере (`crowd_pen / 2`), а не сбрасывается в `0`.

#### Шаг А4. Предпросмотр окружения при открытии кармана + мгновенное закрытие на Фазе 3
- **В `use_skill_on_handler` (`HOOK_USESKILLON`):** добавить ветку для `skill_id == SKILL_STEAL` и `obj_type(targ_obj) == OBJ_TYPE_CRITTER` (не напарник, не мёртв, вне боя): вызывать read-only подсчёт окружения и, если `near_watchers > 0`, вывести 1 строку `{7046}` (`[Окружение: рядом %d свидетелей (-%d%% к шансу кражи)]`). Никаких модификаций фаз/таймеров при простом открытии окна не делать.
- **В `play_alert_reaction` / `steal_proc_handler` (Фаза 1–3 внутри `INTFACELOOT`):**
  - на Фазе 1–2 печатать в монитор имя заметившего свидетеля (`sprintf(theft_str(7048), obj_name(witness))`), чтобы игрок видел реакцию, даже не закрывая окно;
  - на Фазе 3, если `pending_arrest_witness != 0` и `(get_game_mode bwand INTFACELOOT) != 0`: вызвать `tap_key(DIK_ESCAPE)`, чтобы модальное окно закрылось сразу и запустился диалог ареста (вместо ожидания ручного выхода).
- **В `game_mode_change_handler` при выходе из `INTFACELOOT`:** если `get_sfall_global_int("DYN_CAUG") > 0`, обнулить флаг, найти ближайшего активного свидетеля рядом с `dude_obj` и запустить на нём `play_alert_reaction(w, ..., 2 или 3)` — решает проблему поимки на лежачей (`isProne`) цели.

---

### 4.2. Слой Б — `gl_pbs_steal.ssl` (исправленная математика без двойного штрафа)

В `steal_hook`:
1. В самом начале (до `isStandingLarge` и любых `return`):
   ```ssl
   variable dyn_blk  := get_sfall_global_int("DYN_BLK1");
   variable dyn_wpen := get_sfall_global_int("DYN_WPEN");
   variable dyn_wcnt := get_sfall_global_int("DYN_WCNT");
   set_sfall_global("DYN_BLK1", 0);
   set_sfall_global("DYN_WPEN", 0);
   set_sfall_global("DYN_WCNT", 0);
   if (dyn_blk > 0) then return;
   ```
2. Расчёт эффективного штрафа толпы `eff_wpen` (только для `thief == dude_obj` и не-партийных целей, работает и для кражи, и для подкладывания `isPlanting == 1`):
   ```ssl
   variable eff_wpen := dyn_wpen;
   if (eff_wpen > 0 and get_perk(thief, PERK_pickpocket) > 0) then begin
      eff_wpen := floor(eff_wpen * (100 - ini_pickpocket_crowd_discount) / 100);
   end
   ```
3. **Разделение вклада в `stealChance` и `catchChance` (устранение двойного удара!):**
   - `stealChance = (stealModifier - eff_wpen) + has_skill(thief, SKILL_STEAL) - targetAgilityMod;` (потолок `95%`).
   - В `catchChance` (`gl_pbs_steal.ssl:459-468`) не сваливаем весь `-eff_wpen` дважды:
     - при `stealRoll == ROLL_SUCCESS`: добавляем только умеренный риск перехвата взглядом `floor(eff_wpen * ini_witness_catch_success_pct / 100)` (по умолчанию `40%`, то есть при `eff_wpen = 30` это `+12%` риска поимки, а не `+30..55%`);
     - при `stealRoll == ROLL_FAILURE`: добавляем полный риск `floor(eff_wpen * ini_witness_catch_fail_pct / 100)` (по умолчанию `100%`, то есть в толпе провал кражи почти наверняка заканчивается поимкой за руку `result == 0`, а не тихим `result == 2`).
4. **Поимка на лежачей/спящей цели (`isProne`) при свидетелях:**
   - Если `result == 0` и `isProne` и `dyn_wcnt > 0`: ставим `set_sfall_global("DYN_CAUG", 1)` и выводим сообщение `{7047}` (`[Кто-то рядом заметил вашу возню у чужого кармана!]`), чтобы после закрытия `INTFACELOOT` сработал свидетель из `gl_dynamic_theft`.

---

## 5. Конфигурация (INI) и тексты (`.msg`)

### 5.1. `dynamic_theft.ini` (секция `[Detection]`)
```ini
; Max distance in hexes for crowd witnesses during SKILL_STEAL pickpocketing (default: 7)
StealScanRadius=7
; Close-quarter radius where bystanders notice pickpocketing from side/back if not sneaking (default: 3)
StealCloseQuarterRadius=3
; Detection bonus added to best witness for each extra watcher beyond the first (default: 6, cap: 24)
CrowdDetectionStep=6
CrowdDetectionCap=24
; Max pickpocket skill penalty (%) passed to gl_pbs_steal from nearby crowd (default: 45)
StealCrowdMaxPenalty=45
; 1 = exclude pickpocket target himself from crowd watcher count (default: 1)
ExcludeTargetFromCrowdCount=1
; 1 = use actual tile_light() instead of game_time_hour for stealth lighting bonus (default: 1)
UseTileLight=1
```

### 5.2. `ecco_config/misc.ini` (секция `[STEAL]`)
```ini
; Pickpocket perk discount (%) applied to crowd witness penalty (0..100, default: 35)
pickpocket_crowd_discount=35
; Share (%) of crowd penalty added to catchChance on ROLL_SUCCESS (default: 40)
witness_catch_success_pct=40
; Share (%) of crowd penalty added to catchChance on ROLL_FAILURE (default: 100)
witness_catch_fail_pct=100
```

### 5.3. Строки `dynamic_theft.msg` (RU `CP1251` + EN `Latin-1`)
- `{7046}`: `[Окружение: рядом %d свидетелей (-%d%% к шансу кражи)]` / `[Crowd: %d nearby witnesses (-%d%% steal chance)]`
- `{7047}`: `[Кто-то рядом заметил вашу возню у чужого кармана!]` / `[Someone nearby spotted your hand in their pocket!]`
- `{7048}`: `[Вас заметил %s — лучше убрать руки!]` / `[%s spotted you — better pull your hand back!]`

---

## 6. Что проверено на ограничения движка (`sFall 5.1.5.1`)

| Механика | Статус в `sFall 5.1.5.1` | Решение / обход |
|---|---|---|
| Передача данных `gl_dynamic_theft -> gl_pbs_steal` в одном вызове `HOOK_STEAL` | **Работает нативно** (`register_hook_proc` всегда раньше `register_hook_proc_spec`) | 4 ключа `<= 8` ASCII (`DYN_BLK1`, `DYN_WPEN`, `DYN_WCNT`, `DYN_CAUG`) |
| Честный LOS сквозь толпу, но не сквозь стены | `obj_can_see_obj` **не подходит** (режет Стелс и стопорится о жертву) | **`obj_blocking_line(..., BLOCKING_TYPE_SHOOT)`** (проверен в `compile.exe`) |
| Реальное освещение помещений и тёмных углов | `game_time_hour` **не учитывает лампы/казино** | **`tile_light(elev, tile)`** (проверен в `compile.exe`) |
| Выход из модального `INTFACELOOT` на Фазе 3 | `set_sfall_return(2)` держит окно открытым | **`tap_key(DIK_ESCAPE)`** (проверен в `compile.exe`) + тест `restore_stashed_target` |
| Живой HUD-индикатор поверх окна `INTFACELOOT` | Рисовать поверх модального инвентаря без конфликта с `InventoryFilter` рискованно | **Текст в монитор при открытии (`HOOK_USESKILLON`)** — надёжно, 0 конфликтов UI |
| Подхват поимки сторонним свидетелем на лежачей цели | Движок шлёт `pickup_p_proc` только в `target` | Флаг **`DYN_CAUG`** -> перехват в `game_mode_change_handler` после выхода из `INTFACELOOT` |

---

## 7. Пошаговый цикл реализации и закрытой проверки

### Этап 1. Снятие долга `qa_dyn_blk.dat`
1. Проверить дифф исходников `gl_dynamic_theft.ssl` и `gl_pbs_steal.ssl` против `qa_dyn_blk.dat` (подтверждено: в нём только эти 2 `.int`).
2. Перевести оба исходника на `DYN_BLK1`.

### Этап 2. Код, INI и тексты
1. Реализовать в `standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl`: `has_witness_los` (`obj_blocking_line`), `tile_light`, учёт толпы и ближнего сектора, предпросмотр в `HOOK_USESKILLON`, `tap_key(DIK_ESCAPE)` на Фазе 3 и обработку `DYN_CAUG` при выходе из `INTFACELOOT`.
2. Реализовать в `tools/gl_pbs_steal.ssl`: чтение/сброс `DYN_BLK1`/`DYN_WPEN`/`DYN_WCNT`, разделённую математику `stealChance`/`catchChance` без двойного штрафа, `pickpocket_crowd_discount` и выставление `DYN_CAUG` на `isProne`.
3. Обновить `dynamic_theft.ini` (в `mods/`, `standalone_mods/`, `balance_presets/rework_2026/`, `installer/release_defaults/`), `ecco_config/misc.ini` (все зеркала) и `dynamic_theft.msg` (RU `CP1251` + EN `Latin-1`).

### Этап 3. Компиляция, упаковка и чистка VFS
1. Скомпилировать оба скрипта через `tools\compile.exe -p -q -s -Itools\headers -O2`.
2. Перепаковать `dynamic_theft.dat` и `ecco_top_compat.dat` (`tools/pack_dat.py`), вывести `qa_dyn_blk.dat` из `Fallout2_Gameplay\mods\mods_order.txt`.
3. Убедиться, что `Fallout2_HD` и `VAULT13.GAM` не затронуты; обновить `checksums.json` и `release_baseline.json`.

### Этап 4. Автотесты и 5 живых сценариев приёмки
1. `engine_full_audit.py` (оба профиля, 0 FAIL), `deep_balance_audit.py`, `verify_engine_launch.py` + разбор `sfall-log.txt` и `debug.log`.
2. Живые тесты в `Fallout2_Gameplay`:
   - **Тест 1 (Толпа в баре Дыры/НКР, без Стелса):** при открытии кармана сразу пишется `[Окружение: рядом N свидетелей (-X%)]`; при попытке кражи либо срабатывает окрик с именем свидетеля, либо шанс заметно проседает и провал приводит к поимке. На Фазе 3 окно закрывается само через `tap_key(DIK_ESCAPE)` и сразу открывается диалог ареста.
   - **Тест 2 (1х1 в тёмном углу за спиной жертвы):** `DYN_WCNT == 0`, `DYN_WPEN == 0`, `tile_light` даёт реальный бонус тени, ложных тревог нет.
   - **Тест 3 (Ярко освещённое казино Нью-Рино ночью):** `tile_light` видит свет ламп (`light_mod == 0`), халявного «ночного бонуса» под прожекторами больше нет.
   - **Тест 4 (Стелс / Стелс-бой / перк Карманник + подкладывание `isPlanting == 1`):** штраф толпы ощутимо смягчается, мастер-вор может работать; при подкладывании взрывчатки толпа тоже мешает.
   - **Тест 5 (Лежачая цель `isProne` при свидетелях + напарники + `F5 -> F9`):** поимка на оглушённой цели при свидетелях передаётся через `DYN_CAUG` живому свидетелю; экипированное оружие из `gl_pbs_steal` не пропадает; напарники и трупы не штрафуются; после `F5 -> F9` ключи `DYN_*` не залипают.

### Этап 5. Фиксация
- Записать фикс в `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `Fallout.md` (§0 и §7 п.15) и обновить пользовательский `CHANGELOG_2026.txt` (без `FIX-XX`).
