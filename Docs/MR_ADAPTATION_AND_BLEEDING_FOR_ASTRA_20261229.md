# Mutants Rising v1.0.1 -> Fallout 2 UWE (v1.1.4+): полный свод находок, решений и техпроверка для Astra

> **Дата:** 2026-12-29
> **Статус:** `[DRAFT / REVIEW FOR ASTRA]` — игровые файлы `Fallout2_Gameplay`, `Fallout2_HD`, `NEXT_PATCH.md`, `Docs/PATCH_INPUTS.json`, `checksums.json`, лаунчер и сейвы **не менялись**.
> **Контекст очереди:** `RELEASE_HOLD: YES` (см. `NEXT_PATCH.md`). На `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay` сейчас идёт активная проверка владельцем и Astra (`FIX-198-JOINT`, `patch098.dat` `AI-VIC-SULIK`, `patch099.dat` `LOCAL-STATS v3`). Всё ниже предназначено **для единого пакета `v1.1.4+`** после закрытия замеров Astra, чтобы не делать десять разрозненных правок и не сбить телеметрию.
> **Источник анализа (только чтение):** `D:\Games\Fallout_Nevada_Sonora\Fallout_Mutants_Rising_v1.0.1.zip` (`22 019` файлов, `1 265 654 769` Б) против живых `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` и `Fallout2_HD\`.

---

## 1. Короткая сводка сравнения (что нашли в Mutants Rising)

За 23 года авторы MR собрали крупную сюжетную конверсию (`285` карт, `373` строки `quests.txt`, `1 229` `.int`-скриптов), но **по ядру боевой системы и базовым формулам прокачки это классика RPU с точечными надстройками**, а не глубокий ребаланс уровня EcCo и нашей UWE:

- **Движок и sFall:** основной проверенный рантайм MR — `fallout2.exe` + `sfall 4.5.2.1` (против нашего `sfall 5.1.5.1`). В архиве также лежит `fallout2-ce.exe` + `ce.dat`, но в `README.md` MR прямо указано, что CE-версия толком не тестировалась.
- **База боя:** `DamageFormula=0` (ваниль, без EcCo), `OverrideCriticalTable=2` (как в RPU и нашем `ddraw.ini`), `hs_*` хуков **0**. Нет укрытий, CQB, `LineOfFireV3`, `ProneEyes`, `NightFairness`, `PlaytestMove`, нет `Stats.ini`, `Skills.ini`, `Drugs.ini`. Сложность по умолчанию `combat_difficulty=1`, `game_difficulty=1`.
- **ИИ (`AI.TXT`):** 191 пакет против 202 в RPU; новых 4 (`MR Matatu`, `MR Organ Doctor`, `MR Organ Warden`, `MR Test`), изменены 14 (`Khan`, `Tough Khan`, `Berserker`, `Kaga`, `PARTY SULIK/VIC/DOGMEAT`). `called_freq` в массе ванильный (`10` и `20`).
- **Книги (`Books.ini`):** `overrideVanilla=0`, в `[main]` указано `count=5`, фактически описана только одна запись `[1]` (`PID=824`, навык `Traps`) — хвост/недоделка.
- **Напарники (`party.txt`):** много слотов `UNUSED` / `not implemented` (`Father Malkin`, `Elvin`), у `Baxter` `level_pids=-1` закомментированы; рабочая прогрессия у `Doc Camden` и `Dogmeat from Dayglow`.
- **Предметы (`.pro` против RPU `items.lst=596`):** изменены `52` оружия, `5` броней, `21` патрон; добавлены `48` оружий (`56` с `PID >= 530`), `4` брони, `7` патронов. Для справки: в нашей **`Fallout2_Gameplay` сейчас `items.lst=653`, `129` оружий, `23` брони, `33` патрона**.

---

## 2. Полный разбор 10 глобальных скриптов MR (подтверждено байткодом)

Почти все скрипты MR написаны на стандартных хуках `sFall` и работают на нашем `sFall 5.1.5.1` без смены движка:

| Скрипт MR | Хук / механизм | Что делает в точности | Сравнение с UWE |
|---|---|---|---|
| `gl_ammopa.int` (`960` Б) | `HOOK_AFTERHITROLL` (#1) | Корректирует остаток зарядов в магазине **только** для `Tesla Lance mkII` (`PID 591`): `-1` заряд на режиме 1 (удар), `-2` на режиме 2 (разряд), т.к. движок не умеет разный расход по режимам. | У нас уже есть `gl_ammocost_mod.int` + `ecco_config\combat.ini [AMMOCOST]` (`1..3` заряда на энергостволы). Пока нет комбинированных двурежимных энергокопий, скрипт **не нужен**. |
| `gl_weapon_reload.int` (`936` Б) | `HOOK_CALCAPCOST` (#2) | Для `ATKTYPE_LWEP_RELOAD` / `RWEP_RELOAD` жёстко ставит `2 ОД` на 11 стволов (`313`, `571`, `655`, `674`, `12`, `389`, `387`, `768`, `680`, `712`, `832`) и `4 ОД` на `Anti Aircraft Gun` (`597`). Побочно затирает бонус быстрой перезарядки. | **Важная находка конфликта!** У нас в `ecco_config\combat.ini [APCOST]` уже работает `gl_pbs_apcost.int` с единым `reload_cost=3` (`1 ОД` с перком быстрой перезарядки) и `carry_unspent_ap=2`. Второй независимый хук писать нельзя — нужно расширять или оборачивать с учётом `gl_pbs_apcost.int`! |
| `gl_mentats.int` (`504` Б) | `HOOK_USEOBJON` (#8) | Сюжетная заглушка: если `GVAR 802 (GVAR_MUTANT) == 1`, Ментаты (`PID 53`) тратятся без эффекта с репликой `{330}` («вкусные, но не действуют»). | У нас `sfall\drugs.ini` решает реальный анти-стак химии (Ментаты, Баффаут, Психо, Джет, Геркулес, Кожа дракона). **Не нужно.** |
| `gl_opendoors.int` (`1 062` Б) | `map_enter` + цикл | Вне боя ставит дверям `FLAG_WALKTHRU` (`0x4` в `OBJ_DATA_FLAGS=0x24`), в бою снимает. | У нас `fo2tweaks.dat` (`gl_g_autodoors.int`, `autodoors=1`) делает то же самое **лучше**: поддерживает `autoclose`, пропускает двери Убежища и чище переключается на границах боя. **Не нужно.** |
| `gl_tesla_lance_glow.int` (`756` Б) | `HOOK_INVENWIELD` (#25) | При экипировке `PID 590/591` вызывает `obj_set_light_level(critter, 100, 8)`, при снятии — `(0, 0)`. | **100% совместим с `sFall 5.1.5.1`**. Недоделка MR: при снятии не проверяет вторую руку и гасит любой свет. |
| `glhmcrit.int` (`392` Б) + `glhmdmg.int` (`720` Б) | `HOOK_AFTERHITROLL` (#1) + `HOOK_COMBATDAMAGE` (#5) | **Сам триггер кровотечения на ГГ в MR:** при `GVAR_HEALING_MOD (884)==1` и без `Wolverine (1072==0)` крит по ГГ ставит `GVAR 1070=1`; далее если урон `>= 5 HP` (или `>= 0` в темноте для `Child of the Sun`, `GVAR 939==2`), добавляет `GVAR_BLEEDING_WOUNDS (904) += 1`, пишет `{278}` («You're bleeding heavily!»), ставит таймер солнца `+18000` тиков (`GVAR 917`) и сбрасывает истёкший бонус `Healing Rate` от `First Aid` (`GVAR 942/943`). | **Нельзя копировать бинарники или `GVAR 884..1072`:** наш `VAULT13.GAM` заморожен на `GVAR <= 790`! Переносим только логику в свой модуль на `set_sfall_global` (`<= 8` символов) + `saved_map`, добавляя фильтр по типу урона. |
| `glperks.int` (`1 222` Б) | `repeat=300` + `set_fake_perk` | Выдаёт бесплатно (без траты слота уровня) 2 перка: **`Low Blood Pressure`** (`lvl >= 12`, `EN >= 6`: кровотечение вдвое медленнее) и **`Wolverine`** (`lvl >= 18`, `ST >= 6`, `EN >= 8`: `+5` `Healing Rate`, `+10%` normal DR, иммунитет к крови). | `Low Blood Pressure` хорош. `Wolverine` **слишком жирный** для бесплатной награды (`+10% DR` + `+5 HR` + иммунитет) — лучше делать выбираемыми перками и урезать `+10% DR`. |
| `OBJ_DUDE.int` (`31 792` Б) + `glhealit.int` (`4 326` Б) | Процедуры героя + лечение | Вся обработка тиков кровотечения, перевязки (`First Aid` останавливает кровь и даёт временный `+Healing Rate`), расхода аптечек/таблеток `HemoStop`/травмпака, проверки ран после путешествия (`check_wounds_after_travel`). | **Нельзя копировать `OBJ_DUDE.int`:** в него зашиты сюжетные квесты MR (`pull_rus_bullet`, `cassidy_ptr`, `khans_dude_box`, `warehouse_mattress*`, ЗППП-болезнь). Переносим только чистую механику в отдельный `gl_*.ssl`. |
| `glaimwep.int` (`210` Б) | `0x823e` на `game_loaded` | Вызывает один опкод `0x823e` для `Thermo-Herder` (`399`) и `Dynamite Spear` (`679`). По имени скрипта и 1 аргументу-PID вероятно запрещает прицельные выстрелы для AoE/взрывных стволов (точное имя опкода без таблицы `sfall 4.5.1` не подтверждалось). | У нас движок и `combat_ballistics.ini` (`EnableFlamerStream=0`, `EnableExplosiveLaunchers=0`) и так не дают прицеливаться из огнемётов/гранатомётов. **Не нужно.** |
| `glvrax.int` (`592` Б) | `HOOK_COMBATDAMAGE` (#5) | Сюжетный костыль MR под двух NPC: `Vrax.` (`0x10001f1`) остаётся с `1 HP` и падает (`DAM_KNOCKED_DOWN`), `Chacik` (`0x10002a5`) получает `10000` урона при флаге квеста. | **Не нужно.** |

---

## 3. Проверка текущих систем UWE (сняты ложные предположения!)

Перед проектированием пакета сверены живые файлы `Fallout2_Gameplay`:

1. **Скрытность (`Sneak`) в нашей UWE УЖЕ работает заметно глубже ванили:**
   - `ecco_config\combat.ini [STEALTH]`: **`sneak_attack=1`** (навык `40..100`) и **`knockout=1`** (`40..80`, оглушение в ближнем бою из скрытности).
   - `ecco_config\misc.ini`: `remember_sneak=1`, `[USEOBJON_SNEAK]` (незаметное применение препаратов на NPC).
   - `combat_ballistics.ini`: `PlayerSneakBonus=4` к перехвату 1-го хода (`Round-1 Initiative`).
   - `dynamic_theft.ini`: `NoSneakPenalty=45`, `NoSneakSkillPct=25`.
   - `tactical_encounters.ini`: `SneakAvoidMin=40` (уход от случайных встреч).
   - **Вывод по `DontTurnOffSneakIfYouRun=1`:** в ванили бег в стелсе сбрасывает скрытность, и бегать тихо даёт только перк **`Silent Running` («Бесшумный бег»)**. Включение флага `1` с 1-го уровня полностью обесценит этот перк. Лучше оставить `DontTurnOffSneakIfYouRun=0` и при желании снизить требование `Silent Running` (например, с 18 ур. до 9 ур., как в MR).
2. **Экономика патронов (`ecco_config\loot.ini` + `barter.ini`):**
   - На **картах** пачки **уже** урезаны (`[MAP_LOOT_AMMO_QTY]`: `10mm JHP 24->16`, `.44 18->8`, `.223 30->22`, `5mm 40->30`, `SEC 20->10`, `MFC 30->20`) и включён `unload_weapons=1` (предразмещённые стволы разряжаются).
   - На **трупах** стоит `reduce_ammo_percent=0,0` (политика «честного лута», не режем в ноль), зато лекарства срезаны на `65%` (`reduce_drugs_percent=65`).
   - В `barter.ini`: множитель патронов `4=0.90`.
   - **Вывод:** не переписывать `.pro` пачками наугад из MR (тем более в `items.lst=653` есть EcCo-калибры), а при решении о дефиците править централизованно `[MAP_LOOT_AMMO_QTY]` / `barter.ini` / `PROTO_AM_PACK_SIZE` в одном слое после замеров `LOCAL-STATS`.
3. **Харизма и отряд:**
   - В `fo2tweaks.ini` стоит `unlimited_party=0`, то есть потолок спутников = `floor(CH / 2)` (до `5`).
   - В `rpg_balance_2026.ini` Харизма уже даёт ауру точности отряду (`+2%..+10%` при `CH 6..10`, `-3%..-6%` при `CH 1..2`).
   - В `sfall\perks.ini` сейчас **`[Traits] Enable=0`** (трейты ванильные).
4. **Свободные хуки и UI под онлайн-HUD таймеров (`sFall 5.1.5.1`):**
   - **Не заняты ни одним скриптом UWE:** `HOOK_EXPLOSIVETIMER` (`#33`), `HOOK_ONEXPLOSION` (`#36`), `HOOK_ADJUSTPOISON` (`#44`).
   - **Заняты (нужен строгий порядок / `earlier_ownership`):** `HOOK_COMBATDAMAGE` (`spec`), `HOOK_COMBATTURN`, `HOOK_USESKILL` (`spec`), `HOOK_USEOBJON` (`spec`), `HOOK_RESTTIMER`, `HOOK_GAMEMODECHANGE`, `HOOK_CALCAPCOST` (`gl_pbs_apcost.int` + `gl_itemapcost.ssl`).
   - `rpu_russian_uncensored.dat/text/{russian,english}/game/intrface.msg`: `{105}`/`{106}` заняты (`ПЕРЕЛОМ` / `ПЕРЕЛОМ У NPC`), `{107}`, `{108}`, `{109}` пустые.
   - `fo2_pip_timers.dat` (`gl_pipboytimer.ssl`) рисует только квестовые заметки внутри Pip-Boy (`WINTYPE_PIPBOY`), на локальной карте таймеров нет.
   - `gl_rpg26.ssl` имеет `[BalanceMode] ClassicCombat=0/1` (`FIX-201`): при `ClassicCombat=1` новые боевые/медицинские усложнения (кровотечение, индивидуальная перезарядка, если включится как UWE-режим) должны корректно выключаться.

---

## 4. Перки и трейты MR (краткая справка RU)

- **Убранные в MR (`Ranks=0`):** `Presence` («Присутствие», `+10%` к начальной реакции), `Cult of Personality` («Культ личности»), `Adrenaline Rush` («Прилив адреналина», `+1 ST` при `<50% HP`), `Karma Beacon` («Маяк кармы»).
- **Добавленные в MR:** `Low Blood Pressure` («Низкое давление», кровотечение вдвое медленнее), `Wolverine` («Росомаха», `+5 HR`, `+10% DR`, иммунитет к крови).
- **Сдвинутые/усиленные в MR:** `Earlier Sequence` (`+4`), `Faster Healing` (`+4`), `Strong Back`/`Pack Rat` (`50` фунтов), `Educated` (3 ур.), `Snakeater` (3 ур.), `Lifegiver` (6 ур.), `Field Medic` (6 ур.), `Silent Running` (9 ур.), `Weapon Handling` (9 ур.).
- **Ребаланс трейтов в MR:** `Child of the Sun` (вместо `Fast Metabolism`), `Bruiser` (`-1 ОД`, `+20` фунтов), `Small Frame` (`+1 AG`, `-20` фунтов), `Kamikaze` (`+7 Sequence`), `Whiskey Bred` (`-1 IN`, `+10% DR` на все 7 типов), `Born Wild` (`+1 PE`, `+40% Outdoorsman`, `-10% Speech/Barter`), `Gifted` (в слоте `Skilled` с `NoHardcode=0` — **ВНИМАНИЕ:** текст обещает `-5` очков навыков/ур., но ванильный слот `Skilled` обычно даёт **`+5` очков/ур.** и перк раз в 4 уровня — **требует проверки в реальном движке!**), `Natural Leader` (вместо `Gifted`: `+1 CH` + авто-`Magnetic Personality`, но `Jinxed` при `<2` спутниках).

---

## 5. ИТОГОВЫЙ СПИСОК ПО ТРЁМ ЭШЕЛОНАМ (решение владельца + фильтр CTO)

### Эшелон 1 — ТОЧНО БЕРЁМ В ПАКЕТ `v1.1.4+`

1. **Кровотечение + онлайн-HUD таймеров (отдельный модуль `status_hud_bleeding.dat` + `.ini`, `[ТЕСТИРУЕТСЯ]`):**
   - **Живой HUD** (компактная прозрачная плашка `create_win_flag` с `WIN_FLAG_DONTMOVE | WIN_FLAG_TRANSPARENT` + `interface_print`, привязка к `get_interface_rect(WINTYPE_IFACEBAR)`, скрытие в диалоге/инвентаре/бартере/Pip-Boy):
     - **Таймер бомбы** (`PID 51/85 -> 206/209`): `HOOK_EXPLOSIVETIMER` (#33) + `HOOK_ONEXPLOSION` (#36). При успехе (`arg2==2`) — точный `MM:SS` (+ ходы боя). При провале (`arg2==1`) — честно `СБОЙ ДЕТОНАТОРА!`. Ограничение: бомбы, взведённые *до* установки мода в старом сейве, не подхватятся.
     - **Отравление:** `HOOK_ADJUSTPOISON` (#44) + `get_poison(dude_obj)`. На старте — уровень `ЯД <lvl>` (и предупреждение `>100`, где избыток бьёт `2:1` сразу в HP). После первого реального тика (`arg2<0`) — фактический период и `-X HP`.
     - **Кровотечение:** точный отсчёт до следующего тика в секундах / раундах боя.
   - **Механика кровотечения (правила и баланс адаптируем из MR, код чистый под `sFall 5.1.5.1`, без `GVAR > 790`):**
     - Только физический/осколочный урон (`DMG_normal_dam`, `DMG_explosion`) после брони (`net_dmg > 0`); лазеры/плазма/огонь/EMP не режут.
     - Стадии (1..3 или счётчик ран, как в MR — на ревью Astra!).
     - Взаимодействия: `First Aid` (`2 AP` в бою) и `Doctor` + аптечки (`PID 47/91/408/409`) останавливают кровь (а стимпак `40` лечит HP, но не закрывает тяжёлую рану); городские врачи (`vcdrtroy` и др.) сбрасывают кровь; `HOOK_RESTTIMER` будит при потере HP; строгий развод с `Medicine V3` (`earlier_ownership` в `HOOK_USESKILL`/`HOOK_USEOBJON`); автовыключение кровотечения при `ClassicCombat=1` (таймеры бомбы и яда остаются).
     - Переменные строго `set_sfall_global` (`<=8` ASCII) + `saved_map`, без касания `VAULT13.GAM`.
2. **Перки под кровотечение (`Low Blood Pressure` + урезанный `Wolverine`)** вместо слабых ванильных слотов (напр., `Presence` и один из `Cult of Personality` / `Karma Beacon` / `Adrenaline Rush` — после сверки с `Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md`). Делать **выбираемыми**, без бесплатного `+10% DR` у `Wolverine`.
3. **Индивидуальная цена перезарядки оружия в ОД (`HOOK_CALCAPCOST`):**
   - Логика владельца: пистолеты/револьверы быстрее (`2 ОД`), винтовки/дробовики (`2–3 ОД`), тяжёлые пулемёты/миниганы/огнемёты/гранатомёты/плазма (`3–4 ОД`).
   - **Обязательное условие для реализации:** встроить/согласовать с существующим **`gl_pbs_apcost.int` (`reload_cost=3`)** в `ecco_config\combat.ini`, а не вешать конфликтующий второй хук! И сохранить ощутимую пользу перка `Weapon Fast Reload` (напр. `-1` или `-2 ОД`, не ниже минимума `1 ОД`).
4. **Умеренная подсветка экипированного энергооружия (`HOOK_INVENWIELD`):**
   - По аналогии с `gl_tesla_lance_glow.int`, но **без перебора**: не слепящие `(100, 8)`, а мягкое свечение (ориентир: интенсивность `30–50`, радиус `2–4` гекса; сверить визуально на ночных картах) для светящихся энергостволов/факела/электрошокера/плазмы/лазера (только если в кадре выглядит естественно).
   - **Фикс бага MR:** при снятии предмета проверять вторую руку (и не гасить посторонний свет).
5. **Баланс трейта `Gifted` («Одарённый») — штраф «перк раз в 4 уровня»:**
   - Убирает безусловный `must-have`. **Перед кодом проверить**, как `sFall 5.1.5.1` (`Perks.ini` `[Traits] Enable=1`) задаёт `Gifted` + штраф `perk rate`, чтобы случайно не выдать `+5` очков навыков/ур. от слота `Skilled`!

### Эшелон 2 — С ОГОВОРКАМИ / ОБСУДИТЬ С ASTRA (решение по цифрам перед кодом)

1. **Охват кровотечения на 1-й волне:** только живой ГГ (безопасно для баланса и `Medicine V3`) или сразу ГГ + живые напарники?
2. **Точная схема стадий кровотечения:** перенести MR почти 1-в-1 (счётчик ран `GVAR_BLEEDING_WOUNDS` + фиксированный тик + порог `5 HP` от крита + бонус `HR` от `First Aid`) **или** наши 3 ступени (`I/II/III`) с привязкой к `EN` и `net_dmg` (без `HemoStop` и новых `.pro`)?
3. **Урезание пачек патронов (`qty`):** владелец согласен, что патронов много уже со 2–3 города. **Оговорка:** делать централизованно через `ecco_config\loot.ini` (`[MAP_LOOT_AMMO_QTY]`, при желании `reduce_ammo_percent`?) и/или `barter.ini`, **строго после** завершения замеров `LOCAL-STATS`, не ломая политику «честного лута» вслепую и не трогая `rpu_y_ecco.dat` по `.pro` наугад.
4. **Ребаланс `Snakeater` («Змееед»):** в ванили `+25%` к резисту яда за ранг (6 ур.). Спрос владельца: стоит ли оживить? Вариант: спустить на `3` уровень (как в MR) и добавить умеренную синергию (например, ускорение вывода яда / снижение урона от яда в тике через `HOOK_ADJUSTPOISON` или `+10–15%` к сопротивлению радиации? Осторожно: не дублировать `Rad Resistance`!).
5. **Трейт `Natural Leader` («Прирождённый лидер»):** `+1 CH` + авто-`Magnetic Personality`, но `Jinxed` при `<2` спутниках. Отлично ложится на нашу ауру `CH` в `rpg_balance_2026.ini`, **но** проверьте старт в Храме и Арройо (игрок идёт один с `Jinxed`!).
6. **Трейт `Bruiser` («Громила», `-1 ОД` вместо `-2`, `+20` фунтов) и `Born Wild` (`+1 PE`, `+40% Outdoorsman`, `-10% Speech/Barter`):** можно взять вместе с `[Traits] Enable=1`, если не перекосят старт и не дублируют `Gifted`.
7. **Снижение порога `Silent Running` («Бесшумный бег»):** оставить `DontTurnOffSneakIfYouRun=0`, но опустить требование с `18` ур. (ваниль) до `9–12` ур., чтобы стелс-билд не ждал пол-игры.
8. **Ускорение копий (`AP 6 -> 4` на втором режиме):** владелец считает недисбалансным, но проверить против EcCo-прототипов (`combat_ballistics.dat` / `rpu_y_ecco.dat` — у нас копья уже `4/5` ОД, т.е. выигрыш всего `-1 ОД`!).
9. **`Child of the Sun` («Дитя солнца»):** только если захотим вводить зависимость кровотечения от освещённости карты (можно отложить на 2-ю волну).
10. **Ребаланс остальных перков (в т.ч. `Kamikaze +7 Seq`, `Whiskey Bred -1 IN / +10% DR`):** `Kamikaze` может сломать `Round-1 Initiative`, `Whiskey Bred` (`+10% DR`) на старте поверх `Toughness` ослабит ранний бой — обсудить отдельно.
11. **Формат HUD:** компактная прозрачная плашка с живыми цифрами (рекомендация) vs короткие нативные теги `{107..109}` в `intrface.msg` vs комбинация.

### Эшелон 3 — НЕ БЕРЁМ / В ДОЛГИЙ ЯЩИК

- **48 новых и 52 изменённых стволов MR:** **не берём**. У нас уже `129` стволов, боевая система и баллистика откалиброваны под них.
- **`Small Frame` со штрафом `-20` фунтов:** **не берём** (при `SmallFrameFix=1` станет новым `must-have`).
- **`DontTurnOffSneakIfYouRun=1`:** **не берём** (полностью убивает перк `Silent Running`).
- **Скрипты MR `gl_opendoors`, `gl_mentats`, `glvrax`, `glaimwep`, `gl_ammopa`:** **не берём** (либо уже сделано лучше, либо сюжетные костыли MR, либо не требуется).
- **Сырой перенос `OBJ_DUDE.int` и `GVAR 884..1072`:** **запрещено** (сломает сюжет и `VAULT13.GAM`).
- **Переработка `Sneak` в полноценный стелс-экшн (патрули, слух, конусы зрения):** в долгий ящик — в UWE `Sneak` уже даёт засадный крит, нокаут, `+4` инициативы, воровство и уход от встреч; новая система зрения/слуха — отдельный крупный проект.
- **Тазер и нелетальные драки с полицией/тюрьмой (`town_law_nonlethal`):** тазер **не удаляем**, саму систему нелетальных арестов держим отдельной задачей.
- **`Books.ini` MR (`count=5` с 1 записью) и `party.txt` MR:** **не берём**.
- **Мемный лут (`Teddy Bear Gun`, `Bear Bomb`, `PIMP Knuckle Duster`) и `240` сюжетных голов MR:** **не берём**.

---

## 6. Черновик карты пакетного внедрения в 1 проход (после ревью Astra и закрытия `LOCAL-STATS`)

> **Важно:** всё реализуется **одним изолированным пакетом `v1.1.4+`**, чтобы не плодить 10 микропатчей. Перед стартом обязательна ротация/фиксация `NEXT_PATCH.md`, бэкап всех затрагиваемых DAT/INI и сохранение `ClassicCombat=1` изоляции.

1. **Проектирование контрактов (после вердикта Astra):** зафиксировать финальные числа кровотечения, таблицу `PID -> reload AP` (совместно с `gl_pbs_apcost.int`), список светящихся `PID -> (intensity, radius)`, карту замены перков/трейтов в `sfall\perks.ini` (и проверить RU/EN `perk.msg` + `trait.msg`).
2. **Один новый изолированный модуль `mods/status_hud_bleeding.dat` + `mods/status_hud_bleeding.ini` (`[ТЕСТИРУЕТСЯ]`):**
   - `gl_status_hud.ssl` (`HOOK_EXPLOSIVETIMER` #33, `HOOK_ONEXPLOSION` #36, `HOOK_ADJUSTPOISON` #44, `create_win_flag` + `interface_print`, `get_interface_rect(WINTYPE_IFACEBAR)`).
   - `gl_bleeding.ssl` (`HOOK_COMBATDAMAGE` `spec`, `HOOK_COMBATTURN`, `HOOK_USESKILL` `spec`, `HOOK_USEOBJON` `spec`, `HOOK_RESTTIMER`, `HOOK_GAMEMODECHANGE`) — уважает `earlier_ownership`, `Medicine V3`, `Survival Rest`, `ClassicCombat=1`, `set_sfall_global` `<=8`.
   - `gl_weapon_glow.ssl` (`HOOK_INVENWIELD` #25 с проверкой обеих рук и безопасным `obj_set_light_level`).
   - Отдельный выключатель на каждую фичу в `status_hud_bleeding.ini`: `HudEnabled`, `BombTimer`, `PoisonTimer`, `BleedingEnabled`, `WeaponGlowEnabled`.
3. **Централизованная правка `reload_ap`:** выбрать с Astra **одно** место (`gl_pbs_apcost` патч/обёртка либо явный `HOOK_CALCAPCOST` с отключением глобального `reload_cost=3` и явной формулой для `Weapon Fast Reload`). **Никаких двух спорящих хуков!**
4. **Пакет перков/трейтов (`sfall\perks.ini` + RU/EN `perk.msg` / `trait.msg`):**
   - `Gifted` (проверенное поведение очков навыков в реальном `sFall 5.1.5.1`!), `Low Blood Pressure` + урезанный `Wolverine`, выбранные замены (`Presence` и др.), уровень `Silent Running`, при одобрении — `Natural Leader` / `Bruiser` / `Born Wild` / `Snakeater`.
5. **Опциональный слой экономики патронов:** единая настройка в `ecco_config\loot.ini` (`[MAP_LOOT_AMMO_QTY]` / `barter.ini`) — только после цифр из `LOCAL-STATS`.
6. **Интеграция с врачами (`vcdrtroy` и др.), лаунчером и QA:**
   - Сброс кровотечения при полном лечении у врачей;
   - Карточка и тумблер в `Fallout2_NextGen_Launcher` (`mods_data.js`, `main.py`, `i18n.js`, `index.html`, постер `.webp`, `CHANGELOG_2026.txt`);
   - Обязательные проверки: `compile.exe -p -q -s -Iheaders -O2`, `audit_gvar_strict.py` (`0` OOB), `engine_full_audit.py` (`44/44` оба профиля), `deep_balance_audit.py`, офлайн-матрица сценариев (`ClassicCombat=0/1`, `Medicine V3` лежачий напарник, `Survival Rest`, `HOOK_EXPLOSIVETIMER` успех/провал, переполнение яда `>100`, обе руки со светящимся оружием, `reload` с `Fast Reload`), плюс живой плейтест с `sfall-log.txt` и проверка `2560x1440` (`SCALE_2X=1`).
   - Обновить `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `Fallout.md` §0, `NEXT_PATCH.md`, `checksums.json`, `release_allowlist.json`.

---

## 7. Конкретные вопросы и задание для независимого аудита Astra (GPT)

Прошу Astra прочитать этот документ, сверить критичные точки против живого `Fallout2_Gameplay` (`sFall 5.1.5.1`, `ecco_config\combat.ini`, `ecco_config\loot.ini`, `gl_pbs_apcost.int`, `gl_companion_revive.ssl`, `gl_survival_rest.ssl`, `gl_rpg26.ssl`, `sfall\perks.ini`, `Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md`) и дать жёсткий инженерный вердикт:

1. **Кровотечение:** перенести механику MR почти 1-в-1 (с учётом переноса из `GVAR` в `sfall globals`) или перейти на 3 ступени (`I/II/III`) с фильтром типов урона (`DMG_normal_dam`/`DMG_explosion`) и `EN`? Охват 1-й волны: только ГГ или сразу ГГ + живые напарники? Нет ли скрытого конфликта с `Medicine V3` (`HOOK_COMBATDAMAGE`/`HOOK_USESKILL`/`HOOK_USEOBJON`), `PBS` (`gl_pbs_healing_skills.int`), `Survival Rest` (`HOOK_RESTTIMER`) и `ClassicCombat=1`?
2. **Онлайн-HUD (`create_win_flag` + `interface_print` + `WINTYPE_IFACEBAR`):** подтвердить точные ограничения `sFall 5.1.5.1` под `Mode=6` + `SCALE_2X=1` (`2560x1440` / `1280x720`) и проверить, не мигает ли окно / не перехватывает ли клики карты, плюс продумать краевые случаи `HOOK_EXPLOSIVETIMER` (выброс, карман NPC, смена карты, провал `Traps`, загрузка сейва) и `HOOK_ADJUSTPOISON` (первый тик, `Antidote`, `>100` overflow).
3. **Индивидуальная цена перезарядки vs `gl_pbs_apcost.int` (`reload_cost=3`):** как безопасно развести цены (пистолеты/револьверы `2`, винтовки/дробовики `2–3`, тяжёлые/лента/огнемёты/гранатомёты `4`) без двойного списания, без поломки `carry_unspent_ap=2`, `Weapon Fast Reload` и `PlaytestMove`?
4. **`Gifted` + `Skilled` в `sFall 5.1.5.1` (`Perks.ini` `[Traits]`):** проверить, что реально делает `NoHardcode=0` и `StatMod`/`SkillMod` в слоте `Skilled` (даёт ли `+5` или `-5` очков навыков за уровень) и как чище реализовать «`+1` ко всем SPECIAL, `-10%` к навыкам, перк раз в 4 уровня».
5. **Замена перков и трейты:** какие именно ванильные перки безопаснее всего заменить на `Low Blood Pressure` и урезанный `Wolverine` (не ломая `PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md`), и что делать с `Snakeater`, `Silent Running` (уровень `9–12` vs `18`), `Natural Leader`, `Bruiser`, `Born Wild`?
6. **Подсветка оружия (`HOOK_INVENWIELD` + `obj_set_light_level`):** какие именно `PID` из текущих `129` стволов UWE логично подсвечивать, какие `(intensity, radius)` не испортят ночной баланс (`NightFairness` / `tile_light`!), и не затрёт ли `obj_set_light_level(critter, ...)` родную подсветку карты/факела/другой руки или `Sneak` (важно: влияет ли `obj_set_light_level` на заметность в скрытности в движке)?
7. **Экономика патронов:** опираясь на текущие `ecco_config\loot.ini` и телеметрию `LOCAL-STATS`, стоит ли вообще резать пачки дополнительно и где именно (`[MAP_LOOT_AMMO_QTY]`, `barter.ini`, `PROTO_AM_PACK_SIZE`) без поломки эндгейма и `Antidote`/химии?
8. **Внезапные риски / дыры:** что мы пропустили (порядок загрузки хуков, производительность `repeat` на `set_global_script_repeat`, `savegame`-совместимость старых сейвов, `Fallout2_HD` / `Dustlight CE`)?
