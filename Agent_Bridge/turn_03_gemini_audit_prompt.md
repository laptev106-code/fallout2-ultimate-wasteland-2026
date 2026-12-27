# ЗАДАНИЕ НА ТЕХНИЧЕСКИЙ И БАЛАНСНЫЙ АУДИТ НОВОЙ МЕХАНИКИ
## Тема: Медицина, отдых, еда, квест Нагора/Дымка и нокаут напарников (`qa_medicine_nagor_revive.dat`)

Проведи жёсткий независимый аудит (в режиме **ТОЛЬКО ЧТЕНИЕ**, без изменения живой сборки `E:\Games\Fallout2_Ultimate\`, `Fallout2_HD`, зеркала и пользовательских сохранений). Если нужны тестовые прогоны, делай их только во временной копии.

### 1. Какие файлы и артефакты изучить

1. **Карта реализации и спецификация:**
   - `E:\FALLOUT Ult pjt\Docs\IMPLEMENTATION_MAP_MEDICINE_NAGOR_REVIVE.md`
   - `E:\FALLOUT Ult pjt\Docs\REST_MEDICINE_NAGOR_V11.md`
   - `E:\FALLOUT Ult pjt\Agent_Bridge\turn_02_gemini.md`

2. **Закрытая тестовая сборка (куда всё упаковано):**
   - Корень: `E:\Games\Fallout2_QA_Recheck_20261215\Fallout2_Gameplay\`
   - Тестовый архив и порядок загрузки: `mods\qa_medicine_nagor_revive.dat`, `mods\mods_order.txt`
   - Конфиги:
     - `ecco_config\misc.ini` (`first_aid_hp=8,16`, `doctor_hp=6,12`, `heal_time_rest=-1`, `heal_time_travel=-1`)
     - `ecco_config\loot.ini` (`reduce_drugs_percent=65`)
     - `mods\survival_rest.ini`
     - `mods\companion_revive.ini`
   - Сейвы для проверки Арройо: `DATA\SAVEGAME\SLOT08` и `SLOT09`

3. **Новые и изменённые исходники (`.ssl`) и сборщик:**
   - `E:\FALLOUT Ult pjt\tools\gl_survival_rest.ssl`
   - `E:\FALLOUT Ult pjt\tools\_pbs_fork\gl_pbs_healing_skills.ssl`
   - `E:\FALLOUT Ult pjt\tools\gl_companion_revive.ssl`
   - `E:\FALLOUT Ult pjt\tools\_rpu_fork\acnagor.ssl`, `acdog.ssl`, `argarden.ssl`
   - `E:\FALLOUT Ult pjt\tools\_rpu_fork\kcardin.ssl`, `kcsajag.ssl`, `kctorr.ssl`
   - `E:\FALLOUT Ult pjt\tools\pack_qa_medicine_revive.py`
   - Для сверки конфликтов хуков: `gl_pbs_healing_drugs.ssl`, `gl_laststand.ssl`, `gl_pbs_apcost.ssl`, заголовки `E:\FALLOUT Ult pjt\tools\headers\sfall.h` (версия движка `sFall 5.1.5.1`).

---

### 2. Что именно нужно перепроверить до мелочей

Не доверяй тому, что скрипты скомпилировались и `engine_full_audit.py` зелёный. Проверь каждый контракт по исходникам, байткоду `.int` и логике `sFall 5.1.5.1`:

1. **Конфликты и порядок хуков (`HOOK_USESKILL`, `HOOK_USEOBJON`, `HOOK_USEOBJ`, `HOOK_COMBATDAMAGE`, `HOOK_FINDTARGET`, `HOOK_COMBATTURN`, `HOOK_RESTTIMER`):**
   - Как взаимодействуют `gl_companion_revive.int` и `gl_pbs_healing_skills.int` на `HOOK_USESKILL` и `HOOK_USEOBJON`? Если у `gl_companion_revive` срабатывает `revive_companion`, не перехватывает ли `gl_pbs_healing_skills` этот же вызов (или не даёт ли лишний отказ «нельзя в бою» / двойной хил / двойной расход стимпака)?
   - Как `gl_survival_rest.int` (`HOOK_USEOBJON` / `HOOK_USEOBJ`) взаимодействует с `gl_pbs_healing_drugs.int`?
   - Проверь `gl_companion_revive.ssl` в `HOOK_COMBATDAMAGE` vs `gl_laststand.ssl`:
     - Безопасен ли хук во время AI-проверки безопасности очереди/гранаты (когда движок вызывает `HOOK_COMBATDAMAGE` для прикидки урона)?
     - При `cur_hp - 1` и `DAM_KNOCKED_OUT` в `ret0`/`ret2` не остаётся ли у цели `1 HP`, но с последующим добиванием ядом/крит-таблицей или отказом анимации?
     - Правильно ли работает `HOOK_FINDTARGET` в `sFall 5.1.5.1` (возврат `0` в слотах 2..4, когда стоящих целей меньше 4; не заставляет ли AI пропускать ход, если рядом только нокаутированный напарник, а игрок в стелсе/далеко)?
     - Проверь `HOOK_COMBATTURN`: при `event == 1` на ходе `dude_obj` не сгорает ли лишний ход в момент самого падения? Что будет с напарником после окончания боя, если игрок сразу уйдёт на другую карту или отдохнёт, не подняв его?

2. **Отдых, ожидание, еда и гостиницы (`gl_survival_rest.ssl` + `kcardin`/`kcsajag`/`kctorr`):**
   - При `heal_time_rest=-1` в `ecco_config/misc.ini` корректно ли вызывается `HOOK_RESTTIMER` и какие значения `arg0..arg3` реально приходят в `sFall 5.1.5.1` (обычное ожидание по часам vs кнопка «До выздоровления»)?
   - Не блокирует ли `check_food_cap` съедание еды в квестовых или скриптовых случаях? Все ли основные PID еды (`71, 81, 103, 284, 295, 378, 627, 628`) учтены (нет ли упущенных блюд из `EcCo` или `RPU`)?
   - Проверь `kcardin.ssl`, `kcsajag.ssl`, `kctorr.ssl` (и другие гостиницы по игре: Дыра, Нью-Рино, НКР, Реддинг, Сан-Франциско, Убежище 15/Городок Убежища) — везде ли платный ночлег теперь лечит до 100%, или остались места со старым `STAT_heal_rate * 4`?

3. **Навыки `First Aid` и `Doctor` (`gl_pbs_healing_skills.ssl`):**
   - Проверь работу суточных лимитов от `EN` (`3/4/5` и `2/3/4`) + потолок общих попыток `удачных + 2`:
     - Корректно ли обновляется размер массива, если у игрока временно или постоянно выросла `EN` (Buffout, имплант, перк)?
     - Не тратится ли лишний слот или заряд аптечки при `Doctor` ниже порога (`< 50` / `< 65`) или при попытке применить `First Aid` без аптечки выше `65%`?
     - Что будет в старых сохранениях, где в `times_skill_used` уже сохранён массив прежнего размера?

4. **Квест Нагора и Дымка (`acnagor.ssl`, `argarden.ssl`, `acdog.ssl`):**
   - Проверь сценарий на `SLOT08` (`GVAR_ARROYO_DOG == 3`, Нагор застрял в деревне) и `SLOT09`: действительно ли исчезает клон, не ломается ли `map_enter_p_proc` / `map_exit_p_proc` при `DOG_FINISHED_GOOD` и `DOG_SAVED`?
   - В `argarden.ssl`: корректно ли спавнится раненый Нагор (`SCRIPT_ACNAGOR`), не убивает ли его случайный геккон раньше подхода игрока, и корректно ли снимается `DAM_KNOCKED_OUT` + завершается квест после `First Aid` / `Doctor`?
   - Что будет, если взять Нагора в спутники по `CH >= 6` / `Speech >= 45` и вернуться в `arvillag` с Дымком — корректно ли он выходит из партии (`party_remove`), не остаётся ли навечно в отряде и не конфликтует ли с `gl_companion_revive`?
   - Проверь `acnagor.msg` (CP1251, сохранены ли все `{LipTag}`) и `survival_rest.msg` (CP1251 и EN) внутри `qa_medicine_nagor_revive.dat`.

5. **Экономика стимпаков и изоляция сборок:**
   - Проверь математику `PROTO_IT_COST` (`300` / `550`) + `ecco_config/barter.ini` (`SELL` vs `BUY`) + `reduce_drugs_percent=65`: не превращает ли цена `300` найденные стимпаки в слишком выгодный товар на продажу в начале игры?
   - Убедись, что `E:\Games\Fallout2_Ultimate\` и `Fallout2_HD` не затронуты.

---

### 3. Формат отчёта
1. Вердикт: **Готово к тесту / Нужны правки перед тестом / Есть критические баги**.
2. Таблица найденных багов и краевых случаев с точными строками кода, причиной по движку `sFall` и конкретным фиксом.
3. Проверка экономики стимпаков и баланса цифр.
4. Минимальный чек-лист ручной приёмки в `fallout2.exe`.
5. Итог аудита также сохрани в `E:\FALLOUT Ult pjt\Agent_Bridge\turn_04_codex_audit.md`.
