# UWE 1.1.5 RC2: адаптация боевого ИИ и исследование Mutants Rising
31.12.2026 • Независимый статический аудит Dot • **PROPOSAL / LIVE_PENDING / RELEASE_HOLD**

## 0. Основание, доказательность и границы

[ФАКТ] Выполнено по локальному ТЗ Agent_Bridge/PROMPT_AI_OVERHAUL_UWE_AND_MR_20261231_RU.md, 25 572 Б, SHA256 0933da347a0dca237a5a1dfdcdc7ec6ffcb52f72bb1f823eb675c021fd2adcb9d. В оглавлении ТЗ написано «10», но фактически пронумерованы 1–9, включая вопросы владельцу; ниже закрываются именно эти 9 блоков. Ревизия исходников f3b89eab353144392268dc071270aed4fcc295da (ветка main, рабочий ПК, выше 3f6eae8). Профиль C:\AG Projekt\Fallout2_Ultimate\Fallout2_Gameplay. Version.json в родительской папке: game_version/launcher_version 1.1.5, updated_at 2026-12-31 05:09:58. Локальный ClassicCombat=0, combat_difficulty=2, game_difficulty=2, язык russian. HD на этом ПК не является проверенным живым профилем. MR: C:\AG Projekt\Fallout_Mutants_Rising\MutantsRising. Не переносить сюда выводы о домашней сборке без повторной сверки.
[ФАКТ] Шесть агентов GPT-6.2 Astra High, отдельные задания: 1 engine/native/VFS, 2 системы, 3 напарники, 4 враги, 5 MR, 7 телеметрия. Архитектор объединяет 6/8/9, проверяет численные контрпримеры, конфликты и доказательность. Предварительный GitHub-разбор проведён при разрыве связи, затем повторная сверка локальных байтов и логов. Никаких запусков игры, лаунчера, установщика, редактирования игровых файлов или релиза. 6.2 Astra High выбран как доступный проверенный вариант. 
[ФАКТ] Источники: Fallout.md §0 (47500082…), NEXT_PATCH.md (51e08a9a…), Docs/UWE_AI_ENEMIES_AND_COMPANIONS_MASTER_AUDIT_RU.md (a192bd6a…), Docs/UWE_115_GAMEPLAY_AND_LOCAL_STATS_51_IMPLEMENTATION_RU.md (c51beaa0…) §§A4, B1–B6; Docs/ANTIGRAVITY_115_WAVE3_FINAL_FOUR_RU.md (5b551d9f…), Docs/AUDIT_3DAYS_FIX_MAP_RU.md (d06233e5…) §6–7; Docs/MR_TECH_STUDY_PART1_CORE_RU.md (60cba5ea…) и Agent_Bridge/MR_Deep_Tech_Study/{scripts_index.csv,hooks_and_mem.csv,summary_stats.json}; Agent_Bridge/THROWING_BALANCE_SOLUTION_DOT_RU.md (e3b14ba8…). Исторический MR индекс 1.0.1 не выдаётся за 1.0.2.
[ФАКТ] Принята политика DEC-023 и Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md: владелец играет в целостную сборку; агент сам проверяет данные; не меняем Hard ради баланса; отдельно STATIC_PASS, MODEL_PASS и LIVE_VERIFIED. Здесь только статический аудит и моделирование, не in-game pass.

### 0.1. Фактический профиль и артефакты

| Артефакт | SHA-256 / значения |
|---|---|
| ddraw.dll 5.1.5.1 | 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22 |
| mods/combat_ballistics.dat | 628c346196cfe2425dc4e90bf257de5a164bea38364c4ede08aecd6d4a40c6a0 |
| mods/ecco_top_compat.dat | 96de1d7eb8252f270f42d1031adb86c1a5c84039a6e221f19e68e1da57ebda56 |
| mods/qa_medicine_nagor_revive.dat | 2b9befe9100df2a88c2ca0996eeadf9f628ea2e60d243a18ed3750700cc49060 |
| mods/status_hud_bleeding.dat | 8b5439598b0c74bdc071c688d533855690db7b7e9669dd766a6dc38ac3e6bc79 |
| mods/turn07_gameplay_fixes.dat | 1e5f88f966597473daad9ed7f9c3f9531d93098aa3a6b7b64a8194c2067b73a6 |
| patch099.dat | 03879e13f12133aaf72ea90bb6d469fa58323beb44a033e93868065cd235fdd9 |
| mods/mods_order.txt | e4ad712974ad74f3c102d5181fb2b0c85b9f4a550ca1b8d35906a1caa99b2d55 |
| ddraw.ini | e398511848cf00246dea070b66a9c1c8ae0caa7e2cfb419e5966b3fd25757f34 |
| fallout2.cfg | 2c91cc204d9c86da9ac1159b8a2851ae3998ec606ff92931d06150d53657de79 |

[ФАКТ] VFS собрана чтением DAT2, каталога и списка. 65 938 записей, 53 498 победителей, 50 слоёв включая 44 mod entries; без save-state. Winner ≠ исходник с похожим именем. Порядок: master/critter/hires/sfall/numbered patch → фактически активные строки mods/mods_order.txt → loose data. patch098 отсутствует в игре; репозиторная диагностическая копия существует и не активна. 
[ФАКТ] Активны RangeAI Escort=1/Advance=1/SmoothBuckshot=1; ThrowingV1 Enabled=1/AiGuards=1/MinDamagePct=25; AimedV32=1; Cover Enabled=1, CoverAiPreview=0, CoverCompanionStep=0; NightFairness=1; LineOfFire=1 с MoveNative=0/MoveShadow=1; Initiative=1, ApPenalty=2, MinEnemyAP=2; party_equip Enabled=1/LockWeaponInCombat=1. См. активные INI строки соответственно combat_ballistics 22–46, 48–75, 77–85, 117–135, 187–212; party_equip 7–12. 
[ФАКТ] ddraw.ini: DamageFormula=0 (:783), NPCsTryToSpendExtraAP=0 (:964), CheckWeaponAmmoCost=1 (:1310), ReloadReserve=-1 (:1338), AIBestWeaponFix=1 (:1544), AIDrugUsePerfFix=1 (:1556), PartyMemberSkillFix=0 (:1570), AllowUnsafeScripting=2 (:1745), LimitFPS=0 (:222), ProcessorIdle=1 (:528); лимит 120 FPS в ТЗ не означает реальный LimitFPS=120. Не изменять эти настройки. В ddraw.ini нет явной секции CombatAI. Доказанное поведение default native из ранее исследованного бинарника переносится только при совпадающем SHA, не является измерением текущего процесса.

### 0.2. Что закрыто и НЕ подаётся как новое
[ФАКТ] Wave2/3/FIX-216–219: фаза 2 того же актёра не очищает cb_turn/cb_ai_open и observer; оба стрелковых режима и смешанная 4+5 AP защищены; 3-лучевая проверка и post-step safety внедрены; последний обычный нож/копьё имеют существующие guards; downed companion исключается специальным фильтром; Day1 throwing reroll guard присутствует; corrected C7/A/R/F, ключи событий, O return evidence в report.py; patch098 изолирован. Проверять только новые края (THROW в шаговой проверке, neutral threat, тестовый геометрический оракул, отсутствие вражеского наблюдения, ошибки выбора действия). Текущий код не равен автоматически живому результату.
[ФАКТ] Документированный закрытый побайтовый дефект отличать от новых ограничений. FIX-217 не считается исправлением отсутствующего COMBATAI #3 без конкретного подтверждения.

## 1. Карта владения хуками и фазами
[ФАКТ] Фактические INT в combat_ballistics.dat совпадают с standalone .int: gl_combat_ballistics @1181, 143542 Б, af1d74e0a3a2df93…; gl_pbs_ai @36091, 19116 Б, 91c672e3de1c9d53…; gl_pbs_critical_table @41039, 16660 Б, a712e20f00edf…; gl_uwe_range @45106, 26990 Б, 21585ff1e62e1415…. Другие победители: qa_ecCo_apcost_fix.dat::gl_pbs_apcost @0 13958 Б 65ae4e662a97…; qa_balance_phase3.dat::gl_pbs_damage_mod @17189 16410 Б c041d5a91408…; qa_medicine_nagor_revive.dat::gl_companion_revive @6776 43110 Б 81f2edb2e989… и gl_pbs_healing_skills @20645 34016 Б 4f4ad62c1ad0…; party_equip.dat::gl_party_equip @0 17504 Б 5b4d180a71b9…; status_hud_bleeding.dat::gl_status_bleeding @0 30958 Б 1f9e0a5cc118…; patch099::gl_zzuwestat @0 33296 Б 8a4db0e0bb1c….
[ФАКТ] gl_pbs_ai.int Git blob 1394b381…: 27 процедур, weapon_rank 0x2650 (3 арг.), bestweapon_handler 0x31CE, combatturn_handler 0x351E, findtarget_handler 0x3794, canuseweapon_handler 0x44F8, start 0x48CA. Это таблица процедур на байтах, не трасса исполнения.

[ФАКТ] Ядро потока: COMBATTURN ev1 → локальный combat_p_proc → ev2 (переход в native, сохранение контекста) → TeamX SmartBehavior/HidingTactics → выбор вариантов и хуки → фактическая атака/перезарядка/движение/лечение → ev0/завершение; ev−1/−2 границы боя, детали уточнены ниже. Напарник проходит тот же движковый путь, но с party AI profile, распоряжением и lock. Ролевой re-rank для enemy не действует на TEAM_PLAYER (gl_pbs_ai:200–209). Сценарий, отменяющий native, не обязан пройти обычный выбор.
[ФАКТ] gl_uwe_range.ssl:424–457 связывает 1→2, проверяет override/load, разделяет party bind_escort и enemy seek_band; :27–34 ограничивает новым движением human biped. :254–283 escort только ranged-pref и определённые приказы, ограничение 5/7 или исходный зазор, stride 3, снимается при угрозе ≤2 и низком HP; :324–398 enemy seek обеспечивает один гекс при уже доступной видимой цели, HP выше половины, исключает stay/snipe/stay_close и downed из данной подпрограммы (не запрещает саму атаку).
[ФАКТ] gl_pbs_ai:220–276 expected damage/AP + эвристика, без полного вероятностного результата и без полного cone-safety внутри самого ранжировщика; :309–331 разные категории оставлены engine; :377–477 re-rank четырёх движковых кандидатов; на rifle d>=6 score10 (:446–455). gl_pbs_ai:342–353 и gl_combat_ballistics:2797–2799 сохраняют контекст при ev2. 
[ФАКТ] gl_combat_ballistics:2096–2110 cb_ai_open сбрасывается даже на гипотетическом TOHIT; :2231–2247 remember quote и отдельный resolving branch. V3.2 вызывается только attacker==dude_obj: NPC не должен оцениваться по таблицам игрока. No-range probe поправляет лишь освещение, не выполняет full geometry. 
[ГИПОТЕЗА] Не добавлять очередь новых конкурирующих hooks. Один собственник решения, observation и filter не равны owner. Контракт: native предоставляет кандидаты; общий UWE evaluator возвращает чистый прогноз; существующие scripts делегируют/арбитрируют только в фазе, где имеют право. При недостающих данных no-op/delegate, не принудительный attack_complex.

### 1.1. Матрица ответственности
| Решение | Текущие участники/граница | Предлагаемый один владелец |
|---|---|---|
| Цель | #7 native + gl_pbs_ai 4 candidates + gl_companion_revive downed filter + локальный F191; сюжетный combat_p_proc может override | native candidate producer; veto downed/quest/party order; UWE единственный bounded re-rank |
| Оружие | #47 native/role scoring/party_equip lock; #48 canuse guards | party lock hard; fail-closed eligibility; единственный role score; native fallback |
| Mode1/2 | native secondary logic; slot guards и AP helper проверяют сохранение опциона | native final selection, bounded legal-mode quote; никакого дублирования атаки |
| LoF step / оптимум | gl_combat_ballistics try_companion_sidestep; gl_uwe_range escort/advance; native HidingTactics; MoveNative=0 не выключает отдельный sidestep | общий step budget/reservation, максимум одно добровольное UWE перемещение за ход |
| Прицел/shots | native called preferences, EcCo called_tweaks, UWE #0 и #5, NPC preview/final, #1 throwing critical reroll | существующий math writer; scorer only |
| Reload/AP | native scheduler + gl_pbs_apcost #2, AMMOCOST и carry; cb_ap_step pure AP | единая стоимость + movement veto; native исполняет и списывает |
| Лечение | native chem policy, companion revive/healing skills, party-orders из вне боя | существующий владелец состояния/лечения; не дублировать use_obj или расход |
| Побег/сдача | native flee, LastStand в ограниченной сцене, сюжетные overrides | сюжет/мораль прежде score; native terminal action |
| Наблюдение | patch099 gl_zzuwestat, report.py, разные фазы | passive telemetry only, без вмешательства |
[ФАКТ] ClassicCombat=1 не означает отключение всего EcCo. Существующий launcher_nextgen/main.py:493–549 и :599–636 проверяет согласованность INI/порядка; в Classic gl_pbs_ai может побеждать из qa_balance_phase3.dat, gl_uwe_range не регистрирует хуки при Classic (:447–457). Не переносить UWE-правки в общий winner без явного gate. Замена одного INI недостаточна при PRO/DAT drift. [НУЖЕН ЖИВОЙ БОЙ] Release smoke для обоих профилей; в данном read-only аудите только статический контракт, не переключать режим для пользователя.

[ФАКТ] Независимый поиск literal push(INT C001) hook, proc ID, op8262 ordinary / op827D spec, на 110 активных gl_*.int winners (45 DAT2, 4 folder-mods и loose DATA): 245 мест регистрации. Не исчерпывает динамические регистрации и не является runtime trace. Адреса:
| Скрипт | Хук@смещение, O обычный/S специальный |
|---|---|
| pbs_ai | #47@4A30 O; #27@4A66 O; #7@4A74 O; #48@4A92 O |
| combat_ballistics | #11@4932 O; #2@4940 S; #55@49D6 O; #7@49F4 S; #56@4A42 O; #5@4AF6 S; #0@4BEC S; #27@4C9A O |
| range | #12@483C S (unregister @4386 O); #48@691E S; #27@6954 S |
| party equip | #47@C8A S; #48@C98 S |
| revive | #55@1FC2 O; #40@2008 O; #5@2016 S; #7@2024 O; #27@2032 O |
| laststand | #27@D38 O |
| bleeding | #5@12DA S; #27@12E8 O |
| pbs_apcost | #2@3634 O; #27@3642 O |
| critical table | #55@40C6 O; #56@40D4 O; #5@38E0/#40FA O |
| stats | #27@7CD8 S; #47@7CE6 S; #7@7CF4 S; #55@7D02 S; #0@7D10 S; #1@7D1E S; #56@7D2C S; #5@7D3A S |
| other | #48 turn07 npcarmor@1F16 S; #0 pbs_hitchance_mod@FC6 O, spray_settings@DD6 O, grenades_tohit@99C O, rpg26@980 O; #17 AMMOCOST ammocost_mod@304 O and pbs_weapons@646 O; #27 ap_rollover@6E4 O and pbs_bonus_move@E00 O (#40@DBA); #1 pbs_sneak_attack@64C O, pbs_weapons@638 O, molotov@106 O, weapon_glow@56E O |
[ФАКТ] На идентичном DLL из старого дизассемблирования ordinary before special, ordinary reverse registration, special registration order; не утверждает какого именно хука финальный результат при динамических callbacks. FO2Tweaks duplicate damage_mod=0/molotov_fire=0/max_knockback=-1; improved_grenades=1, CheckWeaponAmmoCost=1. 
[ФАКТ] Classic projection из цепочки VFS при исключении combat_ballistics.dat: gl_pbs_ai donor qa_balance_phase3 SHA82ac3d922b4341a1be3c63d07fbfaf90e0c88fc8db8dba5488e7979c39390258 #0@2EB6, #27@2EC4, #47@2F3E, no #7/#48 literal registration; gl_pbs_critical_table reverts EcCo sha2d1284… only #5@D3E; main ballistics и range absent. Общие party_lock/LastStand/revive остаются. Bare Classic=1 + DAT retained unsupported: ballistics still registers several hooks; smooth buckshot :2919 & initiative :2844 guards не общая изоляция; crit table :424–443 AimedLimbCritTableEnabled без прямого Classic. Gate должен согласовывать DAT + INI и ожидаемые winners.

### 1.2. Номера и контракт TeamX (не предположение о порядке всех внутренних вызовов)
[ФАКТ] tools/headers/sfall.h:38–86: #0 TOHIT; #1 AFTERHITROLL; #2 CALCAPCOST; #5 COMBATDAMAGE; #7 FINDTARGET; #11 MOVECOST; #12 HEXMOVEBLOCKING; #27 COMBATTURN; #40 STDPROCEDURE; #47 BESTWEAPON; #48 CANUSEWEAPON. Старый анализ идентичного DLL: 0x10115863/0x1011589F(ev1)→0x1004901F(combat_p_proc если есть)→0x101159AD/0x101159C5(ev2)→0x10049156–77(native SmartBehavior/fallback). Не перенесены эти адреса на upstream CE. 
[ФАКТ] gl_pbs_apcost.ssl:521–534 ev1 начало (ret1 skip), ev0 обычный конец (ret−1 stop combat), ev−1 завершение прерванного боя, ev−2 нормальный конец/cleanup, arg2 loaded; range :424–434 и observer :440–458 используют TeamX ev2/arg3 override. При ev1 LastStand и revive downed veto, AP и R1/sidestep; ev2 range seek/escort + сохранение observer. #7/#47/#48/#2/#0 запрашиваются в разных ветках/повторно. TeamX 91419caf… doc: #55 COMBATATTACK phase,actor,target,weapon,body,mode (phase0 body/mode, phase1 observation); #56 ATTACKHITROLL actor,target,weapon,roll,perk,mode,body → roll. Не общий command veto. #0/#1/#56 результат и #5 damage, #55 phase1. Порядок VFS выбирает победителей одинакового resource path, не доказывает порядок callback разных скриптов.
[ФАКТ] #48 также npcarmor (активный INT canuseweapon_handler@648); #7 f191_find (combat_ballistics:2666–2686) только Сулик PID16777313 packet74 closest, пустые slots, живой видимый последний враг героя. #2 mt_price и Fo2Tweaks ammobox, apcost; #5 EcCo damage_mod/critical/weapons, ballistics, bleeding+revive, stats-only; #55 ballistics/cb_attack_phase, critical/55, revive/55, stats; #56 critical/56, cb c189_roll, stats; #1 weapon_glow+stats, не tactical planner. #40 gl_companion_revive:869+ downed procedures, EcCo bonus_move. called_tweaks в combat_ballistics :248,470,1342. Нельзя автоматически перехватывать сюжетное действие, уже accepted action или предыдущий hard denial. 
[ФАКТ] gl_laststand.int в folder-mod rpu_russian_uncensored.dat sha92f7830003eb9d720e48595cfaf1f118c1ee5b7e5977edf402e1f69e7c5e770d (= tools/gl_laststand.int). INI Enabled=1, KitingDistance=12, LastStandBaseChance=8, FearlessBrutes=1, EnableSurrender=1, SurrenderBaseChance=25, EnableMapEscape=1, EscapeDistance=14, EdgeDistance=16. SSL :124–140 register #27 без Classic guard; :267–281 surrender, drops both weapons and AI_COWARD; :322–340 random map escape sets packet/flee/visibility; :350–378 combat end cleanup arrays (не добавлять второй owner или незапланированное reset packet); :381–424 ev1 excludes party, resets flee for fearless, native skipped by ret1 after escape. Общая механика и Classic ветки, не pure vanilla. Новые tactical overrides обязаны уважать terminal surrender/escape без вмешательства в квест.
[ФАКТ] gl_party_equip.ssl:271–301 lock предпочтение среди двух пригодных кандидатов, не принудительное экипирование отсутствующего; :303–326 unarmed lock -1 denial. gl_companion_revive.ssl:759–811 remove owned downed from enemy candidates, optionally select standing party/player до 8; :819–824 downed turn suppression phases1/2. Нельзя менять это на ещё одну broad attack selector. 
[ФАКТ] CoverAiPreview=0 зарезервированная переменная :540, при use_dist :2116–2120 выполняет cb_cover_dispatch, следовательно запрет флага не доказывает отсутствие штрафа NPC. phase0 :1330–1342 свежая quote годна при совпадении actor,target,weapon,mode,тайлов,d,cls,cover,cap,AP,night,map,elev и ID. Preview TOHIT может инвалидировать cb_ai_open; эффективный shadow scorer обязан быть side-effect-free, не запрашивать живой hook в цикле.

## 2. Матрица 14 механик: враги / напарники
Сокращения: S = standalone_mods/combat_ballistics/scripts; T = tools; D = явное правило выбора на данной ветке; I = косвенное влияние через legality/цену/штраф; N = отдельное правило выбора не обнаружено в проверенных SSL. N не означает «native вообще не умеет». [ФАКТ] Все строки ниже подтверждены локальным исходником указанной ревизии и победителями DAT; [НУЖЕН ЖИВОЙ БОЙ] утверждения об итоговом выборе TeamX по всем строкам не подтверждены текущими логами. Не путать механику игрока с AI awareness.

| № / механика | Враги | Напарники | Проверенный код, пробел и проверка |
|---|---|---|---|
| 1 CoverV2 | I; штраф hit; seek_band ограниченно сохраняет уже закрытую позицию | I; дополнительно LoF, а не полноценный поиск cover | S/gl_combat_ballistics:581–627 SINGLE only, excludes fire/explosion/EMP+multihex; hypothetical source tile != actual даёт 0. S/gl_uwe_range:379–394 shelter. CoverAiPreview/CompanionStep=0; реальный #0 может считать cover. Нативный HidingTactics не доказывает awareness новых критериев. A/B стенка/открытая цель, одинаковый AP и native target candidates. |
| 2 NightFairness | I; штраф 0/10/25/40pp, исключение ночных видов/оптики | I; rank частично компенсирует, свет именно цели | S/gl_combat_ballistics:1729–1774,2098–2110. Нет самостоятельного поиска освещённого тайла в данном SSL; min_to_hit может приводить к отказу. Контроль ночь/свет цели, use_dist=0 не использовать как полноценную геометрию. |
| 3 ShotgunFalloff | D частично: seek band для дроби95=8, slug614=16, dragon641=10 | I: оценка шага, lock/выбранный режим, не общий подход ammo-role | S/gl_uwe_range:337–346; combat_ballistics:1415–1446 falloff post-armor; gl_pbs_ai:230–276 НЕ включает этот множитель в score; :445–451 target-distance одинаково для buck/slug. Сравнить смену режима/дистанции именно при одинаковых кандидатах. |
| 4 CQB | D частично: штраф rifle роль d<=3, scope d<6 | I: реальный TOHIT, ручной lock выше role | gl_pbs_ai:251–264; gl_combat_ballistics:969,2122–2145. AimedV32 лишь игрок :2244. Не отменять lock из-за CQB; альтернативы сравнивать при наличии, разрешённых режиме/боезапасе. |
| 5 scope | D слабая: rifle d>=8 +6/d<=3 -6, d>=6 target score10 | I; нет собственной seek_scope band | gl_pbs_ai:251–264,449–451, range:337–346. Не утверждать что держит 12–25; это role proposal, а не копия таблиц V3.2. |
| 6 ThrowingV1 | D: soft-range score для части PID и hard-range guard; I actual hit/damage | D: last-item guard, I hit/falloff | gl_pbs_ai:62–103,265–270,399–409,453–455,489–536; combat_ballistics:2398–2439,1382–1403,1546–1549. Hard min(PRO,ST/HeaveHo) уже есть. Soft только примитивы PID7/280/320/4/236/319/383, V1 включает ещё 19/423/426/486/45/611/637. Dual-mode item penalty может влиять на melee. Не добавлять второй range guard, оценивать mode отдельно. Гранаты — отдельная область. |
| 7 KD/KO | D для особого downed 1HP filter; I обычные KD/KO | I native flags + ProneEyes; свой downed skip | T/gl_companion_revive:759–812,819–824; S/gl_combat_ballistics:2304–2390. Owned record+HP<=1 отличается от обычных KO/KD, не все лежащие неприкосновенны. Не переоткрывать FIX-210. |
| 8 LoF/FF | D ограниченный step guard | D sidestep/геометрия и AP, party orders, escort | S/gl_uwe_range:184–203,208–234,381–389; gl_combat_ballistics:2697–2788,2825–2830. Разовые step only, безопасная одиночная не гарантирует очередь. Проверка 6 направлений и multihex, свой за целью, преграда. |
| 9 ОД reload/carry/move | I common #2/carry; D безопасный шаг | I common #2/carry; D сохранение 2 слотов | T/_pbs_fork/gl_pbs_apcost:505–518,538–574; S/cb_ap_step.h:135–215,247–290. Стоимость 2/3/4 и перенос2 уже учитываются, не добавлять второй writer. Нужна проверка native AP branch и реального reload, THROW вне AG16. |
| 10 инициатива | I: max(2,AP−2) после успешного контеста | не получатель enemy penalty; первый ход потребляет contest | gl_combat_ballistics:2825–2893. Проверка AP2/3/4, carry, reload vs step. Сценарий с низким AP не тождественен ошибке. |
| 11 bleed/heal | N ordinary player-only; native chem не отменяется | N обычное кровотечение; отдельный downed rescue + native chem | T/gl_status_bleeding:768–787,816–829; T/gl_companion_revive. Не создавать «AI лечение кровопотери у всех» на player-only переменных. hp/chem/owned downed/actual inventory; полный HP не требует расхода. |
| 12 DAM_DROP/limbs | I legality/animation/weapon; явная новая стратегия подбора не доказана | I + ручной lock, skip crippled arm | S/gl_pbs_critical_table:183–225,412–416, gl_combat_ballistics:647–665, range:330. Organic one-arm −20; 2hand/unusable guard. Проверить выбитый предмет, наличие другой руки/запаса, отсутствие бесплатного восстановления. |
| 13 AMMOCOST | I CheckWeaponAmmoCost; D ограниченная проверка оружия/шага | I то же, lock | ddraw.ini:1310, S/gl_uwe_range:36–41,208–234, S/gl_pbs_ai:143–155; combat.ini:102–114: PID24/15=2,396/397=3. 1/2/3 зарядов, reload quote/actual, никакого double payment. |
| 14 grenade/explosion | N отдельный UWE decision of safe blast не доказан, native area_attack_mode остаётся | N отдельный planner; ручные приказы сохраняются | combat_ballistics:584–593,1546–1549; combat.ini:43–46,116–118 Molotov159 Fire/EMP affected armor. Отдельно прямой бросок и область, ally/neutral/self in area; native CE safety не подменять моделированием TeamX. |

### 2.1. Численные контрпримеры и новые приоритеты
[РАСЧЁТ] gl_pbs_ai:445–451 shot target score=(24−d)*2−(DT+DR/2). При DT=DR=0: d6=36, d12=24 для обоих вариантов ammo. Range seek различает 8 vs 16 гексов. Не универсальный оптимум и не p(hit), но подтверждённое расхождение критериев одного решения. S/gl_combat_ballistics:1415–1446 post-armor 100 условных единиц buck d9/12/16 → примерно 57/45/22; slug 100 до10, далее config. Сравнение при одинаковых условиях, не боевой замер.
[РАСЧЁТ] Rifle score d6/d12/d20=10 в re-rank, поэтому нельзя считать дистанцию снайпера «12–25» уже оптимизированной. 
[РАСЧЁТ] tools/test_115_range.py:154–160 d_approx=abs(screen_x diff)//32, при четырех настоящих шагах из 20100 по направлениям 0..5 концы 19696/20496/20900/20504/19704/19300 → 2/4/2/2/4/2. Ошибка классификации 4/6 направлений d=4 как <=3. Это дефект ОРАКУЛА, не доказанный дефект реальной геометрии. q<=1 в test строит луч за целью, SSL :158–166 возвращает после линии к цели. Старый смешанный AP assert :90–96 уже есть, не переписывать без новых данных. Проверить обе чётности/все 6 направлений, границу 3/4, стену и конус за целью. 
[ФАКТ] cb_ag16_slot_viable (cb_ap_step.h:226–243,291–301) учитывает SINGLE/BURST/FLAME, не THROW. Для добровольного sidestep рядом с ally бросок с доступным AP может быть потерян. [НУЖЕН ЖИВОЙ БОЙ] Контроль AP=6 на коле с доступным mode2; при списании1 AP бросок за6 теряется; не означает баг каждый ход, guard для других режимов существует.
[РАСЧЁТ] В отдельной таблице ap_options_model.csv показаны 12 чистых сценариев. В примере A=9, цены4/5, mag2: максимальное число атак остаётся 2 после шага, но возможность 1×mode1+1×mode2 пропадает. Охрана количества атак недостаточна; охранять легальные векторы режима, критерий и бюджет. Никакого вызова живого RNG/TOHIT для этой таблицы. 
[ФАКТ] gl_uwe_range:261–265 проверяет любого живого чужой команды ≤2, а не фактическую враждебность. [НУЖЕН ЖИВОЙ БОЙ] Neutral/hostile/no actor на одном тайле; не менять TEAM без причины.
[ФАКТ] Enemy LastStand: tools/gl_laststand.ssl:211–228,464–469 RANGE_1, loaded/preferred hand, не полная проверка mode2/AP/ST/LoS. Actual PRO: PID7/280 R1/R2 2/16 AP1/2 4/5, PID320 2/14 и 4/6, PID45 22/0 и 5/0. Существующий guard KD/KO/party/brutes :381–447, :257–265 лишь clear flee. [РАСЧЁТ] При KitingDistance=12 выбранное копьё с допустимым mode2 не признаётся этим условием R1<=2. Обратный край у специального ножа R1=22 без проверки всех ограничений. [НУЖЕН ЖИВОЙ БОЙ] Это не запрет THROW всей системой, не ломать surrender. 

## 3. Напарники: адресные профили и боли игрока
[ФАКТ] VFS data/party.txt победитель DB_Enchanced_Miria.dat 15622 Б SHA0ebddaf7c7554ece5905f295870825e6b85e0b34aa72b9a3b378a6e4c3d57a01. AI.TXT ecco_top_compat 173457 Б SHA07861254ddf5e7224c88bc7c945d12d455d882357a8458a44dde77d05f8f4dd1. AI packet в critter PRO BE @0x24; PIDs не равны номеру файла в critters.lst. Ни одна строка не доказывает текущую команду в сохранении. Варианты перечислены по существующим пакетам, даже если меню конкретного спутника не разрешает все dispositions. Все CUSTOM min_to_hit=10, max_dist=12 (пёс max10), не дальность оружия.

| Спутник / реальные PID | Пакеты B/A/D/C/Custom | Custom distance / weapon / target | Разрешённые приказы distance; рекомендация |
|---|---|---|---|
| Вик 16777278 | 53–57 | stay_close / ranged_over_melee / closest | stay_close,snipe,on_your_own,stay; законный выстрел до погони |
| Сулик 16777313 | 73–77 | stay_close / ranged_over_melee / strongest | все 5; melee/throw/PP по фактическому режиму и приказу |
| Кэссиди 16777305 | 68–72 | on_your_own / ranged_over_melee / whomever | все 5; сохранять роль одиночной стрельбы |
| Маркус 16777377 | 63–67 | on_your_own / no_pref / whomever_attacking_me | charge,on_your_own; особые анимации, очередь и расход; human escort не охватывает |
| Ленни 16777323 | 78–82 | stay_close / ranged_over_melee / weakest | stay_close,stay, химия по native policy |
| Майрон 16777376 | 58–62 | snipe / ranged_over_melee / closest | все 5, не превращать саппорт в бесстрашного штурмовика |
| Горис 16777368 | 93–97 | charge / unarmed / closest | charge only; не навязывать firearm role |
| Скайнет 16777295; 16777595/596/597 | 113–117 | stay / unarmed / closest | cyberbrain все5; human charge/on_your_own/stay; abnormal/chimp stay only; 4 мозга раздельно |
| Мирия 16777380 | 103–107 | snipe / ranged_over_melee / closest | все5, сверять animation and order |
| К-9 16777687 | 83–87 | stay_close / unarmed / whomever_attacking_me | stay_close,charge,on_your_own,stay; не роль снайпера |
| Догмит / Псина 16777558 | 165,164,168,166,167 | charge / unarmed / whomever_attacking_me | stay_close,charge,on_your_own,stay; отдельный собачий профиль |
| Робопёс / Киберпес 16777352 | 83–87 | stay_close / unarmed / whomever_attacking_me | stay_close,charge,on_your_own,stay; отдельный Cyberdog, общие пакеты с К-9 |
| Дополнительно Китсунэ 16777718 | 187–191 | charge / unarmed / strongest | те же 4, несогласованность с возможностью ranged меню не runtime bug |
| Дополнительно Кэт Джулс 16777720 | 192–196 | stay_close / ranged_over_melee / strongest | те же 4 |
| Дополнительно Декс 16777719 | 197–201 | stay_close / ranged_over_melee / strongest | те же 4 |

[ФАКТ] Точные default packets для 12: Вик57, Сулик77, Кэссиди72, Маркус67, Ленни82, Майрон62, Горис97, Скайнет117/4 brain PRO, Мирия107, К-9 87, Догмит167, Робопёс87. Separate Robot dog не следует путать с К-9. Cyberdog master.dat::00000136.pro 416 Б SHA4ab3cc7fa79e90aeab4e632ab6eadfe5e119be616fcb3358de425c7722e1dff2, party member6; К-9 master.dat::00000471.pro 411b656113dc… member24; Псина master.dat::00000342.pro 7d2735185877… member19. EN pro_crit.msg {13600} Cyberdog, {34200} Dogmeat, {47100} K-9; RU {13600} Киберпес, {34200} Псина, {47100} К-9. Декс/Китсунэ/Кэт Джулс — дополнительные, не подмена 12.
[ФАКТ] party_orders.dat::scripts/gl_p_party_orders.int 20162 Б SHA347e446c1f1a05b0c4cfe9461036bbe6bfa3d6b2465a790dff6e411630377259 = старый audit L756 (hook31 gamemode @0DF6; hook19 keypress @100E). Клавиши H/F/G/R/X, Ctrl+T, Ctrl+B ammo, но не второй combat-turn planner. gl_party_equip.ssl:271–326 positive lock только среди пригодных из 2, если совместимая анимация и ammo-or-melee; lock −1 запрещает armed animation в CANUSE при orig_res≠0; :548–553/579–581 записывает PID, :600–605 clear; :679–681 registers. Не выдавать lock за абсолютное принуждение держать пустой/выпавший предмет; после смены уровневого PID проверить соответствие. 
[ФАКТ] Revive :116–125 owned record + HP<=1, :155–180 safe wake если HP>1, :814–823 intentional skip ev1/ev2. Это не тупой пропуск, а осознанное правило. 
[ФАКТ] Изолированный gl_zzvicguard.ssl (repo tools/uwe_analytics SHA99302ed781655e3857d9559aa5fb40ac737da913871af2821d49cb791fe13fe1): :10–17 acting reset каждый event, диапазоны Vic/Sulik и уровневые PID; :18–34 ready_gun требует actor party/ranged prefs/stay_close/snipe/stay, SINGLE right weapon, normal damage, ammo>=1, raw PRO AP, no prior return и alive/no prone/flee/blind/crip arm; :48–55 при двух вариантах меняет knife на текущий подходящий gun только с clear_target; :57–89 reorders native closest candidate/empty list через WHO_HIT_ME/hero last attacker; :95 INI без mods\ prefix. patch098 4608B SHA300a1bf73a0481afbf6b215df5316a6581fa2f32bdfbb62cfbb5d87404cad6c5 лежит в tools, не в игре; Fallout.md объясняет изоляцию эксперимента, но не доказывает единственную причину. Не возвращать patch098: старый phase2 reset, raw AP, нет полного lock/AMMOCOST, неполный order/context. Его полезный принцип — диагностировать отказ, а не forcing gun.
[ФАКТ] Профиль Escort применим только к подходящему human бипеду с заряженной правой рукой SINGLE/BURST, поэтому на Маркуса/Гориса/роботов не распространяется автоматически; не ломать их роль. Кандидат «нейтральный рядом» может отключить ограничение погони.
[ГИПОТЕЗА] Дерево «стоит с ОД и не стреляет» и другие жалобы: 
1. Scope source/segment/battle/turn/UID, ev1→ev0, не смешивать врага и спутника. Нет целого хода → UNKNOWN.
2. Downed/KO/dead/flee/override → законный пропуск; не пытаться лечить автоматически за счёт бесплатного стима.
3. Нет видимого достижимого кандидата, cross-ally/door/blocked segment → не считать отказом стрелять.
4. Идентифицировать фактический skill, min_to_hit, ночь/cover/injury. PartyMemberSkillFix=0 не объясняет остановку самостоятельно; native HidingTactics не виноват без trace.
5. Legal mode, native range, ammo≥actual AMMOCOST, actual AP/reload, reserve/animation/injury. Пустой magazine или нет reserve может оправдать knife fallback; последний оружейный guard проверяется отдельно.
6. Friendly fire check, one-step safety, AP options; смешанный SINGLE/BURST уже защищён, THROW требует проверки. 
7. Приказ stay/snipe/charge/on_your_own, реальный HP/runaway, lock. Погоня не должна вытеснять приказ; нейтрал не должен считаться установленной угрозой без проверки hostile edge.
8. Лечение/reload/switch/pickup/movement ≠ отсутствие действия. Только полный eligible no-action при существовании полезного легального действия считать avoidable idle.
[НУЖЕН ЖИВОЙ БОЙ] Все локальные p1..p10 содержат 0 side=1 T/Y/A; доказаний «Вик теперь стреляет лучше» и «Сулик теперь не бежит» нет. Проверка в рамках естественной партии, минимальные контрольные сцены в блоке7. 

## 4. Враги: 202 пакета и привязка всех PRO
[ФАКТ] Полная таблица Agent_Bridge/AI_Overhaul_20261231/ai_packets_live.csv (32 531 Б, SHA dc5160d4e54e81c86effe4083c5d1840eeae38e1ecf5df04e8ee0cac73b64f14): 202 строки, все поля, 553 direct PRO references; 553 unique valid PIDs, 553 critters.lst entries; packet @0x24, team @0x28, body @0x190, kill type @0x198. 67 packet IDs напрямую назначены, 135 не имеют direct PRO. Не значит 135 не используются: карты/скрипты/сейвы могут назначить. Все base PRO team1 по умолчанию, не считать runtime агрессию/дружественность по этому числу.
[ФАКТ] 453 biped/81 quadruped/19 robotic PRO. 148 пакетов min_to_hit=10; 80 unset distance, 35 on_your_own,22 charge,38 stay_close,5 stay,20 snipe,2 random (=202); 0 duplicate fields. Unset ≠ disabled. Активный AI.TXT differs от rpu_y_ecco.dat sha5585e690c700c9b526ecb498ae4e20ff209cadac9dc8b0cdbc0d90e0d4bc967a в 12 пакетах (103–107 Miria; #162/#163 hit_head_end1709→1706; #74 Sulik aggressive sometimes→be_careful; #77 Sulik custom charge→stay_close; #54 Vic aggressive on_your_own→snipe; #196 CatJules/#201 Dex charge→stay_close). #57 Vic custom не менялся от EcCo. Это не набор новых дефектов.
[ФАКТ] #128 Mobsters / #163 Tough Khan distance=random остаются; 0 direct PRO references у обоих. Старое наблюдение, не подтверждённая новая регрессия. CE e97087b combat_ai.cc:162–229 словари: area_attack_mode=no_pref у 14 пакетов Cyberdog #83–87, Dogmeat #164–168, Goris #93–94/96–97 (24 PRO references); best_weapon=never #10 Deathclaw (13); disposition=-1 у #176/181/182/186 (0 прямых). Это значения вне соответствующих CE-словарей, НЕ доказательство runtime TeamX parse error. Все run_away_mode, chem_use, attack_who валидны в CE dictionary; called_freq/secondary_freq 1..1e6, min_to_hit0..90, max_dist1..50. Частота 1e6 зачастую effectively never, не «сломана». Не массово править пакет.
[ФАКТ] #5 Spore Plant содержит 4 kill14,1 kill13,1 kill16,1 humanoid; #10 Deathclaw 13 PRO разных kill types (5 type13,2 type16,2 type8,2 type9,1 type7,1 humanoid). Имя пакета ≠ биологический вид. #142 End_Boss PID288; #134 Enclave Patrol 3 PRO (291/292 и ещё один); #124 Bounty Hunter 10; #135 Merc Captain PID358; #136 Merc Raider PIDs359/360; #26 Gecko 6 (80,81…); #12 Generic Guards 21; #22 Tough Guard 28; #156 Shi Guard10. См. CSV с полным перечислением. Роли actual weapon mode и runtime inventory не извлекаются из critter PRO без карты/скрипта/лога.

| Архетип (гипотеза дизайна) | Откуда определять | Что приспособить, не ломая сюжет |
|---|---|---|
| зверь/насекомое | body+kill type, реальная атака, team hostility | bounded reach/charge, избегать path loops, мораль по packet и FearlessBrutes; не универсальная стая |
| мили/дикарь | weapon mode + последний предмет, роль packet | шаг, если реально приближает достижимую цель и остаётся нужный AP; не считать throw обязательным |
| дробовик/ПП | ammo PID, PRO/slot, actual condition | существующий ammo-aware band + единый score, без магии/добавки точности |
| автоматчик | mode BURST, ammo + allies | проверка cone, reserve AP, при unsafe разрешён одиночный или native fallback |
| винтовка/оптика | профиль weapon+scope, актуальный TOHIT | оценка пользы доступного шага, не навязанный кайtинг; scope оптимум не равен физическому пределу |
| тяжёлое/огнемёт/взрывчатка | actual mode/damage type, ammo, guards | осторожность native area policy; проверять friendly/neutral/invalid; не превращать любого NPC в высокоинтеллектного сапёра |
| босс/элита | конкретный script, GVAR/map context, role gate | scripted veto прежде планировщика, ограниченная тактика только при разрешённом native ходе |

[ФАКТ] CE e97087b combat_ai.cc:1173–1186,3091–3109 max_dist участвует в flee/disengage; min_to_hit :1972–1998,2633–2665 в weapon skill gating и aimed fallback; вторичные ветки :2285–2340 учитывают AP, range, native safety и пороги BE_CAREFUL 50 / BE_SURE85 / ABSOLUTELY_SURE95, ALWAYS/SOMETIMES. Это эталонная открытая реализация, не доказательство идентичности бинарника TeamX; не глобально повышать min_to_hit ради «умных» NPC.
[ФАКТ] COMBATAI RU победитель folder-mod rpu_russian_uncensored 161835 Б sha cd31f36119ec…; EN turn07 @257018 187827 Б aee4ded25d31…; #3/#4 отсутствуют в обоих, обычные Vic IDs2200/2220/2240/2260 присутствуют. Старое наблюдение #3 («said message», а не конкретный request из штатной таблицы) нельзя исправить выдуманной репликой. Текущий sfall-log.txt 7552 Б не содержит повторения message3/4. FIX-216/217 документирует KO guard/Sulik missing40177; нет доказательства закрытия именно Vic #3. [НУЖЕН ЖИВОЙ БОЙ] При повторении фиксировать actorPID+UID, packet, min/max msg range, damage/start/end event и native branch; если неверный index идёт из DLL, исправлять адресно, не добавлять filler.

## 5. Mutants Rising 1.0.2: анализ байткода, не только AI.TXT

### 5.1. Версия и покрытие
[ФАКТ] Официальный релиз https://github.com/Tygernoot/fo2-mutantsrising/releases/tag/v1.0.2 (29.12) и v1.0.3 (31.12) помечены одним Git tag commit ab06982; поэтому номер коммита сам по себе не доказывает версию выпуска. Asset MutantsRising.zip размер1 265 653 521 B, release metadata SHA256 3ede9360016ddcb7ff30378df5dba18514ea8d23c20f6dabc2698b6f49d2003c. Полный архив не скачан, полный SHA не пересчитан. Выборочным чтением центральной директории и диапазона только scripts (около2.33 MB) получены 22 019 entries, SHA центральной директории c2dde7985c16af5af5ee8d2d851acda283f6c4dd9c2441409e8b87eb81d85e20; проверены CRC всех 1229 распакованных INT, 9 619 252 Б, и 602 critter PRO, AI.TXT/party.txt. Упорядоченный script fingerprint SHA256 (UTF8 path+NUL+SHA256 decompressed bytes, порядок ZIP) 74ac2197fb44950bdadbd614e3ad3a40ed39b91429c5ca401991b330e4285161. Локальная копия: все 1229 INT отдельно хешированы, 602 PRO; проверены таблицы процедур и 11 028 выбранных статических sites. Локальный sorted fingerprint basenameLower+NUL+SHA bytes 2242c2d356851d85d0d3e65874d0bb1ac003e930807c685cde4c8dfe22918dd3. Схема отличается от remote ordered fingerprint; не сравнивать напрямую. AI.TXT/party.txt совпадают по SHA. Не выдавать размер за полную побайтовую идентичность локального MR.
[ФАКТ] AI.TXT 153261 Б SHA b7929f0ac8043c77a569d5930ab3fed34839d967ad2513bcd32e1de18d6a1819, 191 уникальная секция/packet_num. PARTY.TXT SHA e75f06e7b889b0f8ae115282714aa7edaeb14528a3c6955e2ba0b89ee5f7e0dc, 27 секций, не 27 действующих компаньонов. 602 PRO: 75 разных packet IDs, все существуют, 468 без script SID в PRO (карта может назначить); MAP script instances, сейвы, квестовый этап и реальная runtime assignment не полностью перечислены. SIDs и bytes не смешивать. 
[ФАКТ] Сканер таблиц процедур INT: 301 combat_p_proc, 796 damage_p_proc, 622 critter_p_proc, 842 timed_event_p_proc. Статические места опкодов (не число запусков):
| Команда | весь корпус: sites / scripts | прямые места в combat_p_proc |
|---|---:|---:|
| attack_complex | 1360 / 556 | 10 (8 scripts) |
| attack_setup | 81 / 45 | 0 |
| critter_add_trait | 824 / 475 | 10 |
| wield_item | 65 / 41 | 0 |
| use_obj_on_obj | 20 / 10 | 0 |
| reg_anim_obj_move_to_tile | 20 / 8 | 0 |
| float_msg | 4121 / 567 | 43 |
| set_proto_data | 16 / 3 | 0 |
| script_overrides | 3202 / 935 | 84 (78 scripts) |
| critter_heal | 60 / 29 | 4 (4) |
| set_flee_state | 26 / 22 | 13 (13) |
| terminate_combat | см. index audit | 14 (14) |
[ФАКТ] Процедурный scan отличается от декомпиляции всех execution paths. Утверждать смысл можно по проверенным байтам, условиям, вызовам и dataflow, но не по имени скрипта. Ноль прямых вызовов в конкретной процедуре не исключает helper callee. Не найдено доказательства глобального MR planner для ammo/cover/weapon selection. Приведены все классы вызовов из ТЗ и важные локальные сценарии; не утверждается восстановление всего source или всех динамических map instances.

### 5.2. AI.TXT сравнение с ванилью
[ФАКТ] Vanilla master.dat::DATA\AI.TXT 158509 Б SHA68400eec1…; 187 секций, из них 182 совпадают по набору ключ=значение, 5 изменены, 4 появились. Это исправляет старое число 187–190 для MR. 
| # | Разница MR к vanilla | Значение для UWE |
|---|---|---|
| 38 | hurt_too_much crippled,blind→пусто, min_hp8→0 | специальный профиль, не переносить blanket removal flee |
| 57 Vic | min_hp10→15 | профиль может менять порог отхода, но не решает aim/AP |
| 151 Oz9 | границы float Msg | локальные реплики, не тактическая модель |
| 162 Khan | aggression10→100, best_weapon ranged_over_melee→ranged, max_dist10→50,min_hp10→5 | charge/closest/min_to_hit10, оба Khan run_away never/area always |
| 163 Tough Khan | closest→weakest, no_pref→ranged_over_melee, stim hurt little→anytime,min_to_hit50→20 | random distance; профиль не равен сценарию и не является образцом глобального UWE |
| 187 MR Test | новый, 0 direct PRO | не производственный default |
| 188 Organ Doctor | новый, 00000801.pro PID16778017 SID−1 | отдельный NPC, не глобальная медицинская тактика |
| 189 Organ Warden | новый, 00000920.pro PID16778136 SID67111117 | отдельная роль |
| 190 MR Matatu | новый, 0 direct PRO | возможны скриптовые назначения |
[ФАКТ] #188/189 aggression50,called_freq3,chem_use always,min_hp10,min_to_hit25,max_dist10; не подтверждает умное лечение. Generic Guards #12 be_careful/closest/ranged_over_melee/stims_when_hurt_lots/min20. Dog #165 berserk charge/never vs #166 coward stay_close/not_feeling_good, оба unarmed: характер меняет допустимую тактику, а не мгновенную точность. У v1.0.3 исправлен wrong AI packet Fake Khans (убегали) и реплики складского охранника в бою; v1.0.2 changelog dog companion binding/Baxtor timing. Это отрицательные контроли, не основание объявлять пакеты162/163 сломанными.

### 5.3. Шесть реально реализованных напарников MR
[ФАКТ] Из 27 секций party.txt: условный player, 18 UNUSED (включая PID455 placeholder), два unimplemented Father Malkin/Elvin, 6 реализованных. Скриптовый PID, PRO default packet, реальные callbacks:
| Имя / PID / packet | INT / SHA prefix | Проверенные действия и условие |
|---|---|---|
| Doc Camden 16777799 #62 | WENDC30.int 7639e32184… | timed @1e88 party_remove/@1f42 party_add: GVAR998!=0 records game time/rejoin team0; damage @3a92 override если related party member. Набор допустимых приказов включает snipe/stay, не runtime command. |
| Smith 16777879 #22 | LVC10.int fec757… | critter @7c2/damage @1a44 forced attack hero при localvar1=1; событийная враждебность |
| Baxter 16777728 #57 | pelkc1.int 4efef0781c… | combat @2678 remove, @268e TEAM=1, @26e4 attack hero при localvar5!=1; duplicate path critter @2824/@283a/@2890. TeamNum не packet! Сюжетное предательство |
| Edwards 16777760 #24 | CEDC7.int 0edff… | critter @242a remove, @2440 TEAM=326, @247e attack hero; timed @a34 remove/@aee add |
| Dogmeat 16777559 #167 | dgc20.int 08fc0c… | explicit PID, timed @a5a remove/@b14 add; combat @2970 if GVAR723<2 override; nodejoin @478c add |
| Paco 16778132 #13 | LVC4.int 2849d5… | timed @8ee scripted movement tile7704, @9ca add, critter @c3c add/@c98 remove; map_enter @25e8 AI_PACKET13, @2600 TEAM332 |
[ФАКТ] GROOMC2.int — Damien Pickett (temporary follower, dialogue lending Dogmeat), не собака. combat @217e GVAR1218==3 conditional override; map enter team handling. define_extra.h OBJECT_AI_PACKET=5, TEAM_NUM=6. Не путать номера trait, временный выход из группы и «напарник бросил игрока». 
[ФАКТ] Наличие этих функций не доказывает ammo management/cover planning или интеллектуальную медицину. В MR narrative state сильнее общих AI profiles. Безусловно переносить нельзя ни фиксированные map/local/global vars, ни поведение betrayal.

### 5.4. Боссы, караулы, сценарные исключения
[ФАКТ] PITBoss1.int 8708 B SHA7b08af248ff5…: map_enter @5f8 set TEAM49 и @610 AI_PACKET22; timed @6be checks fleeing, @838 attack_complex; critter @896 visual sensing/flee, @a10 attack_complex; clear_line @1998 set_proto_data(pid,20,16), restore_line @1c18 set_proto_data(pid,20,0), pitboss_bro @1d72 scripted move hero tile19684/@1e14 set_proto_data(16777224,20,16). 20=PROTO_FLAG, не stat/hit chance. Это постановка сцены с временной мутацией global proto flags, высокий риск state leak при переносе общего кода.
[ФАКТ] LVC56.int::combat_p_proc @0x3274, MORC22.int @0x608 set_flee_state(self,1), в самой процедуре нет HP check; VLTC1 @0x27be, dgc37 @0x532 script_overrides; dgc2 @0x516 и dgc9 @0x586 terminate при combat_active==1/map_var(18)==2, перед этим local_var(5)=0. Это сценарные исключения, не вывод что MR NPC умеет планировать сдачу лучше UWE.
[ФАКТ] Привязка 00000622.pro PID16777838 team1 → #127 NCR Rangers (closest/on_your_own) → SID67110374 scripts.lst khansc3.int → @0x376 сценарная атака на героя при map_var(2)>0. 00000517.pro PID16777733 team1 → #36 Ghoul Guard (stay/closest) → dgc2.int @0x516 заканчивает бой при map_var(18)==2. Два независимо доказанных PID→packet→script→instruction; имя пакета и базовый target preference не управляют всем поведением.

### 5.5. Глобальные скрипты, ручное управление партией и конфиг MR
[ФАКТ] MR 18 gl scripts, registration 6+4 literal sites; glhealit treat_other @d62, first aid bonus @10a0 healer call; glvrax quest-specific damage hook, gl_ammopa ammo after-hit, gl_weapon_reload AP, glhmcrit/glhmdmg bleed, gl_opendoors dynamic passability. Это существующие механики/scene handling, не доказанный generic AI planner. UWE уже имеет собственные #2/AP, damage, revive, bleed; не копировать подсистемы повторно.
[ФАКТ] sfall.dat::gl_partycontrol.int 5594 Б SHA10d026599c185bdf22c816ec74fb53bd76dd1e3d60e2e31e52359d0260bd165b, combatturn_handler @0xc34. MR mods/sfall-mods.ini [CombatControl] Mode=0 (OFF); 1 debug/all,2 party,3 command cursor; возможность ≠ включённая функция. Скан 50 UWE root/mod DAT directories не обнаружил gl_partycontrol/combatcontrol entries, MR control отдельно. MR ddraw.ini ReloadReserve=0 :668, PartyMemberSkillFix=0 :786, AllowUnsafeScripting=0 :866, нет явных SmartBehavior/HidingTactics/NumPathNodes. Не утверждать NumPathNodes=2 активным только по примеру ТЗ. UWE ReloadReserve=-1, AllowUnsafeScripting=2. Не менять ради совпадения с MR.
[ГИПОТЕЗА] Ручной контроль может быть полезен как отдельная режимная опция, но не решение корневых проблем AI. Смена actor обнажает статусы инвентаря, perk/skill, interface, save/reload, combat end. Только после решения владельца и независимого тестирования.

### 5.6. Три корзины переноса
| Берём / адаптируем принцип | Откладываем | Отвергаем |
|---|---|---|
| Разделение packet default, инициирующего combat script, состояния и финального действия. Прямой сценарный veto выше tactics. | Ручной контроль как самостоятельная выключенная по умолчанию опция после обычного AI. | Копирование MR INT, GVAR/map/local vars, literal team/AI IDs и forced attack hero вне оригинальной сцены. |
| Явно наблюдаемые переходы actor/team/packet и причина scripted override, bounded role-specific правила. | Сложные сюжетные сцены/координация отрядов только после scoped design на конкретных UWE картах. | Мутация глобальных prototype flags ради общего позиционирования, жёсткие tile coordinates, terminate_combat как универсальный способ прекратить бой. |
| Разные personality profiles сохраняют вариативность; target ranking только в допустимом pool. | Перенос характеристик четырёх новых MR profiles только если появится аналогичная роль в собственном квесте. | Blanket замену базового AI.TXT / min_to_hit/never flee; 182/187 практически ванильны. |
| Анализ причины отсутствия действия, а не гарантирование выстрела каждым ходом. | Опциональный scoped rescue/medicine только через текущий владельческий интерфейс после доказательства полезности. | Дублирование UWE кровотечения/AMMOCOST/перезарядки/медицины; конкурирующие хуки и «умный» второй движок. |

## 6. Целевая архитектура: Single Owner per Decision

### 6.1. Принцип и контракт
[ГИПОТЕЗА] Сохраняем TeamX как единственного исполнителя native действий. Не заменяем планировщик, не повышаем сложность, не подменяем hit chance игрока. Формируем краткоживущий read-only decision record (actor/map/elev/battle/turn/phase/order/lock/state, candidate target, weapon instance/PID, slot/mode, position, AP/bonus move/carry/loaded/reserve, range/LoS/safety, estimated hit/damage where available, reason/owner). Все pointers только локально на ход, не в сохранения. Никаких изменений persistent GVAR, AI_PACKET/TEAM_NUM или prototype в общем tactical layer.

[ГИПОТЕЗА] Приоритет: уже выполненный сценарный veto/active owner и terminal state -> активный ручной приказ/lock **на допустимом действии** -> hard safety/legality (состояние downed, AP, range, ammo, анимация, настоящий дружественный огонь) -> personality/chem/retreat constraints -> bounded score роли -> TeamX fallback. Lock не заставляет стрелять через героя; manual снаряжение и приказы сохраняются даже если невозможно выполнить сейчас. Сначала не вмешиваться, только reason. Противник не универсально умён, учитывать навыки/характер, без повышающих скрытых бонусов.

| Фаза/хук | Единственный собственник нового решения | Другие обработчики/защита |
|---|---|---|
| ev1 | прежний state owner/native; AP и R1, существующий LoF sidestep; новый coordinator только local decision token | LastStand и revive уже решают skip/terminal; new layer не очищает их return; без глобального mutable lock |
| combat_p_proc | конкретный скрипт NPC/карты | если script_overrides/externally skipped, не «лечить» его планировщиком |
| ev2 | gl_uwe_range (единственный optional move), respect ev1 spent budget | escort и enemy seek сохраняются, no double-step; phase1/2 preserve same actor; loaded/override failclosed |
| #7 | gl_pbs_ai bounded re-rank четырёх native candidates | revive hard exclusion, scoped Sulik exception уже существует, не добавлять второй список; callback return precedence |
| #47/#48 | gl_party_equip lock + gl_pbs_ai единственное ranking/eligibility | native validity/npcarmor, throwing guards; #48 hard denial не отменяется; оценивать mode, не глобальный PID bonus |
| #2/#17 | текущий pbs_apcost/ammocost | прогноз из одинаковой конфигурации, не списывать AP/патроны в scorer; оставить native reload/bonus_move |
| #0/#55/#56/#1/#5 | текущая ballistics/crit/EcCo pipeline | preview/final, no-range vs range; не использовать #55 как общий veto, observer non-mutating; не изменять RNG ради выбора |
| healing/retreat | native chem/LastStand/companion_revive | соблюдать manual party orders, no free stims/no double use, preserve 1HP owned/downed contract |
| ev0/−1/−2 | существующие cleanup + clear local score record | no leftover arrays/objects; load/map transition reset safe, no mutation on absent owner |
| stats | gl_zzuwestat только читатель | reason/actual outcome, never set_sfall_return / set_sfall_arg / consume RNG |

### 6.2. Чистая оценка действия
[ГИПОТЕЗА] Этап 0: capture native candidates, не вызывая повторно боевой TOHIT. Если невозможно получить одинаковую quote для гипотетического тайла (CoverV2 returns zero for src≠actual, cb_ai_open invalidated), считать соответствующие значения неизвестными; запрещено заменять их fake exact%. Написать pure helper только с передачей входов от существующих функций. Сначала AP/reload/ammo and role constraints, не переписывать математику damage/hit. Reuse уже вычисленного TOHIT для этого actor,target,weapon,mode,tile,context, не кешировать между несовпадающей фазой/тайлами; сравнивать actual quote после native loop. Ни один speculative call не должен сдвигать RNG.
[ГИПОТЕЗА] Для игровых действий при наличии доказанных оценок оценивать нормализованный U = ожидаемый чистый результат / фактическая цена ОД - риск/расход/потеря позиции. Конкретный коэффициент задаётся только после модели и A/B; не вписывать вручную проценты нового баланса. Роль дробь/жекан, rifle, melee, throw, heavy/energy определяется mode и loaded ammo, а не текстом AI packet/дистанцией alone. Для d=1..2 выбирать допустимый альтернативный слот только если выше по оценке и нет lock; не заставлять каждого NPC носить запасной ствол. 
[ГИПОТЕЗА] Ограничить decision budget на actor-turn: до 4 нативных целей, не более 2 сравниваемых modes/weapon pair, до 6 соседних candidate tiles, один optional UWE move. Повторный step при том же (actor,turn) запрещён. Пример верхней границы 4×2×(current+6)=56 простых pure оценок, но path/LoS проверки только для выбранных кандидатов и существующего capped range. Это не гарантия скорости; замерять p95. Не создавать full path graph и не выполнять A* в SSL; не запускать repeat таймеры ради thinking. Не использовать create_array без scoped free, не накапливать object IDs в сейве/глобальном пороге.   
[ГИПОТЕЗА] Strict rollback: новые INI keys proposed, все OFF по умолчанию, если Classic=1 или DAT/profile mismatch, новых регистраций/изменения режима нет. Упаковывать один DAT один раз на волну после независимой ревизии, backup manifests; возврат прежнего DAT/config/flags при закрытой игре, не ошибочно закрывать TESTING/RELEASE_HOLD. Разные модули не должны собирать один и тот же DAT одновременно.

### 6.3. Проблемы, которые решаем, и не решаем
Priority P1 (доказанная static inconsistency/риск): ammo-specific score, mode-specific THROW guard, fit actual AP/AMMOCOST and reload, observer vs real action, single optional movement, test geometry. P2 (ограниченная эвристика, требует runtime): neutral threat, scope role, LastStand mode2, noncanonical packets, old message #3. P3 (дизайн): role coordination/limited night/cover, ручной control опционально. Не открывать заново P0 прежнего аудита исправленные байты, не устанавливать patch098. Не использовать 100% hit, free AP, scripted teleport, постоянное изменение team/packet, создание оружия/боезапаса/стимов, автоматическую смену Hard.

## 7. LOCAL-STATS 5.1 и числовой план проверки

### 7.1. Реальные исходные логи, дедупликация
[ФАКТ] Все 18 страниц p*.ini из живого UWE_Analytics p1–10 и Agent_Bridge/Work_Sync_20261230/UWE_Analytics p1–8 разобраны. p1–7 побайтово совпадают, WorkSync p8 4785 B точный префикс живого p8; не суммировать два каталога. Unique live 1455 events, 69 A/R/F (69 accepted), 265 T/Y, 24 starts/23 E. I5 и сегменты без нового маркера p1–9 =1442 events, 69 attacks; I51 p10=13 (L/C8/I/H/S/J/P/V/M×2/B/T/Y), 0 attacks, G/ZG/Q/W/ZQ/ZA/ZI/ZT отсутствуют. Все L difficulty2 classic0 stance1 build115; это не доказывает, что старые бои шли под нынешними байтами. live input SHA p1 bc86d667… p2 0a8f4409… p3 8e9be10b… p4 69a9cefa… p5 17cbbec2… p6 307a8b2b… p7 a5d63d91… p8 6d53b167… p9 ffda8685… p10 6ed9ce8c…; WorkSync p8 052b7cd1…. Полный SHA каждой страницы в приложении analytics_pages.csv.
[РАСЧЁТ] 127 completed T pairs (hero59, other NPC68), 11 unmatched hero starts; hostile 13 attacks /10 успешных, hero56/43. 58/68 hostile complete turns без A, но это не 58 avoidable idle: движение, reload, heal, flee, blocked target, недостаток AP не исключены. Ни одной записи side=1 T/Y/A, ни одного актуального доказанного хода напарника. 
| Enemy PID | completed turns | attacks / hits | turns no A |
|---|---:|---:|---:|
| 16777296 | 40 | 4/4 | 37 |
| 16777297 | 9 | 4/3 | 6 |
| 16777229 | 1 | 2/1 | 0 |
| 16777276 | 12 | 2/1 | 10 |
| 16777287 | 6 | 1/1 | 5 |
[ФАКТ] Total 20 distinct hostile PID:UID, no companion PID; C7 malformed historical56, C5 none; O.ret count 33=1,36=0. O preview ≠ actual R, D component ≠ HP delta C7. До fix retrofit данная старая телеметрия не доказывает поломку активного кода. 
[ФАКТ] patch099 exact 33349 B footer, one uncompressed scripts\gl_zzuwestat.int 33296B SHA8a4db0e0bb1c39008dbd28071374b96d8bcbb842985c0315adf4a3465a7c819f. No patch098 live. tools/uwe_analytics/gl_zzuwestat.ssl SHA84f79269…; report.py e14f3e76…, test_report.py392cf0b6…. Не запускали игру/анализатор с записью, расчёты отдельным parsing in-memory. Исторический тест test_report.py:156–171 skip if raw logs absent and fixed expected1300 events, не выдавать зелёным при текущей выборке. 
[ФАКТ] G/ZG gear snapshot, T/Y/ZT boundaries/returns/intents, Q/W/ZQ candidates/coverage, A/ZA/ZI action phase context/abort; O quote, R actual, C5 reload и C7 damage/HP delta. gl_zzuwestat.ssl:333–356 Q.clear primary PRO range+LoS only, 4 native candidates, cap12 shared Q/W per turn. W.selected :359–372 ARG(1) candidate, not committed. :496–516 observer only companion, enemy shotgun ZG gear snapshot; no Q/W general enemy. report.py:620–631 c_nocall explicit zero and absent instrumentation mixed. :570–577 NPC bucket uses all accepted shots not hero reliability filter :289–296. Prior :394–408 fixes old O.ret count, joinkeys :570–577, unique A/R/F :192–210 and C7 :212–241 are already present; do not refile. 

### 7.2. Минимальное расширение, только после согласования
[ГИПОТЕЗА] v1..v51 unchanged; additive rev52 two bounded events (не менять фактическое название версии пока не реализовано):
- ZJ,uid,pid,stage,decision_id,role,order,weapon_pid,mode,target_uid,range,hit,ap_needed,reason,prior_owner,coverage. Один committed decision/explicit skip, не каждый preview, -1 unknown. Scope sampled hostile + companion. 
- ZK,uid,decision_id,action,ap_before,ap_after,tile_before,tile_after,mag_before,mag_after,result,reason: после реального эффекта либо NONE at completed turn. Join source+segment+battle+turn+uid+decision_id. 
Reason enum (proposal): NATIVE_DELEGATE, LEGAL, INSUFFICIENT_AP, AMMO, BLOCKED_RANGE, BLOCKED_LOS, SAFETY, LOCKED, KO_OWNED, SCRIPTED, NOT_INSTRUMENTED, TRUNCATED, UNKNOWN. Один actor-turn cap12 shared samples + explicit truncation; no additional pathfinding/RNG/side effects; отсутствующее поле = UNKNOWN, explicit zero only after instrumentation and complete closure. Не сохранять persistent UID across maps. 
[ГИПОТЕЗА] Успех report: 100% pair identity в валидных сегментах, explicit coverage, no incorrect joining old/new, invalid/shadow events not counted as attack. Никакого подменённого payload задним числом.

### 7.3. Восемь A/B сцен и точные критерии
[ГИПОТЕЗА] Все KPI ниже цели допуска, не наблюдённые результаты. A/B flags OFF/ON в отдельных подготовленных срезах, одинаковый save вне боя, hashes/map/party/gear/skill/order/difficulty/time+light, seed if supported. Не запускать по настоящему поручению. Минимум 10 пар/≥30 eligible full NPC turns на каждый применимый сравнительный показатель; n numerator/denominator и интервал статистической неопределённости, coverage gate. Если знаменатель0 или данные truncated/unreliable, результат UNKNOWN, не «100%». Владелец играет в целостной сборке; автоматизированный инженерный стенд подготавливает проверки, не надо вручную гонять каждую цифру.
| № / игровой пример | Контроль | KPI B относительно A / абсолютный gate |
|---|---|---|
| 1 Ден, Вик/Кэссиди loaded clear | order/lock, AP на границе одного/двух выстрелов, empty/available reserve | avoidable idle −≥50% relative, ≥90% legal shot opportunity used если безопасна, lock violations0 |
| 2 Арройо/Кламат Сулик/Горис, звери | reachable melee/throw, 5/6 AP, последняя вещь, neutral/hostile | wasted AP turns −≥25% при reachable objective; 100% manual/melee constraints, AP/mag invalid0 |
| 3 Город Убежища/Реддинг охрана shotgun | buck95 vs slug614 near/far, одинаковая броня/target eligibility | ≥90% корректное legal role selection при двух осмысленных вариантах; no invalid mode, нет искусственного бонуса |
| 4 НКР/Сьерра scoped/sidearm | d1/2 vs mid/far, locked/unlocked, 1/2/3 charges | ≥90% role-consistent legal choice when unlocked, lock violations0, no ammo debt0 |
| 5 бой ночью/укрытия | одинаковая сцена свет/темнота, clear/blocked, multihex; all6 directions 3vs4 | avoidably blocked turns −≥50%; no shadow state/RNG changes, no free AP, no excessive hiding |
| 6 Реддинг/Нью-Рино wounded/downed | HP низкий/полный, owned 1HP vs normal KD/KO, heal>1 | 0 UWE-forced attack on protected owned downed, 0 unauthorized stim/duplicate heal, обычная KD/KO не ошибочно отфильтрована |
| 7 Нью-Рино/Анклав burst ally/neutral | single vs burst, свой на ray/behind/obstacle; 6 направлений 2 чётности | 0 UWE intentional unsafe override при наличии legal alternative; no illegal AP/ammo; native no-solution отдельно по принятой политике |
| 8 крупная сцена 15+ NPC, бой/карта/load | 10 пар/все роли, repeated event1/2/end, Classic OFF/ON separate | med turn time ≤+5%, p95≤+10%, stuck/duplicate/transition errors0; Classic no-op 100% expected winners/state/selection unaffected |
[ГИПОТЕЗА] Следующие обобщённые показатели: total turns, actual damage, survival/rescue, ammunition consumption per fight, forced movement budget, difficulty unchanged; relative battle duration median ≤+15% предлагаемый потолок, не гарантировать победу. Если B вызывает более частое бегство/растянутое сражение ради оптимизации AP, откатить соответствующую волну. Gate для shadow: A/B одинаковые RNG draws, AP/HP/mag, candidate order and final attack under same inputs; shadow may only log. 

## 8. Дорожная карта 3 независимых волн (предложения, не код)

### Волна 1 — 80/20, устранение измеримых несовпадений
[ГИПОТЕЗА] Ввести предлагаемые INI-флаги в новом namespace (имена предварительные): AIAdaptation.Enabled=0, Observe=0, LegalMode=0, RoleRange=0, optional StepGuardThrow=0. Не переименовывать существующие keys. 
| Задача | Существующий владелец, файлы | Gate/оракул и риск |
|---|---|---|
| Сначала оракулы | tools/test_115_range.py + отдельный чистый helper, не менять сегодня | all6 dirs, even/odd, center dist3/4; q1 direct line vs q3 full rays, blocks, multihex. Риск ложного PASS — тест независим от копирования реализаций. |
| Mode-aware AP/ammo | cb_ap_step.h, gl_pbs_ai.ssl, gl_pbs_apcost.ssl, common INI [RELOAD_COST],[AMMOCOST] | AP01–12 таблица, mode1/2, ammo 0/1/2/3, reload2/3/4, carry0–2, bonusmove; no change for classic; no quote side effects. Не дублировать уже исправленные #2/guards. |
| Throw optional step | gl_combat_ballistics.try_companion_sidestep / cb_ap_step | actual throw legality and last-item guards; protect feasible mode among options. Fail closed if action type unknown; don't block legitimate defensive move when attacks impossible. |
| Ammo-specific shotgun role / CQB | gl_pbs_ai weapon_rank/findtarget, gl_uwe_range seek, math owner ballistics | same candidates/geometry and mode/cover; current score d6/d12 example; test role change only if actual ammunition differs; manual lock unaffected. |
| KO/medicine and LastStand | gl_companion_revive, gl_laststand, existing owners | downed filter already exists; no second filter, LastStand mode2 legal predicate with intentional flee semantics. Address only after evidence; preserve surrender/escape. |
| AI.TXT/COMBATAI cleanup | ecco_top_compat folder/archives, matching RU/EN providers | do not modify #128/#163 without observed dynamic usage; no fake #3; reject bad field only with TeamX evidence. Re-scan 202/553 and all ranges. |
[ГИПОТЕЗА] Acceptance Wave1: pure scorer and telemetry no-op compared to native; no quote invalidation; at least three eligible scenario groups; zero hard guard regressions, config/saves untouched. Rollback proposed keys off, restore one coherent manifest/DAT per batch. Release packages/signing out of this audit.

### Волна 2 — предсказуемые напарники
[ГИПОТЕЗА] Flags proposed CompanionAssist=0, StepCoordinator=0, PreserveOrder=1 when enabled, optional ThreatIdentityGuard=0. Reuse existing GlPartyEquip/hook priorities and RangeAI/LineOfFire; не запускать patch098. 
- Diagnose reason of idle before changing selection; companion only eligible full turns; explicit no-action and no coverage split. Target/legal weapon/mode and one optional reposition, lock/party order gates.
- Use small local step options; prefer safety but no endless path. Mixed attack vector and remaining AP/carry forecast; if native already spent movement or pending script, delegate. Cover scoring for hypothetical source tile only after pure geometry validated; no repeat #0.
- Escort neutral threat: only known enemy/hostile relation, UNKNOWN preserves current behavior; do not infer team change from neutral object.
- Preserve different AI profile of each 12 companion, brain-form versions, species/animation restrictions; forced melee if accepted order; no free heal/mag reload. 
- Tests: manual locks with empty mag/dropped/level PID; downed vs normal KO/KD vs healed >1; zero invalid effects; doors/blocked line; burst/ally & one-step; evidence KPIs1/2/6/7 plus Classic gate. Rollback one flag and corresponding coherent artifact, do not persist new mutable flags in save. Risk high in script order and manual control, so stage only after Shadow A/B.

### Волна 3 — ролевое поведение врагов и MR-inspired design
[ГИПОТЕЗА] Flags proposed EnemyRole=0, BoundedPosition=0, SceneRules=0, ManualPartyControl=0 (separate project). Reuse gl_pbs_ai bounded re-rank and gl_uwe_range optional movement; LastStand remains terminal owner. 
- Role-aware action selection using actual NPC weapon mode/skill/personality, no extra ammo/hit/AP, no mandatory fallback sidearm. Use existing native path and candidate list, no full squad planner.
- Avoid excessive kiting, cautious movement only when beneficial and candidate known. Cover/night/burst heuristics with caps, different enemy proficiencies, retreat/surrender if appropriate; animal role not new universal group strategy. Boss-specific script veto stays above all.
- MR-inspired approach: explicit scene state/override, distinct role profile and narrative actor. No copying bytecode/GVAR/team/PROTO_FLAG. Temporary support or role coordination only per map, with exit/reset tests; avoid repeat/infinite help.
- New optional manual control is separate design/review, not required for release, opt-in and off by default. Need separate tests changes of active actor, inventory, AP/perks, transition/save/load/UI, scripted temporary party/hostility and rollback.
- Tests: eight A/B pairs including alternate Classic, small/large encounter, difficulty unchanged, p95 bounded, no forced attack of neutral or hero from generic script, preserve boss scripted phase and retreat; before approval no implementation. 
[ГИПОТЕЗА] Recommended order: test oracle + observation → coherent legal action/mode quotes → companion movement/lock → opponent role → authored scene experiments. Do not mix with unrelated quest law, release distribution or patch publishing.

## 9. Семь вопросов владельцу перед написанием кода
1. Темп: тактика с разумным ограничением манёвров или максимально осторожные враги, которые долго прячутся? **Рекомендую** первый вариант: +15% потолок длительности боя как стартовый KPI, без бесконечного кайта.
2. Приказ спутника и выбранное оружие: сохранять всегда, пока действие возможно, либо разрешать временно брать более выгодное оружие? **Рекомендую** сохранять ручной lock, отклонять опасный/невозможный выстрел, без автоматического изменения приказа.
3. Бегство/сдача: оставить мораль и возможность ухода разными у типов врагов или делать всех до конца агрессивными? **Рекомендую** исходную разницу, сохранить LastStand/сдачу и сюжетные запреты, не героизировать всех.
4. Гранаты, стимы, редкие патроны: расходовать строго по необходимости или позволять сильным противникам активнее пользоваться запасом? **Рекомендую** только реально имеющиеся предметы, адекватное состояние HP и осторожность; элита может иметь другой профиль, без бесплатных ресурсов.
5. Лежачий противник: учитывать обычное KD/KO как тактическую возможность, но не добивать защищённого 1HP спутника автоматически? **Рекомендую** да, не расширять невосприимчивость на всех.
6. Ручное управление персонажами как в MR: отдельный optional feature или отложить? **Рекомендую** отложить до стабилизации самостоятельных напарников; mode OFF по умолчанию.
7. Подтверждение внедрения: сначала 80/20, чистые наблюдения и адресные механики, затем партия и только потом сложные роли? **Рекомендую** три независимые волны, переключатели и откат, release hold до проверки, без вмешательства в Classic.

## 10. Источники и итог
[ФАКТ] Локальные пути выше относительны к репозиторию; S/T расшифрованы в блоке2. Открытый эталон CE: https://github.com/alexbatalov/fallout2-ce/blob/e97087b/src/combat_ai.cc, https://github.com/alexbatalov/fallout2-ce/blob/e97087b/src/combat.cc, https://github.com/alexbatalov/fallout2-ce/blob/e97087b/src/item.cc — сравнение, не подмена TeamX. Версии MR https://github.com/Tygernoot/fo2-mutantsrising/releases/tag/v1.0.2 и /v1.0.3 — release notes, проверены выборочные байты не всего ZIP. 
[ФАКТ] Сверка шести проходов: локальные actual winner/INI совпадают у native, modes, companion; enemy подтверждает independent VFS/AI; modes и companions перекрёстно сверили positive lock/THROW/downed guard; QA совпадает с companion (0 side1) и modes (I51 zero attacks). MR локальные counts/AI/party hash подтверждают предварительный выборочный анализ. Основной архитектор независимо сверил исходный SHA, live SHA, контрпример shadow, модель AP и итоговый статус. Не объявлять весь MR декомпилированным до исходников; статическое исследование всех INT + разбор конкретных сценариев и функций соответствует доступным свидетельствам. 
[НУЖЕН ЖИВОЙ БОЙ] Технически выявленные ограничения не равны подтверждённым проблемам движка. Особенно: новый I51 пока не содержит реальных атак и любой текущий вывод о частоте ошибок party неизвестен. Игра и лаунчер не запускались, ничего не исправлено/не опубликовано. Кандидат не утверждён для release. 
[ГИПОТЕЗА] Главная ценность UWE — не добавление второго AI engine, а адаптация решений к уже имеющимся игровым механикам. MR демонстрирует приоритет сценарного состояния над обычным пакетом, не доказанную универсальную боевую модель. Это и следует переносить как принцип, а не .int.

### Приложения и контрольные суммы
[ФАКТ] Материалы, сохранённые в Agent_Bridge/AI_Overhaul_20261231/:
- ai_packets_live.csv — 202 пакета UWE, 553 direct PRO; SHA dc5160d4e54e81c86effe4083c5d1840eeae38e1ecf5df04e8ee0cac73b64f14.
- MR_102_local_script_index.json — 1 229 INT, хеши и процедуры, 1 731 595 Б SHA879ce1ef22d7e595f43c206e5fbb5b8cf771624b8d951dc87895e7a08ba71402.
- MR_102_local_function_sites.json — 11 028 sites, 1 930 583 Б SHA1f9e29c13e53330d07b268b9adfd0806c92f7d486232ca24829801989a073714.
- MR_102_local_critter_profiles.json — 602 PRO, 191 AI, 27 party, 321 519 Б SHAfe2bff01c0a99ed92693d08e1f3e76ef2245f8161dba8f8f43fbcd6d2c60b668.
- ap_options_model.csv — расчёт 12 сценариев, не engine trace. 
- analytics_pages.csv — идентификация сырых входов (без самих логов).
- source_hashes.csv — хеши обязательных текущих исходников, сверка при следующем аудите.

[ФАКТ] Контроль неизменности: повторно вычислено SHA256 для 1049 игровых файлов (.ini/.ssl/.int/.pro/.lst/.msg/.dat/.dll/.exe, <200MB, без Backups/Savegame/UWE_Analytics), общий объём 1129098935 Б; 1049/1049 совпали, новых/пропавших нет. Master.dat/крупные архивы и root version.json/mods_order/fallout2.cfg проверены по размеру и mtime (без изменений); для двух конфигов и порядка выше есть SHA. Не заявляется полный побайтовый охват сейвов, всех медиа и крупных архивов: они не изменялись командами аудита. Git tracked status после чтения неизменен; добавлены только разрешённые документы/таблицы. Никаких изменений игровых файлов.



### Дополнительная проверка всех боевых реплик (блок 4)
[ФАКТ] Проверены все 202×12=2424 диапазона run/move/attack/miss+8 зон: 0 отсутствующих полей, 0 обратных/отрицательных границ. RU и EN по 3817 уникальных ID, дублей0. {40177} Sulik присутствует по одному разу, закрыт статически. Четыре отсутствующих ID одинаковы RU/EN: #145 Crazed Robot (AI.TXT:865), run=10100, miss=10160; #146 Rat God (:6871), run=10000, miss=10060. Оба chance30, run_away_mode=never, 0 прямых PRO; run редко достижим, miss потенциально достижим при динамическом назначении. Не объявлять намеренными sentinel: значения положительные и шанс ненулевой. Вик #57 :6307 chance25, run2200..2219, miss2260..2272, все диапазоны полны; #3/#4 не входят ни в один стандартный диапазон. [НУЖЕН ЖИВОЙ БОЙ] Воспроизвести #3 с actorUID/packet и проверить динамические назначения #145/#146; не добавлять придуманные строки.

### Воспроизводимость приложений
[РАСЧЁТ] ap_options_model.js, 4846 Б SHA57129ebde8f42d0f2b06fdde2ac18de63feb9a083a7bf6d0db20eda14e1ffc97: чистая модель без доступа к игре и без случайности, выполнена отдельно в JS, 12/12 строк согласованы с таблицей, sentinel AP01 mixed vector и AP06 reload boundary PASS. Запуск node ap_options_model.js на доступном Node, локальный runtime не заявляется. CSV sha5642992f399339ef65bcc6cd60721998fa63c9dac882bcaf915520999b93389f (1943 Б), analytics_pages.csv SHA4a816cfe37d01ef63bfe85d5cfb712cb9a3fe9fe60c3cb535bf4190b6dc3cfa2 (1860 Б), source_hashes.csv SHAc93718ab5eb0cacd03fc369adca9010115d7c688603288149a46bde2a480ca88 (1516 Б). Повторное чтение Markdown: 358 строк ожидаемых данных совпали, только дополнительная пустая строка на конце; этот последний раздел добавлен после сверки, затем контроль SHA и заголовков.
