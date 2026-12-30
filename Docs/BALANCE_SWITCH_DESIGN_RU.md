# Переключатель боевого баланса UWE / классический EcCo
## Независимый инженерный аудит и проект 1.1.4

**Статус: [ТОЛЬКО ПРОЕКТ · БЕЗ ПРАВОК ИГРЫ].** 28.12.2026 UTC / 29.12.2026 МСК. Рабочая ветка Gameplay, текущий JOINT. Этот документ не является патчем, разрешением на сборку или выпуск. Игра, лаунчер, verify_engine_launch.py, Git не запускались. Сейвы владельца не читались и не менялись. Код, DAT, INI, порядок, checksums и установщик не изменялись. Шесть независимых агентов Astra 6.2/ultra (6.3 не запустилась на данной учётной записи) и повторные проверки координатора.

## 1. Вердикт владельцу

Да, переключатель реализуем. Загружать заново всю игру и начинать новое прохождение ради него не требуется по формату проверенных предметов; подтвердить это для реальных сейвов надо игровым тестированием. Переключать между запусками, после сохранения вне боя.

Решение: выключать только авторский боевой архив combat_ballistics.dat строкой в списке модов. Он остаётся на диске. Общие исправления EcCo, квесты, лечение, управление напарниками, экономика, NPC и настройки должны остаться. Не выключать Phase3 и AP fix целиком. Старые каталоги пресетов не копировать.

Но простой A пока восстанавливает только классическую **баллистику**, не весь бой: отдельный RPG26 всё ещё даёт бонус Харизмы, стойкость Выносливости; в INI EcCo есть настройки UWE. Предлагаю вариант **A+**: переключение архива, перенос независимых текстовых исправлений в общий слой и отдельный флаг CH/EN, не затрагивающий книги. Название «Классический EcCo» с честной подписью «Боевые правила EcCo, общие исправления и остальные настройки UWE сохранены». Это не чистая историческая сборка EcCo. Если нужен именно 1:1 старый EcCo, сначала согласовать и восстановить проверенные исходные боевые параметры отдельно: A/B/C этого не делают. До этого можно обозначать A как «Баллистика EcCo».

**Вынести в 1.1.4.** В 1.1.3 не вносить новый переключатель и не откатывать действующий JOINT. Завершить имеющийся выпуск и приёмку отдельно. Сейчас NEXT_PATCH.md: OPEN, TARGET_VERSION 1.1.3, RELEASE_HOLD YES; FIX-198-JOINT и DELIVERY TESTING. Только владелец релиза решает, когда снимать HOLD. Уже устаревшие EXE, ZIP/stage по отношению к живому JOINT нельзя считать готовыми на основании этого аудита.

## 2. Основание и воспроизводимая идентификация

Мастер: E:\FALLOUT Ult pjt. Живой: E:\Games\Fallout2_Ultimate\Fallout2_Gameplay. HD = отдельный профиль Canon, не альтернативная конфигурация EcCo. Прочитаны AGENTS.md, GEMINI.md, NEXT_PATCH.md, Fallout.md §0 (не весь журнал), целевые части PATCHES_REGISTRY.md, локальные навыки modder и engine-audit. Project rule: VFS bottom wins, loose DATA выше списка; sFall 5.1.5.1, GVAR 0..790, имена sfall globals <=8 ASCII, RU CP1251/EN Latin-1, сохранение LipTag.

| Живой файл / контрольный вход | Байт | SHA-256 |
|---|---:|---|
| mods/combat_ballistics.dat | 108741 | eaedfd5fbf8cbf56643114ea4e9c45fd92625466298c8d2b5ce52a725841d5fb |
| mods/combat_ballistics.ini | 4652 | 9c5aeaeb8617ea16eee3564d8ba6170a23dae5e7fdee9626ce001b44e631d631 |
| mods/qa_balance_phase3.dat | 30067 | ac85f0e1ffdb0894d8bf334214cd70af2cc6a4e44dfc921b624675ef3a06a8c0 |
| mods/qa_ecCo_apcost_fix.dat | 3449 | 2248796110f9ea68e3ae1ecc98d75661a8dcf40f67a6f47dace7c26eedcd3421 |
| mods/rpu_y_ecco.dat | 1748018 | 881ab66428ad48a1226b40726d6e7913774d03d0ae7012a00493aeedd3160019 |
| mods/ecco_top_compat.dat | 271972 | 2f0440523b2eae8c1f3252ee0430981e92163db82c31712e3f046679fa3c2f98 |
| mods/qa_medicine_nagor_revive.dat | 56869 | 9ed82557a2592a8003c606ad39aa5506c1ca9cb225f23e2f196d9b9bcdc973a7 |
| mods/party_equip.dat | 5368 | 96b5fb5f991f4eb14f7a0015325ac1a513e87ef728f447c09de892aaffcaf31e |
| mods/dynamic_theft.dat | 25592 | d9fa7f5a16be7d065bd655630b14f22d043801cb92d17403ea3a61430cb4b8e3 |
| mods/turn07_gameplay_fixes.dat | 279821 | d70edb6a216b903b947fdde2247a848cda0c9c9fb21dab814a791e627449438c |
| mods/mods_order.txt | 2042 | 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f |
| корневой checksums.json | 22543 | bf1171cc9eae0aab88e748ca8f4d509cbd3fd688cd41a4f180ea7f4e68df7719 |
| ddraw.dll (TeamX sFall 5.1.5.1) | 1832960 | 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22 |

NEXT_PATCH.md SHA 3c295ebcedd023a4ea7826dabf76b4f8e848d9296ed4df280ccb316bf1288e8b. Мастер main.py SHA 192ded07038d682d5f89fee3ca7c4e8b3f75e3af8c767f3a7240bcc1b82b655e (151958 B); копия исходника в игровой папке 141607 B, SHA 4c2f8aaf667f…; это не идентификатор упакованного EXE. Мастер updater.py SHA f9d690fc0cf16c11d5da64a966cb2d7be9d5d4252f1a27c99af3f3f47efe8394. Проверки ниже привязаны к этим входам; при изменении файлов другими чатами пересверить.

VFS считали по действующему списку (43 активных слоя, 78 CRLF-строк), с поддержкой DAT2 **и каталогов с суффиксом .dat**; четыре таких каталога, не считать отсутствующими. Проверены loose DATA и источники всех 23 объединённых путей трёх рассматриваемых архивов, без одноимённых файлов в DATA. Список: L29 rpu_y_ecco, L40 ecco_top_compat, L51 AP fix, L54 Phase3, L66 medicine, L78 combat (последний). История загрузки в существующем sfall-log.txt согласуется с порядком, не является новым игровым тестом.

## 3. Все изменяемые ресурсы (точное сравнение)

### 3.1 Девять PRO: классический -> UWE

Все 9 получают fallback из rpu_y_ecco.dat, НЕ из ecco_top_compat.dat. Восьмёрка оружий 122 B, патроны 81 B, PID и тип ровно те же. Поля BE по схеме Agent_Bridge/Balance_Master_2026/ANTIGRAVITY/build_stage0_snapshot.py:256–296 и tools/deep_balance_audit.py:122,163–166. В таблице не калибровочные предложения, а уже существующие игровые данные двух режимов. Offset = последний байт поля, десятичный 0-based.

| PID / предмет | Единственные изменённые байты, EcCo -> UWE | Поля |
|---|---|---|
| 45 Throwing Knife | 64: 6→8; 68: 10→12 | min/max урон |
| 94 Shotgun | 68: 28→26; 76: 16→24; 80: 7→16 | max урон, дальности 1/2 |
| 95 12 ga. Buckshot | 76: 8→5; 80: 5→4 | множитель/делитель урона патрона, 8/5→5/4 |
| 242 Combat Shotgun | 64: 15→14; 68: 30→26; 76: 16→26; 80: 10→18 | min/max, дальности |
| 268 H&K CAWS | 76: 22→28; 80: 14→20 | дальности |
| 350 Bozar | 76: 50→40 | дальность 1 |
| 354 Pancor Jackhammer | 68: 40→38; 76: 18→24; 80: 12→18 | max, дальности |
| 385 Sawed-Off Shotgun | 68: 32→30; 76: 7→16; 80: 5→12 | max, дальности |
| 639 Piston Spear | 64: 12→16 | min урон |

В этом наборе **нет** изменений магазина, калибра, ammo PID, размера пачки, веса, типа или AP-полей. Магазины 94/242/268/350/354/385 = 2/9/9/5/10/2; 45 и 639 без магазина; пачка 95 = 10. У PID639 нет ресурса в master.dat, поэтому EcCo DAT должен оставаться установленным. Смена режима не удаляет PID. Это сильное статическое основание совместимости, но не сертификат работы со сторонними модами или сейвом в бою.

### 3.2 Три INT + пять MSG (вместе с PRO = ровно 17 ресурсов combat DAT)

| Ресурс в combat DAT | Поставщик/хеш в UWE | Поставщик после A | Что сделать в 1.1.4 (не сейчас) |
|---|---|---|---|
| scripts/gl_combat_ballistics.int | combat; 129090 B, 0fc3acbdb9e1b099… | отсутствует из списка модов | переключать весь DAT; хуки CB, V3.2 JOINT, укрытия V2, ночь, стойка/манёвр, инициатива, CQB, спад дробовиков, AI-A отключаются совместно |
| scripts/gl_pbs_ai.int | combat; 5468 B ac4524f71aa290… | Phase3 82ac3d922b43… (EcCo 713470c7b5b5… ниже) | вернуть исправленный классический AI, не оставлять урезанную CB-версии |
| scripts/gl_pbs_critical_table.int | combat; 16660 B a712e20f00edfe… | EcCo 2d1284f24589… | B4 и дополнительные эффекты выключены; родные critical/drop fixes остаются |
| text/english/game/combat_ballistics.msg | 532 B | нет | оставить в переключаемом слое |
| text/russian/game/combat_ballistics.msg | 518 B | нет | оставить в переключаемом слое |
| text/english/game/pro_item.msg | 81025 B | top_compat | **общие** исправления Min ST 3 ID, вынести в общий актуальный текст |
| text/russian/game/pro_item.msg | 85325 B | top_compat | то же CP1251 |
| text/russian/game/combat.msg | 32303 B | rpu_russian_uncensored.dat (каталог) | **общий** языковой фикс 6 строк, вынести из переключаемого слоя |

Независимая сверка pro_item.msg: ключи 2201 / 35301 / 39701, одинаковые изменения RU/EN (4→5, 5→4, 3→6 соответственно), без новых ключей. Это НЕ описания девяти переключаемых PRO. Корректные требования Strength в действующих EcCo PRO PID22,353,397 всегда 5,4,6; этих трёх PRO внутри combat DAT нет. Значит откат текста давал бы неверные требования в классическом режиме. В RU combat.msg только 1111/1112/1211/1212/1271/1272 («лапу»→«руку»), 802 ключа в обоих состояниях. Сохранить только эти 12 изменений значений (3+3+6) в соответствующих текущих общих языковых файлах и при наличии локпаков в их актуальных победителях; не копировать весь MSG поверх более свежих локализаций. Сверить ID, LipTag, кодировку и hash неизменённых строк. EN combat.msg здесь вообще не заменяется. После переноса обе версии могут иметь одинаковые общие MSG по VFS; надо пересчитать все хеши, не пользоваться текущими хешами как будущими.

### 3.3 Phase3 и APCost: почему нельзя отключать целиком

| Ресурс | UWE | A+ | При экспериментальном B | Классификация |
|---|---|---|---|---|
| qa_balance_phase3.dat::gl_pbs_ai.int | перекрыт combat | 82ac3d922b43 | EcCo 713470c7b5b5 | исправление оценивания оружия, две правки rank; классический called оставлен |
| gl_pbs_damage_mod.int | Phase3 c041d5a91408 | то же | EcCo | один случайный аргумент вместо двойного вычисления, коэффициент очереди не тронут |
| gl_pbs_craft.int | Phase3 89bee931e012 | то же | EcCo | транзакционное списание, откат, стек патронов, компоненты и разбор |
| gl_pbs_barter.int | medicine eaa68c65c498 | то же | то же, а не оригинал EcCo | Phase3 e4fbb648376f исправлял nested typeMultList и стоимость разряженных приборов; позже перекрыт |
| text/english/dialog/dcsmitty.msg | Phase3 | то же | rpu_russian_uncensored.dat | общие подсказки кузнеца, 113 ключей в обоих |
| text/russian/dialog/dcsmitty.msg | Phase3 | то же | rpu_russian_uncensored.dat | общие подсказки, 113 ключей |
| qa_ecCo_apcost_fix.dat::gl_pbs_apcost.int | AP fix 142b133c2c31 (EcCo 6c966f2d61c1) | то же | при B+AP EcCo | защита расхода ОД и медицинская механика, не просто EcCo багфикс. Сохранить общий режим. |

Атрибуция проверена по E:\Projects\QA_Archive_20261216\Fallout2_QA_Three_20261215\phase3_combat/QA_COMBAT.md:9–10, diff/gl_pbs_ai.diff:17–22, diff/gl_pbs_damage_mod.diff:7–14, phase3_craft/v2/delta.diff:91–303, phase3_economy (nested list/charges), phase3_integration. Хеши реально извлечённых INT совпали с кандидатами. Для AP: PATCHES_REGISTRY.md:266–270, turn_05_codex_report.md:12,23, tools/_pbs_fork/gl_pbs_apcost.ssl:568–575. +0/+2/+4 повторные обычные стимы, reload 3/carry 2, сохранённый med4.stim.v2. Убирать AP fix ради боевого пресета без отдельной миграции состояния лечения нельзя.

Смитти: dcsmitty.int остаётся актуальный из top_compat (5e2068a51857) во всех A/B. При B RU 810 теряет точные 10 МЯ/20 МЭ и возврат инструмента, EN 810/820/821/822/840 отличаются; старая 821 без суммы $750. Не доказано, что дерево сломается, но связность подсказок и сделки уже ухудшается. Поэтому B отклонён.

### 3.4 Остальные слои/настройки: остаются в обоих режимах

| Путь | Политика | Причина |
|---|---|---|
| rpu_y_ecco.dat, ecco_top_compat.dat | не трогать | базовый EcCo, актуальные квесты, AG-01, навыки и диалоги |
| ecco_config/combat.ini | не копировать назад; общие значения сохранять по scope A+ | действующий конфиг FIX-86/87, called_tweaks=1, called_freq_mult=0.7, bestweapon, damage, critical, AP, near mod, ammo cost и др.; это уже не чистые заводские коэффициенты EcCo |
| ecco_config/{barter,loot,misc}.ini | не трогать | экономика FIX-96, торговля, кража, честная добыча, лечение, мир, не тема переключателя |
| sfall/{stats,skills,perks,books,drugs}.ini | не трогать | прокачка/сейвы/перки, отдельный дизайн; не откатывать силу/навык уже созданного персонажа |
| mods/rpg_balance_2026.ini + tools/gl_rpg26.ssl | сохранить текущие значения, добавить только эффективный флаг режима в будущей реализации | CH/EN боевые гейты отдельно, BooksLimit остаётся |
| combat_ballistics.ini | сохранить всю конфигурацию в обоих режимах | DAT выкл => она не нужна CB; при возврате прежние настройки точь-в-точь |
| dynamic_theft.dat/.ini, gl_pbs_steal из compat | не трогать | собственные массивы/глобальные флаги, DYN_*, не зависит от CB |
| qa_medicine_nagor_revive.dat, companion_revive.ini, survival_rest.ini | не трогать | med4.down.v1, revive/food/rest, общий бартер; shared COMBATDAMAGE, нужна проверка порядка |
| party_equip.dat/.ini, party_orders | не трогать | PEQ_WPN, выбор оружия, hooks BESTWEAPON/COMBATTURN; проверить взаимодействие с восстановленным AI |
| turn07_gameplay_fixes.dat, gl_laststand, NPC Variety, tactical_encounters | не трогать | FIX-199, NPC и квестовые/технические исправления, не откатывать слой целиком; отличия от чистого EcCo честно отмечены |
| RPU, анимации, интерфейс, talking heads, локализации, wasteland voices, QoL, tray/input/fidgets, HD | не затрагивать | независимые функции, визуал, языковые выборы, профильная изоляция |

gl_rpg26.int SHA f1415f2fa6c1 (из актуального ecco_top_compat), gl_party_equip.int 5b4d180a71b9, gl_companion_revive.int 3990e8397ca4 (совпадает с tools/_e_live_patch_20261225, не старым исходником tools/gl_companion_revive.int), dynamic theft 565ce2a15552. Ни один из трёх первых INT не содержит прямой ссылки на combat_ballistics, но shared hooks не гарантируют отсутствие взаимодействия. gl_rpg26.ssl:80–106,211–271,280–315,398–417. Живой General, CharismaLeadership, EnduranceResilience, BooksLimit все Enabled=1. AG-01 near_mod/arg7 учитывает ожидающий последующий floor CB (253/256); A без дополнительных мер меняет эту цепочку, не означает 1:1 EcCo. Для A+ ввести эффективный gameplay mode в новом ключе [BalanceMode] ClassicCombat в mods/rpg_balance_2026.ini (политика: отсутствует=0, 0=UWE, 1=classic), читаемом gl_rpg26 на game_loaded: при 1 принудительно не регистрировать CH TOHIT и EN COMBATDAMAGE, не менять пользовательские [CharismaLeadership]/[EnduranceResilience] Enabled и [BooksLimit]. При UWE в точности восстановить исходное поведение из пользовательского INI. Конфиг и order коммитятся вместе. Это проект, не написанная правка. Проверить взаимоотношение CH/EN с общей медициной, обычным EcCo и текущими FIX. Не отключать весь gl_rpg26 или менять books counters.

Если владелец хочет строго оригинальные *все* боевые коэффициенты EcCo, потребуется отдельный проверенный узкий ключевой diff ecco_config/combat.ini с оригинальным источником/версией и внятная граница medicine/party/перки. Никакого глобального копирования; не менять экономику и уже накопленные характеристики. Точное имя классики и scope утвердить до реализации. Отдельно проверить дополнительные точки (gl_laststand, tactical_encounters) на собственное влияние на бой; они сохраняются как общие UWE-модули, поэтому нельзя рекламировать 100% идентичность оригиналу.

## 4. Почему Enables недостаточно; сравнение архитектур

**C (общий Enabled=0): отклонить.** В действующем gl_combat_ballistics.ssl вообще нет существующего единого полного мастер-флага. L227 читает called_tweaks из ecco_config/combat.ini; L2994,3001–3005 регистрирует ATTACK_PHASE, TOHIT и COMBATTURN независимо от отдельных UWE-переключателей; L650/1270/2082 вызовы called. mt_on L2983 при v32_on + cv2_algo==2 + PlaytestMove.Enabled; L2985–2990 временные карты, 2991–2992 MOVECOST/CALCAPCOST. Изменённый gl_pbs_ai.ssl:2–5,132–137 регистрирует лишь BESTWEAPON, called-логика перенесена в CB. Если только выключить CB глобальным return, оригинальный обработчик TOHIT/COMBATTURN не вернётся. Phase3 candidate gl_pbs_ai.ssl:73–116,162–174,318–321,326 подтверждает: классический called включается при called_tweaks=1, а исправление затронуло оценку оружия, не called logic. B4 в gl_pbs_critical_table.ssl:249–253/424–443 можно гасить отдельным AimedLimbCritTableEnabled=0, но это не выключает все UWE-изменения и не возвращает обе INT к EcCo. PRO не читают Enabled. A/B сменой поставщика возвращают вместе INT и PRO, не пытаются эмулировать прежний код.

**A:** одна строка combat_ballistics.dat ↔ ; combat_ballistics.dat в исходной позиции. Самый малый, обратимый способ. A сохраняет Phase3+AP. Недостатки A: текстовые регрессии из §3.2 и остаточные CH/EN (plus текущие общие INI). **A+ выбран:** A плюс общий текст и отдельное эффективное отключение CH/EN, без изменения внешней схемы сохранений. Если нужно только «баллистика EcCo», CH/EN можно оставить по отдельному согласованию, тогда это именно A + общий MSG.

**B:** выключить ещё qa_balance_phase3.dat; отвергнут: полезные фиксы damage/craft/AI/Smithy потеряются, barter всё равно из medicine. Вариант B+AP ещё хуже: теряется дополнительная логика лечения и сохранённый счётчик. Архитектура «common vs variant» возможна, но Phase3 не нужно дробить ради A+: смешанные общие тексты из combat перенести точечно, все боевые три INT и девять PRO остаются в переключаемом DAT. Не выносить отдельные PRO в loose DATA.

**Проверка фактического sFall 5.1.5.1:** живой ddraw.ini:43–65/646 описывает список, комментарий ; / # и bottom wins; fallout2.cfg:48,56 указывает master_patches/critter_patches=data; активных PatchFileXX нет. Локальная upstream реализация E:\Projects\Fallout2_DevKit\repos\sfall\sfall\Modules\LoadOrder.cpp:268–287,321–396: скан всех *.dat только при отсутствии TXT, затем читаются валидные строки; отсутствующую строку не подхватывает заново при наличии читаемого TXT. В установленном TeamX DLL агент независимо проверил развилку чтением байткода: RVA 0xDF90C..0xDF930 сначала открывает mods_order.ini, при отсутствии разбор TXT (0xDF450); успешный TXT (0xDF690) обходит автоскан (0xDFD3D..0xDFD42, выход 0xDFFEF); ;/# парсер 0xDF512..0xDF54A, пустые пропускаются 0xDF58C..0xDF590. Активного mods_order.ini в текущем профиле нет. Это подтверждает комментарий при существующем читаемом TXT; не утверждать применимость к другим версиям DLL. Запретить переключение при competing INI, активном PatchFileXX на тот же DAT, отсутствующем/пустом/нечитаемом TXT, дубликатах, loose override, неизвестном порядке. Не удалять TXT, не переименовывать DAT; atomic replace, не оставлять окно отсутствия. В UI пути и комментарии ;, не #, поскольку часть наших Python парсеров поддерживает только ;.

### Старые пресеты

В E:\Games\Fallout2_Ultimate\balance_presets\baseline_verified и мастере baseline top_compat 143518 B, 30 entries SHA deb9e9776f87…, теперь 271972 B/43, 2f0440523b2e…. 18 различий по путям (1 старый-only data/quests.txt, 14 новых, 3 изменённых). Среди новых: data/ai.txt, data/worldmap.txt, gl_pbs_steal.int, gl_rpg26.int, EN/RU perk/pro_item/rpg26/skill/stat.msg. Старые mcvegeir.int a3618059330d26 и mcbaltha.int 217bef1e7ea5de равны EcCo-донорам, живые 8ee4fd4399c180/a60b56fc179a9b; dcsmitty.int 3103dbb5f9b6ad→5e2068a51857. AG-01 PATCHES_REGISTRY.md:430,436,441 фиксирует текущий f1415f2fa6c1, в baseline отсутствует. rework_2026 тоже не эталон (игровой 4d2b62e85440, проект dba1b29b8406, live 2f0440523b2e). Не накатывать архивы.

Текущая tools/switch_balance_preset.py НЕ копирует DAT: :19–37,304–364 защищает ecco_top_compat, mods_order и drugs.ini, переносит allowlisted INI-поля, включая мир, торговлю, кражу, SPECIAL и прочие навыки. Это историческая CLI-утилита, не UI main.py; нельзя использовать её широкую проекцию для точечного боевого переключателя. В будущей реализации можно взять только проверенный паттерн transactional update и guards, не запускать CLI и не копировать старые пресеты. release_staging.py:145–149 допускает только согласованные ddraw проекции, не архивные DAT.

## 5. Сохранения: что доказано, что требуется проверить

### 5.1 Статические данные и байткод

Три INT из CB байт-в-байт с standalone_mods/combat_ballistics/scripts. Агент проверил инструкции с границами секций и литералами на основе sslc/gencode.c:61–78,998–1027, opcodes.h; sFall Opcodes.cpp 96–98/175/195–196, CE interpreter_extra.cc:4906–4911. Это подсчёт статических инструкций, не числа игровых вызовов:

| INT | Инструкции | Прямые save_array / get/set_sfall_global / GVAR/LVAR/MVAR | Другие |
|---|---:|---|---|
| gl_combat_ballistics | 32195 | 0 | load_array ×2, fix_array ×19 |
| gl_pbs_ai | 1244 | 0 | нет собственных persistent write |
| gl_pbs_critical_table | 4224 | 0 | нет собственных persistent write |

CB читает persistent массив **владельца медицины** med4.down.v1 (SSL:739,2411); gl_companion_revive:97–100/999 создаёт/сохраняет его, не CB. fix_array не равен save_array в слот: repos/sfall/sfall/Modules/Scripting/Arrays.cpp:312–329,684,743–757. Позитивные контроли: gl_rpg26 get/set sfall_global 2/2 (RPG_BK_A/B, SSL 374–400), gl_party_equip save/load_array 1/1 PEQ_WPN (97–100,553), gl_companion_revive save/load_array 1/1, get_sfall_global 2. AP med4.stim.v2 остаётся. Нельзя очищать эти массивы ради режима, переписывать GVAR, делать миграцию инвентаря «на всякий случай».

Изменения мира остаются: CB:1017–1024 critter_injure, 2755–56/2803–05 движение и расход AP, critical_table:195–210 реальные выброшенные предметы. Изменение боевых правил не отменяет уже полученные травмы, смерти, предметы, прогресс квестов, прочитанные книги и сделанные ходы. Не обещать точное воспроизведение прежнего боя.

### 5.2 Девять PRO и существующие предметы

Локальный исходник fallout2-ce (спецификация, **не тот же EXE**, живой Gameplay sFall): E:\Projects\Fallout2_DevKit\repos\fallout2-ce\src\proto.cc:579–590,670–681 хранит у объекта ammoQuantity и ammoTypePid (у ammo только quantity). object.cc:427,438,449–457,601–623 PID/условная нормализация при загрузке карты, не доказательство автоклампа произвольного сейва; map.cc:1451 saved flag. item.cc:757–793,1594–1608 читает вес/дальность из текущего PRO. loadsave.cc:2445–2464,2585–2601 копирует PRO из списка party_member_pid; в текущем data/party.txt среди 29 записей ни одной из девяти (единственный item 455). sFall LoadOrder.cpp:405–457,466+,757–763 обрабатывает saved party .sav PRO, не все предметы из инвентаря. Enums.h:809,838: object protoID/ammoPID saveable.

Следовательно текущая пара DAT не создаёт переполнение магазина или потерю предмета из-за несовместимого калибра/ёмкости/веса. На следующем запуске должна использоваться изменённая дальность/урон. На чужих локальных PRO или сторонних модах такой вывод не действует. Не выполнять массовый reload, delete, spawn предметов, принудительное обнуление заряда. Проверить отдельно loaded ammo type, альтернативный патрон, количество/пачку, вес, навык и состояние в руках/рюкзаке/контейнере/на земле, у игрока и напарника. Симметрично UWE→classic→UWE и classic→UWE→classic на копии сейва. Не обещать, что смена изменит уже зафиксированную случайность или сгенерированный лут.

### 5.3 Сейв в бою

ddraw.ini:838–844 SaveInCombatFix=1, автор прямо не рекомендует сохранение в бою; sFall LoadGameHook.cpp:198–212 разрешает только ход игрока, полные AP, не потрачен Bonus Move. CE combat.cc:2093–2117,2214+ сериализует бой, очередь и free move. CB mt_states/tiles/ids в game_loaded:2983–2993 создаются заново, mt_clear; :2884–2891 reset state; :1151–1154,2820–2832 сбрасывает временный state и c189_load, :2843–2845 не выполняет sidestep в loaded_in_combat. Другой режим не реконструирует UB/AI ход прежнего режима. Вывод: режим менять **только после сохранения вне боя**, подтверждение в UI; до специального runtime QA не поддерживать смену на сейве посреди боя. Если загрузили боевой сейв в другом режиме, вернуться к прежнему режиму до продолжения или использовать отдельный предбоевой слот. Лаунчер сам не знает выбранный игроком слот; не выдавать кнопку за детектор боя. Future QA строго на отдельном безопасном слоте в начале хода, не отключая SaveInCombatFix; нельзя требовать создать новый боевой сейв после потраченных AP.

## 6. Лаунчер, контроль целостности и транзакция

### 6.1 Источники и модель

main.py:51 prefs <root>/launcher_config.json, :95–113 _when_idle (updater.gate, busy/_updated и is_game_running, installed profiles); :115–132 _preferences; :318–329 выбор voice; :338–408 availability/renderer; :657–665 init/hardware guards, :703–744 launch_profile; :1339–1353 и :1608–1609 save_config/_apply_config; :1774–1777 сохранение preferences. Общий save_config пишет оба профиля, графику, DRS, INI. Для смены баланса нужен отдельный API, не использовать его как побочный эффект.

Проектируемый контракт:
- get_gameplay_balance() → available, mode ('uwe'/'classic_ecco'/'custom'), persistedMode, effectiveMode, reason. HD-only: not_available; legacy single-dir: убедиться в реальном Gameplay и EcCo, fail closed. Новый ключ gameplayBalance в существующем JSON; если key отсутствует и известный канонический UWE order, default UWE. Не сбрасывать существующий JSON/горячие клавиши. Не путать отсутствие ключа с неизвестным модифицированным списком.
- set_gameplay_balance(mode) → structured result с фактическим состоянием. Только строго два значения; не принимать путь/список файлов из UI. Через _when_idle, дополнительный межпроцессный lock на installation root для двух экземпляров, recheck процессов сразу перед commit; ошибка доступа — блокировать. Preview/warning: «Сохранитесь вне боя, закройте игру. Изменится только бой. Уровень, инвентарь и квесты не сбрасываются. Сейвы в бою пока не поддерживаются после переключения». Подтверждение игрока, без скрытого переключения.
- Единая чистая функция renderer (main.py:360–408) для voice + balance, не две конкурирующие операции, которые могут потерять строки. Разрешённые имена casefold; ровно один управляемый entry, сохранять его позицию/имя, порядок незатронутых активных строк, комментарии, BOM/CRLF, отсутствие CRCRLF; известные штатные order canonical CRLF original. При неизвестной локализации, нестандартном порядке или дубликате не стирать ничего: показать custom, backup/preview, предложить безопасную проверку. Не подхватывать все DAT из папки. Наличие отключённого DAT, обеих баз и mode-dependent общего слоя обязательно. Конфликт TXT/INI и loose patch: блокировать.
- Собрать изменения в памяти, сравнить SHA старых файлов перед каждым commit; предусмотреть snapshot/transaction journal/backups/atomic replace mode INI+order+JSON, readback и rollback всех при ошибке; восстановление незавершённой операции до Play; не перезаписывать чьи-то изменения при откате. Не удалять DAT, не трогать HD, сейвы, пользовательские значения.
- Состояние сначала дисковое, потом UI success. Перед Play/после updater единая проверка/синхронизация voice+balance (:657–665,1608–1609,740), не silent overwrite custom. При миграции в новую версию сохранить режим + выбор озвучки. Если файл недоступен/подписи/целостность не проходят, остановить запуск управляемого режима с понятной ошибкой. Не добавлять лишний runtime процесс.
- UI index.html около Gameplay :499–535 (не рядом с переключателем языка); компактная пара «Баланс UWE / Классический EcCo», текущий effective label, описания, warning. HD: скрытая/недоступная панель «Классический RPU, не EcCo». app.js :149–185,404–409,1373,1445–1472,1853 — загрузка state, одно API, debounce/disable, результат/ошибка/rollback, no forced game restart. i18n.js около 252–277 добавить RU/EN понятные описания; mods_data.js только уточнить маркировку/версию, не внутренние FIX IDs. Не переключать музыку/видео, графику или профили. 
- В коде RPG26 добавить mode-guard, регистрирующий прежние CH/EN hooks только в UWE; BooksLimit без изменения; сборка нового INT и compat DAT по согласованию с владельцем этих файлов, 43 существующих записи сохранить + только целевые правки текстов/INT. Если виновником текста является текущий языковой DAT/каталог, исправить там, не дублировать высокоприоритетный полный файл из старого источника. Не затрагивать HD.
- PyInstaller spec launcher_nextgen/Fallout2_NextGen_Launcher.spec:31–33 включает UI, checksums и INI defaults; предусмотреть подписанный шаблон и версионированное сопоставление order. EXE собирать по финальному master; сверять встроенную копию, не существующий EXE по одному имени.

### 6.2 Хеши: статически вычисленная матрица текущего файла

main.py:2210–2242 выбирает root checksums затем _MEIPASS/source, фильтрует установленные профили и legacy direct. main.py:2260–2288 ожидает hash sha256 или voice_variants; непустые personal INI особый случай, **mods_order.txt не INI**, редактирование даёт corrupted/overall error, не Python exception. DAT остаётся валиден (он физически существует). HD SHA остаётся неизменным по причине режима баланса.

Текущий RU/EN voice effective — 2 состояния, «как в игре» = выбор языка текста, не третье. Gameplay ровно 2×2=4, HD ещё 2, для штатной текущей конфигурации. Это не универсальная матрица внешнего 4×4 языкового add-on. Для него учитывать законные активные слои точного комплекта и реальный fallback. Не объявлять сторонний пакет повреждённым, но не выдавать неизвестные хеши за «проверено».

Root и два агента независимо рассчитали те же полные SHA в RAM, не меняя список. Тест renderer на всех 8 Gameplay исследовательских состояниях: 64 пары переходов/обратимости, включая повтор того же состояния; HD 4 пары. 68/68 PASS, exact byte roundtrip. Это только модель работы со списком, не с игрой, не реализация UI. Таблица B/B+AP только для доказательства сравнения, их не разрешать как штатные.

| Профиль, голос, mode | Байт | SHA-256 |
|---|---:|---|
| Gameplay RU UWE | 2042 | 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f |
| Gameplay EN UWE | 2042 | 1271191521060e1f52ffa00a32a4c36538661fa1903101fc608e8311858b2f2b |
| Gameplay RU A | 2044 | 923461577c7e613fe33ae5be49157ff96a8d2cad2f3f414d67e492a9d93766aa |
| Gameplay EN A | 2044 | adce51f37da31c4c3fb76e11e610f59bc0285417e2e4d7a965cfad93dfa7fab2 |
| Gameplay RU B | 2046 | b6c023c7c7b3768f387652a6f9f52530119fc67b6dc8a87f8f3497f58827137c |
| Gameplay EN B | 2046 | 889e6c61790ccc425b9267bd440e6ba0b71a721c60daf0efd2f2f0ac0a15386a |
| Gameplay RU B+AP | 2048 | 6e0d6762aba51d40afba05dd51b401274c04367a8da023bcbb0b3aa7a87eefc4 |
| Gameplay EN B+AP | 2048 | 56ab0acfb4110716f9981fff467718b25f14dded4c20168f463e56887cfbd8a4 |
| HD RU | 1443 | cf5c2ca66040dd2d61d8506b7a3bd6ae4d0d7607285ac8324c825e216ac008ec |
| HD EN | 1443 | ad3c934e1ba11261fc1a39cdb5dd44cfeeb1b25943b82184694915077ee9c61f |

Проект checksums: оставить legacy sha256+size для UWE RU и voice_variants для обратной совместимости (старый клиент), новую именованную карту order_variants с парой mode/voice и sha256+size (в будущем только четыре Gameplay). Привязка к финальному подписанному канону, соответствие фактическому effective mode включая INI marker; не принимать произвольную user-edit как valid, не «лечить» изменённые игровые DAT через самоперезапись hash. Не размывать проверку на все .txt/.ini. Проверить root, bundle, staging, pinned allowlist; size проверять по конкретному варианту, а не требовать canonical 2042 для A. Для стороннего order статус «пользовательский порядок, нештатная конфигурация», отдельная диагностика/preview, проверка DAT отдельно и отсутствие угрозы потери профиля. Понятный статус missing/corrupted genuinely invalid, custom не равен проверенному stock. Для настоящего 4×4 add-on тестировать все 16 реально установленных комбинаций × 2 (если 4×4 доступен одновременно), порядок с сохраняемыми языковыми слоями и correct MSG priority; число уникальных хешей зависит от способов переключения и не обязано равняться 32. В HD баланс не добавлять.

## 7. Доставка и миграция

### 7.1 Почему текущий online/manual/Setup может сбросить выбор

Прямо по живым данным 2042 B и sha 2d0cea6a… vs release_baseline 1.1.0 1869 B, sha 068837f7…. update_scope.py:76–87 personal = профильные INI и mods/*.ini, не mods_order.txt. Поэтому publish_update.py:55–64,187–225 включает отличающийся order в кумулятивный delta. updater.py:576–577/880–975 ставит канонический файл через replace, а migrate_gameplay :718–739 проверяет наличие DAT + merge INI, выбор не восстанавливает. Setup: installer/release_stage/files.iss:269 Gameplay и :1624 HD ignoreversion; release_staging.py:201–211 генерирует это. Ручной apply_patch.ps1 создаёт tools/publish_update.py:234–408,416–447; backup+Copy-Item -Force :288–299 заменяет order. По отдельности ни один текущий путь не гарантирует сохранение режима. Статический вывод, обновление не запускали.

### 7.2 Выбранный контракт будущей доставки

1. **Отделить подписанный канонический шаблон от live order**. Новый эталон installer/release_defaults/Fallout2_Gameplay/mods/mods_order.txt хранится в проекте и встраивается в подписанный EXE вместе с release-version-specific old/new templates и схемой. Если нужно отдельное обновляемое asset, только после проверки совместимости whitelist старого клиента; не вводить путь, который он отвергнет. Предпочтителен уже предусмотренный signed launcher asset, не новый root-файл непонятного происхождения. Старый клиент 1.1.1/1.1.3 получает новый launcher через текущий проверенный маршрут, без перезаписи mutable Gameplay order в online delta. Поскольку между 1.1.0 и 1.1.4 есть новые обязательные слои, новый лаунчер обязан выполнить миграцию списка перед готовностью/Play; просто исключить order из патча **недостаточно**.
2. **Версионированный merge**: old canonical (known baseline), текущий список и new canonical. Сохранять пользовательские voice, mode, дополнительные строки, относительное положение если совместимо, но вставлять обязательные новые слои строго по их позициям; удалять только явно объявленные obsolete entries и только после проверки зависимостей. Неизвестный локпак/неоднозначный merge/дубликат => no destructive overwrite, backup, точная причина, preview/repair; не заявлять обновление завершённым, пока новая обязательная конфигурация не применена. Fresh install берёт текущий canonical UWE. В обновленной установке mode marker и JSON восстанавливаются/сверяются одновременно. При отсутствии prefs определить old order только из известных хешей/структуры; не угадывать. Первое появление настроек A+ на upgrade 1.1.x не должно неожиданно откатывать UWE.
3. **Runtime vs release.** update_scope.py:76–87 отделить canonical artifact от live mutable order именно Gameplay (не исключать все .txt). publish_update.py:_collect_release_delta 187–225, явная проверка canonical и выбранных approved inputs; producer не отправляет mutable live order. source в release_staging.py:97–115 должен использовать canonical в release_defaults, не order автора; check_payload :141–165,186–193 проверяет hash/size канона и все легальные варианты, наличие disabled DAT тоже. Новое имя режима не подменяет подпись; Ed25519, manifest и checksums не обходить.
4. **Auto update.** main.py:57–69 после enlist_config(), но до ready, выполнить merge + атомарную синхронизацию mode и voice/общих INI. updater.py:769–791,810–849,851–877,941–975 snapshot/rollback уже включают launcher_config и mods_order; дополнить config_targets mode INI и transaction manifest, чтобы guard вернул прежние байты и prefs при любом отказе. Мигрировать только установленный Gameplay; HD-only нет никакого create. Проверить authenticated EXE, обновление со старого клиента, fail closed на wrong signature/rollback/recovery, без доступа к ключу в рамках этого аудита.
5. **Inno Setup.** installer/release_allowlist.json: актуальные pins Gameplay order (238), HD order (1591), checksums (2733), EXE, DAT/INT и новых утверждённых общих text assets. Для fresh install canonical order; для upgrade только existing Gameplay order охранять (предпочтительно onlyifdoesntexist в generated files.iss и явно продуманный uninsneveruninstall для пользовательских настроек, не глобально), после установки новый лаунчер применяет migration, не перетирать пользовательский выбор. installer/setup_script.iss:104 include regenerated, :16 версия; не редактировать generated include руками. Для HD сохранить текущую логику. Удаление установки/сейвы отдельная политика, не менять в этой задаче. Не добавлять личный launcher_config.json, сейвы, Backups, logs или абсолютные пути в распространяемые артефакты. Согласовать изменения с release owner.
6. **Ручной ZIP.** Генератор _manual_patch_ps1 (publish_update.py:234–408) и _write_manual_patch_zip :411–447, а не правка сгенерированного файла в архиве. Backup prefs/order/marker, сохранить режим, не доставлять mutable order как обычный payload; или реализовать точно тот же migration core, или обязательный первый запуск обновлённого лаунчера (до прямого запуска EXE игры) с понятной инструкцией. При ошибке rollback. Если ручной вариант не покрывает этот сценарий, не выпускать как совместимый. 
7. **Релиз.** После отдельной разработки обновить Docs/PATCH_INPUTS.json, NEXT_PATCH, PATCHES_REGISTRY и CHANGELOG по реальным результатам, staging pin и новый EXE. Любой sync Git только отдельным согласованным действием; сейчас LOCAL_ONLY, Git не трогали. Подписание/публикация требуют самостоятельной приёмки и владельца.

## 8. План тестов (будущая приёмка, не выполнено сейчас)

| Gate / проверка | Критерий PASS |
|---|---|
| Единый renderer | 2 voice × 2 balance штатных Gameplay, 2 HD; оба направления, idempotence; точный canonical bytes, CRLF/BOM, нет дублей, все сторонние строки сохраняются; miss/corrupt/double entry и conflicting INI fail closed, отсутствие DAT не включает auto-scan. Фактические варианты текущего файла выше проверены только в RAM. |
| VFS | эффективные 17 ресурсов + общие 12 текстовых правок; nine PRO fields/identity и MSG language/LipTag; Phase3 AI/DMG/Craft/Smithy и AP сохраняются; HD ни одного EcCo слоя. Проверить collision при всех разрешённых language selections, включая установленный 4×4 addon. |
| Static engine audit | tools/engine_full_audit.py в изолированных профилях, режим-aware deep_balance_audit.py: текущий :128 ожидает UWE PID242 14/26/26, после A верный EcCo 15/30/16, не менять expected на заведомо неверный. Для классики отдельный утверждённый expectation и режимный schema; 0 новых FAIL, отдельно фиксировать прежние warnings. audit_gvar_strict, скомпилированный INT и SOURCE↔DAT hash, no duplicate global scripts, both profile parity. |
| Математика и хуки | UWE равен JOINT без новых отклонений (historical R2, night, P2, AI-A, movement); classic получает исходный Phase3 called/AI, EcCo native TOHIT/DAMAGE/crit, нет B4/CB/mt/Cover. CH/EN gate и BooksLimit, AG-01 (оба hook orders и near_mod floor), AI party BESTWEAPON/COMBATTURN, revive COMBATDAMAGE, medicine counter; вызовы не дублируются. |
| Реальные сейвы | Только после отдельного разрешения, копии, ни один личный слот не заменять. На раннем/среднем/позднем прогрессе UWE→classic→UWE / classic→UWE→classic вне боя; полный/полупустой/пустой магазин, loaded alt ammo, stack PID95, вес, PID, рука/рюкзак/контейнер/земля, player/companion; follow-up карту/переход/сейв/перезагрузку. Нет missing object, сброса ammo, crashes, изменения квестовых флагов/счётчиков. |
| Бой | Созданный тестовый предбоевой слот; отдельно безопасный боевой слот начала хода, не отключать SaveInCombatFix; проверить загрузку обеими ветками и recovery. Если runtime crash/расхождение, запретить переключение на боевых сейвах, не объявлять их поддержанными. |
| Смитти/квесты | EN/RU 810/820/821, $750, инструмент/возврат/ремонт; Вегейр и Бальтас, AG-01, FIX-199 KO/flee и NPC variety, сохранение party lock и оживления напарника; нет потери сообщений. |
| Launcher transaction | Gameplay-only, HD-only, both, legacy direct; работающий game/launcher update/process check unavailable, отказ доступа, сериализация двух UI/экземпляров, power-loss между writes, compare-before-commit и rollback; preferences, hotkeys/settings/voice неизменны, UI не показывает success до readback. |
| Checksums | Canonical и все *ровно* одобренные варианты, size/hash и mode marker, unknown order custom not OK, missing/corrupted DAT fail, no modified checksum trust; root and bundle parity; tamper/version mismatch fail closed. |
| Доставка | Тесты tools/test_release_stage.py, test_update_signatures.py, test_updater_resume.py, test_update_self_swap.py, test_update_loopback.py; дополнить 1.1.0/1.1.1/1.1.3→1.1.4 (старый клиент, новый EXE, known/unknown local order), повтор, crash before ready, rollback exact bytes, online/manual/Setup fresh/upgrade. Проверить внешнюю подпись/manifest без отключения защиты; no release unless tests + owner approval. |
| Release gate | 1.1.3 не меняется этой задачей. Отдельный 1.1.4 только после игровой приёмки, signed staging с совпадающими hash/allowlist, review всех сохранений/локализаций. |

### 9. Кто что проверил: шесть независимых направлений

1. DAT/PRO/VFS: все ресурсы, побайтные различия, fallback, все три текстовых группы, старые пресеты, установленный sFall load order branch.
2. Hooks и Phase3/AP: исходники, архивные кандидаты/хеши, called restoration, B4, RPG26 и независимые тексты, медсчётчик.
3. Сохранения: прямой instruction scan трёх INT, позитивные контроли, CE/sFall как источники, предметы и SaveInCombatFix.
4. Launcher: master/live source различия, UI/API, voice/render и checksums, штатная матрица.
5. Update/release: online/manual/Setup, canonical vs mutable, rollback, подпись, old client compatibility gates.
6. Dependencies/regression: общие модули, Smithy, RPG26, старый baseline и patch board. Координатор независимо воспроизвёл SHA и 68 пар roundtrip в RAM, проверил actual Min ST PID22/353/397 и исходники, не заимствовал необоснованные предположения.

**Итог:** A+ технически обоснован, но проект до реализации. Сохранение общего EcCo fix stack важнее буквального выключения всех UWE DAT. 1.1.4 после отдельной приёмки, 1.1.3 не задерживать этой функцией. Ни один тест реального запуска не проведён по прямому запрету владельца. Подлинные результаты предыдущих тестов FIX-198-JOINT в существующем журнале не переименовывать в приёмку нового режима.

### 10. Финальная проверка границ задания

До/после сверены SHA-256 81 пути (файлы живого Gameplay mods, checksums, целевые исходники лаунчера и инструментов, AGENTS/NEXT_PATCH/Fallout). 80/80 защищённых путей совпали, единственное различие в существующих файлах - разрешённая вставка 598 B в Fallout.md §0, строка 21 (old 84d878c442d6..., new 6ab500cecc23...). Новым файлом добавлен только этот документ. Не утверждаем сплошное хеширование всех вложенных каталогов и всего диска. HD order проверен как отдельный неизменяемый целевой профиль; его режимы исследовались только в памяти. Git, игра, лаунчер и тест запуска не использованы. Статус LOCAL_ONLY.
