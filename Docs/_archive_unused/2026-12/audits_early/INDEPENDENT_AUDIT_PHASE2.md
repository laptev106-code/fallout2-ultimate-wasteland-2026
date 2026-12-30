# INDEPENDENT_AUDIT_PHASE2 — Fallout 2: Ultimate Wasteland Edition (2026)

**Режим:** read-only. Файлы игры, лаунчера, инсталлятора и `.ssl` не изменялись; сборка инсталлятора не запускалась. Все проверочные скрипты лежали в `%TEMP%` (созданы и удалены в этой сессии).
**Дата:** 02.12.2026.
**Профили:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay` (Ultimate), `E:\Games\Fallout2_Ultimate\Fallout2_HD` (Canon/Clean), мастер-репо `E:\FALLOUT Ult pjt`.
**Инструменты:** `tools/engine_full_audit.py` (`build_profile_vfs`, `read_dat2_directory`, `extract_dat2_file`) + собственный VFS-merged слой (base `master.dat`/`critter.dat` + `mods\mods_order.txt` + loose-каталоги): **51 061 путь**; `tools/hookscripts.md`, `tools/headers/sfall/*.h`, sha256-сверка `checksums.json`, сравнение `.int` по md5.

## Сводка

| Уровень | Кол-во | Кратко |
|---|---|---|
| Критические | 3 | 100 % загрузка ядра (оба профиля), мёртвый обработчик Wasteland Voices Extended, dustlight.exe не исполняет ни sfall-скрипты, ни `ddraw.ini` |
| Средние | 9 | `gameSpeed` не читается и затирается 175→145; HD отстал на два `.int`; лаунчер пишет Ultimate-настройки в Canon; 2204 LipTag без `.acm`; расхождения `dialog_female`; `aibkdor` без проверки `create_object_sid`; утечка карт в `dynamic_theft`; `*.dmp` в инсталляторе; устаревший `mods_data.js` |
| Мелкие | 5 | потеря патронов при неудачном `create_object_sid`; мутация прототипа «Молотова» на сессию; мусор в `HD\mods`; 24 записи `heads.lst` без арта; остаточный баг `gl_laststand` после Load Game |

Предыдущий блокер **C-1 (`data\ai.txt`) закрыт**: в слое перевода `rpu_russian_uncensored.dat` каталога `data\` больше нет (остались `art`, `proto`, `scripts`, `text`, 937 файлов). Верхний `data\ai.txt` теперь даёт `ecco_top_compat.dat`: 173 450 Б, 9 007 строк, `hurt_too_much` — 164 записи, из них 131 с `crippled` (в `rpu_y_ecco.dat` ровно те же 131/164 и 142 с `blind`). Вырезания `crippled` нет.

---

## A. Критические

### P2-01. `ProcessorIdle=0` + `CPU_USAGE_FIX=0` в обоих профилях → постоянные 100 % одного ядра
**Где:** `Fallout2_Gameplay\ddraw.ini:526` `ProcessorIdle=0`, `f2_res.ini:225` `CPU_USAGE_FIX=0`; то же в `Fallout2_HD` (`ddraw.ini:526`, `f2_res.ini:225`); записывается лаунчером: `launcher_nextgen/main.py:367` (`"ProcessorIdle": 0 if smooth_scroll else 1`), `:399` и `:967` (`"CPU_USAGE_FIX": 0`), `:936` (`proc_idle_val = 0 if cfg.get("smoothScroll", True) else 1`).
**Доказательство:** комментарий самого sfall: `tools/sfall_ddraw.ini:465` — «Set to 1 to allow the game to go idle during each input loop, **preventing 100% CPU usage**». Комментарий f2_res: `f2_res.ini:223-224` — «Set to 1 to reduce CPU usage and heat generation by allowing the system to go idle. This setting should not be enabled if Sfalls "ProcessorIdle" setting is also enabled».
**Что происходит у игрока:** оба механизма сна выключены одновременно, поэтому цикл ввода крутится вхолостую: одно ядро занято на 100 % в меню, на карте мира и в городе; на ноутбуках — нагрев и троттлинг. Настройка «Плавная камера» (`ui/index.html:441-442`) честно выключает `ProcessorIdle`, но парная `CPU_USAGE_FIX` не включается.
**Минимальный фикс:** в `main.py` в оба словаря (`:399`, `:967`) писать `"CPU_USAGE_FIX": 1 if proc_idle_val == 0 else 0`; строку `:360`/`:936` оставить как есть. Это разрешено документацией f2_res, т.к. `ProcessorIdle` при этом равен 0.

### P2-02. `gl_wv_extended.ssl`: обработчик реплик не выполняется никогда
**Где:** `standalone_mods/wasteland_voices/scripts/gl_wv_extended.ssl:235-246` и `:302-303`.
**Доказательство:** регистрируется только `HOOK_STDPROCEDURE` (id 40), а `HOOK_STDPROCEDURE_END` (id 41) — отдельный хук (`tools/headers/sfall/sfall.h:70-71`). По документации `tools/hookscripts.md:812`: `arg3 - 1 after procedure execution (for HOOK_STDPROCEDURE_END), 0 otherwise`. Код читает 4-й аргумент в `is_end` и на `if (is_end == 0) then ... return;` (`:242`) выходит всегда, дополнительно сбрасывая `wv_ext_saw_dialog := 0`.
**Что происходит у игрока:** не работает вся «Extended» часть мода — реакция горожан после диалога и квестовые реплики: 38 диапазонов, **249 строк** (`mstr_custom` → `custom.msg`, ID 5320–5945; все 249 присутствуют и непусты — проверено). Работает только `map_enter_p_proc` (реплики Мирии при входе в город, ID 5900–5945), т.к. он не зависит от хука.
**Минимальный фикс:** добавить в `start` `register_hook_proc(HOOK_STDPROCEDURE_END, ext_stdprocedure_handler);` (и оставить `HOOK_STDPROCEDURE` для сброса флага при старте диалога), либо переписать условие под один хук: `HOOK_STDPROCEDURE_END` + `if (proc_id != 11) then return;`.

### P2-03. «Dual-Engine»: под `dustlight.exe` не работают ни `.int`-скрипты, ни `ddraw.ini`
**Где:** `Fallout2_HD\Dustlight-README.txt` (разделы «What you need», «Mods», «Known limits»), `Fallout2_HD\Play_Dustlight.bat`, `Fallout2_HD\dustlight.exe` (10 061 312 Б).
**Доказательство:** README: «It runs on Fallout 2 Community Edition (CE), the open-source rebuild of the engine» и «Et Tu's fix … doesn't work: **it needs an sfall feature that Fallout 2 CE doesn't have yet** (the same happens with CE's own exe)». CE — пересборка движка: она не грузит `ddraw.dll` (sfall) и не читает `ddraw.ini`, поэтому `ProcessorIdle`, `SpeedMultiInitial`, `LimitFPS`, `AllowUnsafeScripting` и все наши `gl_*.int` через `HOOK_*` в dustlight инертны. Лаунчер при этом по умолчанию запускает `fallout2.exe` (`main.py`, `launch_profile`: «Default to fallout2.exe…»), т.е. расхождение скрыто от игрока.
**Что происходит у игрока:** запуск через `Play_Dustlight.bat` даёт «чистую» CE-игру без Last Stand, QoL, подсветки, очков, Temple Hints и без EcCo-совместимых правок — при этом профиль называется Canon/Clean и в паспорте прохождения (`main.py::get_mod_passport`) отображается список активных модов, которых в этом движке нет.
**Минимальный фикс:** в `Play_Dustlight.bat`/README добавить предупреждение «sfall-моды не работают», в UI лаунчера возле кнопки HD — сноску о двух движках; в паспорт добавлять строку «Движок: dustlight.exe (CE) — авторские модули неактивны», если запущен не `fallout2.exe`.

---

## B. Средние

### P2-04. `SpeedMultiInitial`: значение из INI не читается, при первом сохранении 175 затирается на 145
**Где:** `launcher_nextgen/main.py:499-541` (`default_cfg` не содержит `gameSpeed`, `runSpeed`, `smoothScroll`; при наличии `launcher_config.json` выполняется `default_cfg.update(saved); return default_cfg` — чтение INI не выполняется), `:688-694` (чтение INI только в ветке «JSON отсутствует»), `:937` (`raw_gspeed = str(cfg.get("gameSpeed", "145"))`), `launcher_nextgen/ui/js/app.js:866` (`selGameSpeed.value = String(this.config.gameSpeed || '145')`), `ui/index.html:451-457` (опции 100/125/145/175/200, «145 — по умолчанию»).
**Доказательство состояния:** `launcher_config.json` (810 Б) не содержит `gameSpeed`/`runSpeed`/`smoothScroll`; при этом `Fallout2_Gameplay\ddraw.ini:105` и `Fallout2_HD\ddraw.ini:105` — `SpeedMultiInitial=175`.
**Что происходит у игрока:** лаунчер показывает «145 %», хотя в игре 175 %. Любое сохранение настроек (включая автоматическое: `_validate_and_heal_ini` → `self.save_config(cfg)` при восстановлении INI, `main.py:97`) молча переписывает `SpeedMultiInitial` в **обоих** профилях на 145 — игрок видит «скорость изменилась сама».
**Минимальный фикс:** добавить `"runSpeed": True, "smoothScroll": True, "gameSpeed": "175"` в `default_cfg` (`:499`) и при загрузке JSON добирать отсутствующие ключи из INI (не изменяя уже сохранённые), а не возвращаться сразу.

### P2-05. HD не получил последние сборки `gl_qol_interface.int` и `gl_highlighting.int`
**Где:** `Fallout2_HD\mods\rpu_russian_uncensored.dat\scripts\` против `Fallout2_Gameplay\mods\rpu_russian_uncensored.dat\scripts\`.
**Доказательство (md5/размер/дата):** `gl_qol_interface.int` HD `f6db747c`/4 176 Б (01.12 02:48) ↔ GP `582c4cec`/4 218 Б; `gl_highlighting.int` HD `40bddebf`/8 046 Б ↔ GP `611fa406`/8 136 Б. Остальные совпадают побайтово: `gl_laststand.int` `a97d82a6`/12 396 (03.12 01:44), `gl_glasses`, `gl_temple_hints`, `gl_pariah_fix`, `gl_k_walking_speed`.
**Что происходит у игрока:** в HD крутятся предыдущие версии QoL-интерфейса и подсветки; правки FIX-97…FIX-102 (в т.ч. мастер-ключ QoL и обработка Space) в HD отсутствуют.
**Минимальный фикс:** залить в HD те же `.int`, что в Gameplay (файлы не зависят от EcCo), и добавить их в `checksums.json`.

### P2-06. Лаунчер пишет Ultimate-настройки в профиль Canon
**Где:** `main.py:949` (`target_dirs.append(self.hd_dir)`), `:967`/`:977`/`:978` (`CPU_USAGE_FIX`, `ProcessorIdle`, `SpeedMultiInitial`), `:1062` (`run_speed` в `mods\fo2tweaks.ini`).
**Доказательство:** `Fallout2_HD\ddraw.ini:526` `ProcessorIdle=0`, `:105` `SpeedMultiInitial=175`; `Fallout2_HD\mods\fo2tweaks.ini` получает `run_speed` при каждом сохранении.
**Что происходит у игрока:** «каноничный» профиль ускоряется на 45–75 % и теряет сон CPU так же, как Ultimate; при этом `AllowUnsafeScripting` для Canon корректно не выставляется (`:373`), т.е. изоляция сделана наполовину.
**Минимальный фикс:** для `is_canon_dir` не писать `SpeedMultiInitial`/`run_speed` (или писать `100`/`0`), оставив пользователю возможность переопределить вручную.

### P2-07. 2 204 реплики с LipTag ссылаются на отсутствующие `.acm`/`.lip`
**Где:** `text\russian\dialog\*.msg` (VFS), второй блок `{id}{LipTag}{текст}`.
**Доказательство (VFS 51 061 путь):** 1 039 файлов, 3 271 тег, 2 204 без `.acm` (и ровно те же 2 204 без `.lip`). По слоям: `rpu_russian_uncensored.dat` — **1 593**, `talking_heads_that_rpu_map_update_patch.dat` — 604, `rpu_russian.dat` — 7. Примеры: `vcdrtroy.msg` (`TROY1…TROY16`), `dcmom.msg`, `ncrenesc.msg` (116 тегов), `vcstark.msg` (111). В индексе `sound\speech\` 1 226 стемов (1 177 `.acm`, 1 075 `.lip`).
**Что происходит у игрока:** движок пытается проиграть несуществующий файл — реплика выводится молча; для «говорящих голов» без `.lip` не будет липсинка. Краша не зафиксировано (живой прогон не делался).
**Минимальный фикс:** очистить второй блок у строк без файла (массовая правка `.msg` в слое перевода) либо доложить аудио; проверять скриптом из этого аудита перед каждой сборкой.

### P2-08. `dialog_female` расходится с `dialog` по набору сообщений (14 файлов)
**Где:** `text\russian\dialog_female\*.msg` (374 файла) против `text\russian\dialog\*.msg` (1 039).
**Доказательство:** у 666 файлов женского варианта нет вовсе — это норма (sfall подменяет только существующие). Реальная проблема в 14 файлах с разными наборами ID; худший — `dcvic.msg`: **27 ID есть только в мужской версии** (2405, 5100, 5101, 5102, …), обратных нет. Далее: `acnagor.msg` +5 только в женской, `dcjoey.msg` +3, `dcmetzge.msg` +3, `acvillgr.msg` +2, `ahelder/kcslim` +1, `hczaius/mcvegeir/ncalgern/qcmartin` −1. Все 374 женских файла переведены (файлов без кириллицы — 0).
**Что происходит у игрока:** при игре за героиню sfall подставляет файл целиком; для 27 реплик Вика текст не будет найден.
**Минимальный фикс:** синхронизировать наборы ID (дописать недостающие строки в `dialog_female`, взяв текст из мужского файла с сохранением своего LipTag).

### P2-09. `aibkdor.ssl`: объект двери уничтожается без проверки результата создания
**Где:** `tools/aibkdor.ssl:27-28`, `:43-44`, `:66-67`, `:96-97`.
**Доказательство:** во всех четырёх ветках `Door := create_object_sid(33555365, …); destroy_object(self_obj);` — `Door` нигде не проверяется на 0.
**Что происходит у игрока:** если создание объекта не удалось (лимит объектов на карте, битый SID), заскриптованная дверь Храма исчезает, а проход остаётся заблокированным — софтлок квеста без возможности повторить.
**Минимальный фикс:** `Door := create_object_sid(...); if (Door != 0) then destroy_object(self_obj); else display_msg("…");`.

### P2-10. Утечка карт в `gl_dynamic_theft.ssl`
**Где:** `standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl:84, 91, 98` (`theft_phase_map`, `theft_time_map`, `theft_tile_map`), `:103/:110/:112` (`witness_map`).
**Доказательство:** пять `create_array_map`, один `free_array` (только `witness_map`); `theft_*_map` не освобождаются ни в одной ветке (`:132` обнуляет только `witness_map`).
**Что происходит у игрока:** при каждой переоценке свидетелей карта аллоцируется заново без освобождения предыдущей — рост памяти за длинную сессию (в сейв не попадает).
**Минимальный фикс:** перед каждым `create_array_map` освобождать старую (`if (theft_phase_map != 0) then free_array(theft_phase_map);`), либо создавать карты один раз в `start` и чистить `clear_array_map`.

### P2-11. Инсталлятор утащит crash-дампы (3,9 МБ)
**Где:** `installer/setup_script.iss:73` — `Excludes` содержит только `crash.dmp`.
**Доказательство:** в профиле лежат `Fallout2_Gameplay\crash_12022026_043636.dmp` (3 941 473 Б) и `sfall-log_crash_12022026_043636.dmp` (23 878 Б); под маску `crash.dmp` они не попадают.
**Что происходит у игрока:** в установке оказывается дамп чужого падения и «sfall-log» с расширением `.dmp`; при следующем запуске такие файлы только путают диагностику.
**Минимальный фикс:** заменить `crash.dmp` на `*.dmp` в обеих строках `Excludes` (`:73`, `:76`) — заодно закроет `sfall-log_crash_*.dmp`.

### P2-12. `mods_data.js` устарел: 39 карточек против «Exactly 36», активный модуль описан как установленный
**Где:** `launcher_nextgen/ui/js/mods_data.js:2` («Exactly 36 verified modules»), `:357` (`resurrection_ui` — «ТЁМНЫЙ МЕТАЛЛИЧЕСКИЙ ИНТЕРФЕЙС (RESURRECTION)», «54 панели…»).
**Доказательство:** в массиве 39 объектов `id:`; `resurrection_interface.dat` присутствует в `mods\` (731 512 Б), но в `mods\mods_order.txt:14` строка закомментирована (`; resurrection_interface.dat`) — мод не загружается. Файл в мастер-репо и в `E:\Games\Fallout2_Ultimate\launcher_nextgen` идентичны (`2ddd0b40…`), т.е. правка нужна в обоих.
**Что происходит у игрока:** лаунчер рекламирует интерфейс Resurrection, которого в игре нет; счётчик модулей не совпадает с реальностью.
**Минимальный фикс:** убрать карточку `resurrection_ui` (или пометить «отключён») и поправить комментарий на фактическое число.

---

## C. Мелкие

### P2-13. `gl_pbs_steal.add_ammo_rounds`: патроны списываются даже при неудачном `create_object_sid`
**Где:** `tools/gl_pbs_steal.ssl:128-141`.
**Доказательство:** `obj := create_object_sid(...); if (obj) then begin … end` — но `rounds -= chunk;` стоит вне `if`, цикл `while (rounds > 0)` уменьшает счётчик независимо от успеха.
**Эффект:** при отказе создания объекта игрок теряет патроны без выдачи.
**Фикс:** `if (obj) then begin … rounds -= chunk; end else break;`

### P2-14. `gl_molotov.ssl` меняет прототип «Молотова» на всю сессию
**Где:** `tools/gl_molotov.ssl:44-47` — `set_proto_data(PID_MOLOTOV_COCKTAIL, PROTO_WP_DMG_TYPE, DMG_explosion/DMG_fire)` внутри `HOOK_AFTERHITROLL`.
**Доказательство:** `set_proto_data` пишет в таблицу прототипов, а не в конкретный объект; после броска в декорацию тип урона остаётся `explosion` до следующего броска в криттера (и наоборот).
**Эффект:** урон и описание предмета зависят от предыдущего броска; в сейв не сохраняется.
**Фикс:** выставлять тип урона через `set_attack_*`-параметры атаки, не трогая `proto_data` (или возвращать исходное значение сразу после `set_attack_*`).
*Примечание:* скрипт поставляется внутрь `ecco_top_compat.dat` (`scripts\gl_molotov.int`), т.е. активен.

### P2-15. Мусор в `Fallout2_HD\mods`
**Где:** `Fallout2_HD\mods\wasteland_voices.ini.bak` (2 545 Б), `dynamic_theft.dat` (12 394 Б) при выключенной строке в `mods_order.txt`, `gl_laststand.ini` с `Enabled=0` при загруженном `gl_laststand.int`.
**Доказательство:** `mods_order.txt` содержит `; [Canon/Clean disabled] wasteland_voices.dat` и `; [Canon/Clean disabled] dynamic_theft.dat`; `wasteland_voices.dat` из HD уже удалён, а `.ini.bak` остался.
**Эффект:** игрок и диагностика видят «моды Canon», которых нет; лишние файлы попадут в установку (маска `*.ini.bak` инсталлятором не исключается — исключается `*.bak`, и это спасает).
**Фикс:** удалить `wasteland_voices.ini.bak`, `dynamic_theft.dat` (и его `.ini`) из HD.

### P2-16. `heads.lst`: 24 кода без арта (плюс 27 служебных слотов)
**Где:** `art\heads\heads.lst` (248 записей) из `rpu_russian_uncensored.dat`; арт — 2 553 файла в `art\heads\` (base + моды).
**Доказательство:** без совпадающего файла 51 запись, из них 27 — служебные слоты `head1…9`, `face1…9`, `objh1…9` (в файле есть комментарий `;end of free head slots`). Остальные 24: `sullj, sulla, sulma, sulca, sulro, sulpa, sulap, myrca, myrro, myrpa, myrap, casun, ceri, rhea, hangm, cindy, rodny, guzz, slvf1-3, slvm1-3`.
**Эффект:** не подтверждён — вероятно, неиспользуемые варианты голов; в игре не проверялось.
**Фикс:** либо удалить эти строки из `heads.lst`, либо подтвердить, что движок их не запрашивает.

### P2-17. `gl_laststand`: сбежавшие враги остаются невидимыми после Load Game (не закрыто)
**Где:** `tools/gl_laststand.ssl:295` — `if (event_type == -2 and is_load == 0 and (get_game_mode bwand LOADGAME) == 0)`.
**Доказательство:** при `is_load != 0` массив освобождается без `set_obj_visibility(who, 0)`, а невидимость не сохраняется в сейв.
**Эффект:** после F9 невидимый противник продолжает бой; вылечить можно только новой загрузкой без боя.
**Фикс:** восстанавливать видимость и в ветке загрузки (`is_load != 0`), т.к. объекты уже в памяти.

---

## Проверено — чисто

1. **`checksums.json` / Integrity Doctor:** 33 записи, 0 отсутствующих, 0 несовпадений sha256 и размеров на текущем состоянии диска (`Fallout2_Gameplay`, `Fallout2_HD`, `ecco_config\*.ini`, три `.int` слоя перевода, `mods_order.txt`). Лаунчер ищет манифест в `root_dir`, затем в `_MEIPASS`, затем рядом с `main.py` (`verify_integrity`) — порядок корректен.
2. **Инсталлятор — источники синхронны:** `E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe`, `launcher_nextgen\main.py`, `ui\js\app.js`, `ui\js\mods_data.js`, `checksums.json` побайтово совпадают с мастер-репо (`2d14c0a6…`, `60e6cbe5…`, `37896ba3…`, `2ddd0b40…`); exe собран 03.12 01:46, т.е. после FIX-102. Все `Source:`-пути существуют.
3. **`data\ai.txt` (C-1):** верхний слой `ecco_top_compat.dat` 173 450 Б; `hurt_too_much` 164 записи, 131 с `crippled`, 142 с `blind`, 20 пустых — идентично `rpu_y_ecco.dat`. Блока «без `crippled`» больше нет.
4. **Прототипы `.pro`:** в `ecco_top_compat.dat` 3 прототипа, в `foxx_rebuild_tribute.dat` 9 — у всех размер, PID, message ID и первые 0x40 байт совпадают с одноимёнными из `master.dat`; нулевых полей относительно ванили — 0. Отдельно проверено: 14 item-прототипов имеют внутренний PID ≠ номеру файла (напр. `00000007.pro` → PID 13) — **это ванильная особенность** (то же в `master.dat`), не дефект.
5. **Квестовые `.ssl` (kcbob, kcdunton, kctorr, kcyellow, mccornel, mcfarrel, nctray, qcmartin, vccasidy, vcdrtroy, dcsmitty, dcjoey, eckaga1-5):** ни одного `set_sfall_return(-1)` (отмены обработчиков), ни одного `create_array` (утечек массивов нет), `while`-циклов нет; `party_member_obj` используется с проверкой (`vccasidy.ssl:233`); `destroy_object` — 9 вызовов в проверенных файлах (по 1 в `kcbob/kcyellow/mcfarrel`, 6 в `vcdrtroy`), все по объектам, полученным из инвентаря/карты.
6. **`gl_laststand.ssl` — освобождение массивов:** после каждого `free_array` следует `:= 0` (`:102`, `:301-317`), повторного освобождения нет; `start` больше не обнуляет `escaped_list`, а поднимает его из сейва (`load_array(SAVED_ESCAPED_LIST)`).
7. **`gl_pariah_fix.ssl`:** `HOOK_ONDEATH`, проверка `dead_critter != 0`, `obj_pid`, снятие `PERK_jinxed_perk` — корректно; `PID_PARIAH_DOG=16777600` (0x01000180) валиден.
8. **`gl_temple_hints.ssl`:** чтение `ddraw.ini|Misc|TempleTutorial` с фолбэком «включено» при отсутствии ключа, все сообщения — в `display_msg`, «дорогих» вызовов в `map_update_p_proc` нет.
9. **Тексты:** все 1 039 RU-диалогов и 374 `dialog_female` декодируются CP1251 без ошибок; файлов без кириллицы в `dialog_female` — 0; ID сообщений в `wv_dialog.msg`/`custom.msg` не дублируются (733 записи, max ID 5984).
10. **Лаунчер — изоляция Canon:** для `Fallout2_HD` `AllowUnsafeScripting` записывается как `0` (а не `2`, `main.py:373` и `:975`), в HD `ddraw.ini:1733` стоит `0`; EcCo-INI (`DerivedStats`/`SkillsFile`/…) для Canon комментируются (`_sync_ecco_ddraw_inis(enable=False)`).

## План минимальных фиксов (по приоритету)

1. `main.py:399, 967` — `CPU_USAGE_FIX = 1` при `ProcessorIdle=0` → снять 100 % CPU в обоих профилях (**P2-01**).
2. `gl_wv_extended.ssl:302` — добавить `HOOK_STDPROCEDURE_END` → вернуть 249 реплик (**P2-02**).
3. UI/README — пометить, что `dustlight.exe` не исполняет sfall-моды и `ddraw.ini` (**P2-03**).
4. `main.py:499-541` — дочитать `gameSpeed`/`runSpeed`/`smoothScroll` из INI и не затирать 175 (**P2-04**), затем `:967-978` — не писать Ultimate-скорость в Canon (**P2-06**).
5. Скопировать свежие `gl_qol_interface.int`, `gl_highlighting.int` в HD (**P2-05**) и внести их в `checksums.json`.
6. `setup_script.iss:73,76` — `*.dmp` вместо `crash.dmp` (**P2-11**).
7. `aibkdor.ssl` — проверка `Door != 0` (**P2-09**); `gl_dynamic_theft.ssl` — освобождение карт (**P2-10**).
8. Синхронизировать 14 файлов `dialog_female` (**P2-08**) и вычистить LipTag без `.acm` (**P2-07**) — пакетной правкой `.msg` с проверкой тем же скриптом.
9. `mods_data.js` — 39 против 36 и карточка Resurrection (**P2-12**); `gl_pbs_steal.ssl:128-141` (**P2-13**); `gl_molotov.ssl:44-47` (**P2-14**); мусор в `HD\mods` (**P2-15**).

## Что не проверялось

- Живой запуск игры и любого движка: 100 % CPU, отсутствие звука у 2 204 реплик, поведение `aibkdor` при отказе `create_object_sid`, видимость беглецов после F9, эффект `set_proto_data` у «Молотова» — только статика.
- Содержимое расходящихся `.int` в HD (нет дизассемблера sfall-скриптов): вывод об отставании HD сделан по md5/размеру/дате, а не по декомпиляции.
- Построчный аудит 6 тыс. строк квестовых `.ssl` (проверялись целевые паттерны: отмена обработчиков, массивы, циклы, `destroy_object`, `party_member_obj`).
- `nvapi64.dll`-профиль NVIDIA (запись в реестр драйвера) и фактический FPS-лимит.
