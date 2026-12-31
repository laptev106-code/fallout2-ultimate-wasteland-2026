# Fallout 2 UWE: независимая спецификация баланса метания DOT

**31.12.2026 • инженерная модель игровых механик • REVIEW / не готово к автоматическому внедрению**

Документ для Astra и Antigravity. Никаких изменений игровых файлов, запуска игры, лаунчера, публикации или выпуска патча. Этот документ отличается от общего аудита Byte_Audit_20261230_2025Z/REPORT_RU.md.

## 0. Основание, границы достоверности и версии

- [FACT] Прочитаны оба задания: THROWING_PROBLEM_REPORT_20261230_RU.md (SHA256 46024faa07eb2d1c351cf89632806e71d6d053cd3b76b83aceaaa05413447772), PROMPT_GPT_DOT_THROWING_BALANCE_20261230_RU.md (a6c79c284c51733d54df71b1be26a22c17e257e6d1d7af96686e5cd97f68f61a). Нормализованные Git blobs 55836d3b515194ad5010c5068b15a029890eda9d и 51f6151329b430d82efd5de8bfe098240260e280, опубликованная база 9bfbef6.
- [FACT] Домашний checkout E:\FALLOUT Ult pjt, HEAD 4f34f5984814f5a87d7c7401c1cec0325b2c8f88. Сборка дома, рабочие журналы и текущая ветка разработки НЕ одна и та же стадия. Домашняя установленная ветка Classic EcCo / AI RC2: баллистический DAT не активен, однако PRO и EcCo INI действуют. Старые игровые логи — факты о той сессии, не доказательство текущей ветки.
- [FACT] В ходе аудита одновременно изменились локальные gl_combat_ballistics.ssl, gl_pbs_ai.ssl, gl_zzuwestat.ssl и report.py. Старые выводы привязаны к снимку Work и pinned source; новые грязные изменения рассматриваются отдельным кандидатом, нельзя считать их собранными или активными. Никакие чужие изменения не перезаписывались.
- [FACT] Шесть направлений независимой сверки: дальность/AP/AI; KD/KO; crit/EcCo; PRO/доноры; хуки/телеметрия; Python-модель. Первый проход на Astra 6.2 Ultra прервался из-за лимита, повторный возобновлён. Результаты представлены по доказательствам, не по количеству агентов.
- [ASSUMPTION] Все предлагаемые коэффициенты далее — тестовая виртуальная модель, не физическая симуляция, не доказательство игрового ощущения. Результат исходного/целевого режима отделён от измеренных логов.

## 1. Свидетельство из анализатора

[FACT] Work_Sync_20261230/UWE_Analytics/p1..p8.ini: 1300 событий, 64 A/R/F, 54 атаки игрока, 34 броска (29 PID320 + 5 копьё), 24 R-успеха, 18 R-критов, 10 R-промахов. p1+p2 теперь 199+217=416 записей, 19 A (исходный отчёт описывал первые 16). Первые десять бросков: R=1,1,3,2,3,1,3,3,3,3; 7 успешных бросков, 6 критов (4/4 головы, 2/3 ноги), не 8 успешных. A11..16 шесть обычных ближних ударов копьём, не эквивалентная выборка. 6/7 =85.7% среди попаданий и 6/10 =60% среди попыток; выборка мала и отобрана, не оценка общей вероятности.

| Атаки | Условия | native raw | финал | трактовка |
|---|---|---:|---:|---|
| A8→9 p1 | PID320, d7, PE5, skill102, AC14, gecko, flags0→1 | 60→100 | 59→59 | +40 движка съедено ограничением |
| A18→19 p2 | PID320, d7, PE7, skill104, AC13, flags0→3 | 79→119 | 61→61 | повтор того же эффекта |
| A17 p2 | PID320 d8 PE7 skill104 |75|60|R=3 D10 eff2049|
| A6 p1; A26/A32 p3 | d8, R=1, D actualzone8, HP −2/−4/−4 | — | — | промах в R и контакт/урон в D, не переименовывать в попадание |

[FACT] В парах меняются UID объекта, поэтому связь определяется сессией, индексом атаки, прототипом, контекстом/тайлом и HP, а не только UID. 64 O.capped=R.chance; ret_count 33×1 и31×0 — не меткость. 53 C7 укорочены, dt не prior. 215 Y prior0. 
[HYPOTHESIS] CE pinned e97087b combat.cc 3779–3813: ветка прямого промаха не-гранаты может использовать tile_num_beyond и конечный blocking object; на d=8=range это исходная цель. _check_ranged_miss L3474 исключает intended target; поэтому endpoint fallback сильнее гипотезы о повторном успешном броске. TeamX 5.1.5.1 не доказан этим кодом. Считать R и результат D раздельно, подтвердить на журнале committed DAM_HIT / фактический target, zone, HP. 
Источник: https://github.com/alexbatalov/fallout2-ce/blob/e97087b9582f37075db347a89898887320753f8b/src/combat.cc#L3779-L3813

## 2. Блок 1: предел и мягкая дальность

[FACT] cb_throw_limit L311: 3*clip(ST+2r,0,10), rank для героя/подтверждённого party. Native CE item.cc 1594–1630: min(PRO,3*min(10,ST+2r)); optional sFall perkHeaveHoModTweak меняет формулу. Не включать одновременно второй hard range tweak. Сама Throwing не меняет native cap. Для слабого героя ST3 r0 предел9, r1 предел15 до ограничения PRO. ST5:15→21; ST7:21→27; ST9:27→30. Повышать нижний PRO отдельно; не отменять native range check.

[ASSUMPTION] Профиль B: R=min(PRO_mode,3*min(10,ST+2h)); step=-1 при skill<60, иначе min(3,(skill−60)//40). S=min(R,max(1,Base+step+floor(max(0,ST−minST)/2)+2h)). x=max(0,d−S). Новый finalHit=clamp(min(rawHandled,cap)−p*x,0,armCap); применить существующие геометрические/cover ограничения одним проходом, одинаково для preview и действительного броска, не записывать штраф вторично в arg7. DamageFactor=max(.25,1−q*x/100) только для игрового прямого атрибутированного попадания, при допустимом режиме; площадь/радиус/огонь/EMP не меняются. Никакой попытки при d>R, недоступном hit mode, отсутствии AP/предмета или недопустимой цели; нулевая вероятность не разрешается lucky floor. Дополнительный старый +2/+4 Heave Ho применяется только в старом режиме, не в B. Показывать R и S в UI, отдельно причину невозможного действия.
 
| PID | PRO R | Base | p пп/hex | q %/hex | AP | STmin | текущий базовый damage |
|---|---:|---:|---:|---:|---:|---:|---|
|320|14|6|6|10|6|4|2–4|
|7|16|7|5|8|5|4|3–10|
|280|16|8|5|8|5|4|6–12|
|19|15|5|6|9|4|1|1–3|
|423/426/486|10|4|6|9|4|2|3–6|
|4|10|4|6|10|5|2|2–6|
|236|10|5|5|9|5|2|5–12|
|319|8|4|6|10|4|1|2–5|
|383|8|3|7|11|4|1|1–4|
|45|22|9|3|5|5|3|6–10|
|611|16|7|4|7|5|5|10–18|
|637|28|11|3|4|5|4|8–16|
|159|18|7|4|0|5|3|20–35|
|613|15|7|4|0|4|3|20–45|
|25|25|10|3|0|4|3|30–70|
|26|25|10|3|0|4|4|60–100|
|27|25|10|3|0|4|4|100–150|
|421|30|10|3|0|4|2|300–500|

[FACT] 79/205 flares и 365/583 plant spikes исключаются. Это игровые PID/характеристики, не реальные предметы. PID320 ST7 skill102 h0: R8→14, S8; d8 без нового штрафа, d9 −6пп /90% damage; d14 −36пп /40%. Сохранять AP6 первым экспериментом: не смешивать дальность, AP, крит и позу без раздельной A/B матрицы. Снижение AP 6→5 =+20% damage/AP при равном уроне; 5→4 =+25%. Нельзя автоматически перенести низкий AP из другой игры с иной экономикой.

[ASSUMPTION] Для NPC общий расчёт S/R из того же mode. Если d>S, не выбирать дальний вариант исключительно потому, что PRO R увеличен. Сравнить текущие AP, законность, ожидаемую игровую ценность действия и доступность позиции; при hit≤5% вместо бессмысленного броска поиск допустимой короткой позиции либо другого действия. Не расходовать последний экземпляр обычного ножа, если нет запасного пригодного предмета; не зацикливаться при отсутствии пути. Обязателен guard Classic и отдельный флаг AI, не привязывать к визуальному режиму.


### 2.1. Heave Ho контроль (фиксируем skill102, h=0/1/2)

S/R, строки ST3,5,7,9 соответственно:
| PID | ST3 | ST5 | ST7 | ST9 |
|---|---|---|---|---|
|320|7/9,9/14,11/14|7/14,9/14,11/14|8/14,10/14,12/14|9/14,11/14,13/14|
|7|8/9,10/15,12/16|8/15,10/16,12/16|9/16,11/16,13/16|10/16,12/16,14/16|
|25|9/9,13/15,15/21|12/15,14/21,16/25|13/21,15/25,17/25|14/25,16/25,18/25|
|637|9/9,14/15,16/21|12/15,14/21,16/27|13/21,15/27,17/28|14/27,16/28,18/28|

Даже при упоре в PRO остаётся +2 мягких гекса за ранг; не добавляем сверх этого +2/+4 к попаданию. Не подменяем ST для проверки minST. Ранги NPC должны совпадать с реальной native веткой; особые партийные права проверяются отдельно.

## 3. Блок 2: состояние цели, ограничение попадания и ProneEyes

[FACT] Старый cb_organic L172–185 отсеивает не M/F и не biped, PID C288/470/480, диапазоны122–133/523–541, 177/481/482/483/506/549, NOLIMBS/INVULN. Этот фильтр нужен для человеческой анатомии/травм, не для общего состояния цели. Pinned old V32 return до FIX196; native raw KD OR KO +40 один раз (CE combat.cc 4437–4445 и 4474–4491). Фильтр сбрасывал is_ko/is_kd у геккона, итог ограничен 59/61 несмотря на native raw +40.

[FACT, concurrent] 01:37 MSK текущий незакоммиченный gl_combat_ballistics.ssl SHA256 3d63813283eb78c812c915a52fe3213d2939562bac71ecca035d7890265c321b размер145069. L1782–84 can_ko уже независимо от anatomy (не dead/INVULN); L1840 if anatomy OR is_ko; L1913 HeaveHo без anatomy. По исходнику уже ожидается 59→73 и 61→75 (KD 67/69) для этих пар, но НЕ доказательство обновлённого INT/игры. При малом raw добавка pen*(11−d)/15 на KO после native+40 всё ещё действует; KD асимметричен человеку/нечеловеку, legacy FIX196 жив. В diff также удалены 210 AG16 строк, вне данного задания; не пересобирать и не вносить поверх чужой работы. Первое решение: принять уже сделанное исправление состояния как текущий кандидат, проверить регрессии, не внедрять дубликат.

[ASSUMPTION] Единая cap-policy, контролируемая флагом. Считать состояние из DAM_KNOCKED_OUT (приоритет), DAM_KNOCKED_DOWN, отдельно от визуальной позы; dead/INVULN и незаконная зона = запрет. Для всех живых целей, у которых подтверждена поддержка native KO/KD, включая мужчин/женщин, детей, гулей, супермутантов, гекконов, собак, крыс, скорпионов, deathclaw, alien, floater, допустимо применять cap lift к доступным зонам. У растений/роботов/турелей, NOLIMBS — [UNKNOWN] поддержка каждого флага/зоны, по умолчанию не создавать новую анатомию, не выдавать выдуманный KO. Проверять отдельно PID/type и штатное меню зоны, а не форсировать глаза. Не расширять cb_organic глобально.

| Самостоятельный игровой класс | KD головы по d=1,3,8,16,30 | KO головы |
|---|---|---|
|MELEE|10,8,4,0,0|16,14,8,0,0|
|THROW|10,8,8,5,2|16,14,14,8,3|
|HAND|9,8,6,3,0|15,14,10,5,0|
|SMG|9,8,5,2,0|15,13,9,4,0|
|BUCK|8,7,3,0,0|14,11,6,0,0|
|SLUG|8,8,7,4,0|14,14,12,8,0|
|LONG|5,6,8,8,4|9,11,14,14,7|
|SCOPE|3,4,7,9,6|6,8,13,15,10|
|HEAVY|4,4,6,6,3|8,8,11,11,5|
|BOZAR|3,4,6,7,4|6,8,11,12,6|

Интерполировать с округлением ближайшего целого, после 30 плавно до нуля в 41. Δzone=head*weight: 1.0 голова, .75 конечности, .50 пах, .50 KD/.75 KO глаза; торс/навскидку уже получает native raw+40, дополнительный cap lift не нужен. C0 стоячий V32 со своими role caps, затем min(zmax,C0+Δ). Max головы90, руки93, ноги95, пах88; повреждённая рука сохраняет ограничение75. Eyes≤headcap−4, реальная eyes≤head после cover/soft. 
[ASSUMPTION] Убрать дополнительный KO raw бонус и −24 KD из r2_zone_raw в новой ветке; оставить standing AG gap (по старой человеческой анатомии). Одинаковое handling для всех состояний в контрольном эксперименте; сравнить отдельно, если требуется облегчение handling по KO. Native +40 не восстанавливать и не дублировать. Standing baseline неизменна. Для gecko A8 raw60→59, A9 raw100→73, прогноз KD raw100→67; A18/A19 61→75, KD69. Это модель, не замер.

Сохраняем THROW curve [46,38,26,15,8,2,2,2,2] at d=[1,5,9,13,17,25,33,41,50], HAND [56,45,33,21,13,5,2,2,2], MELEE [64,48,32,15,5,2,2,2,2]. Не увеличивать дальнее прицеливание в глаза вместе с расширением R до результатов матрицы. 
Legacy FIX196 не добавляет свои +20/+10, EyeMinClose5/Far2 в новом режиме: одна общая cap policy для UWE/V32 и fallback, Classic полностью исключает новые изменения. Нативно допустимые глаза с видимостью могут сохранить 1–2 только внутри S, не выше head/torso после всех штрафов; не создавать шанс на незаконной зоне, отсутствующем LOS или за пределом R, не отменять soft.


Дополнительные QA ограничители: NOLIMBS означает невозможность потери конечности, не обязательно невозможность выбора; определять разрешённые зоны фактическим API/меню игры. NOKNOCKBACK не доказательство иммунитета к KO. Native raw для floater/plant/static/mobile robots/turret сохраняется, cap lift только после конкретного per-PID подтверждения. cb_class L254–280 исключает reload, burst/streams, fire/explosion/EMP; отдельный THROW direct DMG_normal кроме 79/205/365/583. Этому блоку не присваивать гранаты. Окончательный guard legal выполняется после mt_hit. Матрица: flags0/1/2/3/DEAD, NOLIMBS/INVULN, многогексовые, elevation, LOS, ammo/AP, руки, PE1/10, light/armor, роли/зоны/d1..30/S±1/R±1. HOLD при KD>KO, eyes>head, двойном +40, незаконной цели или нежелательной смене standing.

## 4. Блок 3: критический бросок EcCo

[FACT] VFS actual scripts/gl_throwing_bonus.int 5936 bytes SHA256 15d83afbe05474497f7f7020acbcf26f3d66196247a2c5cb44a0db216951f962, itemdamage @0xD18 rollcheck @0x105A. Исходный EcCo bc2a927 scripts_src/_pbs_main/gl_throwing_bonus.ssl L91–114: переопределение результата reroll на успешном броске normal damage, randomDelta>=0, не PID365/583. Не повышает TOHIT. В packed также строка damage_bonus_skill_mult, текущий INI ключа не содержит; отдельно проверить default. 
https://github.com/phobos2077/fo2_ecco/blob/bc2a927d671aceb0f29f41a00148fdbbf8c30e05/scripts_src/_pbs_main/gl_throwing_bonus.ssl

[FACT/config] LK8: B=15+2*8=31. Корректная вероятность по roll margin, при H=hitChance целое и равномерном u=1..H: C=LK+10*Finesse+5*MoreCrit+zone_bonus; zone torso0, legs20, arms/groin30, head40, eyes60. Pcrit|hit = sum(clamp(C+B+floor((H−u)/10),0,100) /100)/H. Pcrit/attempt=H/100*Pcrit|hit. При H=0 обе вероятности0. B=0 для excluded. Finesse damage tradeoff +30 DR при non-bypass, BetterCrit влияет на severity, не на шанс; учитывать вариант bypass/non-bypass раздельно, а не считать каждый крит бронепробоем. Для A8 H59 LK8 F1 head: E margin 145/59=2.4576 пп; 91.46% conditional/53.96% attempt при B31; 60.46%/35.67% без бонуса. Это математическое ожидание при данной модели, не измеренная доля. Формула независимого объединения 1−(1−p0)(1−B/100) не соответствует verified reroll: только sensitivity ошибочной гипотезы.  
[ASSUMPTION] Кандидат 5+1*LK для специализированного direct Throw, исключения 19,320,423,426,486,4,236,319,383,365,583; ранние 7/280 отдельная чувствительность с исключением. Не менять глобальную критическую таблицу, не удваивать шанс с обычным ножом. apply_melee_dmg_mult .7→.4 только для direct normal throwing, без изменения melee. dr_adjust_5 −20→−10, раздельно проверить DT, dr_adjust_4 −20 оставить. Не переносить изменения на Classic или AI до сравнительной проверки. Важнее избавить раннее оружие от слишком частого эффекта, чем сделать все броски одинаковыми.

## 5. Блок 4: обычные ножи, файлы PRO

[FACT] Активные домашние winners через VFS; PID не равен числу имени файла (например, 4=00000012.pro, 7=00000013.pro). Проверять items.lst, header PID, winning DAT и SHA, не подменять соседний файл.

|PID|flags_ext old→new|r1/r2 new|AP1/2 new|proj old→new|min/max|perk|minST|
|---|---|---|---|---|---|---|---|
|4|00000043→00000054|1/10|4/5|FFFFFFFF→05000006|2–6|−1|2|
|236|0000A043→0000A054|1/10|4/5|FFFFFFFF→05000006|5–12|−1|2|
|319|0000A043→0000A054|1/8|3/4|FFFFFFFF→05000006|2–5|−1|1|
|383|0000A043→0000A054|1/8|3/4|FFFFFFFF→05000006|1–4|−1|1|
|7|A054 unchanged|2/16|4/5|05000007 unchanged|3–10|keep|4|
|280|A054 unchanged|2/16|4/5|05000007 unchanged|6–12|keep|4|
|320|A054 unchanged|2/14|4/6|05000007 unchanged|2–4|keep|4|
|611|35 unchanged|16/1|5/keep|keep|10–18|keep|5|

[ASSUMPTION] 4/236/319/383 mode thrust/throw: сохраняем старый thrust AP, поскольку dr_adjust_4 влияет на thrust, не теряем исходный эффект melee. Анимация1 сохраняется, проверяем видимую projectile art в каждом hand/mode; обычные ножи не получают EcCo enhanced critical. Отдельно проверять контроль specialized PID45, текущий Home EcCo damage6–10, RC2 manual release PRO уже8–12 (остальные range22/AP5/ST3/proj05000006); замораживаем в модели 6–10 как conservative baseline, чувствительность8–12, не откатывать имеющийся release buff. 
[FACT] PID522 wakizashi winner EcCo flagsA043, anim14, damage8–24, ranges1/1, AP3/4, projectile−1, ST2, perk60 Penetrate; ранний rpu_wakizashi_animations.dat 4–12/AP3/3 перекрыт. Не восстанавливать старый PRO без VFS доказательства, анимация без броска.

## 6. Блок 5: доноры и прогрессия

[FACT] Home MR 1.0.1 архив и распакованные файлы, 565 PRO, 102 weapon, 18 throw, локализация MR1.0.0 + RU.2. GitHub compare MR1.0.1...1.0.2 показывает только удаление hotfix ZIP; содержимое новой отдельно собранной версии не подтверждено байт-в-байт. Не выдавать 1.0.1 за 1.0.2. https://github.com/Tygernoot/fo2-mutantsrising/compare/v1.0.1...v1.0.2

|MR PID|mode|damage|range|AP|ST|perk|
|---|---|---|---|---|---|---|
|319 Switchblade|4/5|2–5|1/15|3/3|1|keep|
|45 Throwing Knife|5/3|4–6|16/1|3/4|3|60|
|672 Boomerang|5|15–20|25|4|1|60|
|679 Dynamite Spear|5|25–40 explosive|8|5|4|keep|
|761 Trog Spear|4/5|14–22|2/8|4/4|6|keep|
|771 Throwing Hatchet|5|12–16|15|3|2|60|
|778 Throwing Spear|5|9–14|16|3|3|60|
|590/591 Tesla Lance|melee/throw|12–24/25–40 electrical|2/8|4/4|4|keep|

[FACT] MR320 range8 AP4, MR7/280 range8 AP4; UWE320 range8 AP6 and 7/280 range8 AP5. Perk59=accurate,60=penetrate,61=knockback,67=flameboy. Не путать 672/637 и механику возвращения предмета. Не копировать MR PID в UWE: коллизии, другие скрипты, экономика, анимации.
[FACT] Sonora v1.16.4_Complete.zip master.dat 1,268,575,168B CRC32 6E356AEB, DAT2 26708 entries, items.lst 516 entries SHA5942c17b16bc3e4e336445a2cd0f16d77fc3dc9e5fef42075e4f9d237c8e5165. fission.dat 126 entries,0 item PRO. Rock18 1–4,r10 AP3 ST1 m5/1; Knife19 3–6,r12 AP4 ST2 m5/3; Spear137 4–12,r2/8 AP4/4 ST4 m4/5. Grenades20/21/22/23 m5/5 two profiles r10/15 AP5/7, damage15–35/25–50/50–100/50–100; Molotov159 10–20 r10/15 AP5/7 ST4. 11 throw PRO incl pseudo flares/acid. Поддерживает дифференциацию, а не бесконечную дальность. Nevada Extended HD2.0.3.4 только EXE, проверена версия PE, нет доступного статического распаковщика; [UNKNOWN] содержимое PRO; не запускать установщик и не придумывать сравнение.
[ASSUMPTION] Early 320/7/19 остаются доступными, короткими, экономичными при возврате/наличии предметов. 280 выше damage, но не гарантированная доминация. Mid 45 специализирован по дальности/роли, 611 по урону, 637 по досягаемости; тестировать бронированные цели с экономическим ограничением, поздний не обязан побеждать Gauss. MR771/778 — идеи отдельных niche предметов, не новые обязательные PID. AoE считать отдельно на несколько целей, не сравнивать буквально single-target DPA; не поднимать радиус, penetration или crit одновременно.


### 4.1. Дополнительная критическая проверка (важное уточнение)

[FACT] Установленный ddraw.ini L1133 RemoveCriticalTimelimits=0, bodypart modifiers L868 закомментированы. CE e97087b random.cc85–120 native crit/fail запрещены до gameTime/GAME_TIME_TICKS_PER_DAY≥1 (864000 ticks); Work p1/p2 A1..16 game_time≈421798..422842 <864000. EcCo HOOK_ROLLCHECK проверяет успешный delta без day-gate. Это объясняет возможное появление критов в метании при их отсутствии в первых шести melee; [HYPOTHESIS] точное совпадение TeamX требует подтверждения. Не сравнивать первый игровой день с обычным native crit без оговорки. Вариант B должен явно принять решение о gate: предпочтительно не менять глобальный таймер, соблюдать аналогичный gate в новом reroll, проверять до/после864000 и RemoveCriticalTimelimits=0/1. 
При H60 margin 0..5 равновероятен: для LK4/6/8/10,F0/1,M0/1/2, z=0/20/30/30/40/60, conditional=Σ clamp(LK+10F+5M+z+B+k,0,100)/6 (%), per attempt ×.60. Это компактная полная формула для всех 144 сочетаний (24 builds×6 зон); примеры:

|LK,F,M|old torso/leg/arm-groin/head/eyes|specialist B5+LK|excluded B0|
|---|---|---|---|
|4,0,0|29.5/49.5/59.5/69.5/89.5|15.5/35.5/45.5/55.5/75.5|6.5/26.5/36.5/46.5/66.5|
|8,1,0|51.5/71.5/81.5/91.5/100|33.5/53.5/63.5/73.5/93.5|20.5/40.5/50.5/60.5/80.5|
|10,1,2|67.5/87.5/97.5/100/100|47.5/67.5/77.5/87.5/100|32.5/52.5/62.5/72.5/92.5|

Кандидат исключить дополнительно7/280 (консервативный запуск): 4,7,19,236,280,319,320,365,383,423,426,486,583. Мягкая альтернативная специализация исключает только импровизированное/обычные ножи, оставляет7/280 небольшой B. Сравнить таблицу; не делать exclusion аналогом damage/DT/DR gate: no_bonus_weapon_pids регулирует крит, не все бонусы. damage_bonus_skill_mult=0 явно. Опциональный поздний предел только вклада B, не урезать native базу: effectiveB=min(B,max(0,95−base)). 
[FACT] KnockoutTime=35: sFall patch 0x424FA7 clamp35..100; CE combat.cc4805 10*(35−3EN) ticks, combat.cc3071 gameTimeAddSeconds(5) per round. EN3/4/6/8/10→260/230/170/110/50 ticks ≈ceil(5.2/4.6/3.4/2.2/1)=6/5/4/3/1 round increments. Игровая очередь/повторный KO ещё не проверены. Оставить35, менять частоту не глобальную длительность. Источник: https://github.com/alexbatalov/fallout2-ce/blob/e97087b9582f37075db347a89898887320753f8b/src/random.cc#L85-L120

### 5.1. Базовый DPA контроль без armor/crit/hit

[FACT/model] При 100% uncalled среднее baseDamage/AP: pole .50; spear throw1.30 vs thrust1.625; sharpened1.80 vs thrust2.25; 45 1.60 (RC2 2.00); 611 2.80; 637 2.40; knife4 .80 (thrust1),236 1.70 (thrust2.125),319 .875 (thrust1.17),383 .625 (thrust.83). Контроль reference PRO домашний: PID8 Pistol 5–10/AP4=1.875; 9 SMG 7–12/AP5=1.90 single; 10 Hunting12–20/AP5=3.2; 242 CombatShotgun15–30/AP5=4.5 single; 143Sniper28–38/AP6=5.5;392Gauss34–46/AP5=8.0. Реальный burst, AoE, reload, цена патронов/предметов, возврат, perk penetration и частота KO — отдельные параметры. При P≥40% на S первый шаг сверх S у кола ≥(40−6)/40×.90=.765 от того же базового попадания; второй ≥.56; не вводить floor hit на краю дальности. Для раннего uncalled throw DPA не должен систематически превышать равнонавыковые pistol/SMG; 70–100% single gun DPA для позднего специалиста — гипотеза целевого нишевого уровня, не гарантия и не одна универсальная норма.

## 7. Блок 7: хуки, Classic, телеметрия

[FACT] V32 v32_apply_cover L1707–1710 исключает THROW/MELEE, CoverV2 dispatcher @565–578 требует ATTACK_MODE_SINGLE; не путать отсутствие нового cover penalty с native wall/LOS. CoverThrownDirect зарезервирован, один INI ключ его не реализует. mt_hit L1253–1259 не модифицирует throw (class7, допустим2..6). Новый профиль должен использовать существующий HOOK_TOHIT, не отдельный competing hook; ret0 и arg0 один раз, arg7 только engine/base, не итог soft. 
[FACT] EcCo gl_throwing_bonus packed #16 @ca2 + #46 @cc8 (НЕ #1), #27/#9 housekeeping; damage_mod #5@1b6c/#16@1b7a/#4@1b88; normal reverse registration. gl_pbs_apcost #2 владеет AP quote. При #16 сохраняем lower/upper и prior adjustments; при #46 один reroll, не добавлять независимый повтор; #5 postarmor direct falloff только при явном ownership.
[ASSUMPTION] combatdamage_falloff_handler L1331–1417: вставить после prior-count/flags/ret0/1/4 reconciliation, до shotgun gate; только действительный source/target, matching attack token/weapon+mode, положительный effective damage, committed flagsSource DAM_HIT, direct normal; не burst/extra/unknown accident. При отсутствии доказательства route пропускать и записать причину. Масштабировать только amountTarget/effective slot0 через действующий контракт, сохранить amountSource/flags/KB, не применять armor второй раз; arg2 и все пять return slots только после prior mediator gates. ABI #5 только args0..11. При расходящемся ret-only medicine пропускать. Не корректировать R задним числом. Отдельно доказать сохранение item count / drop / return.
ClassicCombat=1 полностью bypass нового профиля, но также отдельный preset PRO/INI/packed module. Один флаг не вернёт изменённый PRO. Atomic rollback по manifest restores DAT/pro/INI/order/analytics version, игра закрыта. Существующую Classic/EcCo пользовательскую ветку не подменять.
[FACT] Concurrent update: gl_pbs_ai.ssl 11667→13981, SHA prefix7bfe2504→e1c6bd09; analytics gl_zzuwestat.ssl 27535→31758, 10f0c101→be9a01e3; report.py42897→66533 f2a39e8d…; C7 уже содержит reserved prior0 +dt L373, watch_turn rcnt/ret0 L395–397, Y count L466–467, O фактический ret0 + отдельный count L524–551; parser accepts recovered C7 L120–146. Не повторять исправления. Remaining issue flush_d_targets L376–390: может брать p_arg другой цели и писать старый primary_id; verify UID/PID/map/elevation; фактическая и исходная цели разные rows/baselines, иначе unknown. Новая D schema: effective ret0/flagsSource, actual victim UID, selected weapon mode, committed DAM_HIT, no RNG/no mutation other than log. Старый O ret_count невозможно восстановить как ret0. 53 malformed recoverable C7, 1300 raw events; no-return0 отличать от explicit returned0.


## 8. Блок 8: готовая diff-спецификация (НЕ внедрено)

### 8.1. PRO overlay
Новый опциональный UWE-only overlay с таблицей из §2/§5, не трогать base EcCo DAT. Перед сборкой положить рядом manifest SHA для source baseline и каждого PRO, сверить items.lst/header/kind. Поля PRO big-endian: flags_ext 0x18, weight0x2C, cost0x30, anim0x39, damage min/max0x3D/0x41, dtype0x45, range1/2 0x49/0x4D, projectile0x51, minST0x55, AP1/2 0x59/0x5D, perk0x65. Patch только намеченные поля, остальные сохранять побайтно. 05000006 projectile PID → active misc/00000006.pro → FID05000004 → art/misc/knife.frm SHA31ae7c58ae62b5d5a09646d3f94e24c329408ed61551a74ec823719e8982b1b0. 12 обычных player armor/body prefixes имеют dm art, индивидуальные NPC FRM проверить. Нельзя считать анимацию готовой только по projectile.
Перекрёстная сверка: D предложил более длинные 4=14/AP6,236=12/AP6,319=10/AP5,383=8/AP5; для первого теста заморожен профиль A §2 и §5 (10/10/8/8 и5/5/4/4) ради одной матрицы и отчётливо короткой ниши. Это альтернативы, не два одновременных изменения. Нижний AP не уменьшать дополнительно. Профиль D оставить как sensitivity, а не готовый патч. Если 236 вытесняет 45 на близкой дистанции из-за damage, сначала проверять размер запаса, диапазон и DPA, не занижать melee damage.
 
### 8.2. EcCo INI и явные gates
[FACT] Найдены три repo INI и live, на момент проверки:
- balance_presets/rework_2026/ecco_config/combat.ini + installer/release_defaults/Fallout2_Gameplay/ecco_config/combat.ini оба SHA164753207f2805c3748fec18e51df73450d43f46a0a3e5e1397a033d84291d2d.
- repo ecco_config/combat.ini SHA17ccb14089ed1be2d87c36e543bad045fdafda6ad69a179dcf2706ef610e3ebe (другая версия, не копировать целиком).
- live Gameplay/ecco_config/combat.ini SHA7094c202cac31dbabcebe46b4e80786f5dc2cc262a090c459bb7d9fe153e0f2a8.
Все имели в relevant keys dr_adjust_5=-20, bonus_crit_chance=15, luck_mult=2, list365,583, apply_melee_dmg_mult=.7. Синхронно менять ключи только в UWE preset-owned трёх источниках с проверкой owners; не blindly overwrite whole file, live только через signed/staged update после утверждения. 
~~~ini
[THROWING]
bonus_crit_chance=5
bonus_crit_chance_luck_mult=1
no_bonus_weapon_pids=4,7,19,236,280,319,320,365,383,423,426,486,583
apply_melee_dmg_mult=0.4
damage_bonus_skill_mult=0
; NEW explicit gate, requires code owner + docs (not an existing key):
direct_melee_bonus_weapon_pids=7,280,45,611,637
[ATTACK_MODES]
dr_adjust_5=-10
; dr_adjust_4 remains -20
~~~
[ASSUMPTION] -10DR/-1.3DT for proper7/280 and specialist45/611/637; 0/0 for improvised/ordinary, separate damage_mod PID gate required; no_bonus_weapon_pids excludes only reroll, not itemdamage. Default old+0.7×max, -20DR/-2.6DT. Native normal only. Gate direct bonus by mode AND PID not dtype alone; use no bonus for area or nonnormal. Preserve Classic EcCo original configuration and base PRO. Keep KnockoutTime35. New proposed keys require corresponding implementation, cannot solve via INI only.
 
### 8.3. combat_ballistics source diff-spec
New [ThrowingV1] Enabled=0 default, UWE profile only explicitly1; [ThrowingV1_PIDxxx] or typed table from §2 with R/SoftBase/HitPP/DamagePP/MinDamagePct=25; [ProneCapV1] Enabled=0, arrays §3. Bounded integers; missing/invalid row no change, log reason. Read once via cb_ini path mods+legacy L203. Shared throw_policy(actor,w,atk_type,d): checks slot mode ATTACK_MODE_THROW → class+profile, S/R, penalty; validated range cap native. Both early torso path L1822 and targeted L1917–1939 call same policy once; head/lucky same penalty; if !legal final0 after mt_hit. Raw arg7 never includes soft. Legacy/NPC L2265/2287 only when real use_dist and existing provider; guard range_pen>0, V32 early return no duplication. No extra HeaveHo accuracy at new gate. Prone policy based on native flags and legal, no extra raw; retire duplicate FIX196 for enabled UWE path. 
Damage path before CALIBER_12GA gate; guard prior return ownership; proven matching #55/#56 serial/token if available. c189_primary L778 requires BODY_UNCALLED and cannot be reused unmodified for aimed. A suggested arg12; hooks verifier says published #5 args0..11 only. **Reject arg12 unless exact installed ABI/symbol/test proves it**; use verified supported info or skip unknown. Native hit context and source/target/weapon/zone captured once; no double armor; round_half_up(amountTarget*pct/100), zero stays0, no damage-floor promotion, preserve crit/effect/flags/knockback, follow existing return slots.
 
### 8.4. gl_pbs_ai.ssl
[FACT old] weapon_rank L85 ATKTYPE_LWEP1, L91 mode2 only burst, L93 range1, weapon_type L127 primary only, L164 mixed types early exit. Current dirty source different; locate semantic equivalent before editing. Add mode-specific candidate per hand/slot; legal target, ST/AP/native use, LOS/elev/status, friend safety, no override locked PartyEquip. #47 can reject only with valid hostile target arg4; target0 party UI no invention. #48 HOOK_CANUSEWEAPON arg0 actor,arg1 item,arg2 hitmode,arg3 original native can-use. #48 no target arg; do not infer current target from stale WHO_HIT_ME. Never override native/prior denial; no new unconditional rank override. 
First safest candidate: NPC ordinary knives4/236/319/383 refuse throw (player retains choice); relax only after proving held-inclusive count≥2 plus separate target/AP/position checks. #48 deny secondary LWEP2=1/RWEP2=3 only mode throw, preserve melee. For spear/hatchet dual role avoid last valuable weapon if count<2 and no alternative valid item; uncertain count means conservative. Dedicated throw45/637 and disposable stake/stone not blanket denied. Use actual native min_hit plus proposed25% threshold in validated target context; primitive d≤S, specialized d≤R if >=25%. #47 alone not enough; confirm #48 fires on selected AI slot. If not, leave new knife mode off until safe veto proven. Avoid #7 sorting collision with FIX191/revive. 
Source hook doc: https://sfall-team.github.io/sfall/hook-types/#canuseweapon
 
### 8.5. Прогон, порядок и откат
1. Freeze transaction: рабочие файлы, git diff чужой работы, exact DAT winners (PRO and INT), INI, Analytics and mode. Подписывать только итоговый approval release, не этим аудитом.
2. First fix: existing concurrent posture candidate verify static/compiled match (особенно AG16 удаление), tests standing/KD/KO scope, legal, head≥eyes, d≥41 no lift. Отдельная telemetry поправка, raw R vs true actual contact; no forced hit. 
3. Soft range flags+PRO ownership separate. Run source/parser/model regression. Test no new penalty within S, monotonic beyond S, hard caps. Then separately evaluate crit day-gate, DPA/armor and AI. Ordinary knives only after art/mode/AI validation; final economy and release. 
4. Player-facing QA instructions (не запускались): 5–10 fights храм, Gecko, Klamath, Den/Modoc, Vault City, raider metal, mutant, Enclave PA. Fixed loadout/save copy, compare d=S−1/S/S+1/R−1/R/R+1, 0/AP−1/exact AP, valid/blocked LOS, opponent standing/KD/KO, same target/HP, body zones, native R, actual D, C7, O ret_count/ret0, item count & AP. Hero and companion, 1→2→1 knife, both hands, one/adjacent blockers endpoint route, Classic↔UWE with restart. 
5. Stage overlay mode-specific; back up manifest, VFS/.pro/.int and INI; flag off is only runtime rollback. Atomic preset restore data + scripts + order + config + analytics, preserve saves as user data. Verify previous hashes after restoration. 
6. Release gate HOLD until compiled active winners, live legal matrix and combat playtest approved. No source/manifest overwrites while another agent edits; no actual game/launcher run in this audit.


## 9. Блок 6: исполненная симуляция и принятие решений

[FACT] Agent_Bridge/throwing_sim_dot.py SHA256 d75c88fffe19a67249abce23637b4b34051af4e79b5e4c0e71180b1a9290c667. Отдельный агент написал и запустил; root независимо повторил на Python3.13 с -B. Два запуска SELFTEST PASS.
~~~text
PASS rows=169650 baseline-control assertions
rows=169650 archetypes=4 configs=5 targets=5 distances=13 states=3 zones=3 weapons=29 models=2
work_v32 legal 34710 range_block 26715 mode_block 11700 AoE_called_block 11700 legal_zero 3066
proposal_ABC legal 41775 range_block 31350 mode_block 0 AoE_called_block 11700 legal_zero 4337
PASS matrix bounds/range/uniqueness/no-AoE-damage/A8-A9/source-crit/soft assertions
~~~
Legal zero subset legal, не дополнительное число. Range_block больше после добавления четырёх легальных режимов, которые раньше считались NO_MODE. --crit-grid агентом дополнительно проверен 1728 строк + header. Скрипт не запускает игру, не изменяет данные, результаты в stdout; команды:
~~~powershell
python -B throwing_sim_dot.py --selftest
python -B throwing_sim_dot.py
python -B throwing_sim_dot.py --csv
python -B throwing_sim_dot.py --crit-grid
python -B throwing_sim_dot.py --settings-json '{"exclude_spears":false}'
~~~
[ASSUMPTION] 4 archetypes: early lv2 ST7 PE5 AG10 LK8 F1 Throw102; weak lv2 ST3 PE6 AG8 LK5 Throw70 HH0 vs1; mid lv10 ST6 PE7 AG9 LK6 Throw130 HH1 MoreCrit1; late lv20 ST10 PA PE8 AG10 LK9 F1 Throw180 HH2 MoreCrit2 BetterCrit1 Pyro1; base ST8 in PA adjustable, not established. Targets Gecko AC14 DT0 DR0 EN4 HP35; leather AC18 DT2 DR25 HP45 EN5; metal AC22 DT4 DR30 HP70 EN5; supermutant AC18 DT4 DR30 HP120 EN8; PA AC30 DT12 DR40 HP150 EN8. All AG6 and AC/EN except Gecko synthetic. Distances 1,3,5,7,8,10,12,14,16,20,22,25,28. Standing/KD/KO, torso/head/eyes. Native approximate raw kernel skill+8PE−4d−AC−zone+40*down with strength/handling terms, explicit raw override controls A8/A9; exact native combat kernel not claimed. Equal-skilled melee/SMG/rifle/shotgun/sniper/Gauss controls. Normal single-target damage surrogate, called AP+1, critical x2 default and alternatives, Finesse +30 DR nonbypass, no burst/reload/exact ammo DT/DR, rifle range internals not modelled exactly. Armor bypass alternate probability25%, not verified actual table. Non-normal and AoE ED/DPA not computed (NA not zero); center-hit estimate only, no asserted blast count/scatter/crit severity. 
[FACT] active stats.ini [11] min1 shift0−5 multi0=2, base meleeDmg=max(1,2*(baseST−5)); sFall Math.cpp98–99 op_round=lroundf, positive rounding half-up; ST7=4, old max bonus3 vs .4 bonus2. Base derived value not effective PA ST; log base values during future QA.
 
|Сценарий|TOHIT old→B|Crit given hit old→B|Crit/attempt old→B|DPA old→B|
|---|---|---|---|---|
|early pole d7 head standing|59→59|91.46→60.46|53.96→35.67|.66→.29|
|early pole d7 head KO|59→73|91.46→61.16|53.96→44.65|.66→.36|
|early pole d8 head KD|58→66|91.41→60.82|53.02→40.14|.65→.32|
|early pole d14 head stand|blocked→0 legal|NA|NA|NA→0|
|weak spear d12 torso HH0|blocked→blocked|NA|NA|NA|
|weak spear d12 torso HH1|blocked→21|NA→5.57|NA→1.17|NA→.22|
|early spear d5 leather torso|95→95|53.26→22.26|50.60→21.15|1.53→.88|
|early knife4 d5 leather torso|NO_MODE→95|NA→22.26|NA→21.15|NA→.25|
|mid knife45 d12 metal torso|95→95|42.26→26.26|40.15→24.95|1.85→1.22|
|mid hatchet d12 metal torso|95→87|42.26→25.86|40.15→22.50|3.29→1.86|
|mid boomerang d12 metal torso|95→95|42.26→26.26|40.15→24.95|2.81→1.98|
|late boomerang d20 PA torso|95→95|66.26→47.26|62.95→44.90|1.28→.67|
|late knife45 d20 PA torso|95→92|66.26→47.11|62.95→43.34|.67→.24|

Контрольные reference DPA: early SMG leather .83, mid hunting metal1.93/shotgun2.92; late sniper PA1.52/Gauss2.36. RC2 knife45 8–12 instead6–10 model DPA1.60 vs1.22. Permissive spears early .98; first-day native gate scenario .70; late boomerang with 25% critical bypass 1.10 (default .67), crit multiplier1.5 .45. This first-day toggle models native gate for non-rerolled throws; new specialist reroll itself needs separate day-gate decision and live verification. Actual old logs are early <864000 ticks; don't interpret post-gate estimates as exact replay.

### 9.1. Вывод архитектора
Не выкатывать одновременно полное снижение crit, damage bonus, armor adjustment и soft beyond S без QA. Ранний копьё .88 против .83 SMG в модели близко к цели, по геккону кол 0.29–.36 не должен превращаться в бесконечно доступный гарантированный KO. Mid hatchet/boomerang ~.96–1.03 hunting DPA: niche viable. **Late boomerang PA .67 / sniper1.52≈44%, /Gauss2.36≈29%; это ниже намеченной нишевой цели.** Вариант conservative ABC не закрывает позднюю игру полностью. Не добивать позднюю ветку глобальными бонусами; проверить режимы specialty B/armor separately, реальные игровые таблицы крит severity/armor/resists и экономику, возврат, дефицит. Может быть целесообразны отдельные late throwing role/расходники из идей MR, без копирования чисел/ID. Не поднимать глобальный crit ради PA; избыточный ранний crit останется. 
На 14 гексах новая дальность не гарантирует шанс в голову; модель head0 legal, но torso36% (ранний gecko, предварительная sensitivity). Это именно разница "можно сделать попытку" и "попадание гарантировано". При d≤S новая дальность не снижает прежнее попадание; допустимая вероятность по другим причинам может быть0.
[HOLD] До подтверждения current dirty source → compiled INT → active winner, проверки exact TeamX KO/contact/timegate, donor Nevada и MR1.0.2 бинарника, позднего DPA и AI mode. Документ завершён как независимый проект/аудит, а не утверждение готовности live-патча.

## 10. Независимая сверка, открытые вопросы
- A↔B: одинаковые штрафы head/current, raw +40 один раз, no lucky beyond S, S8 d7 не мешает бонусу KO.
- C↔sim: подтверждены bytecode reroll random(1,100) <= critBonus+randomDelta/10; 0x12CC.., source opcodes 8032 FETCH,803C DIV,8039 ADD,8035 LE. Отдельный daygate. 24 combinations×zones, all available rows.
- D↔A↔hooks: AP/slot/flags/proj, conservative A profile выбран, D alternative сохранён; nonbonus only crit vs separate damage gate. #48 and Classic overlay. Wakizashi winning EcCo SHA6fff9d2566396fbd73ba648133fafcfe3c06e5fc3732bd1068fb063014cca907 vs earlier old animation DAT SHA1b3ed98d39e74840dc02b019c7933cef92c067fa8657ca1bfd9840e4ec6100e1, order lines10/29. 
- Hooks↔root: arg12 conflict resolved NO unverified ABI; changed C7 partly fixed, identity mismatch still check. No running game.
- Donor archives: MR1.0.1 SHA9e01aac9ff78852a4374cc085d8720789d7f1f7140af9d6b6763560548127d12; Sonora SHA4a96b3326b62c6a908b80d479a5eb598d3f7bc97c14ced3621e92945615b8dfc; Nevada EXE SHAe732fbf6ddf87f7136170a60930b8b0e957de0a36f2d236df61f4a56b1024686. MR1.0.2 official notes no explicit weapon balance modifications, https://github.com/Tygernoot/fo2-mutantsrising/releases/tag/v1.0.2 ; not claim exact build equality.
- Outstanding user/design decisions: (1) align specialist reroll with native first day or explicitly deliberate exemption; recommendation align in UWE (2) late specialist viability vs scarcity, preserve gun role, no global crit buff; (3) ordinary NPC knife use closed initially, relax only after mode proof.
- Все 8 блоков имеют конкретные выводы; недоступные donor PRO / native runtime / exact crit severity обозначены UNKNOWN, не заменены синтетической уверенностью. Работа аудит/моделирование закончена, release HOLD. Никаких игровых файлов не изменено.

