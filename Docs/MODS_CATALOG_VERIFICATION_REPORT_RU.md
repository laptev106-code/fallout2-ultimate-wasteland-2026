# Fallout 2: Ultimate Wasteland Edition (2026) — проверка всех 56 карточек каталога
**Статус: ЗАВЕРШЕНО, 56/56 карточек, 6/6 независимых агентов.** 29 декабря 2026 г., снимок 05:15–05:24 UTC. Аудит только чтением; живой запуск не выполнялся. Результат относится к локальной dev-сборке на E:, не автоматически к публичному релизу.

## 1. Сводка для владельца

| Итоговый вердикт | Количество |
|---|---:|
| Работает полностью по проверяемой статике | 6 |
| Работает частично | 9 |
| Описание устарело / неточно | 30 |
| Не работает / выключен целиком | 0 |
| В планах: не включён | 5 |
| В планах: часть уже в игре | 6 |
| **Всего** | **56** |

**Главное:** 0 полностью неработающих карточек по статике не означает 56 работающих модов. 11 карточек в планах, из них 6 имеют отдельные готовые компоненты или используемую основу, а 45 заявлены active/testing/experiment. У 30 описание и/или числа на деле не совпадают с текущей поставкой либо недоказуемы. Из 9 частичных некоторые отключены настройкой пользователя, это не обязательно дефект. Шесть «полностью» означают подтверждённые доступные статические утверждения, а не проведённый плейтест. Никаких балансовых формул по этому аудиту не предлагается менять наугад.

### 10 наиболее существенных находок
1. Текущий локальный EXE: 56 карточек, фактический опубликованный кандидат 1.1.3 в локальной папке Updates: 54. Отсутствуют карточки стойки/ночи и переключателя в старом UI. Версия 1.1.4 в работе; не рекламировать её как уже выпущенную. Это не доказывает отсутствия самой ночной механики в опубликованных DAT.
2. У HD неверное имя ключа Ctrl: ItemMoveSkipDragKey; установленная TeamX DLL читает ItemInstantMoveKey, при отсутствии использует Shift=42. GP задаёт Ctrl=29. Исправление конкретного ключа, потом ручная проверка обеих клавиш.
3. Автодвери включены, но GP отключает мод сохранения всего инвентаря при гибели. EcCo даёт свои условия. Нельзя обещать нулевые потери. Реальные лекарства сокращены на 65%, не 55%.
4. «248 голов» = 248 записей heads.lst, 246 различных префиксов, служебные записи и дубли. Не 248 подтверждённых индивидуальных NPC и не полная речь. 241/242 пар LipTag у Сулика, отсутствует slk10b; у Троя/Мирии ряд тегов без совпадающих ACM путей.
5. 89 файлов Кэссиди суммарно, не на каждый тип брони. 5486 файлов речи = 2743 ACM + 2743 LIP в отдельном архиве; не 5486 реплик Foxx.
6. 27 новых моделей массовки подтверждены, но 92 разрешённых SCR_* вместо 100+, охрана NCR явно исключена; счёт 40+ карт требует отдельного доказательства. 692 Wasteland Voices это текстовые ID на язык, не звуковые реплики.
7. 44 рецепта EcCo подтверждены, не найдены арбалеты и обещанный полевой костёр. В двух рецептах уже есть обратная разборка. Лара имеет тексты найма, но отсутствует в party.txt: новый спутник не доказан.
8. MapBlur Enable=0 в обоих профилях, ряд категорий подсветки выключен; 15 UI ресурсов повышенного разрешения перекрыты русскими, некоторые реально меньше. Это отдельные опции/описания и точки для исправления, не повод переставлять весь VFS.
9. Ранее найденные проблемы EN/FIX-202 действительно исправлены: 517/517 строк в эффективном VFS обоих профилей; combatai 3811 ID, pro_crit 588, scrnset 91, нет кириллицы в этих английских ресурсах, ID40177 восстановлен. Не переносить старый вывод о дефекте в текущий отчёт.
10. В текущем GP активен UWE. Переключатель Classic теперь проверяет состояние и защищён откатом/маркером, но несколько отдельных атомарных записей не гарантируют единую транзакцию после аварийного отключения. Старая ошибка миграции из техаудита не подтверждена в новой реализации. HD по умолчанию использует Dustlight/CE; его модовую совместимость нельзя считать равной sFall.

### Что сломано, что только описано неточно
- Статически конкретные несоответствия: имя Ctrl в HD, неверные описания лута/клавиш/дистанций, апскейл после VFS и отключённые опции. Наличие ошибок VM vientdor/hcchad в сохранённом логе подтверждает, что абсолют «0 ошибок» неверен; виновность UPU или конкретного сегодняшнего мода не доказана. Не обнаружен P0 полностью отключённого игрового модуля-карточки. Все динамические эффекты остаются на отдельной живой приёмке.
- Не путать отсутствие отдельного DAT с отсутствием функции: многие скрипты объединены в RPU, EcCo, Foxx, turn07 или каталоги .dat.
- Никаких правок игры, лаунчера, INI, сейвов, Git. Разрешены только этот Markdown и одна строка в Fallout.md §0. Публичный релиз не менялся.

### Метод и зафиксированный снимок
Шесть групп: 01–09 ядро; 10–18 NPC/UI; 19–30 мир/звук; 31–39 тактическая механика; 40–47 QoL/баланс; 48–56 планы. Максимальная реально доступная модель GPT-6.2 Astra Ultra (попытка 6.3 persistent отклонена платформой), Dot независимая сверка VFS/EXE/UI/хешей. Источники AGENTS.md, NEXT_PATCH.md, Fallout.md §0 (только вводный раздел), mods_data.js/i18n.js/index.html/CHANGELOG сверены. Конфигурации и бинарные индексы реальных файлов, не заявления прежних отчётов. Метаданные звуковых файлов проверены без воспроизведения/копирования музыки. FRM/INT проверялись как данные. Скрипты игры не исполнялись.

Профили: E:\Games\Fallout2_Ultimate\Fallout2_Gameplay (GP), Fallout2_HD (HD). Порядок VFS sFall: master, HRP, critter, sfall, номерные patch*.dat, ExtraPatches, mods_order сверху вниз, loose data; нижняя строка выигрывает; каталоги *.dat тоже монтируются. engine_full_audit.py:187–301 использован исключительно как read-only парсер (savegame и .sav пропущены, verify_payloads=False); выборочно чтение фактических записей. Это не полная CRC-проверка всех ресурсов и не модель Dustlight. GP 43 активные строки, 50 слоёв вместе с системными/локальными, 53409 путей/11192 коллизий; HD 30 строк, 35 слоёв, 51056 путей/10913 коллизий. 129 ключевых входных файлов (включая настройки и DAT <200 МиБ) SHA до/после независимой сверки совпали 129/129; не включались личные сейвы, переменные игровые логи или большие музыкальные данные. Временная разница исторических логов и текущего диска отмечена отдельно.

Контрольные SHA-256:
- mods_data.js: 5791f9b01ccefd160e7b4f5b86dfc2f040ea4717b7a5ddd0a0936b44aa097787; CHANGELOG_2026.txt: 2b4e586d0e18e25e4fb341cb3635ecd8dde1ac402d3c2ac14e8a837ca562d192.
- GP mods_order: 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f; HD: cf5c2ca66040dd2d61d8506b7a3bd6ae4d0d7607285ac8324c825e216ac008ec; GP RPG INI 2c57dc8b0f8358920b91a57d9d2b098a5ee4504457ca37e4f652be8caa4f46b8, ClassicCombat=0.
- Живой Fallout2_NextGen_Launcher.exe 24 782 502 B, fd2ac246e683b37d5a4f260119c4dbf7e71a76b74309f5e8f7ec0433af5c2374. CArchiveReader (без запуска) подтвердил точное равенство внутренних четырёх UI файлов проектным: index.html 9dcd5920cad365437b0bf0a61aa6aa15dcb721f9a4bb2aa8f59b4b0d3503424e; app.js 25bce03b750d932d36c344be1a32caa28b7bc41f3ed1290ed59b1c68658bd7db; i18n.js 6116db2fa6e21e4a7012127082551b85e6891829bee873cb3876b34583320af4; mods_data.js см. выше. Внешний ui/ у установленного корня отсутствует.
- Updates/v1.1.3/Fallout2_NextGen_Launcher.exe SHA 76bdd65a1dbd909b26f5271c8feec1506f6b06541067d5ec37114e95471951dc, embedded mods_data.js SHA 345a186ac3c26153c40b5a21bf6b2613e7f077cb0025aa714dd262666031b1e3, ровно 54 ID без balance_switch, stance_night_combat. Не скачивались и не менялись внешние релизы.

## 2. Сводная таблица 56 карточек
В графе LIVE «да» требуется для динамического эффекта; «нет для установки» означает только проверку отсутствия пакета, не обещание работы будущей механики. F/полностью означает статическое подтверждение, O/описание не означает поломку модуля.
| № | ID | Название | Метка каталога | Профиль | Вердикт | Главное отличие | LIVE |
|---:|---|---|---|---|---|---|---|
| 01 | `master_patch` | СВОДНЫЙ ПАТЧ СБОРКИ | active | GP/HD (особенности GP) | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Общий пакет, не единый верхний архив; часть описания 1.1.4-dev. | да |
| 02 | `rpu` | RESTORATION PROJECT UPDATED | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Реальные локации и квесты, рекламные числа не доказаны. | да |
| 03 | `upu` | UNOFFICIAL PATCH UPDATED | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | UPU интегрирован в RPU, «0 ошибок» опровергнуто журналом. | да |
| 04 | `community_fixes` | COMMUNITY NARRATIVE FIXES 2026 | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Семь ветвей присутствуют, RU/EN не одинаково описали Смитти. | да |
| 05 | `talking_heads` | TALKING HEADS ADDON v3.7 | active | GP/HD sFall | РАБОТАЕТ ЧАСТИЧНО | 248 строк heads.lst, не 248 подтверждённых индивидуальных лиц с озвучкой. | да |
| 06 | `sfall` | SFALL v5.1.5.1 (ОБНОВЛЁННЫЙ ДВИЖОК) | active | GP/HD sFall; HD CE отдельно | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Скорость 100–200 только GP; 120/240Гц и стабильность не доказаны. | да |
| 07 | `weapons` | COMBAT & WEAPON ANIMATIONS | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 6 ракурсов FRM, а не 8. | да |
| 08 | `rpu_explosions_stranger` | НОВЫЕ ВЗРЫВЫ И ТАИНСТВЕННЫЙ НЕЗНАКОМЕЦ | active | GP/HD sFall | РАБОТАЕТ ПОЛНОСТЬЮ (статически) | 11 визуальных FRM и 10 ступенчатых прототипов. | да |
| 09 | `armor` | NPC ARMOR VISUAL EVOLUTION | active | GP/HD sFall | РАБОТАЕТ ПОЛНОСТЬЮ (статически) | Пять поддерживаемых типов; fallback при отсутствующей анимации. | да |
| 10 | `marcus` | MARCUS ARMOR & DOGMEAT KEVLAR | active | GP/HD sFall | РАБОТАЕТ ПОЛНОСТЬЮ (статически) | Обе брони включены; характеристики разных профилей различаются. | да |
| 11 | `cassidy` | JOHN CASSIDY TALKING HEAD | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 89 FRM суммарно, не 89 кадров каждой брони. | да |
| 12 | `angela` | АНГЕЛИНА БИШОП В ОТРЯДЕ | planned | GP/HD | В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто) | Новый спутник не установлен. | нет для установки |
| 13 | `miria` | MIRIA COMPANION REWORK | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Версии карточки v2.0 и changelog v1.1 не согласованы. | да |
| 14 | `damage` | БАЛЛИСТИКА ECCO И ПРОБИТИЕ БРОНИ (YAAM) | active | GP UWE/EcCo; HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Формула EcCo не равна двум работающим движкам YAAM. | да |
| 15 | `doors` | AUTODOORS & LOOT PROTECTION | active | GP/HD sFall | РАБОТАЕТ ЧАСТИЧНО | Автодвери включены, сохранение всего лута только HD настройка. | да |
| 16 | `inventory` | ADVANCED INVENTORY & SORTING | active | GP/HD sFall | РАБОТАЕТ ЧАСТИЧНО | HD Ctrl: неверный ключ и fallback Shift. | да |
| 17 | `pip_timers` | ЗАПИСКИ-ТАЙМЕРЫ В ПИП-БОЕ (3 КВЕСТА) | active | GP/HD sFall | РАБОТАЕТ ПОЛНОСТЬЮ (статически) | Три таймера, одна записка по приоритету. | да |
| 18 | `mapblur` | INTERFACE UPSCALED & MAPBLUR FX | active | GP/HD sFall | РАБОТАЕТ ЧАСТИЧНО | Размытие выключено, часть UI уменьшена поздним RU слоем. | да |
| 19 | `audio_unlocked` | РАЗБЛОКИРОВАННЫЕ ЗВУКИ ОРУЖИЯ | active | GP оба баланса, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 64 правила, не 2–3 звука на любое оружие. | да |
| 20 | `music` | СТУДИЙНЫЙ САУНДТРЕК МАРКА МОРГАНА | active | GP+HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 31 ACM ~369 МиБ, GP ещё WAV 1,047 ГБ. | да |
| 21 | `crafting` | WASTELAND CRAFT & PIPE WEAPONS | active | GP оба баланса, HD нет | РАБОТАЕТ ЧАСТИЧНО | 44 рецепта, арбалетов и специальной ловушки под колёса не подтверждено. | да |
| 22 | `hunting` | HUNTING, HARVESTING & FIELD SURVIVAL | active | GP оба баланса, HD нет | РАБОТАЕТ ЧАСТИЧНО | Нет доказательства приготовления на костре без радиации. | да |
| 23 | `highwayman` | HIGHWAYMAN OVERHAUL & TRUNK FIX | active | GP оба баланса; HD общие фиксы без EcCo | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Экономика машины отличается по профилям; абсолютная гарантия багажника не доказана. | да |
| 24 | `encounters` | CURATED ENCOUNTERS & WORLD ENGINE | active | GP/HD sFall | РАБОТАЕТ ПОЛНОСТЬЮ (статически) | Настройки случайных встреч подтверждены; ритм 1998 не измерен. | да |
| 25 | `graphics` | ЧЁТКИЕ ПИКСЕЛИ 2X, РАЗРЕШЕНИЕ И RESHADE | active | GP/HD sFall; ReShade GP | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Фильтр сейчас Bilinear; ReShade только GP; CE scale иной. | да |
| 26 | `dustlight` | ОБЪЁМНЫЙ СВЕТ DUSTLIGHT (CE) | experiment | HD CE experiment | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 0.9.4-beta/SDL2 с собственным светом, не полный sFall. | да |
| 27 | `worldmap` | PANORAMIC EXPANDED WORLDMAP | active | GP/HD sFall; CE частично неизвестно | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Широкая карта требует логической высоты720, 21:9 не проверено. | да |
| 28 | `last_stand_ai` | УМНОЕ ПОВЕДЕНИЕ ВРАГОВ В БОЮ | testing | GP оба баланса, HD выключен | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 12 гексов это снятие флага бегства, а не гарантированная дистанция. | да |
| 29 | `uncensored` | AUTHENTIC UNCENSORED TRANSLATION | active | GP/HD sFall | РАБОТАЕТ ЧАСТИЧНО | 517/517 исправлений подтверждены, полная синхронизация речи нет. | да |
| 30 | `foxx_pack` | НАСЛЕДИЕ FOXX (REBUILD PACK) | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 5486 файлов ACM+LIP, а не 5486 фраз и не из Foxx DAT. | да |
| 31 | `wasteland_voices` | WASTELAND VOICES (ЖИВЫЕ ГОЛОСА ПУСТОШИ) | testing | GP оба баланса, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 692 текстовых реплик, не записанная озвучка. | да |
| 32 | `dynamic_theft` | НОВОЕ ВОРОВСТВО И БДИТЕЛЬНОСТЬ | testing | GP оба баланса, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 150% взятки не фиксированная итоговая цена; EN пропустил порог 400. | да |
| 33 | `npc_variety` | РАЗНООБРАЗИЕ ВНЕШНОСТИ МАССОВКИ V2.0 | testing | GP оба баланса, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 27 новых префиксов есть; 92 разрешённых SCR, не 100+; полиция NCR исключена. | да |
| 34 | `smooth_arrow` | ПЛАВНАЯ СТРЕЛКА И БЕГ ПО КЛИКУ ВНЕ БОЯ | testing | GP оба баланса, HD нет | РАБОТАЕТ ПОЛНОСТЬЮ (статически) | Один активный скрипт, опции включены. | да |
| 35 | `tactical_encounters` | ТАКТИЧЕСКИЕ СЛУЧАЙНЫЕ ВСТРЕЧИ | testing | GP оба баланса, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 14–18 гексов от центра врагов, не от края карты. | да |
| 36 | `survival_medicine_revive` | МЕДИЦИНА, ОТДЫХ, ЕДА И СПАСЕНИЕ НАПАРНИКОВ | testing | GP оба баланса, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | 300/550 базовая стоимость, а не цена; окно 8–11 минут не универсально. | да |
| 37 | `combat_ballistics` | БАЛЛИСТИКА, ПРИЦЕЛИВАНИЕ И УКРЫТИЯ V3.2 | testing | GP UWE; Classic снимает, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Пол 1–2 только для легального прицела в глаза, не любых прицельных атак. | да |
| 38 | `stance_night_combat` | СТОЙКА, МАНЁВР И НОЧНАЯ ТОЧНОСТЬ | testing | GP UWE; Classic снимает, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | CQB касается определённого оружия, не всех гранат. | да |
| 39 | `balance_switch` | ПЕРЕКЛЮЧАТЕЛЬ БАЛАНСА: UWE / ECCO | testing | GP UWE/EcCo; HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Согласованный режим, но три последовательные атомарные записи не одна атомарная транзакция. | да |
| 40 | `party_equip` | РУЧНАЯ ЭКИПИРОВКА НАПАРНИКОВ [E] | testing | GP оба баланса, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Stay close у Сулика/Кэт Джулс/Декса только CUSTOM. | да |
| 41 | `qol_interface` | БЫСТРЫЙ ВЫХОД ИЗ ИНВЕНТАРЯ И КНОПКА ГОТОВО | testing | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | A не универсальный выход, GP/HD разные INT. | да |
| 42 | `tactical_highlight` | ПОДСВЕТКА ЛУТА, ЯЩИКОВ И ЛИНИИ ОГНЯ | testing | GP/HD sFall | РАБОТАЕТ ЧАСТИЧНО | Scenery/Doors/Critters/EmptyCorpses выключены. | да |
| 43 | `rpg_balance_2026` | РОЛЕВОЙ БАЛАНС 2026: SPECIAL, НАВЫКИ И ХИМИЯ | testing | GP UWE/EcCo; HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | EN упускает Classic-условие; книги порог до чтения, не гарантированный cap. | да |
| 44 | `honest_loot_barter` | ЧЕСТНАЯ ДОБЫЧА, ТОРГОВЛЯ И КРАЖА У ОХРАНЫ | testing | GP оба режима, HD нет | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | Лекарства −65%, не −55%; штраф −10 не по лежачему. | да |
| 45 | `party_orders` | ПРИКАЗЫ СПУТНИКАМ (PARTY ORDERS) | active | GP/HD sFall | РАБОТАЕТ ЧАСТИЧНО | Приказы подтверждены, универсальная антипаника не доказана. | да |
| 46 | `keys_help` | ПАМЯТКА ГОРЯЧИХ КЛАВИШ [K] | active | GP/HD sFall | ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО | K работает только на подходящем игровом экране, памятка без фильтров. | да |
| 47 | `tactical_lootable_armor` | СНЯТИЕ БРОНИ ПО ТИПУ УДАРА | planned | GP основа; HD нет | В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ | Таблица 177 PID→13 бронь уже есть, дроп брони по удару нет. | да |
| 48 | `tactical_combat_ai` | ТАКТИКА БОЯ, ОТДАЧА И КРОВОТЕЧЕНИЕ (ПОД ВОПРОСОМ) | planned | GP partial UWE/Classic | В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ | UWE укрытия/CQB, Last Stand, повторные стимуляторы/bleedout; новый пакет не весь. | да |
| 49 | `llb_skills_quests` | ОЖИВЛЕНИЕ РЕДКИХ НАВЫКОВ И КВЕСТОВ | planned | GP оба баланса; HD без EcCo | В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ | Два рецепта обратной разборки, отдельные навыковые ветви уже есть. | да |
| 50 | `perks_special_revival` | РЕБАЛАНС ПЕРКОВ, НАВЫКОВ И SPECIAL | planned | GP/HD (новый Slice4 не найден) | В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто) | RPG-база #43 не доказывает конкретные сценовые бонусы Slice4. | нет для установки |
| 51 | `companion_roles_expansion` | ПАРТИЙНЫЕ РОЛИ, ОСМОТР И НОВЫЕ СПУТНИКИ | planned | GP/HD отдельные тексты, роль GP частично | В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ | 33 реплики найма Лары уже есть, но не доказана играбельная спутница. | да |
| 52 | `town_law_nonlethal` | ЗАКОН ГОРОДОВ И НЕЛЕТАЛЬНЫЙ НОКАУТ | planned | GP оба баланса, HD нет | В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ | Кража и скрытный нокаут уже есть, общего закона за выстрел нет. | да |
| 53 | `tactical_hud_qol` | БОЕВОЙ QOL И ТАЙМЕР ВЗРЫВЧАТКИ v1.1 | planned | GP/HD | В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто) | Новый HUD, хоткей обычного стима и таймер взрывчатки не подтверждены. | нет для установки |
| 54 | `world_replayability_v11` | РЕИГРАБЕЛЬНОСТЬ, НОЧНОЙ СВЕТ И ЭНДГЕЙМ | planned | GP/HD частично базовые условия | В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ | Репутационные встречи и свет при краже есть, новый эндгейм/режимы не доказаны. | да |
| 55 | `dlc_locations_craft` | ЛОКАЦИИ SCRAPHEAP, BUNKER 21 И 20 РЕЦЕПТОВ | planned | GP/HD | В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто) | Нет Scrapheap/Bunker21 и +20 рецептов. | нет для установки |
| 56 | `track_b_vaultvox` | НЕЙРО-ОЗВУЧКА 248 3D-ГОЛОВ И АССЕТЫ SONORA | planned | GP/HD | В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто) | Новый AI-voice пакет RU/EN и декорации не установлены. | нет для установки |

## 3. Детальный разбор по порядку
Каждая карточка ниже содержит точные RU/EN поля источника (цитаты неизменны, не новые обещания), затем статические факты, расхождения и рекомендации. Короткие хеши используются как идентификаторы конкретного снимка; пути DAT/INI относительны профилю, SSL/Python/JS относительны проекту. Если совпадение исходника с INT не доказано, исходник служит пояснением, не заменяет наблюдение. Отдельно указывается что требует LIVE.


### 01. master_patch | СВОДНЫЙ ПАТЧ СБОРКИ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD (особенности GP).

**Карточка RU** (v1.1.3, СВОДНЫЙ ПАКЕТ): Сводный пакет игровых исправлений (RPU + EcCo + авторская сборка): закрыты квестовые тупики в Храме Испытаний, Клэмате, Дэне, Модоке, Нью-Рино, Городе Убежища и Анклаве; возвращены 248 говорящих 3D-голов и анимация губ; вычитаны русские и английские диалоги (включая расширенный перевод 18+ без цензуры); добавлены переключатель боевого баланса UWE / Классический EcCo, честная ночная стрельба, «Стойка и манёвр», 27 моделей жителей из Mutants Rising и исправление цикла атак у вырубленных врагов.

Отменяет: Старые баги 1998 года, квестовые тупики, лаги в 2K/4K, потерю 3D-голов, цензурные искажения смысла, спам вырубленных врагов и ошибки английской локализации.

Характеристики: Приоритет: загружается поверх базовых модов; Режимы: Расширенный (UWE / EcCo) и Классика; Диалоги: паритет RU 18+ и EN (включая женские); Графика: DirectX 9, 2K/4K и широкая карта мира

**Карточка EN** (v1.1.3, CORE PATCH): MASTER COMPILATION PATCH. Master game patch (RPU + EcCo + Ultimate Edition): resolves quest softlocks across Temple of Trials, Klamath, Den, Modoc, New Reno, Vault City, and Enclave; restores 248 3D talking heads and female dialogue lip-sync; refines RU/EN localization (incl. expanded 18+ dialogue); adds the UWE / Classic EcCo combat balance switch, symmetric night accuracy, Stance & Maneuver, 27 Mutants Rising crowd models, and the knocked-out random-encounter loop fix.

Fixes: 1998 softlocks, quest deadlocks, 2K/4K stuttering, missing 3D heads, censored dialogue distortions, knocked-out AI attack loops, and English localization leaks.

Specs: Priority: top game override layer; Modes: Expanded (UWE / EcCo switch) and Canon; Dialogues: RU 18+ and EN parity (incl. female); Graphics: DirectX 9, 2K/4K & widescreen worldmap

**Сверка и главная проблема:** Общий пакет, не единый верхний архив; часть описания 1.1.4-dev.

**Факты, ограничения и рекомендация:** JS:5. GP rpu L3, EcCo L29, turn07 L69, CB L78; HD rpu L3 и turn07_hd_common L50 без EcCo/CB. Launcher version 1.1.3, CHANGELOG:8–11 переключатель/локализация в работе 1.1.4. Карточка обещает квесты, 248 голов, RU/EN, ночные и stance механики, 27 моделей; подтверждены файлы/слои (см. 04,05,29,33,37–39), не все NPC, липсинк/квестовые исходы/2K–4K. i18n.js:61–62 EN 1200+ RPU fixes; исправить версию, не обещать верхний DAT и полный охват Canon.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 02. rpu | RESTORATION PROJECT UPDATED

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.4.34 (v28.0), КОНТЕНТ МИРА): Возвращение всего, что Black Isle не успели допилить к релизу 1998 года: монастырь Аббатство, заброшенный комплекс АЗОС (EPA), Деревня Дикарей, лагерь работорговцев в Дыре, тайна сестры Сулика и десятки вырезанных веток квестов по всей Северной Калифорнии.

Отменяет: Порезанный в спешке контент оригинала, пустые углы на карте мира и оборванные на полуслове истории.

Характеристики: Новые локации: +6 крупных точек на карте; Квесты: +45 цепочек; Персонажи: 80+ новых NPC; Озвучка: восстановленные реплики

**Карточка EN** (v2.4.34 (v28.0), WORLD CONTENT): RESTORATION PROJECT UPDATED. Restores the areas and quests Black Isle had to cut before the 1998 deadline: the Abbey monastery, the Environmental Protection Agency (EPA), the Primitive Tribe, the Den Slaver Camp, Sulik's missing sister storyline, and dozens of expanded quests across Northern California.

Fixes: Cut 1998 content, empty corners of the worldmap, and unfinished questlines.

Specs: New areas: +6 major worldmap locations; Quests: +45 restored quest chains; Characters: 80+ new NPCs; Audio: restored voice lines

**Сверка и главная проблема:** Реальные локации и квесты, рекламные числа не доказаны.

**Факты, ограничения и рекомендация:** JS:24; rpu.dat SHA 27db830e0fb67d02..., 13365 путей, 1513 INT, 2492 PRO, 550 ACM; победители GP11717 HD11962. abbey.map,tribe01/02,slvcamp выиграл RPU, epamain1/2 Foxx, epasl turn07. vault13.gam GVAR_SULIK_SISTER; quests.txt RPU157 строк целей против master110, GP164; 61 [Area] против49. +47 записей/+12 зон ≠ +45 цепочек/+6 крупных/80+ NPC. Версия 2.4.34 (28.0) по комплекту не аттестована. Оставить именованные примеры, проверить достижимость карт и сестру Сулика.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 03. upu | UNOFFICIAL PATCH UPDATED

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.4.34 (v28.0), 1200+ ФИКСОВ): Большая чистка багов 1998 года: исправлено больше 1200 технических ошибок, ломающих квесты, портящих сохранения или вешающих игру при переходе между картами на современных Windows.

Отменяет: Вылеты на Windows 10/11, тупики в диалогах, битые сохранения и зависания скриптов на переходах.

Характеристики: Исправлено багов: 1200+; Ошибок скриптов: 0; Защита сохранений: Активна; Совместимость: 100%

**Карточка EN** (v2.4.34 (v28.0), 1200+ FIXES): UNOFFICIAL PATCH UPDATED. A massive technical cleanup of 1998 Fallout 2: over 1,200 bugfixes eliminating quest dead-ends, broken dialogue scripts, savegame corruption, and map-transition crashes on modern Windows.

Fixes: Windows 10/11 crashes, dialogue dead-ends, broken saves, and map script freezes.

Specs: Bugs fixed: 1,200+; Script errors: 0; Save protection: Active; Compatibility: 100%

**Сверка и главная проблема:** UPU интегрирован в RPU, «0 ошибок» опровергнуто журналом.

**Факты, ограничения и рекомендация:** JS:43; отдельного upu.dat нет, upu.ini [main] goris_derobing_speed=50,critters_walk_faster=1,wipe_inventory=1; upu_russian_sound.dat звуковой слой. GP sfall-log:221,223–225,228 vientdor.int NULL и hcchad.int map var out of range; не доказана виновность UPU. 1200+ не число проверенных кейсов, 100% совместимость/сейвы без вылетов недоказуемы. Снять абсолюты; регрессия старых сейвов/переходов.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 04. community_fixes | COMMUNITY NARRATIVE FIXES 2026

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v1.0, СЮЖЕТНЫЕ ДЫРЫ): Доработка самых обидных сюжетных нестыковок Пустоши: Хайвеймен у Смитти можно восстановить навыками Science/Repair без лишних трат, Джоуи можно убедить отдать медальон призрака Анны словом или умом, на часах Корнелиуса находятся крысиные улики, Торр и братья Дантоны не ломаются при тупом герое, доктор Трой ищет вакцину от Винта, а старик Кэссиди рассказывает о своём сердце.

Отменяет: Склероз NPC после сдачи квестовых предметов, потерянные детали для машины и безвыходные диалоги без стрельбы.

Характеристики: Смитти и Хайвеймен: ремонт своими руками; Призрак Анна и Джоуи: мирное решение; Часы Корнелиуса: крысиные улики; Доктор Трой: вакцина от Винта

**Карточка EN** (v1.0, QUEST FIXES): COMMUNITY NARRATIVE FIXES 2026. Closes notorious narrative gaps: Smitty installs the Highwayman Fuel Cell Regulator cleanly, Joey can be talked or outsmarted out of Anna's locket, Cornelius's pocket watch leaves real clues, Torr and the Duntons handle low-INT dialogue cleanly, Dr. Troy researches the Jet cure, and Cassidy talks about his heart condition.

Fixes: NPC amnesia on quest turn-ins, lost car upgrades, and combat-only quest dead-ends.

Specs: Smitty & Highwayman: clean car upgrades; Anna & Joey: non-violent resolution; Cornelius's watch: rat clues; Dr. Troy: Jet antidote path

**Сверка и главная проблема:** Семь ветвей присутствуют, RU/EN не одинаково описали Смитти.

**Факты, ограничения и рекомендация:** JS:62; dcsmitty.int GP ecco_top_compat 5e2068a51857726d / HD uncensored abb4172886d31dc6; dcjoey 52e6c8c49880169a, mccornel 3ba7549d1b807540, kcdunton 00d69036039e6d17, vccasidy 78768f61565dbdc1 uncensored оба; kctorr medicine eff968a7f0eb615d GP / uncensored 7b037a9966f3547f HD; vcdrtroy ecco_top/uncensored. tools/dcjoey.ssl:443 Speech>=55 или IQ>=7, dcsmitty:341–342 Science/Repair>=60; kcdunton:503 NodePastureLowIQ; vccasidy:600–601 Doctor>=75 NodeHeartCureBar есть в INT; vcdrtroy:1214–15,1232 квест/противоядие; MSG Mccornel165, Joey802/820, Troy7704–05. RU самостоятельный ремонт/поздние Science/Repair; EN установка Fuel Cell Regulator самим Смитти, CHANGELOG75–78 самостоятельный ремонт/подъёмник. Согласовать формулировку; пройти все варианты, не обещать отсутствие софтлоков.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 05. talking_heads | TALKING HEADS ADDON v3.7

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v3.7 (248 голов), 3D-ГОЛОВЫ ЛИДЕРОВ): Живые анимированные 3D-головы для важнейших персонажей Пустоши 2241 года: Первая Гражданка Линетт, президент Танди, дикарь Сулик, работорговец Мецгер, дон Джон Бишоп, учёный Горис и ещё две с лишним сотни лиц. Горис по-прежнему прячет морду под капюшоном до первого боя.

Отменяет: Безликие пустые рамки в диалогах — теперь собеседники моргают, кривятся и шевелят губами в такт речи.

Характеристики: 3D-головы: 248 моделей (15 из оригинала + 233 новых); Горис: теневой капюшон до боя; Качество графики: 32-бит; Синхронизация губ: полная

**Карточка EN** (v3.7 (248 heads), 3D TALKING HEADS): TALKING HEADS ADDON v3.7. Animated 3D talking heads for key 2241 Wasteland figures: First Citizen Lynette, President Tandi, Sulik, Metzger, John Bishop, Goris, and over two hundred other characters. Goris still hides beneath his robes until combat begins.

Fixes: Blank dialogue boxes—characters now blink, emote, and lip-sync to spoken lines.

Specs: 3D heads: 248 models (15 vanilla + 233 custom); Goris: hooded robe preserved until combat; Color depth: 32-bit head art; Lip-sync: fully aligned

**Сверка и главная проблема:** 248 строк heads.lst, не 248 подтверждённых индивидуальных лиц с озвучкой.

**Факты, ограничения и рекомендация:** JS:81; talking_heads.dat 2392 члена (2216 FRM/175 INT/1 LST), прямые победители GP2257 HD2268. heads.lst turn07 обоих 09913a48a8d72229:248 записей,246 префиксов, badge/jones дубли; master13 включая RESER, RPU15. 40 из 246 не имеют одноимённых FRM, включая резервные FACE/HEAD/OBJH (не 40 поломанных NPC). Lynet/Tndi2/Sulik/Metzg 16 FRM, Bishp/Goris13; lynetbf1 214×200,42800 B = индекс палитры/пиксель, не исходный 32-bit арт. EN vcdrtroy.msg 76 тегов TROY, mcmiria 39 MIRIA, 0 совпадающих ACM путей; Sulik 241 пара; upu.ini goris_derobing_speed50. Исправить index.html:165,206, i18n:37–38,61–62, CHANGELOG107–112; живой звук/анимация.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 06. sfall | SFALL v5.1.5.1 (ОБНОВЛЁННЫЙ ДВИЖОК)

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall; HD CE отдельно.

**Карточка RU** (v5.1.5.1, DIRECTX 9 И 120 ГЦ): Обновление движка на DirectX 9: высокие разрешения экрана и плавные 60–240 Гц, точная мышь, колёсико прокрутки, настройка скорости игры (100–200%), быстрый бег и плавная камера в городах, плюс сон процессора без лишней нагрузки.

Отменяет: Медленную мышь, рваные 30 кадров, микропаузы при прокрутке камеры, нагрев и зависания при Alt-Tab.

Характеристики: Графика: DirectX 9 (окно без рамки); Скорость игры: настраивается 100–200%; Камера и бег: плавный скролл и быстрый шаг; Версия движка: v5.1.5.1

**Карточка EN** (v5.1.5.1, DIRECTX 9 & 120 HZ): SFALL v5.1.5.1 (ENGINE EXTENDER). Modern DirectX 9 engine layer: native widescreen resolutions at 60–240 Hz, crisp mouse response, scroll-wheel support, adjustable game speed (100–200%), smooth map scrolling, and proper CPU idle handling without 100% core load.

Fixes: Sluggish mouse input, choppy 30 FPS, map scroll stutters, CPU overheating, and Alt-Tab crashes.

Specs: Renderer: DirectX 9 (Borderless Windowed); Game speed: adjustable 100–200%; Scroll & run: smooth idle and fast run; Engine build: sFall v5.1.5.1

**Сверка и главная проблема:** Скорость 100–200 только GP; 120/240Гц и стабильность не доказаны.

**Факты, ограничения и рекомендация:** JS:100; обе ddraw.dll FileVersion5.1.5.1 SHA6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22. ddraw.ini:129 Mode6,139/141 2560×1440,529 ProcessorIdle1; f2_res.ini:39 REFRESH_RATE0,42/45 WINDOWED/WINDOWED_FULLSCREEN1. SpeedMultiInitial L105 GP175 HD100. index.html611–617 выбирает100/125/145/175/200, main.py1788–89,1802,1832 принудительно HD100. Уточнить границы, не обещать отсутствие Alt-Tab сбоев/рывков/нагрузки; проверить экран.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 07. weapons | COMBAT & WEAPON ANIMATIONS

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.6, ОРУЖИЕ): Сотни новых кадров анимации для арсенала Пустоши: длинноствольные винтовки, мечи вакидзаси, удлинённый огнемёт, честные вспышки у ствола и анимации перезарядки.

Отменяет: Ограничение 1998 года, где обрез, охотничий карабин и штурмовая винтовка выглядели в руках одинаково.

Характеристики: Оружие: винтовки, клинки, огнемёт; Направления: все 8 ракурсов; Синхронизация звука: 100%; Тайминги ОД: родные

**Карточка EN** (v2.6, WEAPONS): COMBAT & WEAPON ANIMATIONS. Hundreds of restored animation frames for Wasteland firearms and melee gear: distinct long-rifle sprites, wakizashi blades, extended flamer jet, clean muzzle flashes, and reload animations.

Fixes: 1998 sprite recycling where shotguns, hunting rifles, and assault rifles shared the exact same silhouette.

Specs: Weapons: rifles, wakizashi, flamer; Directions: full 8-way animations; Audio sync: 100%; AP timings: original feel

**Сверка и главная проблема:** 6 ракурсов FRM, а не 8.

**Факты, ограничения и рекомендация:** JS:119; L7/9/10 rifle430 FRM+6 PRO, wakizashi406 FRM+1 PRO, flamer16 FRM; победители GP392/392/13 HD398/393/13. GP у шести винтовок и вакидзаси EcCo/compat PRO сохраняет код анимации13/14 offset0x39–0x3c. haenroap,hanpwrqa,hanpwrkl FRM v4 шесть смещений ракурсов, кадров8/9/9. Не гарантия синхронности/неизменности ОД, анимация/звук LIVE.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 08. rpu_explosions_stranger | НОВЫЕ ВЗРЫВЫ И ТАИНСТВЕННЫЙ НЕЗНАКОМЕЦ

**РАБОТАЕТ ПОЛНОСТЬЮ (статически)**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.4.34, СПЕЦЭФФЕКТЫ И ПЕРК): Два заметных дополнения RPU в одном модуле: переработанные анимации взрывов для гранат, ракет, динамита и плазмы, а также улучшенный перк «Таинственный незнакомец» — союзник больше не бегает всю игру со стартовым пистолетом, а растёт в уровне и вооружении вместе с Избранным.

Отменяет: Одинаковый спрайт взрыва на всё оружие и бесполезного на поздних уровнях Таинственного Незнакомца.

Характеристики: Взрывы: отдельные эффекты под тип урона; Незнакомец: рост уровня с героем; Арсенал союзника: по этапу игры; Совместимость: Gameplay и Canon

**Карточка EN** (v2.4.34, VFX & PERK): ALTERNATIVE EXPLOSIONS & MYSTERIOUS STRANGER. Bundles two RPU visual and tactical upgrades: distinct explosion visuals for grenades, rockets, dynamite, and plasma, plus an Improved Mysterious Stranger whose stats, armor, and weapons scale alongside the Chosen One.

Fixes: Identical explosion sprites for every ordnance type and a Mysterious Stranger who becomes obsolete after mid-game.

Specs: Explosions: distinct fire/plasma/HE sprites; Stranger: scales dynamically with level; Loadout: upgrades through game stages; Compatibility: Gameplay & Canon

**Сверка и главная проблема:** 11 визуальных FRM и 10 ступенчатых прототипов.

**Факты, ограничения и рекомендация:** JS:138; alternative_explosions 11/11 FRM, improved_mysterious_stranger 10/10 PRO PID270/271/280–287, соответствуют 10 EN pro_crit, 5 пар с различными параметрами. rnddsrt.int RPU 7e41bc0e3dea1fa3 содержит ID ступеней; ecmststr.int b68adcbe67a8a3c1. Справочный DevKit RPU scripts_src/maps/rnddsrt.ssl201–233 выбор по уровню; rndenctr/ecmststr.ssl257–300 оружие. Ступени, не непрерывная формула. Проверить взрывы и появление NPC в ранней/поздней игре.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 09. armor | NPC ARMOR VISUAL EVOLUTION

**РАБОТАЕТ ПОЛНОСТЬЮ (статически)**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v3.1, БРОНЯ НАПАРНИКОВ): Напарники честно переодеваются, когда вы выдаёте им новую броню: Сулик, Вик, Кэссиди и Мирия меняют свой вид в кожанках, металлических латах, боевой броне и Силовой Броне Т-51b.

Отменяет: Невидимую броню: больше никаких спутников, которые носят Силовую Броню в кармане, но бегают под пулями в старой майке.

Характеристики: Сулик: все классы брони; Вик: полный комплект спрайтов; Женские напарники: кожа / металл / боевая / силовая; Силовая броня: поддерживается

**Карточка EN** (v3.1, COMPANION ARMOR): NPC ARMOR VISUAL EVOLUTION. Companions visually equip the armor you give them: Sulik, Vic, Cassidy, and Miria swap sprites across leather jackets, metal armor, combat armor, and T-51b Power Armor.

Fixes: Invisible companion armor where allies tanked plasma shots wearing their starting rags.

Specs: Sulik: all armor tiers supported; Vic: complete sprite set; Female allies: leather / metal / combat / PA; Power Armor: full sprites

**Сверка и главная проблема:** Пять поддерживаемых типов; fallback при отсутствующей анимации.

**Факты, ограничения и рекомендация:** JS:157; npc_armor 2797,2795 прямых победителей; gl_npcarmor.int заменён turn07 обоих SHA4e6fa4e147fd59ce. npcarmor.ini [ArmorTypes],[Default],[1] Sulik,[2] Vic,[3] Cassidy,[7] Miria; critters.lst GP npc_variety HD uncensored; Sulik пять серий122 FRM/FR* каждая, Vic117/117/117/117/182, Cassidy153/122/116/105/116, Miria125/125/132/205, PA общая hapowr. Agent_Bridge/Turn07/Mods/src/gl_npcarmor.ssl47–48,74–98,171,200–202 fallback/art_exists. Уточнить, что не все сочетания оружия/брони гарантированы; проверить смену/отрисовку.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 10. marcus | MARCUS ARMOR & DOGMEAT KEVLAR

**РАБОТАЕТ ПОЛНОСТЬЮ (статически)**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v1.8, ТЯЖЕЛЫЙ ЭКИП): Тяжёлая броня для шерифа Маркуса и кевларовый жилет для Псины — теперь мутант и верный пёс не превращаются в решето от первой очереди патруля Анклава у Наварро.

Отменяет: Смертность Маркуса и Псины в поздней игре из-за того, что на них нельзя было надеть ничего прочнее собственной шкуры.

Характеристики: Броня Маркуса: полноценный рост защиты; Защита от плазмы: усилена; Кевлар Псины: защита от пуль и осколков; Баланс эндгейма: честный

**Карточка EN** (v1.8, HEAVY COMPANION GEAR): MARCUS ARMOR & DOGMEAT KEVLAR. Heavy super-mutant armor for Sheriff Marcus and ballistic kevlar barding for Dogmeat, keeping both late-game viable against Enclave patrols around Navarro.

Fixes: Fragile late-game Marcus and Dogmeat who previously had zero armor upgrades.

Specs: Marcus armor: tiered defensive scaling; Plasma resistance: improved; Dogmeat kevlar: bullet & shrapnel protection; Endgame balance: fair

**Сверка и главная проблема:** Обе брони включены; характеристики разных профилей различаются.

**Факты, ограничения и рекомендация:** Карточка JS:176 обещает броню Маркуса и кевлар Псины, получение у NPC. В обоих rpu.ini:3,5 marcus_armor=1,dogmeat_armor=1; RPU abbill.int 986ffc0c9eb7/hcliz.int 1bed998f9ed9 содержат ключи; EN pro_item.msg PID 571/588 K-9 Kevlar, 589/590 Mutant Armor. PRO 588 RPU 5a1929c80c58 normal DR/DT 5/1, explosion 10/2; 590 GP rpu_y_ecco.dat 395efdc254fc, HD rpu.dat 013944fbf015, plasma DR/DT 30/0 GP и 10/6 HD. В обоих режимах GP остаётся. EN tiered не означает несколько комплектов. Проверить выдачу/переодевание на сейве, не обещать выживание в Наварро.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 11. cassidy | JOHN CASSIDY TALKING HEAD

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.0, 3D-ГОЛОВА): Полноценная говорящая 3D-голова старого бармена и караванщика Джона Кэссиди из Пригорода Города Убежища — со шрамами, усами, живой мимикой и хриплой актёрской озвучкой.

Отменяет: Обидное молчание и пустое текстовое окно у одного из лучших спутников в игре.

Характеристики: 3D-модель: в духе Black Isle; Анимация губ: синхронизирована с речью; Броня: 89 кадров под любую броню; Звук: 44.1 кГц

**Карточка EN** (v2.0, 3D TALKING HEAD): JOHN CASSIDY TALKING HEAD. A full 3D animated talking head for Vault City's veteran bartender John Cassidy—complete with scars, mustache, expressive lip-sync, and gravelly voice acting.

Fixes: The silent empty portrait box for one of Fallout 2's best companions.

Specs: 3D model: authentic Black Isle style; Lip-sync: matched to voice lines; Armor: 89 frames for every armor tier; Audio: 44.1 kHz voice pack

**Сверка и главная проблема:** 89 FRM суммарно, не 89 кадров каждой брони.

**Факты, ограничения и рекомендация:** JS:195; foxx_rebuild_tribute.dat SHA 7cc63d2d5b0bc771dc3985109653909032f9e8202bbab3adfb3ff6f11767ab86 выигрывает 89 art/heads/cas*.frm (16 обычных+73 прочих, 726 суммарно frames per direction). heads.lst turn07 09913a48a8d7, vccasidy.int rpu_russian_uncensored 78768f61565d. 61 ACM/LIP @44100 в cassidy_voice_joey_bracken_hq; 396 пар @22050 в armored_talking_heads_speech. EN «89 frames for every armor tier» ошибочно, CHANGELOG 109–110 «89 спрайтов брони» включает базовые 16. Переименовать в 89 файлов FRM на все варианты. В RU/EN vccasidy.msg по 61 уникальному тегу, все найдены в casdy и шести озвученных броневерсиях; casun есть в heads.lst, папки звука casun в VFS нет, fallback не доказан. Липсинк и тембр тестировать в игре.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 12. angela | АНГЕЛИНА БИШОП В ОТРЯДЕ

**В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто)**. Каталог: planned; GP/HD: GP/HD.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Капризная дочка мафиозного босса Джона Бишопа как полноценный напарник Избранного. Планируемый порт из RP-CE (исходники ещё требуют переноса и вычитки): своя ветка диалогов, реакция на разборки семей Нью-Рено, переодевание брони и приказы отряду в пределах лимита Харизма / 2.

Отменяет: Эпизодическую роль Ангелины на одну сцену, превращая её в полноценную спутницу.

Характеристики: Статус: в планах v1.1 (архивы ещё не импортированы); Язык: планируется RU и EN; Оружие: пистолеты и ПП; Лимит: общий учёт Харизма / 2

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): ANGELA BISHOP COMPANION. [PLANNED v1.1 · NOT ACTIVE YET] Crime boss John Bishop's sharp-tongued daughter as a full recruitable companion. Planned RP-CE port (source files still pending clean import): custom dialogue, New Reno family reactions, armor sprites, and Party Orders under the Charisma / 2 cap.

Fixes: Angela's one-scene cameo, turning her into a reactive long-term party member.

Specs: Status: planned for v1.1 (source pending import); Languages: planned RU & EN; Weapons: pistols & SMGs; Cap: follows Charisma / 2 party limit

**Сверка и главная проблема:** Новый спутник не установлен.

**Факты, ограничения и рекомендация:** JS:214; data/party.txt DB_Enchanced_Miria 0ebddaf7c755 =29 секций 0–28, Angela нет; RP-CE слой отсутствует в обоих orders. talking_heads.dat ncangbis.int 499a5d1d89d5 и EN/RU MSG относятся к существующей NPC Нью-Рино. RU/EN будущее: пистолеты/ПП, CH/2, реакция семей. Убрать устаревшую цель v1.1; не называть её доступной.

**LIVE:** отсутствие конкретного подключённого пакета проверено статически; пользовательский результат будущей механики не оценивался.

### 13. miria | MIRIA COMPANION REWORK

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.0, КОМПАНЬОН): Женитьба в Модоке больше не приговор: Мирия научилась ждать на месте, расти в уровнях, надевать боевую броню и прикрывать спину в бою. А если надоест — отец Тулли в Нью-Рено оформит развод.

Отменяет: Бесполезный балласт в лице навязанной жены, которая лезла под пули с ножом и гибла на первой засаде.

Характеристики: Команда «Жди здесь»: есть; Прокачка: 4 ступени роста; Обмен вещами: полный; Развод: у отца Тулли в Нью-Рено

**Карточка EN** (v2.0, COMPANION): MIRIA COMPANION REWORK. Modoc's shotgun wedding is no longer dead weight: Miria can now wait in place, level up across 4 stages, wear combat armor, and fight reliably—or get cleanly divorced through Father Tully in New Reno.

Fixes: A suicidal forced spouse charging Enclave patrols with a combat knife.

Specs: Wait command: supported; Progression: 4 level-up stages; Gear trading: full inventory; Divorce: Father Tully in New Reno

**Сверка и главная проблема:** Версии карточки v2.0 и changelog v1.1 не согласованы.

**Факты, ограничения и рекомендация:** JS:233; CHANGELOG 226–227 v1.1; происхождение версии не доказано. DB_Enchanced_Miria::data/party.txt [Party Member 10] PID16777380, четыре level_pids16777766..769; эффективные PRO rpu_russian_uncensored.dat 00000550..553.pro; npcarmor.ini:93–100 Jacket/Leather/Metal/Combat; rpu.ini:14 miria_can_wait=1. mcmiria.int победитель uncensored SHA d0426608fe9651da75fcde4fe7f1f6462fd402945500cb7fbaf4cfa584902473, ключ wait/party gear; turn07 mcmiria.msg IDs1008–1009 и ncftully.msg259,482,490,960, map-update patch ncftully.int 07293d7cf747 содержит setup divorce script. Обе ветки установлены, проверить развод, экипировку, рост уровня и AI.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 14. damage | БАЛЛИСТИКА ECCO И ПРОБИТИЕ БРОНИ (YAAM)

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP UWE/EcCo; HD нет.

**Карточка RU** (EcCo v0.9 + YAAM, БАЛАНС УРОНА): Исправленная математика брони и патронов через модуль EcCo (gl_pbs_damage_mod, формула класса YAAM): бронебойные патроны (AP) действительно вскрывают металлическую и Силовую Броню, экспансивные (JHP) и картечь наносят высокий урон по мягким целям без брони, колющие удары и броски получают -20% к сопротивлению цели, а очереди сохраняют критический множитель для 50% пуль вместо 100%-го спама критами.

Отменяет: Абсурдную формулу 1998 года, где экспансивные пули пробивали броню лучше бронебойных, а AP-патроны годились только на продажу.

Характеристики: Формула AP/JHP: модуль EcCo gl_pbs_damage_mod; Очереди: критический множитель на 50% пуль; Колющие и бросок: -20% к сопротивлению цели; Энергооружие и ЭМИ: баланс батарей и сбой СБ

**Карточка EN** (EcCo v0.9 + YAAM, BALLISTICS): ECCO & YAAM BALLISTICS OVERHAUL. Fixes Fallout 2's broken armor penetration math via EcCo (gl_pbs_damage_mod, YAAM-tier model): Armor-Piercing (AP) rounds reliably defeat Metal and Power Armor, Hollow-Point (JHP) and buckshot shred unarmored flesh, thrusting melee/thrown attacks gain -20% target DR adjust, and bursts carry critical multipliers on 50% of rounds instead of all-or-nothing burst spikes.

Fixes: The 1998 bug where JHP beat AP against armored foes and AP ammo was only good as merchant trash.

Specs: AP/JHP math: EcCo gl_pbs_damage_mod engine; Burst crits: 50% critical-eligible rounds; Thrust & throw: -20% DR penetration adjust; Energy & EMP: cell cost & PA 1-turn EMP stun

**Сверка и главная проблема:** Формула EcCo не равна двум работающим движкам YAAM.

**Факты, ограничения и рекомендация:** JS:252; rpu_y_ecco > qa_balance_phase3 gl_pbs_damage_mod.int c041d5a91408 и в Classic; ecco_config/combat.ini:18,20,22,24,37,39 enabled=1, fraction=.5, dt_mode_positive/negative=0/1, dr_adjust_4/5=-20; ddraw.ini:784,1311 DamageFormula=0, CheckWeaponAmmoCost=1. AMMOCOST:102–112 расход1–3; L116 emp_effect_armor_pids=3,232,348,349; gl_pbs_weapons.int aeadcdda5c45 читает ключ. EN обещает 1-turn, RU сбой; первый крит очереди сохраняется, не 50% каждого короткого бурста. AmmoYAAM.ini есть, не доказывает второй движок. Исправить описание, живой замер урона/EMP, формулы не изменять.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 15. doors | AUTODOORS & LOOT PROTECTION

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.4, АВТО-ДВЕРИ): Незапертые двери сами распахиваются перед идущим персонажем (autodoors в fo2tweaks, можно отключить в лаунчере), а при сгорании врага от лазера или плазмы снаряжение остаётся доступным в кучке пепла или слизи (особенность сборки RPU/движка).

Отменяет: Сотни лишних кликов по каждой деревянной двери и сгоревший в труху редкий ствол после крита из плазменной винтовки.

Характеристики: Авто-двери: переключается в лаунчере; Потеря лута: 0%; Пепел и слизь: можно обыскивать; Задержка: мгновенно

**Карточка EN** (v2.4, AUTODOORS): AUTODOORS & LOOT PROTECTION. Unlocked doors open automatically as you walk through (fo2tweaks autodoors, toggleable in the launcher), while enemies melted by plasma or vaporized by lasers leave their gear lootable inside the ash/goo pile.

Fixes: Hundreds of pointless door clicks and vaporized rare loot after plasma criticals.

Specs: Autodoors: toggleable in launcher; Loot loss: 0%; Ash & goo piles: fully lootable; Delay: instant

**Сверка и главная проблема:** Автодвери включены, сохранение всего лута только HD настройка.

**Факты, ограничения и рекомендация:** JS:271; fo2tweaks.ini:20 autodoors=1, gl_g_autodoors.int 215307c0b0f3 прекращает в бою; main.py:1339–1342,1935–1945 реальная привязка. gl_g_no_drop_items_on_death.int 6f8afca35354 переносит инвентарь через временный контейнер; fo2tweaks.ini:58 GP=0 HD=1. GP ecco_config/loot.ini weapon_drop_chance=30, destroy_weapon_percent=0, reduce_drugs_percent=65; это не нулевая потеря вещей. Проверить разные виды гибели; не включать конфликтующий хук вслепую.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 16. inventory | ADVANCED INVENTORY & SORTING

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v4.2, ИНВЕНТАРЬ): Человеческий инвентарь: прокрутка колёсиком мыши в рюкзаке и торговле, фильтр по категориям (оружие, броня, химия, патроны), автоперезарядка после боя и перенос пачек одним Ctrl+кликом.

Отменяет: Возню со стрелками прокрутки по одному пикселю и нудное перетаскивание патронов горстями.

Характеристики: Колесо мыши: везде; Быстрый перенос: Ctrl + клик; Вся пачка: Shift + клик; Фильтр рюкзака: по типу

**Карточка EN** (v4.2, INVENTORY): ADVANCED INVENTORY & SORTING. Modern inventory ergonomics: mouse wheel scrolling in backpacks and barter screens, category filters (weapons, armor, chems, ammo), post-combat auto-reload, and Ctrl+Click stack transfer.

Fixes: Tiny scrollbar arrow clicking and dragging ammo stacks one by one.

Specs: Mouse wheel: inventory & barter; Quick move: Ctrl + Click; Full stack: Shift + Click; Inventory filter: by item type

**Сверка и главная проблема:** HD Ctrl: неверный ключ и fallback Shift.

**Факты, ограничения и рекомендация:** JS:290; InventoryFilter.dat каталог 36 ресурсов, InvenFilter.ini:3 Enable=1, 35 выигрывают, gl_invenfilter.int заменён turn07 обоих SHA 946f4a180f2b418d509e3b286c5c8814e1cd29312d5d5bb8d99cd0c9c127d707; WPN/ARMOR/DRUG/AMMO присутствуют. fo2tweaks.ini:42 auto_reload=1, gl_g_auto_reload.int 214d5b8c2654; ddraw.ini:363 UseScrollWheel=1, 483/491 ItemFastMoveKey=42 (Shift), FastMoveFromContainer=1; 503 GP ItemInstantMoveKey=29, HD ItemMoveSkipDragKey=29, которого нет в ASCII/UTF16 TeamX ddraw.dll SHA 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22. PE read-only: чтение ItemInstantMoveKey VA0x101011DA, при отсутствии ключа VA0x10101202 ставит 0x2A=42 (Shift), совпадает с ItemFastMoveKey. Этот путь Ctrl в HD не настроен; другой обработчик не исключён. Исправить имя и проверить Ctrl/Shift. RU колесо «везде» шире EN; Ctrl и Shift разные операции.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 17. pip_timers | ЗАПИСКИ-ТАЙМЕРЫ В ПИП-БОЕ (3 КВЕСТА)

**РАБОТАЕТ ПОЛНОСТЬЮ (статически)**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v1.2, СТИКЕРЫ-НАПОМИНАЛКИ): Записка в Пип-Бое видна, пока идёт отсчёт времени в одном из трёх заданий — заправить самогонный аппарат в Кламате (24 часа), спасти Карла/слэгов в Модоке (дни) или отстоять караул у Сальваторе в Нью-Рино (24 часа). В остальное время записка не показывается.

Отменяет: Необходимость держать в уме часы и дни именно для этих трёх срочных квестов.

Характеристики: Кламат: самогонный аппарат (24 ч); Модок: отсчёт по слэгам (дни); Нью-Рино: караул Сальваторе (24 ч); Вне этих квестов: скрыт

**Карточка EN** (v1.2, QUEST TIMERS): PIP-BOY TIMERS (3 TIMED QUESTS). A subtle sticky note inside the Pip-Boy screen that appears ONLY while one of three timed quests is running: Whiskey Bob's still in Klamath (24h), Karl/Slags in Modoc (days), or Salvatore's watch in New Reno (24h). Hidden at all other times.

Fixes: Guessing hidden countdown clocks on Fallout 2's three timed quests.

Specs: Klamath: Whiskey Bob still (24h); Modoc: Slag countdown (days); New Reno: Salvatore guard shift (24h); Otherwise: completely hidden

**Сверка и главная проблема:** Три таймера, одна записка по приоритету.

**Факты, ограничения и рекомендация:** JS:309; каталог fo2_pip_timers.dat 9/9 выиграли (5 FRM, INT, SSL, README, иллюстрация). gl_pipboytimer.int SHA f7bf60340c92a4ad58b329952d5ad0aa7838250bb6ed91f06ef970fdee01bb2c; SSL:30–37,57–74,88–89 still 24 часа, masontmr +24 часа, Slags в днях; рисует в Пип-Бое active>0, приоритет still→Salvatore→Slags. Срабатывание/исчезновение на сейве не проверялось.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 18. mapblur | INTERFACE UPSCALED & MAPBLUR FX

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2.1, ЧЕТКИЙ ИНТЕРФЕЙС): Чёткое масштабирование меню под высокие мониторы и опциональное размытие фона только за окнами Паузы, Персонажа и Пип-Боя (диалоги, инвентарь и торговля остаются резкими). По умолчанию размытие выключено (Enable=0), включается тумблером в настройках лаунчера.

Отменяет: Пестроту карты на паузе и мелкие кнопки меню на высоких разрешениях.

Характеристики: Где размывает: Пауза, Персонаж, Пип-Бой; Диалоги и рюкзак: без размытия; По умолчанию: выключено (Enable=0); Переключатель: в настройках лаунчера

**Карточка EN** (v2.1, CRISP UI & BLUR): INTERFACE UPSCALED & MAPBLUR FX. Crisp upscaled UI artwork for modern displays plus optional background blur behind Pause, Character, and Pip-Boy overlays—keeping dialogue, inventory, and barter sharp. Off by default (Enable=0) and toggleable in the launcher.

Fixes: Visual clutter behind menus and tiny buttons on high-DPI monitors.

Specs: Blur scope: Pause, Character, Pip-Boy; Dialogue & inventory: unblurred; Default state: disabled (Enable=0); Toggle: in launcher settings

**Сверка и главная проблема:** Размытие выключено, часть UI уменьшена поздним RU слоем.

**Факты, ограничения и рекомендация:** JS:328; DB_MapBlurFX gl_map_blur_fx.int 62267eb776c6/shaders/mapblur.fx 1e77a484963f, INI:2–10 Enable=0, Pause/CharacterScreen/PipBoy=1, Inventory/Containers/Barter/UseScreen/Dialog=0; main.py:1509–20,1980–85 реальная привязка. fo2_interface_upscaled.dat 88, 15 игровых заменяет rpu_russian.dat и 1 служебный readme pip_timers. helpscrn 960×720→640×480, twnbrokn 700×682→450×450, eg_vct01 1024×768→640×480. Не поломка выключенного blur; уточнить апскейл и точечные локализованные текстуры; визуальный тест.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 19. audio_unlocked | РАЗБЛОКИРОВАННЫЕ ЗВУКИ ОРУЖИЯ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v1.1, ЗВУКИ BLACK ISLE): Возвращает в строй скрытые звуковые вариации выстрелов, ударов и перезарядки, которые лежали в архивах Black Isle с 1998 года, но не звучали из-за ошибки старого движка.

Отменяет: Монотонное «тук-тук» одним и тем же звуком при каждой стрельбе очередями.

Характеристики: Звуки: подлинные архивы 1998 г.; Поддержка: sFall; Вариации: 2–3 на оружие; Конфликты: нет

**Карточка EN** (v1.1, 1998 AUDIO ARCHIVE): RESTORED BLACK ISLE WEAPON AUDIO. Unlocks alternate gunfire, impact, and reload sound variations that shipped inside Black Isle's 1998 archives but never played due to an engine lookup bug.

Fixes: Repetitive single-sample weapon sounds during burst fire.

Specs: Source: authentic 1998 archives; Integration: native sFall; Variations: 2–3 per weapon; Conflicts: none

**Сверка и главная проблема:** 64 правила, не 2–3 звука на любое оружие.

**Факты, ограничения и рекомендация:** JS347–363; turn07_gameplay_fixes gl_weapon_sfx_variation.int 82620e637cc77651 = Agent_Bridge/Turn07/Mods/overlay/scripts; SSL114–157. rpu_y_ecco config/sfx_weapon.ini f96b71f1e309e664 64 активных,37 A/27 H/0 R;59 со списком1,2, четыре принудительных2, одно3 (не три звука). HD нет скрипта/конфига. Исправить перезарядку, диапазон, sFall сам по себе/без конфликтов. Слушать только в игре при разрешении.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 20. music | СТУДИЙНЫЙ САУНДТРЕК МАРКА МОРГАНА

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP+HD sFall.

**Карточка RU** (44.1 кГц, СТЕРЕО 44.1 КГЦ): Тревожный эмбиент Марка Моргана в студийном качестве: вместо пережатого моно 22 кГц с диска 1998 года звучит чистый стереопоток 44.1 кГц (31 композиция, 369 МБ), который не обрывается даже во время разговоров.

Отменяет: Глухую «бочку» старого CD-сжатия и тишину в диалогах.

Характеристики: Треков: 31 композиция (369 МБ); Формат: стерео ACM (вместо моно 22 кГц); Частота: 44.1 кГц; Музыка в диалогах: включена

**Карточка EN** (44.1 kHz, 44.1 KHZ AUDIO): MARK MORGAN STUDIO SOUNDTRACK. Mark Morgan's haunting dark-ambient score restored to 44.1 kHz stereo (31 tracks, 369 MB), replacing the muffled 22 kHz mono files of 1998 and continuing seamlessly through dialogue.

Fixes: Muffled 1998 compression and dead silence during NPC conversations.

Specs: Tracks: 31 ambient pieces (369 MB); Format: stereo ACM (vs 22 kHz mono); Sample rate: 44.1 kHz; Dialogue music: enabled

**Сверка и главная проблема:** 31 ACM ~369 МиБ, GP ещё WAV 1,047 ГБ.

**Факты, ограничения и рекомендация:** JS366–382; GP/HD по31 ACM386836875B=368,92 МиБ (386,84MB), заголовки stereo44100. Только GP ещё31 WAV PCM stereo/44100 1047189076B, те же имена; DShow: ddraw.ini313–319,327,1359 EnableMusicInDialogue1. HD WAV нет. CHANGELOG24 WAV/DShow, карточки RU/EN только ACM. Не обещать непрерывный звук на любом движке; проверка только метаданных заголовков, без воспроизведения.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 21. crafting | WASTELAND CRAFT & PIPE WEAPONS

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v2.0, САМОПАЛЫ И КРАФТ): Кустарное оружие и полевой крафт Пустоши (44 рецепта): самопалы из водопроводных труб, арбалеты, коктейли Молотова и шипы под колёса. Встречается у шпаны Дыры и рейдеров — в Арройо и Храме Испытаний чужеродного оружия нет.

Отменяет: Пустой старт и странную ситуацию, когда у оборванных бандитов из оружия либо нож, либо сразу дорогой пистолет.

Характеристики: Кустарный арсенал: самопалы и арбалеты; Рецепты: 44 рецепта крафта EcCo; Спавн: Дыра и рейдеры; Канон Арройо: не тронут

**Карточка EN** (v2.0, CRAFT & PIPE GUNS): WASTELAND CRAFT & PIPE WEAPONS. Gritty wasteland improvisation (44 crafting recipes): pipe zip-guns, crossbows, Molotov cocktails, and caltrops. Distributed realistically among Den thugs and raiders while keeping Arroyo and the Temple of Trials untouched.

Fixes: Awkward early-game weapon jumps straight from shivs to pristine factory pistols.

Specs: Scrap arsenal: pipe guns & crossbows; Recipes: 44 EcCo crafting blueprints; Spawns: The Den & raiders; Arroyo canon: strictly preserved

**Сверка и главная проблема:** 44 рецепта, арбалетов и специальной ловушки под колёса не подтверждено.

**Факты, ограничения и рекомендация:** JS385–401; rpu_y_ecco config/pbs_craft.ini c186d1c8c91fdcf7 44 активных Recipe; qa_balance_phase3 gl_pbs_craft.int 89bee931e0125fa5; ZIP_GUN L585, Molotov182, trap kit spike354. Crossbow нет среди44/EN pro_item. Шипастая ловушка не доказательство шипов под колёса. ecco_top_compat data/worldmap L407/418 у KLA_Bandits/KLA_Homeless PID300 Zip Gun, не Дыра/не неизменность карт Арройо. CHANGELOG127 корректно44. Исправить список и проверить меню/ресурсы.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 22. hunting | HUNTING, HARVESTING & FIELD SURVIVAL

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v2.0, ОХОТА И РАЗДЕЛКА): Охотничий нож и навык «Скиталец» наконец кормят героя: со свежих туш гекконов и скорпионов снимаются шкуры, хвосты на противоядие и мясо, которое можно поджарить на костре без радиации.

Отменяет: Бесполезность «Скитальца» и пустую трату времени на отстрел ящериц в начале игры.

Характеристики: Добыча: шкуры, мясо, железы; Готовка: жарка мяса на кострах; Навык: Скиталец (Outdoorsman); Экономика: честный старт дикаря

**Карточка EN** (v2.0, HUNTING): HUNTING, HARVESTING & FIELD SURVIVAL. Makes Outdoorsman and hunting gear genuinely useful: skin geckos and radscorpions for pelts, tails, and meat you can cook over campfires for clean healing.

Fixes: Useless early-game wildlife kills and a neglected Outdoorsman skill.

Specs: Harvest: hides, meat, glands; Cooking: clean campfire steaks; Skill: Outdoorsman scaling; Economy: honest tribal survival

**Сверка и главная проблема:** Нет доказательства приготовления на костре без радиации.

**Факты, ограничения и рекомендация:** JS404–420; rpu_y_ecco gl_pbs_monster_parts.int 265fa904e3bb211f читает ecco_config/loot.ini MONSTER_PARTS enable1 L23–25. pbs_craft.ini54 MEAT_STEW PID628 требует нож4/236, First Aid+Outdoorsman80, готовые jerky/iguana; L82 ANTIDOTE хвост/два малых хвоста и Doctor+Outdoorsman50. Рецепта жареного на костре/полевого огня нет, добычу мяса всех видов не гарантировать. HD обычные шкуры/хвосты не EcCo. Проверить добычу/крафт.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 23. highwayman | HIGHWAYMAN OVERHAUL & TRUNK FIX

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP оба баланса; HD общие фиксы без EcCo.

**Карточка RU** (v3.2, АВТО ХАЙВЕЙМЕН): Надёжный «Хайвеймен»: багажник больше не теряет сложенное добро при переездах, расход ядерных батарей приведён в чувство, а Смитти и Т-Рэй честно чинят и форсируют движок.

Отменяет: Кошмар с пропавшим багажником машины и прожорливостью батарей.

Характеристики: Багажник: 100% сохранность лута; Регулятор Смитти: -30% расхода; Тюнинг: работает как положено; Скрипты: проверены

**Карточка EN** (v3.2, HIGHWAYMAN): HIGHWAYMAN OVERHAUL & TRUNK FIX. A dependable Chrysalis Highwayman: the trunk stops vanishing on map transitions, energy cell fuel burn is properly balanced, and Smitty and T-Ray handle repairs and upgrades cleanly.

Fixes: The notorious disappearing car-trunk bug and excessive microfusion fuel drain.

Specs: Trunk: 100% item persistence; Fuel regulator: -30% drain; Upgrades: fully functional; Scripts: verified

**Сверка и главная проблема:** Экономика машины отличается по профилям; абсолютная гарантия багажника не доказана.

**Факты, ограничения и рекомендация:** JS423–439; rpu_y_ecco gl_pbs_car_rebalance.int читает CAR_TRAVEL; ecco_config/misc.ini149–161 enable_tweaks1, speed.75, base75, regulator−30, blower25; vanilla−50 по INI; HD EcCo отсутствует. dcsmitty.int GP compat5e2068a51857 HD uncensored abb4172886d3; nctray.int uncensored оба492a0ecb1cbf = tools/nctray.int. CHANGELOG76–78,91–92. Уточнить профиль; живой тест багажника/переходов.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 24. encounters | CURATED ENCOUNTERS & WORLD ENGINE

**РАБОТАЕТ ПОЛНОСТЬЮ (статически)**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v5.1.5.1, БАЛАНС ВСТРЕЧ): Исправление таймера карты мира на быстрых процессорах (WorldMapEncounterFix=1, Rate=28): случайные встречи происходят в нормальном ритме 1998 года, а не каждые три секунды пути.

Отменяет: Бесконечный спам засад на каждом квадрате карты из-за высокой частоты современного CPU.

Характеристики: Спам встреч: устранён; Темп карты: откалиброван (Rate=28); Выбор боя: по навыку Скитальца; Карта: 16:9 панорама

**Карточка EN** (v5.1.5.1, ENCOUNTER PACING): CURATED ENCOUNTERS & WORLD ENGINE. Fixes the modern-CPU worldmap travel timer bug (WorldMapEncounterFix=1, Rate=28) so random encounters roll at authentic 1998 pacing instead of spamming ambushes every three seconds.

Fixes: Non-stop encounter ambush spam caused by modern processor clock speeds.

Specs: Ambush spam: eliminated; Map pacing: calibrated (Rate=28); Avoidance: Outdoorsman rolls work; Worldmap: 16:9 panorama

**Сверка и главная проблема:** Настройки случайных встреч подтверждены; ритм 1998 не измерен.

**Факты, ограничения и рекомендация:** JS442–458; ddraw.ini568/584/586 FPSPatch1/Fix1/Rate28, текст580–582 об отвязке от скорости; фактическая DLL содержит ключи, настройки карты264/265/271. Не обещать отсутствие спама, избегание, картинку16:9 или точный ритм без живой проверки; CE отдельно.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 25. graphics | ЧЁТКИЕ ПИКСЕЛИ 2X, РАЗРЕШЕНИЕ И RESHADE

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall; ReShade GP.

**Карточка RU** (v4.2, 2K / 4K И RESHADE): Поддержка 1080p, 1440p и 4K в 32-битном цвете: по умолчанию включены хрустящие чёткие пиксели (без мыла), крупные кнопки меню и безрамочное окно с плавным Alt-Tab. Встроены чистые цветовые профили ReShade (выравнивание градиентов и тон без размытия шрифтов).

Отменяет: Мыло растянутой картинки, крошечные кнопки меню, мыльный FXAA и вылеты при сворачивании Alt-Tab.

Характеристики: Разрешения: до 4K UHD (32-бит); Картинка: чёткие пиксели или сглаживание; ReShade: Deband + LUT без мыла; Масштаб меню: 2X / 4X крупный интерфейс

**Карточка EN** (v4.2, 2K / 4K & RESHADE): CRISP 2X SCALING, HI-RES & RESHADE. Supports 1080p, 1440p, and 4K in 32-bit color: crisp integer-style 2x pixel scaling by default, readable oversized menu controls, borderless Alt-Tab stability, and optional non-blurry ReShade LUT presets.

Fixes: Blurry upscaling, microscopic HUD buttons, smeared FXAA text, and Alt-Tab crashes.

Specs: Resolutions: up to 4K UHD (32-bit); Filtering: crisp Point or Bilinear; ReShade: Deband + clean LUT; UI Scale: 2X / 4X readable layout

**Сверка и главная проблема:** Фильтр сейчас Bilinear; ReShade только GP; CE scale иной.

**Факты, ограничения и рекомендация:** JS461–477; ddraw139/141 2560×1440, f2_res28/29 1280×720,35 32bit,42/45 borderless,181 menu1. main1220 default point,1473/1747 0=Point/2=Bilinear; текущий169 TextureFilter2, не сбой дефолта. index357–359 1080/1440/4K; main1720–1747 1/2/4 и минимум640×480; CE 4×→ce_scale3. ReShade GP main1692–1708,2045–2090, d3d9.dll.off, Deband.fx/LUT.fx; HD пакет отсутствует. Уточнить разницу CE/sFall, проверить рендер.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 26. dustlight | ОБЪЁМНЫЙ СВЕТ DUSTLIGHT (CE)

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: experiment; GP/HD: HD CE experiment.

**Карточка RU** (v0.9.4-beta (опция в HD), [ЭКСПЕРИМЕНТ · ТОЛЬКО HD/CE]): [ЭКСПЕРИМЕНТ · ТОЛЬКО ДЛЯ CANON/HD] Альтернативный открытый SDL2-движок (dustlight.exe) с объёмным светом от ламп и костров и динамическим туманом войны. Важно: CE пока не исполняет sFall-скрипты (.int) и не читает ddraw.ini, поэтому основной режим запускается на стабильном sFall 5.1.5.1.

Отменяет: Плоскую равномерную засветку подземелий без теней и лучей.

Характеристики: Статус: эксперимент в HD (Play_Dustlight.bat); Туман войны: динамический SDL2; Ограничение: без sFall-скриптов; Основной движок: sFall 5.1.5.1

**Карточка EN** (v0.9.4-beta (HD extra), [EXPERIMENTAL · HD/CE ONLY]): DUSTLIGHT ENGINE (FALLOUT 2 CE). [EXPERIMENTAL · CANON/HD ONLY] An optional open-source SDL2 engine build (dustlight.exe) with dynamic fog of war and volumetric lighting. Note: CE does not execute sFall .int scripts or read ddraw.ini yet, so standard launches default to sFall 5.1.5.1.

Fixes: Flat, unshadowed dungeon lighting without atmospheric falloff.

Specs: Status: optional HD extra (Play_Dustlight.bat); Fog of war: dynamic SDL2 lighting; Limit: no sFall hooks/scripts; Primary engine: sFall 5.1.5.1

**Сверка и главная проблема:** 0.9.4-beta/SDL2 с собственным светом, не полный sFall.

**Факты, ограничения и рекомендация:** JS480–496; HD dustlight.exe SHA4f62daebe63567ee, строки0.9.4-beta/SDL2/hd_lighting.hlsl/HD:lighting up/bloom; BAT L8 запускает его. main1034–1046,1231 HD default Dustlight, GP fallout2.exe1031. Строка миграции ddraw.ini→game.cfg существует, но не чтение всех sFall настроек. Динамический туман войны сцены не подтверждён (строка о worldmap). Реальное освещение/совместимость только LIVE; не переносить VFS sFall на CE.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 27. worldmap | PANORAMIC EXPANDED WORLDMAP

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall; CE частично неизвестно.

**Карточка RU** (v3.1, ПАНОРАМА 16:9): Полноэкранная широкоформатная карта Северной Калифорнии (WideWorldMap + ExpandWorldMap) без чёрного квадрата 640×480: весь путь от Арройо до Наварро и Сан-Франциско виден с маркерами переходов и плавным шрифтом.

Отменяет: Маленькое окошко карты мира 4:3 посреди чёрного экрана на мониторах 2K и 4K.

Характеристики: Формат: 16:9 / 21:9; Обзор: от края до края; Рамка: чистая; Чёткость: высокая

**Карточка EN** (v3.1, 16:9 PANORAMA): PANORAMIC EXPANDED WORLDMAP. True fullscreen widescreen Northern California worldmap (WideWorldMap + ExpandWorldMap) replacing the cramped 640x480 box—showing the full stretch from Arroyo to Navarro and San Francisco with travel markers.

Fixes: The tiny 4:3 worldmap window floating in black borders on 2K and 4K displays.

Specs: Aspect: 16:9 / 21:9; View: edge-to-edge map; Frame: clean high-res border; Clarity: sharp

**Сверка и главная проблема:** Широкая карта требует логической высоты720, 21:9 не проверено.

**Факты, ограничения и рекомендация:** JS499–515; ddraw264/265/271/1427 ExpandWorldMap/WideWorldMap/Markers/Font1, требование890×720 L262. enhanced_worldmap 23/23, wrldmp00 350×300; worldmap.frm rpu_russian.dat 890×720 SHA7bebcb0e3b. 1080p/2×960×540 не достигает720; не доказано от края до края, вся карта сразу или 21:9. CE строка WorldMapTravelMarkers, не все ключи. RU «плавный шрифт» опущен EN. Проверить карту разных экранов.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 28. last_stand_ai | УМНОЕ ПОВЕДЕНИЕ ВРАГОВ В БОЮ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба баланса, HD выключен.

**Карточка RU** (v1.2 (Expanded · Тест), [ТОЛЬКО EXPANDED · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Продуманное поведение врагов в бою (gl_laststand): раненые стрелки не убегают на край карты, а отходят на дистанцию до 12 гексов и продолжают огонь; супермутанты, роботы, Когти смерти и чужие не паникуют (FearlessBrutes); тяжелораненый боец с шансом 8–12% (зависит от ST/EN) может пойти в последний рывок. Устранено зацикливание боевых реплик и пустых атак у вырубленных и бегущих врагов в 10 скриптах случайных встреч. На случайных встречах вооружённый бегущий враг с шансом 25% бросает оружие и сдаётся, а при побеге за край карты (>= 14 гексов) даёт 50% ОО без повторного фарма (сюжетные боссы вроде Каги и города не затрагиваются).

Отменяет: Нудную погоню за последним подбитым бандитом по всей карте, панику роботов и глупую сдачу сюжетных боссов.

Характеристики: Статус: только Expanded (в Canon / Clean отключён); Ярость отчаяния: 8–12% (12 уникальных реплик); Отход стрелков: до 12 гексов, 4 класса без паники; Случайные встречи: 25% сдача, 50% ОО при бегстве

**Карточка EN** (v1.2 (Expanded · Testing), [EXPANDED ONLY · TESTING]): LAST STAND & SMART COMBAT AI. [ACTIVE IN EXPANDED · TESTING] Smarter wounded enemy behavior (gl_laststand): injured gunners kite up to 12 hexes and keep shooting instead of bolting mindlessly; super mutants, robots, deathclaws, and aliens stay fearless; critically wounded fighters have an 8–12% Last Stand surge (higher with ST/EN >= 7). Fixes combat-bark spam and inactive attack loops on knocked-out or fleeing enemies across 10 random-encounter scripts. On random encounters, fleeing armed foes have a 25% surrender chance, and escaping off the map edge (>= 14 hexes) awards 50% XP without save/load farming (story bosses like Kaga and towns are excluded).

Fixes: Chasing fleeing raiders across huge maps, panicking robots, and silly boss surrenders.

Specs: Status: Expanded only (disabled in Canon / Clean); Last Stand surge: 8–12% (12 unique combat barks); Kiting & Fearless: 12-hex kite, 4 fearless types; Random encounters: 25% surrender, 50% XP on edge flee

**Сверка и главная проблема:** 12 гексов это снятие флага бегства, а не гарантированная дистанция.

**Факты, ограничения и рекомендация:** JS518–534; GP uncensored gl_laststand.int SHA59d4ad61fa29dfa9 = tools, HD INT нет/Enabled/Surrender/Escape0. GP INI3–40 1/12/8/1/1/25/1/14/16. SSL144–173 12 фраз,290–293 HP<=22% или<=15 и<=30%,397–408 четыре fearless ID3/10/13/16,445–455 один бросок сдачи для подходящих;464–468 >=12 снимает fleeing, не приказывает держаться<=12/стрелять. 478–482 ST/EN>=7 +2% каждый=8/10/12. 415–424 бегство>=14 от цели И<=16 от края. 297–331 половина XP только подходящим уроненным игроком/партией, paid UID. Turn07 10 ec*.int присутствуют. Поведение/фарм LIVE.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 29. uncensored | AUTHENTIC UNCENSORED TRANSLATION

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v2026.2, 18+ БЕЗ ЦЕНЗУРЫ): Жёсткий перевод Пустошей 18+ без цензурного сглаживания (гибрид точности 1С и дерзости Фаргуса): в 66 файлах восстановлены 517 резких реплик строго по английскому оригиналу (Нью-Рино, Дыра, Наварро, Майрон, боевые выкрики, включая женские диалоги), уточнён «оральный массажист» в диалогах порностудии, исправлены смысловые ляпы и опечатки. В обоих профилях также возвращены английские тексты меню настроек экрана, боевых выкриков (Мирия, Сулик) и описаний критов.

Отменяет: Сглаженную цензуру 1С, смысловые искажения (вроде голого «массажиста» и «минировал члены Анклава»), кириллицу в английском режиме и сломанные кодировки.

Характеристики: Жёсткий 18+: 66 файлов / 517 восстановленных строк; RU и EN: паритет меню, женских диалогов и выкриков; Говорящие головы: полная синхронизация губ; Кодировка: чистый CP1251 / ANSI без кракозябр

**Карточка EN** (v2026.2, UNCENSORED): AUTHENTIC UNCENSORED DIALOGUE. Uncensored 1998-style Wasteland localization pairing 1C's accurate lore terminology with Fargus's gritty New Reno tone: restores 517 gritty 18+ lines across 66 files directly from the English original (New Reno, The Den, Navarro, Myron, combat barks, and female parity), clarifies adult studio wording, and fixes translation blunders. Also restores clean English text for screen settings, combat barks (Miria, Sulik), and crit messages in both profiles.

Fixes: Sanitized censorship, mistranslations, Russian text leaking into English mode, and broken text encodings.

Specs: Uncensored 18+: 66 files / 517 restored lines; RU & EN: screen menu, female & bark parity; Talking heads: full lip-sync parity; Encoding: clean CP1251 / ANSI

**Сверка и главная проблема:** 517/517 исправлений подтверждены, полная синхронизация речи нет.

**Факты, ограничения и рекомендация:** JS537–553; по списку NEW из Backups/pre_FIX202_uncensored_18plus_20261229/diff_report.md и текстам реальных победителей 517/517 ID в66 файлах, оба профиля включая vcrandal105. EN combatai3811/pro_crit588/scrnset91 без кириллицы, 40177 присутствует (FIX203). kcsulik.msg242 уникальных LipTag,241 имеют пары, slk10b отсутствуют LIP/ACM. Исправить абсолютное обещание, не считать весь перевод идеальным; целевые диалоги/речь LIVE.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 30. foxx_pack | НАСЛЕДИЕ FOXX (REBUILD PACK)

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v19.03.26, [ПАКЕТ FOXX]): Отдельный модуль с лучшими наработками Foxx (foxx_rebuild_tribute.dat): надеваемые очки без занятия рук (зеркальные +1 Харизма и обычные +1 Восприятие), полные женские диалоги (359 файлов без мужских окончаний), силовой взлом монтировкой AleSiS, починка лифтов АЗОС (EPA), 89 кадров брони для головы Кэссиди, 5 486 файлов озвучки спутников в броне, сейфы Бишопов и смерти супермутантов.

Отменяет: Застревания в лифтах EPA, кривой взлом монтировкой, мужские обращения к героине и держание очков в руке вместо оружия.

Характеристики: Женские диалоги: 359 файлов (RU/EN); Очки без рук: зеркальные +1 CH, обычные +1 PE; Голова Кэссиди и озвучка: 89 кадров / 5 486 фраз; Смерти супермутантов: 409 спрайтов Pixote

**Карточка EN** (v19.03.26, [FOXX PACK]): FOXX REBUILD TRIBUTE PACK. A dedicated tribute module packing Foxx ReBuild's finest improvements: wearable stat glasses leaving hands free (Mirrored Shades +1 CH, Eyeglasses +1 PE), complete female dialogue parity (359 files), crowbar forced-entry by AleSiS, fixed EPA elevators, 89 armored Cassidy head frames, 5,486 armored speech files, Bishop safes, and Pixote's super-mutant deaths.

Fixes: EPA elevator traps, broken crowbar forcing, misgendered female dialogue, and holding eyeglasses in weapon slots.

Specs: Female dialogues: 359 files (RU/EN); Hands-free eyewear: +1 CH shades / +1 PE glasses; Cassidy & speech: 89 frames / 5,486 armored files; Mutant deaths: 409 Pixote sprites

**Сверка и главная проблема:** 5486 файлов ACM+LIP, а не 5486 фраз и не из Foxx DAT.

**Факты, ограничения и рекомендация:** JS556–572; foxx_rebuild_tribute.dat1286 записей,359 RU+359 EN dialog_female,89 FRM cas*,409 art/critters, последние два набора выигрывают; ни одна female не победила непосредственно Foxx. GP EN352 female_fix/6 turn07/1 medicine, RU354 uncensored/4 turn07/1 medicine; HD EN351 female_fix/7 turn07/1 arroyo, RU355 uncensored/4 turn07. armored_talking_heads_speech.dat5486/5486,2743 ACM+2743 LIP. EN files верно, RU phrases нет. gl_glasses.int uncensored66c58ddc34c74c68=tools; SSL50–108 +1CH PID433/+1PE PID415 cap10. Foxx3 maps incl epamain1/2, niabissf/nimrbsf/nimrsbsf, поздние INT; лифт/сейф/монтировка/женские окончания/речь LIVE. INI v1.0.0 vs v19.03.26 возможная дата исходника, не приравнивать.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 31. wasteland_voices | WASTELAND VOICES (ЖИВЫЕ ГОЛОСА ПУСТОШИ)

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v1.1.0 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Живой фон во всех 23 поселениях Пустоши: прохожие делятся слухами, реагируют на Силовую Броню и тяжёлые пушки (даже при Интеллекте < 4), шепчутся при виде Маркуса или Гориса, а Мирия и напарники выкрикивают фразы в дороге и при критических попаданиях в бою (проверка по флагам атакующего). Починена привязка к городам и Убежищу 13, возвращено 249 молчавших реплик.

Отменяет: Мёртвую тишину на улицах городов и равнодушных прохожих, не замечающих вашу Силовую Броню или мутантов в отряде.

Характеристики: Статус: включён в Расширенном режиме; Охват: 23 поселения (692 строки RU/EN); Реакции: броня, ствол, мутанты, IN < 4; Управление: вкл/выкл в лаунчере

**Карточка EN** (v1.1.0 (Active · Testing), [ACTIVE · TESTING]): WASTELAND VOICES (REACTIVE BARKS). [ACTIVE IN EXPANDED · TESTING] Reactive town atmosphere across all 23 settlements: citizens comment on local quests, Power Armor, heavy weapons, low-INT characters, and mutant/deathclaw allies, while companions bark during travel and true attacker critical hits. Town mappings and 249 post-talk reactions fully restored.

Fixes: Silent town streets where citizens ignore Power Armor and super mutants.

Specs: Status: active in Expanded profile; Scope: 23 towns (692 RU/EN lines); Triggers: PA, guns, allies, IN < 4; Toggle: launcher settings

**Сверка и главная проблема:** 692 текстовых реплик, не записанная озвучка.

**Факты, ограничения и рекомендация:** JS575; wasteland_voices.dat SHA65d613a724df, L42,2 INT+4 MSG; RU и EN по692 уникальных ID wv_dialog, по733 в custom; gl_wv_core.ssl285–299 15 групп262 ID; extended204–220 ещё8 групп136 ID, 3 убежища делят набор. 23 группы ≠23 независимых поселения. float_msg 328–345 TALK без открытия диалога,427+ крит напарника урон>=25 вероятность45%, пауза4с. INI EnableMod/CoreRPU/ExtendedMods=1 и 4 ReactTo*=1; main.py1989–1994 связь. 249 исторических не подтверждено; CHANGELOG221 692/23 уточнить. Проверить float_msg в игре.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 32. dynamic_theft | НОВОЕ ВОРОВСТВО И БДИТЕЛЬНОСТЬ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v1.3 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Полноценная система собственности и стелса: отслеживает незапертые шкафы и предметы на столах, разделяет свои и чужие вещи, учитывает конус обзора, свет клетки (tile_light), штраф шумной брони (металлическая -15%, силовая -30%), Стелс-бой (+40%), отмычки (+15%) и 13 перков. В радиусе 7 гексов свидетели суммируют штраф кражи (до -45%, боковой обзор без Стелса 1–3 гекса) и выводят сводку при открытии кармана; при поимке карман закрывается и охрана в пределах 12 гексов открывает диалог ареста: уговор, откуп (150% цены; крупные кражи от 400 кр.), отсидка 6 ч в НКР, Брокен Хиллс или Реддинге (штраф/выдворение в Городе Убежища) либо подворотня (до 4–10 HP).

Отменяет: Халявный вынос незапертых шкафов и столов, карманные кражи посреди толпы без штрафа и мгновенную бойню со всем городом.

Характеристики: Статус: включён в Расширенном режиме; Толпа и свет: 7 гексов, штраф до -45% + tile_light; Штрафы и перки: Металл -15% / СБ -30%, 13 перков; Арест: уговор, откуп 150%, тюрьма (НКР/БХ/Реддинг), ГУ

**Карточка EN** (v1.3 (Active · Testing), [ACTIVE · TESTING]): DYNAMIC THEFT & WITNESS SYSTEM. [ACTIVE IN EXPANDED · TESTING] Full ownership and stealth system: monitors unlocked cabinets and tabletops with own-vs-stolen accounting, sight cones, tile lighting, armor noise penalties (Metal -15%, Power Armor -30%), Stealth Boys (+40%), lockpick tools (+15%), and 13 perks. Witnesses within 7 hexes stack up to a -45% penalty (side blind spots without Sneak closed at 1–3 hexes) and show a pocket summary; arrest auto-closes the pocket into guard dialogue within 12 hexes (Speech, 150% bribe, 6h jail in NCR/Broken Hills/Redding, Vault City fine/expulsion, or alley beatdown to 4–10 HP).

Fixes: Free looting of unlocked cabinets/tables, consequence-free pickpocketing in crowds, and instant town-wide massacres.

Specs: Status: active in Expanded profile; Crowds & light: 7 hex scan, up to -45% + tile_light; Gear & perks: Metal -15% / PA -30%, 13 perks; Arrest: Speech, 150% bribe, jail (NCR/BH/Redding), VC exile

**Сверка и главная проблема:** 150% взятки не фиксированная итоговая цена; EN пропустил порог 400.

**Факты, ограничения и рекомендация:** JS594; dynamic_theft.dat d9fa7f5a16be, L43,3/3 победителя gl_dynamic_theft.int и RU/EN MSG. INI Enabled1 OnlyPeacefulTowns1 ScanRadius10 StealScanRadius7 close3 crowd max45 GuardCallRadius12 tile light1, metal15/power30/stealth40/tools15 major400. 13 PERK; SSL1094–1117 база max(городская ставка,1.5×стоимость), рецидив, скидка до60% и нижняя граница;1390–1410 6ч,1430 HP4–10. Не гарантированные конечные проценты; проверить свидетелей, арест и расчёт.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 33. npc_variety | РАЗНООБРАЗИЕ ВНЕШНОСТИ МАССОВКИ V2.0

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v2.0 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Убирает клонов на улицах городов (более 100 скриптов массовки по 40+ картам): горожане, рабочие, жители Дыры, охрана НКР, бойцы Мордино и Райт, панки и стражи Ши, шахтёры Реддинга, работорговцы, сироты (модели из Nevada и Mutants Rising) и гули Гекко получают разную внешность по климату города, полу, классу брони и доступным анимациям. Добавлены 27 моделей из Mutants Rising, убрана подмена гулей человеческими моделями и включён равномерный подбор без повторов (AdaptiveCap=1, KeepClassicPct=20). Именные и квестовые персонажи, напарники и супермутанты остаются в оригинале.

Отменяет: Толпы одинаковых клонов в городах и ошибочные человеческие модели у гулей Гекко.

Характеристики: Статус: включён в Расширенном режиме; Охват: 100+ скриптов + 27 моделей Mutants Rising; Равномерность: AdaptiveCap=1, KeepClassicPct=20 (NV_MAPS6); Безопасность: art_exists + Tier Lock (без VAULT13.GAM)

**Карточка EN** (v2.0 (Active · Testing), [ACTIVE · TESTING]): NPC CROWD VARIETY V2.0. [ACTIVE IN EXPANDED · TESTING] Eliminates town clones across 100+ generic crowd scripts over 40+ town maps: citizens, dockworkers, Den squatters, NCR cops, Mordino/Wright mobsters, Shi punks and guards, Redding miners, slavers, orphans (Nevada and Mutants Rising models), and Gecko ghouls receive varied looks matching town climate, gender, armor tier, and weapon animations. Adds 27 ported Mutants Rising sprites, fixes Gecko ghoul model leaks, and distributes models evenly without crowding (AdaptiveCap=1, KeepClassicPct=20). Named/quest NPCs, companions, and super mutants stay unchanged.

Fixes: Crowds of identical town clones and mismatched human models on Gecko ghouls.

Specs: Status: active in Expanded profile; Scope: 100+ scripts + 27 Mutants Rising sprites; Distribution: AdaptiveCap=1, KeepClassicPct=20 (NV_MAPS6); Safety: art_exists + Tier Lock (no VAULT13.GAM edits)

**Сверка и главная проблема:** 27 новых префиксов есть; 92 разрешённых SCR, не 100+; полиция NCR исключена.

**Факты, ограничения и рекомендация:** JS613; npc_variety.dat f146ecd709b4 L44,2128 FRM+INT+critters.lst (победитель), 32 префикса,27 имеют FRM на индексах162–188 из189. gl_npc_variety.ssl393–425 92 разных SCR_* возвращают разрешённый класс;7 исключены (99 определений). SCCOP/SCCGTGRD и NMCOPP защищены L395,344; 40+ карт не доказаны фактическими заменами. 383–390/763–779 ограничители напарников/голов/видов; NV_MAPS6 art_exists KeepClassicPct20 AdaptiveCap1;792–806 малые группы<=16 до10%. CHANGELOG18 100+ и224–225 гули Sonora ошибочно (157–160 люди). Тест разнообразия/охраны.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 34. smooth_arrow | ПЛАВНАЯ СТРЕЛКА И БЕГ ПО КЛИКУ ВНЕ БОЯ

**РАБОТАЕТ ПОЛНОСТЬЮ (статически)**. Каталог: testing; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v1.1 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Убирает необходимость постоянно переключаться между стрелкой и прыгающим по гексам курсором вне боя: вы всегда управляете плавной стрелкой, а клик по пустой земле сразу запускает штатную ходьбу или бег (с учётом AlwaysRun, Shift и контракта sFall 5.1.5.1). При входе в бой автоматически включается классический гекс, чтобы видеть цену пути в ОД и красные кресты.

Отменяет: Дёрганный гексовый курсор при прогулках по городам и лишние переключения ПКМ вне боя.

Характеристики: Статус: включён в Расширенном режиме; Вне боя: плавная стрелка + клик по земле; В бою: классический гекс с ценой ОД; Защита: проверка объектов sFall 5.1.5.1 + HUD

**Карточка EN** (v1.1 (Active · Testing), [ACTIVE · TESTING]): SMOOTH ARROW MOVE (OUT OF COMBAT). [ACTIVE IN EXPANDED · TESTING] Removes constant right-click toggling between arrow and hex cursors outside combat: keep a pixel-smooth arrow cursor at all times while clicking empty ground runs/walks natively (respecting AlwaysRun, Shift, and sFall 5.1.5.1 cursor checks). Automatically restores the hex cursor in combat for AP path costs and blocked tiles.

Fixes: Jerky hex-snapping cursor movement and repetitive RMB mode switching out of combat.

Specs: Status: active in Expanded profile; Out of combat: smooth arrow + ground click; In combat: classic hex cursor with AP cost; Safety: sFall 5.1.5.1 object & HUD guards

**Сверка и главная проблема:** Один активный скрипт, опции включены.

**Факты, ограничения и рекомендация:** JS632; L45 smooth_arrow.dat c2d1588eb888 1/1 INT. INI Enabled1 AutoArrowOutOfCombat1. SSL28–45 исключает HUD/объекты;73–81 штатный movement для клика (Shift/AlwaysRun в движке),102–110 режим боя,136–158 хуки мыши/режима/возврат. CHANGELOG248 верен. Проверить GUI/бег/AP глазами.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 35. tactical_encounters | ТАКТИЧЕСКИЕ СЛУЧАЙНЫЕ ВСТРЕЧИ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v1.0 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Оживляет навыки Скитальца (Outdoorsman), Скрытности (порог 40%+) и перки разведки на карте мира: при успешном обнаружении отряд выходит на тактическую позицию на краю карты (14–18 гексов от центра) вместо спавна в плотном кольце врагов, а при провале проверки возможна честная засада без 100%-ной безнаказанности.

Отменяет: Нелепый спавн прямо в плотном кольце рейдеров даже при высокой прокачке Скитальца.

Характеристики: Статус: включён в Расширенном режиме; Позиция на краю: 14–18 гексов от центра; Навыки и пороги: Скиталец + Скрытность 40%+; Перки: Скаут, Рейнджер, Следопыт, Призрак

**Карточка EN** (v1.0 (Active · Testing), [ACTIVE · TESTING]): TACTICAL RANDOM ENCOUNTERS. [ACTIVE IN EXPANDED · TESTING] Makes Outdoorsman, Sneak (40%+ threshold), and scouting perks tactical on the worldmap: successful spotting deploys your party at a map-edge flank (14–18 hexes out) instead of surrounded in the center, while failed rolls preserve honest ambushes.

Fixes: Unfair ambushes spawning you in the middle of a raider circle despite high Outdoorsman.

Specs: Status: active in Expanded profile; Edge deployment: 14–18 hexes from center; Skills & thresholds: Outdoorsman + Sneak 40%+; Perks: Scout, Ranger, Pathfinder, Ghost

**Сверка и главная проблема:** 14–18 гексов от центра врагов, не от края карты.

**Факты, ограничения и рекомендация:** JS651; L46 tactical_encounters.dat 501cd73c3826 1 INT+2 MSG; INI Enabled1 EdgeMinDist14 Max18 SneakAvoidMin40. SSL201–254 центр группы врагов=среднее координат; до6 направлений, свободные клетки для живого отряда, иначе остаются на месте. 266,292–355 обычные встречи, не спец/загрузка; max(Outdoorsman+бонус,Sneak−20+бонус), потолок80, Scout/Ranger/Pathfinder/Ghost ночью. Исправить геометрию и проверить тесную/открытую карту.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 36. survival_medicine_revive | МЕДИЦИНА, ОТДЫХ, ЕДА И СПАСЕНИЕ НАПАРНИКОВ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v3.0 (Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ТЕСТИРУЕТСЯ В РАСШИРЕННОМ РЕЖИМЕ] Медицина V3 и спасение напарников: короткое ожидание — 0 HP, в пути по карте +2 HP за 6 ч (до 50% здоровья); привал >= 6 ч — до 25% HP; еда — до 70%; платный отель — 100%. Первая помощь (6–32 HP, без наборов лечит до 50/65/75% HP, в бою за 2 ОД, крит x1.5 в бою / x2.5 вне боя), Доктор (травмы рук/ног 60/50/30 и глаз 75/65/45 — без сумки / сумка врача / саквояж парамедика), стимпаки (300/550 кр., штраф ОД при повторе за ход +0/+2/+4). Сбитый напарник истекает кровью по 4-ступенчатой шкале (окно спасения в бою +50%, после боя до ~8–11 мин, порог гибели 90–120 ед.), повторные попадания углубляют рану вместо мгновенной смерти (враги стараются бить стоящих), а осмотр даёт точный таймер при Докторе 80+ или диапазон при Докторе 40–79 / Первой помощи 65+.

Отменяет: Бесплатный автохил на голом камне, спам переломов с Доктором 20%, мгновенную гибель напарников от случайной очереди и слепой таймер нокаута.

Характеристики: Отдых и еда: 0 HP (ожид.) / 25% (привал) / 70% (еда) / 100% (отель); Лечение: ПП 6–32 HP (до 50/65/75% голой), Доктор 60/50/30, +0/+2/+4 ОД; Кровопотеря V3: +50% времени в бою (порог 90–120 ед.); Осмотр раненого: точный (Доктор 80+) / диапазон (Д 40+ или ПП 65+)

**Карточка EN** (v3.0 (Testing), [ENABLED · TESTING]): SURVIVAL MEDICINE, REST, FOOD & COMPANION REVIVE. [TESTING IN EXPANDED PROFILE] Medicine V3 & companion bleedout overhaul: waiting heals 0 HP, worldmap travel restores +2 HP per 6h (up to 50% HP); >= 6h field rest caps at 25%; food heals up to 70%; paid inns heal 100%. First Aid (6–32 HP, bare skill caps at 50/65/75%, 2 AP in combat, 1.5x combat / 2.5x non-combat crit), Doctor (limb thresholds 60/50/30 and eyes 75/65/45: bare / Bag / Paramedic), stimpaks (300/550 caps, repeated combat AP surcharge +0/+2/+4 AP). Downed companions bleed out on a 4-tier scale (+50% combat window, up to ~8–11 min post-combat, fatal threshold 90–120), follow-up hits deepen wounds (enemies prioritize standing threats), and inspecting shows an exact timer at Doctor 80+ or a range at Doctor 40–79 / First Aid 65+.

Fixes: Free 100% field healing exploits, low-skill Doctor spam, instant companion deaths from stray bursts, and blind knockout timers.

Specs: Rest & food: 0 HP wait / 25% camp / 70% food / 100% inn; Healing: FA 6–32 HP (50/65/75% bare cap), Doc 60/50/30, +0/+2/+4 AP; Bleedout V3: +50% combat timer (90–120 fatal depth); Inspect downed: exact (Doc 80+) / range (Doc 40+ or FA 65+)

**Сверка и главная проблема:** 300/550 базовая стоимость, а не цена; окно 8–11 минут не универсально.

**Факты, ограничения и рекомендация:** JS670; L66 qa_medicine_nagor_revive.dat 9ed82557a259 12INT+8MSG20/20; healing побеждает EcCo, barter Phase3; AP отдельно qa_ecCo_apcost_fix. tools/_pbs_fork/gl_pbs_healing_skills.ssl198–229,309–326 и ecco_config/misc.ini HEALING_SKILLS: ПП6–32 потолки50/65/75 при <50/50+/90+, крит×1.5/2.5; докторские пороги рук/ног/глаз60/50/30 и75/65/45: смещение−10, сумки+10/+30. Combat FA2ОД RepeatStimApPenalty2; survival_rest.ini6ч/25%, еда70%, travel2HP/6ч до50%. 300/550 PROTO_IT_COST tools/gl_survival_rest.ssl63–65. build/gl_companion_revive.ssl290–305,387–392,428–446,648–659 порог90–120 и150% окна, 3 нефатальные степени+смерть, повторное попадание может сразу убить (NativeFatalPreserve1); длинное окно зависит от EN. Doctor>=80 точно,40/ПП65 диапазон. tools/_pbs_fork/gl_pbs_apcost.ssl:79–82,121–130,527,568–570: +2 за каждый ранее использованный обычный стимпак в ход; Super здесь 0; +0/+2/+4 первые три, не жёсткий потолок. Победитель qa_ecCo_apcost_fix INT 142b133c2c31aa64734fa9d01d85a97b659224a3ceb6fc26091da72e56d42b9b содержит имена med_stim_penalty/med_payment/med_repeat/med_stims; тождество компиляции не доказано. Не менять формулы; тест лечения/таймера/смерти/цен.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 37. combat_ballistics | БАЛЛИСТИКА, ПРИЦЕЛИВАНИЕ И УКРЫТИЯ V3.2

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP UWE; Classic снимает, HD нет.

**Карточка RU** (v3.2 Final (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Система баллистики V3.2 Final и укрытий V2 (отключается переключателем «Классический EcCo» в карточке запуска при сохранении общих текстовых и квестовых правок): 10 отдельных профилей точности по классам оружия (ножи/рукопашная и пистолеты сильны в упор, ПП до 21 гекса, охотничьи/энерговинтовки и безгильзовые G11 на средней дистанции, оптика с плавной кривой 1-16 гексов и отдача тяжёлого оружия и Bozar в упор). Потолки головы, рук, ног и паха у винтовок и оптики растут отдельно от глаз после ближнего боя; сбитые с ног (KD) и вырубленные без сознания (KO) цели дают разные приоритеты и бонусы добивания, а минимальные 1-2% в прицел срабатывают только при реальном выстреле без стены и при наличии патронов. Дробовики 12 калибра бьют дальше со спадом урона по дистанции (картечь, жекан, «Дыхание Дракона»), обычные попадания в голову/глаза дают до +30%/+45% к урону, укрытия V2 режут точность за стенами и ящиками (-4/-8% торс, -6/-12% части тела), союзники уходят с линии огня на шаг за 1 ОД, а входящие криты дают редкий перелом (8%, макс 1 за бой).

Отменяет: Обрыв точности оптики на 8 гексах, провал прицела в голову из винтовок на дистанции, фальшивые 2% через стену и запредельную точность пулемётов в глаза.

Характеристики: Баллистика V3.2 Final: 10 профилей классов, плавный Scope Range, G11 -> long; Прицел и лежачие: раздельные KD и KO, честный пол 1–2% без стен; Укрытия V2 и 12к: -4/-8% торс (-6/-12% зоны) + спад урона картечи/жекана; Инициатива и отряд: шаг напарника за 1 ОД и 8% входящих переломов (1/бой)

**Карточка EN** (v3.2 Final (Active · Testing), [ACTIVE · TESTING]): COMBAT BALLISTICS V3.2, AIMED SHOTS & COVER V2. [ACTIVE IN EXPANDED · TESTING] Ballistics V3.2 Final & Cover V2 (can be toggled off via Classic EcCo on the launch card while keeping shared quest and text fixes): 10 distinct weapon-class curves (melee/pistols excel point-blank, SMGs to 21 hexes, rifles/G11 hold mid-range, scoped rifles use a smooth 1-16 hex ramp with close-range handling penalties on long/heavy/Bozar). Rifle/scope head, arm, leg, and groin caps scale independently from eyes past contact range; knocked-down (KD) and unconscious (KO) targets separate recovery and finisher ceilings, while the 1-2% lucky aimed floor triggers only on legal shots with clear walls and ammo. 12-gauge shells retain distance damage falloff, non-crit head/eye hits add up to +30%/+45% damage, Cover V2 applies -4/-8% torso (-6/-12% aimed) behind light cover, companions sidestep for 1 AP, and incoming enemy crits keep an 8% limb fracture chance (1/fight cap).

Fixes: Scoped rifle 7->8 hex cliff, rifle headshot collapse at mid-range, fake 2% behind walls/empty mags, and bloated SMG/heavy eye-shot caps.

Specs: Ballistics V3.2 Final: 10 weapon curves, smooth Scope ramp, G11 -> long; Aimed & downed: separate KD vs KO ceilings, legal-only 1–2% floor; Cover V2 & 12ga: -4/-8% torso (-6/-12% zones) + shell distance falloff; Init & squad: 1-AP ally sidestep and rare 8% limb fracture (1/fight)

**Сверка и главная проблема:** Пол 1–2 только для легального прицела в глаза, не любых прицельных атак.

**Факты, ограничения и рекомендация:** JS689; L78 combat_ballistics.dat bd796e12c44f (9PRO/3INT/2MSG,14/14); gl_combat_ballistics.int 0fc3acbdb9e1b099 = standalone. UWE gl_pbs_ai вытесняет Phase3/EcCo, gl_pbs_critical_table EcCo; Classic Phase3/EcCo. SSL1452–1471 10 профилей,1492–1511 PID352/391 long,350 Bozar;1678–1692 оптика1–16,1870–1891 KD/KO отдельные потолки;21 пистолет/ПП шкала предела глаза, не физическая дальность. 1783–1801 проверки патронов/дальности/стены;1901–1917 пол только legal видимой цели, <=head. INI ShotgunFalloff картечь100/75/45/20/10, жекан100/75/50/25, огненный100/50/15; AimedNormalBonus head30/eyes45 потолки12/15; IncomingLimbs8% условной попытки max1 новая травма/бой. Укрытия547–605 только проницаемые и прямой одиночный выстрел>=3, верхние6/12 зоны,4/8 торс, guard до0. MoveNative0 не выключает отдельный реальный шаг 2717–2756/2803–2805 клетка и1ОД после перемещения. CHANGELOG22 исторический 5/2 в1.1.2. Живой тест попадания/боеприпасов/напарника.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 38. stance_night_combat | СТОЙКА, МАНЁВР И НОЧНАЯ ТОЧНОСТЬ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP UWE; Classic снимает, HD нет.

**Карточка RU** (v1.0 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Два слоя внутри combat_ballistics.dat. Первый (NightFairness): темнота симметрично снижает точность игрока, напарников и врагов с логичными исключениями для роботов, подземных жителей и части существ, а в упор для гранатомётов и ракетниц свет и дистанция считаются без двойного штрафа. Второй (Стойка и манёвр): одиночный выстрел людей с места с нулевым остатком ОД даёт скидку -1 ОД на первый выстрел следующего хода (от 4 ОД, до первого шага), но делает стрелка на открытом месте на +4% уязвимее; отход минимум на 2 гекса после выстрела снижает точность врага по нему (-5% в открытом поле, -2% за укрытием). Отключается переключателем «Классический EcCo».

Отменяет: Нечестный иммунитет ИИ к темноте, двойной штраф гранатомётов в упор и однообразные перестрелки стоя на одной клетке.

Характеристики: Стойка: -1 ОД на первый выстрел после 0 ОД с места; Уязвимость: +4% в открытом поле при трате скидки; Манёвр: -5% в поле / -2% за укрытием (2+ гекса); Ночь и CQB: честный свет и гранатомёты/ракетницы

**Карточка EN** (v1.0 (Active · Testing), [ACTIVE · TESTING]): STANCE, MANEUVER & NIGHT COMBAT. [ACTIVE IN EXPANDED · TESTING] Two layers inside combat_ballistics.dat. NightFairness applies darkness accuracy penalties symmetrically to the player, allies, and enemies (with logical exceptions for robots, underground dwellers, and certain creatures) and normalizes CQB light/distance for launchers and grenades. Stance & Maneuver rewards human single-shot turns ending at 0 AP from standstill with a -1 AP discount on next turn's first shot (base 4+ AP, before moving), adding +4% incoming hit chance in the open when used; moving 2+ hexes after firing lowers incoming hit chance (-5% open, -2% behind cover). Toggled off by Classic EcCo.

Fixes: Asymmetric AI immunity to darkness, doubled CQB launcher penalties, and static turret-like firefights.

Specs: Stance: -1 AP on first shot after 0 AP standstill turn; Exposure: +4% hit chance in the open when discount used; Maneuver: -5% open / -2% cover (2+ hex move); Night & CQB: symmetric darkness & launchers/grenades

**Сверка и главная проблема:** CQB касается определённого оружия, не всех гранат.

**Факты, ограничения и рекомендация:** JS708; тот же DAT/INT; combat_ballistics.ini NightFairness Enabled1 PlaytestMove Enabled1; три PE константы fallout2.exe статически совпали L1575. SSL1531–1640 ступени тьмы40/25/10, герою native, NPC поправка; роботизированные/видовые/6 подземных script-id исключены. CQB1659–1675 <=1 гекс, фильтр PID630/634 и PID13/270 с патроном14; EN «launchers and grenades» шире RU. mt_turn/price/hit1149–1254 база>=4, до первого шага скидка1,0ОД конца,+4 в поле только подтверждённая трата,2+ гекса от обеих отправных точек −5/−2. Живое списание/фазы/свет не проверены.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 39. balance_switch | ПЕРЕКЛЮЧАТЕЛЬ БАЛАНСА: UWE / ECCO

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP UWE/EcCo; HD нет.

**Карточка RU** (v1.0 (Лаунчер · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Переключатель на карточке запуска позволяет сравнивать боевую систему UWE (баллистика, прицельные зоны, укрытия, ночь, «Стойка и манёвр», боевые бонусы CH/EN) с классическим боем EcCo. При выборе «Классический EcCo» общие исправления квестов, медицины, экономики, крафта, лимита книг, разнообразия массовки и напарников остаются активными. Переключение выполняется атомарно с проверкой слоёв, автоматическим откатом при ошибке записи и маркером восстановления. Менять режим нужно при закрытой игре после сохранения вне боя; боевые сейвы после смены пока не поддерживаются.

Отменяет: Необходимость держать две разные установки или вручную править mods_order.txt для сравнения боёвки.

Характеристики: Два режима: Баланс UWE и Классический EcCo; Общие фиксы: квесты, медицина, экономика и книги сохранены; Безопасность: атомарная запись, откат и маркер сбоя; Условие: закрытая игра и сейв вне боя

**Карточка EN** (v1.0 (Launcher · Testing), [ACTIVE · TESTING]): COMBAT BALANCE SWITCH: UWE / ECCO. [ACTIVE IN EXPANDED · TESTING] Launch-card switch letting you compare full UWE combat (ballistics, aimed zones, cover, night penalties, Stance & Maneuver, CH/EN combat bonuses) against Classic EcCo combat. Switching to Classic EcCo keeps shared quest, medicine, economy, crafting, book cap, NPC variety, and companion fixes intact. Uses atomic transactional updates with rollback on write failure, active-layer validation, and recovery markers. Save outside combat and close the game before switching; mid-combat saves are not yet supported.

Fixes: Maintaining duplicate installs or manually editing mods_order.txt to compare combat balance.

Specs: Two modes: UWE Balance and Classic EcCo; Shared fixes: quests, medicine, economy & books kept; Safety: atomic write, rollback & recovery marker; Rule: close the game and save outside combat

**Сверка и главная проблема:** Согласованный режим, но три последовательные атомарные записи не одна атомарная транзакция.

**Факты, ограничения и рекомендация:** JS727; ClassicCombat0/CB активен; gl_rpg26.int c2165fe3f1e7c4f7 содержит ClassicCombat/BooksLimit/CH/EN. main.py441–503,509–530 проверка 4 обязательных слоёв/порядка/конкурентов/INI; 557–705 lock, закрытая игра, backups, три последовательные атомарные записи, итоговая проверка, откат с проверкой и маркер на неудачу отката;1017+ блок запуска при несовпадении. updater.py826–930 новое восстановление; вложенный EXE подтвердил код. Маркер не заранее, а при пойманном сбое отката: аварийное отключение между записями не гарантирует единый rollback, но несогласованность блокирует запуск. Сохранение вне боя это правило пользователя, не проверка сейва. CHANGELOG9 «атомарно» уточнить: боевой слой, не вся оригинальная EcCo. Медицина/экономика/крафт/книги/NPC остаются. Нужен изолированный живой переход туда/назад; dev 1.1.4 не обещать в опубликованной 1.1.3.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 40. party_equip | РУЧНАЯ ЭКИПИРОВКА НАПАРНИКОВ [E]

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (v1.0 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Клавиша E вне боя (при наведении на спутника или через список отряда) открывает меню прямого выбора конкретного оружия и брони напарника. Проверяется совместимость анимаций текущей модели и брони, выбранный ствол и голые руки фиксируются в бою (с учётом приказов Party Orders). Напарники-стрелки Сулик, Кэт Джулс и Декс больше не бросаются с оружием дальнего боя в лобовую атаку, а держатся рядом с игроком, и Сулик при нехватке патронов/ОД на очередь или риске задеть союзника сам переходит на одиночный выстрел (добавлена недостающая боевая фраза).

Отменяет: Навязчивый автовыбор «лучшего оружия» ИИ, когда напарник прячет нужную винтовку и лезет в ближний бой с ножом или бесполезным пистолетом.

Характеристики: Статус: [ТЕСТИРУЕТСЯ] в Расширенном режиме; Клавиша: E вне боя (наведение или список отряда); Фиксация: ствол или голые руки + совместимость с броней; Умный огонь Сулика: одиночный при нехватке ОД/патронов или союзнике у цели

**Карточка EN** (v1.0 (Active · Testing), [ACTIVE · TESTING]): MANUAL COMPANION EQUIPMENT [E]. [ACTIVE IN EXPANDED · TESTING] Press E outside combat (hovering a companion or anywhere for the party list) to manually assign exact weapons and armor. Verifies model/armor animation support and locks your chosen gun or unarmed mode in combat (respecting Party Orders). Ranged AI for Sulik, Cat Jules, and Dex now holds position near the player instead of charging recklessly, and Sulik switches from burst to single shot when low on ammo/AP or near an ally (with his missing combat bark restored).

Fixes: Unwanted 'Use Best Weapon' AI auto-switching that makes companions drop your chosen rifle for a knife or stray pistol.

Specs: Status: [TESTING] in Expanded profile; Hotkey: E out of combat (hover or party list); Locking: keeps weapon or bare hands + animation checks; Smart AI: Sulik switches burst->single near allies or low ammo/AP

**Сверка и главная проблема:** Stay close у Сулика/Кэт Джулс/Декса только CUSTOM.

**Факты, ограничения и рекомендация:** JS746; party_equip.ini7,10,12 Enabled1/Hotkey18(E)/LockWeaponInCombat1; L75 DAT96b5fb5f991f4eb1, gl_party_equip.int5b4d180a71b99d9d=standalone, 2 MSG. SSL105–125 модель/анимация,248–270 E только вне боевого режима,271–326 блокировки,679–681 BESTWEAPON/CANUSEWEAPON. data/ai.txt GP compat6298edbdc3ad4cf1: только CUSTOM charge→stay_close, BERSERK charge, AGGRESSIVE on_your_own; HD custom charge. 40177 оба языка присутствуют. patch098 отдельный эксперимент, не доказательство публичного выбора одиночного огня. CHANGELOG17,200 уточнить; живой выбор/серия/риск.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 41. qol_interface | БЫСТРЫЙ ВЫХОД ИЗ ИНВЕНТАРЯ И КНОПКА ГОТОВО

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP/HD sFall.

**Карточка RU** (v1.4 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ] Удобства, экономящие сотни кликов: закрытие рюкзака или ящика щелчком мимо окна, большая кнопка «ГОТОВО», независимая настройка автозакрытия опустевшего ящика мышью или клавишей A и корректный вход в бой по Пробелу на карте (set_sfall_return -1). Торговля и карманная кража у живых NPC защищены от случайного закрытия, а справка клавиш живёт на K.

Отменяет: Прицеливание в крошечную кнопку выхода, ручное закрытие пустых ящиков и конфликт клавиши J со старой справкой.

Характеристики: Статус: включён по умолчанию; Выход: клик мимо окна или клавиша A; Бой с карты: клавиша Пробел (-1); Торговля и кража: защищены

**Карточка EN** (v1.4 (Active · Testing), [ACTIVE · TESTING]): QUICK LOOT, CLICK-OUTSIDE & KEY HELP. [ACTIVE · TESTING] Quality-of-life ergonomics saving hundreds of clicks: close inventory/containers by clicking outside, larger DONE button, independent auto-close toggles for empty containers (mouse or 'A'), and clean Spacebar combat toggle on maps. Barter and live pickpocketing are protected from accidental closes, and key help lives on 'K'.

Fixes: Hunting tiny Done buttons, closing empty boxes manually, and J hotkey conflicts.

Specs: Status: active by default; Close: click outside or 'A' (independent); Combat toggle: clean Spacebar hook; Barter & Steal: protected from auto-close

**Сверка и главная проблема:** A не универсальный выход, GP/HD разные INT.

**Факты, ограничения и рекомендация:** JS765; gl_qol_interface.ini13/18/23/27/32 пять ключей1 SHA07e83d4ad2984294. GP qa_phase4_input gl_qol_interface.int382e4cff9c73b13a=tools, HD uncensored58a76e38daa12f3a без нового space_owned (не доказывает поломку). SSL GP92–114/207–228/231–256 no trade/combat; клик мимо, увеличенная зона ГОТОВО; Esc на отпускание A лишь при Take All опустошил тот же контейнер/труп; пробел на локальной карте эмитирует A, бой оставляет завершение хода. RU/EN specs исправить, EN KeysHelp отдельный46; CHANGELOG241–250 точнее. Проверить клики/экраны.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 42. tactical_highlight | ПОДСВЕТКА ЛУТА, ЯЩИКОВ И ЛИНИИ ОГНЯ

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: testing; GP/HD: GP/HD sFall.

**Карточка RU** (v1.3 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ] Быстрая подсветка объектов без мерцания и лишней нагрузки на FPS: Shift (удержание) и Caps Lock (постоянный режим). Находит лут и трупы (жёлтый), ящики (зелёный), замки и сейфы (красный), терминалы (фиолетовый), пустышки (серый), лестницы, врагов на линии огня в бою (CombatLofHighlight с обновлением при ходе ИИ) и не конфликтует с Shift в инвентаре.

Отменяет: Поиски мелких предметов в траве, слепые перестрелки за углами, мерцание и просадки FPS в 2K/4K.

Характеристики: Статус: включён по умолчанию; Клавиши: Shift / Caps (без инвентаря); В бою: красный контур линии прострела; Производительность: троттлинг шагов и кэш

**Карточка EN** (v1.3 (Active · Testing), [ACTIVE · TESTING]): SMART OBJECT & COMBAT LOF HIGHLIGHTING. [ACTIVE · TESTING] Throttled, flicker-free object highlighting via Shift (hold) or Caps Lock (toggle). Marks loot & corpses (yellow), containers (green), locks/safes (red), terminals (purple), empty boxes (gray), stairs, and active combat line-of-fire enemies (CombatLofHighlight), without conflicting with Shift fast-move in inventory.

Fixes: Pixel-hunting items in grass, unclear combat lines of fire, outline flicker, and 2K/4K lag.

Specs: Status: active by default; Hotkeys: Shift / Caps (inventory-safe); Combat LOF: red outline on clear shot lines; Performance: step-throttled + cached

**Сверка и главная проблема:** Scenery/Doors/Critters/EmptyCorpses выключены.

**Факты, ограничения и рекомендация:** JS784; GP qa_phase4_input gl_highlighting.int7ffdd9d14b84d154, HD uncensored986a988269ab6f3a; INI Items/Containers/EmptyContainers/Corpses/CheckLOS/CombatLofHighlight1; Scenery/Doors/EmptyCorpses/Critters0. GP SSL27–34/332–340/389–413 красный замок требует Doors, терминалы/лестницы Scenery. Заявлены по дефолту и CHANGELOG246–247, сейчас выключены. Scan42/54 Shift, Caps, 440–505; LOF261–303, RefreshAfterTurn в обоих INT. Написать какие категории включить; цвет/LOS/отклик/FPS LIVE.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 43. rpg_balance_2026 | РОЛЕВОЙ БАЛАНС 2026: SPECIAL, НАВЫКИ И ХИМИЯ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP UWE/EcCo; HD нет.

**Карточка RU** (v1.0 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Оживление характеристик, навыков и перков. В радиусе 12 гексов Харизма даёт отряду +2%..+10% к меткости при CH 6–10 (и -3%..-6% при CH 1–2); Выносливость EN 6–10 даёт 6–30% шанса устоять при сбивании с ног, а нечётные значения (5/7/9) улучшают лечение и резисты (боевые бонусы CH/EN выключаются в режиме «Классический EcCo»). Лимит чтения книг (5 на навык, 7 с «Пониманием», потолок 85%, плюс 3 новые книги: Медицина, Бомбы и Ловушки, Капитал) сохраняется в обоих режимах. Открытие рюкзака в бою стоит 0 ОД, действие 2 ОД (1 ОД с «Быстрым доступом»); усилены «Мастер воровства» (+25%), «Призрак» (+40%), «Выживальщик» (+30%), «Рейнджер» (+20%), «Сапёр» (+20%), «Потрошитель» (от 80% Холодного или Рукопашного) и «Пироман» (плюс Метание 75), «Bonus Rate of Fire» отключён ради баланса, а боевая химия (Психо, Баффаут, Ментаты, Винт, Геркулес) больше не стакается в несколько доз подряд.

Отменяет: Бесполезную Харизму в бою, чтение книг до 150%, перекос ОД и стак нескольких доз Психо/Баффаута подряд.

Характеристики: Аура 12 гексов: CH 6–10 (+2..+10% отряду) / CH 1–2 (-6..-3%); Выносливость: EN 6–10 -> 6–30% от сбивания + нечётное лечение; Книги: лимит 5 (+2 «Понимание»), потолок 85%, +3 новые книги; Перки и химия: 1 ОД Быстрый доступ, Потрошитель, анти-стак

**Карточка EN** (v1.0 (Active · Testing), [ACTIVE · TESTING]): RPG BALANCE 2026: SPECIAL, SKILLS & CHEMS. [ACTIVE IN EXPANDED · TESTING] Revitalizes SPECIAL, skills, and perks: Charisma gives companions a 12-hex +2%..+10% accuracy aura at CH 6–10 (-3%..-6% at CH 1–2); Endurance EN 6–10 grants 6–30% knockdown/stun resilience with odd-EN healing/resist scaling. Skill books cap at 5 (7 with Comprehension, 85% max) plus 3 new books (Medical, Traps/Bombs, Barter). Combat inventory opens for 0 AP and costs 2 AP per action (1 AP with Quick Pockets); buffs Master Thief (+25%), Ghost (+40%), Survivalist (+30%), Ranger (+20%), Demo Expert (+20%), Slayer (Melee or Unarmed 80), and Pyromaniac (or Throwing 75); removes Bonus Rate of Fire for AP balance and blocks chem stacking (Psycho, Buffout, Mentats, Jet, Hercules).

Fixes: Dump-stat Charisma in combat, infinite book grinding, inventory AP exploits, and multi-Psycho/Buffout stacking.

Specs: 12-hex aura: CH 6–10 (+2..+10% party) / CH 1–2 (-6..-3%); Endurance: EN 6–10 -> 6–30% stun resist + odd-EN scaling; Books: max 5 (+2 Comprehension), 85% cap, +3 new books; Perks & chems: 1 AP Quick Pockets, Slayer, no chem stack

**Сверка и главная проблема:** EN упускает Classic-условие; книги порог до чтения, не гарантированный cap.

**Факты, ограничения и рекомендация:** JS803; gl_rpg26.int compat c2165fe3f1e7c4f7=tools. rpg_balance_2026.ini6–40 + SSL213–274,297–315,340–402,414–421: 12 гексов до спутника, (CH−5)*2 или −(3−CH)*3, EN6–10 6–30% против KD/KO только подходящее попадание. Classic снимает два боевых хука, сохраняет книги. Stats.ini не выключается. Книги5+2, при навыке>=85 чтение блок, возможен перескок с последней; Books.ini7–28 PID635/636/539. Perks.ini6,9,14,15,26 25/30/40/20/20;49–60 [5]Level999,[23]Skill2Mag80,[101]75. Stats.ini43–65 лечебная формула min1+, резисты3*EN и6*(EN−1). Drugs.ini33–69 лимит отложенных эффектов не запрет дозы/зависимости. combat.ini93,96 per_action1/reload3; qa_ecCo_apcost_fix INT142b133c2c31aa64, SSL28,425–443,557–561 открытие0, обычно 2/1, reload отдельно. LIVE бой/последняя книга/химия.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 44. honest_loot_barter | ЧЕСТНАЯ ДОБЫЧА, ТОРГОВЛЯ И КРАЖА У ОХРАНЫ

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: testing; GP/HD: GP оба режима, HD нет.

**Карточка RU** (v1.0 (Включён · Тест), [ВКЛЮЧЁН · ТЕСТИРУЕТСЯ]): [ВКЛЮЧЁН В РАСШИРЕННОМ РЕЖИМЕ · ТЕСТИРУЕТСЯ] Враги после смерти сохраняют 100% своего последнего оружия и неизрасходованных патронов (30% шанс выпадения ствола на землю, лишняя медицина у врагов урезана на 55%, чтобы работал дефицит). Цены настроены под этот лут и спрос в 10 городах: потолок продажи (60%) строго ниже минимальной цены покупки (65%), а жетоны Реддинга приведены в норму (x1.5 вместо x5). У нокаутированного/лежачего NPC можно украсть оружие прямо из рук и разрядить патроны из магазина (навык от 30%, штраф -10% за разрядку).

Отменяет: Исчезновение пушек и патронов с трупов, накрутку денег на жетонах Реддинга, бесконечный арбитраж в бартере и кражу пулемёта из рук стоящего часового.

Характеристики: Трофеи: 100% стволов и невыстреленных патронов (-55% лишних аптечек); Торговля: потолок продажи 60% < покупки 65%, спрос 10 городов; Реддинг: закрыт арбитраж жетонов (x1.5 вместо x5); Кража оружия: только в нокауте/лёжа (навык 30%+, -10% магазин)

**Карточка EN** (v1.0 (Active · Testing), [ACTIVE · TESTING]): HONEST LOOT, BARTER & KNOCKOUT STEAL. [ACTIVE IN EXPANDED · TESTING] Defeated foes retain 100% of their active weapon and unspent ammo (30% ground drop odds, surplus meds trimmed by 55% to keep survival meaningful). Regional prices across 10 towns prevent arbitrage (sell cap 60% < buy floor 65%, Redding scrip trimmed from x5 to x1.5), while knocked-out/prone NPCs can be disarmed and have loaded magazines emptied via Steal (30%+ skill, -10% unload penalty).

Fixes: Vanishing enemy weapons/ammo, Redding scrip arbitrage, 1:1 barter exploits, and disarming wide-awake guards mid-conversation.

Specs: Loot: 100% weapons & unspent ammo (-55% surplus enemy meds); Barter: 60% max sell < 65% min buy, 10-town regional demand; Redding: scrip arbitrage closed (x1.5 instead of x5); Weapon steal: KO/prone only (30%+ skill, -10% mag unload)

**Сверка и главная проблема:** Лекарства −65%, не −55%; штраф −10 не по лежачему.

**Факты, ограничения и рекомендация:** JS822; loot.ini6/11/16–21 SHA1764ef7006bd5cb6 weapon30%, destroy_weapon_percent0, reduce_drugs_percent65; gl_pbs_critter_loot.int EcCo70ace03fa0833f7d. barter.ini17/44/49–67 0.60,0.65,10 TOWNDEMAND, Redding13 PID494×1.5 (раньше×5 исторически не доказано); gl_pbs_barter.int EcCo>Phase3>medicine eaa68c65c49886ef. misc.ini28–35 allow_equipped_steal=allow_loaded_ammo_steal1, база30/размер15 penalty−10; SSL285–290,385–407,430–438 обнажает оружие вне боя у живого лежачего гуманоида вне партии, крупный предмет у стоящей цели 30+15×размер min35, −10 isLoadedAmmo&&!isProne, лежачему +20. compat gl_pbs_steal.int829f9c39e81eace4=tools. Обновить RU/EN; тест инвентаря/вероятностей/торговли.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 45. party_orders | ПРИКАЗЫ СПУТНИКАМ (PARTY ORDERS)

**РАБОТАЕТ ЧАСТИЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (v1.4 Enhanced, ГОРЯЧИЕ КЛАВИШИ): Быстрое управление отрядом без бесконечных разговоров: Ctrl+T отправляет спутников собрать лут с земли (не мешая карте города на T), F/G — лечиться и обыскивать трупы, Ctrl+B — переключить тип патронов (AP/JHP), H — убрать оружие. Покалеченные напарники («Берсерк» и «Агрессивный») больше не паникуют от перелома руки или ноги.

Отменяет: Утомительную болтовню с каждым напарником по очереди и бегство спутников при первой же сломанной конечности.

Характеристики: Сбор лута: Ctrl+T; Тип патронов: Ctrl+B (AP / JHP); Лечение и лут трупов: F / G; Травмы: напарники не бегут от переломов

**Карточка EN** (v1.4 Enhanced, HOTKEYS): PARTY ORDERS HOTKEYS. One-key squad management without tedious dialogue trees: Ctrl+T orders companions to gather ground loot (leaving Town Map on T untouched), F/G to heal and loot corpses, Ctrl+B to swap AP/JHP ammo, and H to holster weapons. Aggressive and Berserk allies no longer flee just from a crippled limb.

Fixes: Tedious one-by-one companion micromanagement and allies fleeing over a broken limb.

Specs: Gather loot: Ctrl+T; Swap ammo: Ctrl+B (AP / JHP); Heal / loot bodies: F / G; Injuries: no panic from crippled limbs

**Сверка и главная проблема:** Приказы подтверждены, универсальная антипаника не доказана.

**Факты, ограничения и рекомендация:** JS841; L25 party_orders.dat0d10b115e3f6c349 gl_p_party_orders.int347e446c1f1a05b0; party_orders.ini10–15,23,26 e1ea5e2f460b76a1 H35 F33 G34 Ctrl+T20+29 Ctrl+B48+29, AMMO_AP31–41, PLootNearbyItems1. data/ai.txt GP compat6298edbdc3ad4cf1 HD DB_Enchanced_Miria0006180d387a2807:35/36 PARTY AGGRESSIVE/BERSERK сохраняют hurt_too_much=crippled,blind. Sulik aggressive GP5956, run_away_mode=tourniquet5966; berserk never не гарантия всех. INT команды/очередь, не доказана отмена бегства всех. Ограничить обещание, тест перелома/приказа.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 46. keys_help | ПАМЯТКА ГОРЯЧИХ КЛАВИШ [K]

**ОПИСАНИЕ УСТАРЕЛО / НЕТОЧНО**. Каталог: active; GP/HD: GP/HD sFall.

**Карточка RU** (KeysHelp 2026, ШПАРГАЛКА [K]): Внутриигровая шпаргалка горячих клавиш поверх любого экрана по нажатию K (свободная клавиша без конфликта с sFall и Party Orders). Показывает быстрые команды отряда, фильтры инвентаря, подсветку предметов и системные комбинации прямо в игре.

Отменяет: Необходимость сворачивать игру в поисках списка горячих клавиш.

Характеристики: Вызов оверлея: клавиша K; Совместимость: изолирован от J и Ctrl+T; Профили: активен в Expanded и Canon; Архив: KeysHelp.dat (gl_keyshelp.int)

**Карточка EN** (KeysHelp 2026, HELP OVERLAY [K]): IN-GAME HOTKEY CHEAT SHEET [K]. In-game keyboard reference overlay triggered anytime with K (isolated from sFall and Party Orders hotkeys). Displays squad commands, inventory filters, item highlighting, and quick save keys directly on screen.

Fixes: Alt-tabbing out of Fallout 2 to look up mod hotkeys.

Specs: Toggle overlay: K key; Compatibility: no collision with J or Ctrl+T; Profiles: active in Expanded & Canon; Package: KeysHelp.dat (gl_keyshelp.int)

**Сверка и главная проблема:** K работает только на подходящем игровом экране, памятка без фильтров.

**Факты, ограничения и рекомендация:** JS860; K37; Foxx>KeysHelp>turn07 обоих gl_keyshelp.int7469f1b82bee43dd = Agent_Bridge/Turn07/Mods/overlay. KeysHelp4 PCX; src/gl_keyshelp.ssl12–25 get_game_mode==0 и game_ui_is_disabled. ukeys.msg RU/EN100–111 F/G/H Ctrl+B/T Shift/Caps F4/5/8/9, фильтров инвентаря нет вопреки desc. Не обещать все экраны/отсутствие конфликтов. Добавить строки или снять обещание; проверить K.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 47. tactical_lootable_armor | СНЯТИЕ БРОНИ ПО ТИПУ УДАРА

**В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ**. Каталог: planned; GP/HD: GP основа; HD нет.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Развитие честной добычи оружия: шанс снять броню по таблице соответствия моделей врагов и PID брони будет зависеть от добивающего удара. Ножи, кастеты и выстрел в голову берегут броню, а взрывы и плазма уничтожают её (0%). Дроп ребалансируется по цене под экономику EcCo, а силовая броня Анклава в обычном бою не падает.

Отменяет: Необъяснимую пропажу целой брони после рукопашного боя — без слома экономики EcCo.

Характеристики: Статус: в планах v1.1 (требует таблицу моделей .pro); Взрывы и плазма: 0% шанса на броню; Экономика: урезание цены под EcCo barter; Анклав: 0% в обычном бою

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): TACTICAL LOOTABLE ARMOR (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Planned follow-up to honest weapon loot via a strict critter-model-to-armor-PID map: armor drop odds depend on the killing blow. Knives, fists, and headshots preserve armor, while explosions and plasma shred it (0%). Prices balance against EcCo trade, and Enclave Power Armor remains 0% drop normally.

Fixes: All armor vanishing even after clean melee kills, while protecting EcCo market prices.

Specs: Status: planned for v1.1 (needs .pro-to-PID table); Explosives & plasma: 0% armor drop; Economy: price-tuned for EcCo barter; Enclave PA: 0% drop in standard fights

**Сверка и главная проблема:** Таблица 177 PID→13 бронь уже есть, дроп брони по удару нет.

**Факты, ограничения и рекомендация:** JS879; planned; rpu_y_ecco.dat config/critter_armor.ini [CRITTER_TO_ARMOR] SHA64d77af0c4e355fe 177 уникальных PID существ→13 PID брони; gl_critter_armor_stamp.int854fd23c3efc8061 AC/DR/DT, не создаёт лут. gl_pbs_critter_loot.int оружие/патроны, не броня/добивающий удар; HD нет. Не выдавать 0% для плазмы/Анклава за действующую функцию; статус B по инфраструктуре, сама механика не включена.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 48. tactical_combat_ai | ТАКТИКА БОЯ, ОТДАЧА И КРОВОТЕЧЕНИЕ (ПОД ВОПРОСОМ)

**В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ**. Каталог: planned; GP/HD: GP partial UWE/Classic.

**Карточка RU** (Идея v1.1 (на переработке), [ПОД ВОПРОСОМ · НА ДОРАБОТКЕ]): [ПОД ВОПРОСОМ · СЕЙЧАС НЕ ВКЛЮЧЁН] Основная часть тактической боёвки уже реализована в активных модулях сборки: укрытия V2, штрафы длинноствола в упор, прицельные криты по частям тела и отход стрелков работают в модулях баллистики и поведения ИИ, а штраф повторных стимпаков (+0/+2/+4 ОД) и кровопотеря сбитых напарников — в медицине. На пересмотре под вопросом остаются отдельные идеи для v1.1+: периодическое кровотечение у стоящих бойцов (сомнительно при уже работающих переломах и кровопотере раненых), отдача очередей от Силы (ST), бонус дальности снайперам ИИ и эндгейм-тюнинг Анклава в ai.txt.

Отменяет: Лишнее дублирование уже готовых боевых механик — решает, нужны ли игре отдельное кровотечение и отдача очередей от ST.

Характеристики: Уже работает: укрытия V2, прицел, CQB и стимпаки (+0/+2/+4 ОД); Поведение ИИ: отход и штурм вынесены в gl_laststand; Под вопросом: кровотечение у стоящих (поверх уже живых травм); На доработке: отдача очередей от ST, снайперы ИИ и Анклав

**Карточка EN** (Draft v1.1 (under review), [UNDER REVIEW · CONCEPT]): TACTICAL COMBAT CONCEPTS & BLEEDING (UNDER REVIEW). [UNDER REVIEW · NOT ACTIVE] Core tactical gunplay is already implemented in live modules: Cover V2, CQB penalties, aimed limb crits, and ranged kiting run in Ballistics and Last Stand AI, while the repeated stimpak AP penalty (+0/+2/+4 AP) and downed companion bleedout run in Medicine. Only separate concepts remain under review for v1.1+: DoT bleeding for standing combatants (questionable alongside existing cripples and bleedout), ST-based burst recoil, extra AI sniper range, and endgame Enclave ai.txt tuning.

Fixes: Overlap with already shipped combat/medicine systems while evaluating standing-unit bleeding and ST burst recoil.

Specs: Already live: Cover V2, aimed crits, CQB & stimpaks (+0/+2/+4 AP); AI retreat: handled separately in Last Stand AI; Under review: standing-unit DoT bleed (alongside existing wounds); Draft ideas: ST burst recoil, AI snipers & Enclave endgame

**Сверка и главная проблема:** UWE укрытия/CQB, Last Stand, повторные стимуляторы/bleedout; новый пакет не весь.

**Факты, ограничения и рекомендация:** JS898–915; GP UWE CB gl_combat_ballistics.int0fc3acbdb9e1b099, INI24–26 Cover enabled algo2,74–75 aimed limb,130–132 CQB; uncensored gl_laststand.int59d4ad61fa29dfa9, gl_laststand.ini3,7 GP Enabled1 12 гексов. qa_ecCo_apcost_fix gl_pbs_apcost.int142b133c and companion_revive.ini21 RepeatStimApPenalty2; SSL79–82,568–570 +0/+2/+4 обычным стимпакам; medicine gl_companion_revive.int3990e839 [BleedoutV3] Enabled1. Classic отключает CB не медицину/Last Stand, HD нет. DoT стоящих, отдача очередей по ST и новый AI снайперов Анклава не установлены по доступным данным. RU specs913 отход+штурм, EN914 retreat. Проверить ОД и AI.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 49. llb_skills_quests | ОЖИВЛЕНИЕ РЕДКИХ НАВЫКОВ И КВЕСТОВ

**В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ**. Каталог: planned; GP/HD: GP оба баланса; HD без EcCo.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Ролевые проверки 1-й волны в Кламате, Дэне и Городе Убежища (Наука, Ремонт, Доктор, Скиталец, Ловушки, Торговля, Азартные игры) плюс углубление ручных навыков: разборка трофеев на детали поверх уже работающего крафта EcCo (44 рецепта), тихий и шумный взлом замков и разведка Скитальца при входе в локацию.

Отменяет: Мёртвые навыки в листе персонажа и прохождение ключевых сцен одним и тем же набором умений.

Характеристики: Статус: в планах v1.1 (в Beta 1.0 отключён); Опора: лор 1998 года и экономика EcCo; Навыки: Ремонт, Взлом, Скиталец, Доктор; Подход: один финал, разные пути

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): SKILL & QUEST VARIABILITY OVERHAUL (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Wave-1 dialogue skill checks across Klamath, The Den, and Vault City (Science, Repair, Doctor, Outdoorsman, Traps, Barter, Gambling) plus practical skill hooks: salvaging gear into parts atop EcCo's existing 44 craft recipes, quiet lockpicking vs noisy crowbar/explosive breach, and Outdoorsman entry scouting.

Fixes: Neglected character-sheet skills and one-dimensional quest progression.

Specs: Status: planned for v1.1 (inactive in Beta 1.0); Canon: strict 1998 Black Isle rules; Skills: Repair, Lockpick, Outdoorsman, Doctor; Design: multiple paths, same lore outcome

**Сверка и главная проблема:** Два рецепта обратной разборки, отдельные навыковые ветви уже есть.

**Факты, ограничения и рекомендация:** JS917–934; EcCo config/pbs_craft.ini c186d1c8c91fdcf7 44 активных, L397/646 undo1 TRAP_KIT_MINE и SUPER_TOOL_KIT; Phase3 gl_pbs_craft.int89bee931e0125fa5 undo_one_item/undo_batch/undo_all_items. dcsmitty.int compat5e2068a51857726d + phase3 MSG810/821 и tools/dcsmitty.ssl341 Repair/Science>=60. vcdrtroy.int compat88b688716fa73141 + tools/vcdrtroy.ssl1053,1553 Doctor>=75 (CHANGELOG76–78,93–94). SneakAvoidMin40 встречи ≠ разведка у входа во все города. Универсальный salvage, семь навыков по всей волне, шум всех дверей не подтверждены. RU specs932 экономика EcCo, EN933 канон1998. Проверить ветви.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 50. perks_special_revival | РЕБАЛАНС ПЕРКОВ, НАВЫКОВ И SPECIAL

**В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто)**. Каталог: planned; GP/HD: GP/HD (новый Slice4 не найден).

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Следующий этап развития перков и навыков (Slice 4) поверх уже работающих правок SPECIAL/книг/перков в «Ролевом балансе 2026»: интерактивные опасности и обходные пути на картах Кламата (Ремонт/Ловушки/Наука на станке и пульте), локальное освещение на Военной базе без запуска общей сети (Ремонт >= 75 + «Мастер на все руки»), торговая реплика у Мерка (Бартер > 60) и точечная роль перков «Осторожность» (+10 к распознаванию за 3 гекса) и «Лёгкий шаг» (+15 и первый безопасный проход).

Отменяет: Пассивность «Осторожности», «Лёгкого шага» и «Мастера на все руки» в подземельях и отсутствие реактивных ловушек на картах.

Характеристики: Статус: в планах v1.1 (Slice 4, базовые твики уже в rpg_balance_2026); Локации: Кламат (ловушки), НКР (Мерк), Военная база (свет); Перки: Осторожность, Лёгкий шаг, Мастер на все руки; Баланс: строгий фильтр ЛЛБ без кнопок победы

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): PERKS, SKILLS & SPECIAL OVERHAUL (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Next-wave Slice 4 perk & skill reactivity layered atop the already active RPG Balance 2026 tweaks: interactive hazards and bypass paths in Klamath (Repair/Traps/Science on workbench & console), localized Military Base lighting without booting main power (Repair >= 75 + Jack of All Trades), Merk's Barter > 60 dialogue route in NCR, and map roles for Cautious Nature (+10 detection at 3 hexes) and Light Step (+15 and safe first trigger).

Fixes: Passive utility of Cautious Nature, Light Step, and Jack of All Trades in dungeons plus static map hazards.

Specs: Status: planned for v1.1 (Slice 4 atop active rpg_balance_2026); Maps: Klamath hazards, NCR Merk Barter, Mariposa light; Perks: Cautious Nature, Light Step, Jack of All Trades; Balance: strict Lore/Logic/Balance guardrails

**Сверка и главная проблема:** RPG-база #43 не доказывает конкретные сценовые бонусы Slice4.

**Факты, ограничения и рекомендация:** JS936–953; GP compat gl_rpg26.int c2165fe3f1e7c4f7 + INI10–40 CH/EN, книги, switch отдельно. Не найдено доказательств +10/3 гекса, +15/безопасный триггер, Repair>=75+Jack of All Trades для света, Barter>60 Мерка. scmerk.int map_update_patch10bb3dfcbc911baf и klatrap.int RPU8e46c921913e3201 оба профиля; отдельная карта/скрипт Slice4 не идентифицированы. Строки SLICE4 wasteland_voices и ID5730–5778 другой мод. Не выдавать общую систему за реализацию конкретных сцен.

**LIVE:** отсутствие конкретного подключённого пакета проверено статически; пользовательский результат будущей механики не оценивался.

### 51. companion_roles_expansion | ПАРТИЙНЫЕ РОЛИ, ОСМОТР И НОВЫЕ СПУТНИКИ

**В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ**. Каталог: planned; GP/HD: GP/HD отдельные тексты, роль GP частично.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Осмотр характеристик, навыков, КБ и переносимого веса спутников через диалог или оверлей плюс прикладные партийные роли (ремонт Вика, следопытство Сулика, полевое лечение Ленни с расходом аптечек, химия Майрона, наука Гориса/Скайнета). Также в плане чистый импорт Сери и Лары (RP-CE 0.81.1, исходники ещё не на диске) с лимитом Харизма / 2.

Отменяет: Подбор спутников вслепую и роль напарников как одинаковых «носильщиков с пушкой».

Характеристики: Статус: в планах v1.1 (в Beta 1.0 отключён); Осмотр: статы, навыки, вес и КБ/ОД отряда; Роли: помощь через диалоги и скрипты отряда; RP-CE 0.81.1: Сери/Лара требуют импорта, CH/2

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): COMPANION ROLES, INSPECTION & EXPANSION (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Full inspection of companion SPECIAL, skills, AC, AP, and carry weight via dialogue/overlay plus practical team utility (Vic Repair, Sulik Outdoorsman, Lenny First Aid using real kits, Myron chems, Goris/Skynet Science). Also plans clean import of Seri & Lara from RP-CE 0.81.1 (sources not on disk yet) under the CH / 2 limit.

Fixes: Blind companion management and party members acting as identical generic gun mules.

Specs: Status: planned for v1.1 (inactive in Beta 1.0); Inspection: full party stats, skills & AC/AP; Team Roles: via companion scripts & dialogue; RP-CE 0.81.1: Seri/Lara pending import, CH/2

**Сверка и главная проблема:** 33 реплики найма Лары уже есть, но не доказана играбельная спутница.

**Факты, ограничения и рекомендация:** JS955–972; RU/EN обычные и женские dclara.msg 33 реплики ID800–895 (EN обычный uncensored5796ba4fc296fd48, EN женский female_fix69c79d3fb205c132). dclara.int map_update_patch18928fc7f5e32b5f; party.txt DB_Miria0ebddaf7c75529 секций, Лары/Сери нет. Vic repair MSG2808, Sulik разведка904, GP craft.use_party1. Полноценный инспектор SPECIAL/КБ/ОД/веса, CH/2 нового импорта, лечение реальным набором как новая роль не доказаны. RU specs970 вес, EN specs отсутствует, обе desc есть. Найм/помощь LIVE.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 52. town_law_nonlethal | ЗАКОН ГОРОДОВ И НЕЛЕТАЛЬНЫЙ НОКАУТ

**В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ**. Каталог: planned; GP/HD: GP оба баланса, HD нет.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Расширение силовой реакции городов поверх уже работающей системы краж (dynamic_theft): 1) нелетальный нокаут на 1 HP для кулаков, дубинки и электрошокера (с защитой квестов на убийство); 2) реакция ближайшей охраны в радиусе на уличную потасовку или выстрелы — без спавна лишних патрулей: задержание, уговор, штраф по нравам города, избиение до 1–10 HP или бой вместо мгновенной резни всего города.

Отменяет: Мгновенную бойню всего города из-за потасовки в баре или случайной драки на улице и равнодушие прохожих к стрельбе.

Характеристики: Статус: в планах v1.1 (собственность и кражи уже в dynamic_theft); Нокаут: кулаки, дубинка, шокер (1 HP KO); Охрана в бою: задержание и диалог при драке/стрельбе; Без спавна: работают только живые стражники карты

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): TOWN LAW & NON-LETHAL KNOCKOUT (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Violent-crime & brawl layer built atop the active theft system (dynamic_theft): 1) 1 HP non-lethal knockout for fists, clubs, and cattle prods (with kill-quest safety); 2) nearby guard intervention in street brawls or gunfire without spawning extra patrols—offering arrest, Speech, lore-scaled fines, a 1–10 HP beating, or combat instead of instant town-wide massacres.

Fixes: Instant town-wide massacres over a tavern fistfight or street brawl and bystanders ignoring gunfire.

Specs: Status: planned for v1.1 (theft/ownership live in dynamic_theft); Knockout: fists, club & cattle prod (1 HP KO); Brawl response: guard dialogue on fights & gunfire; Zero bloat: uses only existing map guards

**Сверка и главная проблема:** Кража и скрытный нокаут уже есть, общего закона за выстрел нет.

**Факты, ограничения и рекомендация:** JS974–991; dynamic_theft gl_dynamic_theft.int565ce2a1555208a0 find_nearest_guard/arrest_node_speech/arrest_node_bribe; INI5,7,9,16,37 ArrestDialog1 GuardCallRadius12 confiscate1 enabled1 peaceful towns only; CHANGELOG208–218 именно кража. EcCo gl_pbs_sneak_knockout.int814d4c1d9288a4be combat.ini82–87 STEALTH knockout1/min40/max80. Не гарантия1HP от любого кулака/дубинки/шокера; арест за драку или выстрел, kill-quest, избиение1–10HP как общий закон не доказаны. RU/EN совпадает. Проверить городские сценарии.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 53. tactical_hud_qol | БОЕВОЙ QOL И ТАЙМЕР ВЗРЫВЧАТКИ v1.1

**В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто)**. Каталог: planned; GP/HD: GP/HD.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Набор прикладных удобств, которых ещё нет в сборке: хоткей обычного стимпака (строго без суперстимпаков и с честным списанием ОД в бою), плавающий таймер раундов над активной взрывчаткой, захлопывание открытых крышек ящиков на карте при отходе дальше 4 гексов (без квестовых объектов) и расширение строк combat.msg.

Отменяет: Лишние клики ради обычного стимпака, забытые таймеры динамита и вечно открытые крышки ящиков на карте.

Характеристики: Статус: в планах v1.1 (в Beta 1.0 отключён); Стимпак: хоткей со списанием ОД (без супер); Бомбы: таймер HOOK_EXPLOSIVETIMER + float_msg; Карта: закрытие крышек ящиков (4+ гекса)

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): COMBAT QOL & EXPLOSIVE TIMER v1.1 (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Practical combat & QoL additions not yet in the build: a quick regular-stimpak hotkey (Super Stimpak blocked, honest AP cost in combat), floating countdown ticks over armed explosives, auto-closing physical containers on the map when walking >4 hexes away (quest boxes excluded), and expanded combat.msg lines.

Fixes: Extra inventory clicks for basic stimpaks, unflagged dynamite timers, and open map container lids.

Specs: Status: planned for v1.1 (inactive in Beta 1.0); Stimpak: AP-paying hotkey (Super blocked); Explosives: HOOK_EXPLOSIVETIMER countdown; Map: auto-close container lids at >4 hexes

**Сверка и главная проблема:** Новый HUD, хоткей обычного стима и таймер взрывчатки не подтверждены.

**Факты, ограничения и рекомендация:** JS993–1010; GP qa_phase4_input gl_qol_interface.int382e4cff9c73b13a HD uncensored58a76e38daa12f3a; INI23,27 AutoCloseEmptyContainers1 CloseOnTakeAllKey1 закрывает окно лута (CHANGELOG245), не крышку объекта на расстоянии. В VFS INI/привязках не выявлены обычный стим отдельно от суперстима или всплывающий обратный отсчёт. EN combat.msg RPU a578b26c91fd7c24; расширение без новых ID не проверить. RU specs1008 4+ включает4, EN1009/desc >4. Унифицировать порог.

**LIVE:** отсутствие конкретного подключённого пакета проверено статически; пользовательский результат будущей механики не оценивался.

### 54. world_replayability_v11 | РЕИГРАБЕЛЬНОСТЬ, НОЧНОЙ СВЕТ И ЭНДГЕЙМ

**В ПЛАНАХ: ЧАСТЬ УЖЕ В ИГРЕ**. Каталог: planned; GP/HD: GP/HD частично базовые условия.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Реиграбельность для ветки v1.1+: отряды мстителей на карте мира по репутации (рейнджеры НКР и работорговцы через HOOK_ENCOUNTER), ночная заметность от реального освещения (без ломки скриптов патрулей), реакции спутников на Марипозу и Вышку, предыстории в Арройо, вариативный лут сейфов и тумблер запрета сейвов в бою.

Отменяет: Одинаковый сценарий повторных прохождений и безразличие карты мира к крупным поступкам героя.

Характеристики: Статус: в планах v1.1 (в Beta 1.0 отключён); Карта мира: встречи мстителей (HOOK_ENCOUNTER); Стелс: демаскировка от света (tile_light); Сюжет: реакции отряда и старт в Арройо

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): WORLD REPLAYABILITY, NIGHT LIGHT & ENDGAME (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Replayability pass for v1.1+: reputation-driven worldmap hit squads (NCR Rangers & Slavers via HOOK_ENCOUNTER), night stealth scaled by real tile lighting (without breaking town patrol scripts), endgame reactions to Mariposa and the Oil Rig, Arroyo backgrounds, variable stash pools, and a no-combat-save toggle.

Fixes: Identical repeat playthroughs and a static worldmap ignoring major player choices.

Specs: Status: planned for v1.1 (inactive in Beta 1.0); Worldmap: reputation hunter squads; Stealth: real tile_light detection scaling; Story: endgame party reactions & Arroyo origins

**Сверка и главная проблема:** Репутационные встречи и свет при краже есть, новый эндгейм/режимы не доказаны.

**Факты, ограничения и рекомендация:** JS1012–1029; GP compat data/worldmap.txt e18e150b36639229 L1242–1249 Bounty_Hunter_* GVAR1>1 или GVAR0<−500, вероятность15%, vault13.gam GVAR0 PLAYER_REPUTATION/GVAR1 CHILDKILLER_REPUTATION. Не новый HOOK_ENCOUNTER рейнджеров/работорговцев. dynamic_theft.ini27 UseTileLight1 кража, CB tile_light бой, не общий стелс. GP/HD ddraw.ini842–844 поддерживает SaveInCombatFix2, фактическое1, тумблера no-combat-save main.py нет. Реакции отряда после Нефтяной вышки/Марипозы, биографии Арройо, меняющиеся сейфы не подтверждены. HD theft/CB нет.

**LIVE:** динамический результат, в том числе поведение на сохранении, FPS, звук и видимый интерфейс (где применимо), не удостоверен этим аудитом.

### 55. dlc_locations_craft | ЛОКАЦИИ SCRAPHEAP, BUNKER 21 И 20 РЕЦЕПТОВ

**В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто)**. Каталог: planned; GP/HD: GP/HD.

**Карточка RU** (План v1.1 (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1 · СЕЙЧАС НЕ ВКЛЮЧЁН] Планируемое расширение карты и крафта (исходники модов ещё не импортированы на диск): изоляция каноничной локации Scrapheap (Крипты и Дураки из демо Fallout 1), баланс «Бункера 21 и грузовиков» (-75% лута, слияние scripts.lst) и 20 походных рецептов из Mades Redo, встраиваемых в существующий крафт EcCo (44 рецепта в pbs_craft.ini).

Отменяет: Фанатские бункеры с горами плазменного оружия на 1-м уровне и дублирующий конфликтующий крафт.

Характеристики: Статус: в планах v1.1 (исходники ещё не на диске); Scrapheap: изоляция в dlc_scrapheap.dat (ур. 8–12); Bunker 21: чистый scripts.lst и −75% лута; Крафт: +20 рецептов к 44 готовым в EcCo

**Карточка EN** (Planned v1.1 (inactive), [PLANNED · NOT ACTIVE]): SCRAPHEAP, BUNKER 21 & 20 LORE RECIPES (PLANNED). [PLANNED v1.1 · NOT ACTIVE YET] Planned map & survival expansion (external archives pending clean import): isolated Scrapheap (Crypts vs Fools from FO1 demo), rebalanced Bunker 21 & Truck Locations (-75% loot inflation, merged scripts.lst), and 20 curated survival recipes from Mades Redo integrated into EcCo's existing 44 pbs_craft.ini recipes.

Fixes: Overpowered fan bunkers full of free plasma rifles at level 1 and conflicting craft scripts.

Specs: Status: planned for v1.1 (archives not on disk yet); Scrapheap: isolated dlc_scrapheap.dat (lvl 8–12); Bunker 21: clean scripts.lst & -75% loot rebalance; Crafting: +20 curated recipes atop EcCo's 44

**Сверка и главная проблема:** Нет Scrapheap/Bunker21 и +20 рецептов.

**Факты, ограничения и рекомендация:** JS1031–1048; оба order без dlc_scrapheap.dat/пакета Bunker21. GP maps.txt EcCo39bbb757..., HD RPU0730a15e..., эффективные city.txt/scripts.lst не содержат Scrapheap/Bunker21 по идентификатору/названию; GP ровно44 рецепта, не64; HD без EcCo. Уровни8–12, −75% лута,+20 Mades недоставлены; база44 не DLC. Проверка не весь диск.

**LIVE:** отсутствие конкретного подключённого пакета проверено статически; пользовательский результат будущей механики не оценивался.

### 56. track_b_vaultvox | НЕЙРО-ОЗВУЧКА 248 3D-ГОЛОВ И АССЕТЫ SONORA

**В ПЛАНАХ: НЕ ВКЛЮЧЁН (чисто)**. Каталог: planned; GP/HD: GP/HD.

**Карточка RU** (План v1.1+ (не включён), [В ПЛАНАХ · НЕ ВКЛЮЧЁН]): [В ПЛАНАХ v1.1+ · СЕЙЧАС НЕ ВКЛЮЧЁН] Опциональный пакет озвучки всех 248 говорящих 3D-голов через нейросети (RU и EN): клонирование тембров 1998 года для старых героев, кастомные голоса для 233 новых голов Talking Heads Addon, генерация липсинка (.lip) и штатный формат речи 22050 Гц ACM в отдельном DAT-архиве. В дополнение — точечный перенос статичных декораций и звуков из Fallout Sonora и Nevada.

Отменяет: Немоту сотен новых 3D-голов и текстовых веток в Talking Heads Addon без ломки немых массовку-NPC.

Характеристики: Статус: в планах v1.1+ (опциональный DAT); Охват: все 248 3D-голов из heads.lst (RU/EN); Движок: клонирование тембра + .lip и .acm; Трек В: проверенные .frm/.acm Sonora/Nevada

**Карточка EN** (Planned v1.1+ (inactive), [PLANNED · NOT ACTIVE]): AI VOICING FOR 248 HEADS & SONORA ASSETS (PLANNED). [PLANNED v1.1+ · NOT ACTIVE YET] Optional AI voiceover pack covering all 248 3D talking heads (RU & EN): voice cloning from 1998 samples for classic characters, tailored voices for the 233 new Talking Heads Addon NPCs, full .lip mouth-sync generation, and native 22050 Hz ACM speech packaged as a toggleable DAT addon—paired with curated static scenery and audio from Fallout Sonora and Nevada.

Fixes: Silent dialogue lines across 233 modded 3D talking heads while leaving non-head ambient NPCs intact.

Specs: Status: planned v1.1+ (optional DAT addon); Coverage: all 248 3D talking heads (RU/EN); Tech: voice cloning + .lip sync + 22050 Hz ACM; Track B: curated Sonora/Nevada art & audio

**Сверка и главная проблема:** Новый AI-voice пакет RU/EN и декорации не установлены.

**Факты, ограничения и рекомендация:** JS1050–1067; нет VaultVox DAT/слоя и выбора. GP/HD turn07 heads.lst SHA09913a48a8d722294f1c04c80e8b3457745e545c63c380661435cd3209bef283 =248 записей/246 разных basename, badge/jones повторены; master13/RPU15/TH247. Не 233 новых уникальных героя, не доказательство двуязычной речи/22050 нового пакета/липсинка. Существующие голоса не AI-пакет. GP npc_variety 2130 записей,2129 art/critters incl lst,1 INT,0 сцен/ACM; CHANGELOG224–225 именно облики Sonora/Nevada, не TrackB декорации/звук. Не выдавать за готовый DLC.

**LIVE:** отсутствие конкретного подключённого пакета проверено статически; пользовательский результат будущей механики не оценивался.

## 4. Обратная сверка: реальные слои против карточек

### 4.1. Активные модули, которые не представлены отдельными карточками
Не надо превращать каждый служебный пакет в отдельный «мод». Но нужно добавить привязку к родительской карточке или технический индекс, чтобы было понятно, кто обеспечивает функцию. Ниже строки GP/HD (без учёта системных master/critter/sFall/HRP и временных root patch).

| Слой | GP / HD | Где отражён | Что добавить в каталог |
|---|---|---|---|
| rpu_alternative_explosions, rpu_improved_mysterious_stranger | оба | 08 | два слоя в одной карточке, не дублировать |
| rpu_enhanced_worldmap | оба | 27 | имя слоя и требования логического размера |
| rpu_extended_flamer, rpu_rifle_animations, rpu_wakizashi_animations | оба | 07 | фактические 3 слоя, шесть ракурсов |
| fo2_interface_upscaled, DB_MapBlurFX | оба | 18 | два независимых элемента, blur опционален |
| fo2_pip_timers | оба | 17 | смонтированный каталог |
| cassidy_head | оба | 11 | 17/17 перекрыты, но те же пути обслуживает более поздний слой; нет необходимости удалять исходник без побайтного сравнения |
| cassidy_voice_joey_bracken_hq, talking_heads, armored_talking_heads_speech | оба | 05/11/30 | звук и текст отделить от количества голов; RU/EN voice layer |
| npc_armor, DB_Enchanced_Miria | оба | 09/13 | явная привязка текущих INT |
| party_orders, fo2tweaks, InventoryFilter | оба | 15/16/41/42/45 | одна карта зависимостей, не считать отдельные карточки как независимые пакеты |
| rpu_y_ecco | GP | 14/19/21/22/23/43/44 и др. | один основной набор EcCo вместо множества физических модов |
| rpu_russian, upu_russian_sound | оба | 03/29 | базовый текст и переключаемая русская речь |
| talking_heads_that_rpu_map_update_patch | оба | 05/04 | совместимость RPU/голов, отдельной карточки нет |
| foxx_rebuild_tribute, rpu_russian_uncensored | оба | 29/30 и 04 | поздние общие исправления, не самостоятельность каждого фикса |
| ecco_top_compat | GP | 01/04/14/40/43/44 | отдельный совместительный слой, критичный для экономики, AI, CH/EN, не отключать при Classic |
| KeysHelp | оба | 46 | INT побеждает из turn07, четыре PCX здесь |
| wasteland_voices, dynamic_theft, npc_variety, smooth_arrow, tactical_encounters | GP | 31–35 | отдельные карты есть, у HD соответствующего эффекта нет |
| english_female_dialog_fix, english_intro_captions_fix | оба | 01/05/29/30 косвенно | нет отдельных карточек; 359 и 2 ресурса соответственно; добавить к локализации явно |
| qa_ecCo_apcost_fix, qa_balance_phase3 | GP | 14/21/36/43/44 | нет отдельных карточек; несмотря на QA в названии, реально активны в mods_order; обязательные патчи, не снимать при Classic |
| tray_head_fix | GP | косвенно 05/01 | 1 INT, 0 непосредственных победителей; проверить, нужен ли слой, не удалять без сравнения |
| qa_phase4_input | GP | 41/42 | отдельной карточки нет, два действующих INT; HD использует иные версии |
| qa_phase4_fidgets | оба | 01/05/07 косвенно | 2 ресурса, 1 победитель; явно назвать как общий визуальный фикс, не обещать совместимость CE |
| qa_medicine_nagor_revive | GP | 36/44 | 20/20 ресурсов, в том числе barter, не отключать компонент Classic |
| arroyo_nagor_fix | HD | 01/04 косвенно | 1 ресурс победитель; не значит, что HD получил медицину GP |
| turn07_gameplay_fixes / turn07_hd_common_fixes | GP / HD | 01, 04, 05, 29, 46 и др. | явный перечень исправлений и профиль; 55/43 победителей |
| party_equip | GP | 40 | реально отдельный пакет |
| combat_ballistics | GP UWE | 37/38/39 | один DAT для 3 карточек, 14/14 ресурсов; отключается только во втором режиме GP |

Пакеты без активной строки: en_Cassidy_Voice, en_Voice (оба профиля, сейчас RU), resurrection_interface (закомментирован), GP uwe_voice_1c_override.dat (на диске, не подтверждён как активный). f2_res.dat и sfall.dat нельзя из-за отсутствия строки автоматически считать выключенными: первый монтируется по HRP-конфигу, второй как системный архив из корня. В mods есть одноимённые копии/ссылки, сам факт нахождения не является основанием для удаления. Системные слои и loose data учтены в полном VFS.

### 4.2. Индекс фактических слоёв: число ресурсов и прямых победителей
Прямые победители означают число путей, последний источник которых именно этот слой. 0 победителей не означает, что модуль «сломался»: более поздний архив может намеренно включать те же ресурсы. Системный sFall VFS (не CE), метаданные обоих профилей; локальные patch098/099 выделены отдельно.
```text
Fallout2_Gameplay unique 53409 collisions 11192 layers 50 listed 43
master.dat 23138 winning 16651  root
mods\f2_res.dat 25 winning 22  root
critter.dat 7120 winning 4587  root
sfall.dat 16 winning 11  root
patch098.dat 1 winning 1  root
patch099.dat 1 winning 1  root
rpu.dat 13365 winning 11717  
rpu_alternative_explosions.dat 11 winning 11  
rpu_enhanced_worldmap.dat 23 winning 23  
rpu_extended_flamer.dat 16 winning 13  
rpu_improved_mysterious_stranger.dat 10 winning 10  
rpu_rifle_animations.dat 436 winning 392  
rpu_wakizashi_animations.dat 407 winning 392  
fo2_interface_upscaled.dat 88 winning 72 dir 
fo2_pip_timers.dat 9 winning 9 dir 
DB_MapBlurFX.dat 2 winning 2  
cassidy_head.dat 17 winning 0  
cassidy_voice_joey_bracken_hq.dat 183 winning 183  
talking_heads.dat 2392 winning 2257  
armored_talking_heads_speech.dat 5486 winning 5486  
npc_armor.dat 2797 winning 2795  
DB_Enchanced_Miria.dat 522 winning 512  
party_orders.dat 10 winning 10  
fo2tweaks.dat 60 winning 59  
InventoryFilter.dat 36 winning 35 dir 
rpu_y_ecco.dat 706 winning 600  
rpu_russian.dat 1546 winning 1379  
upu_russian_sound.dat 2134 winning 2134  
talking_heads_that_rpu_map_update_patch.dat 172 winning 103  
foxx_rebuild_tribute.dat 1286 winning 522  
rpu_russian_uncensored.dat 1098 winning 713 dir 
ecco_top_compat.dat 43 winning 40  
KeysHelp.dat 5 winning 4  
wasteland_voices.dat 6 winning 6  
dynamic_theft.dat 3 winning 3  
npc_variety.dat 2130 winning 2130  
smooth_arrow.dat 1 winning 1  
tactical_encounters.dat 3 winning 3  
english_female_dialog_fix.dat 359 winning 352  
english_intro_captions_fix.dat 2 winning 2  
qa_ecCo_apcost_fix.dat 1 winning 1  
qa_balance_phase3.dat 6 winning 4  
tray_head_fix.dat 1 winning 0  
qa_phase4_input.dat 2 winning 2  
qa_phase4_fidgets.dat 2 winning 1  
qa_medicine_nagor_revive.dat 20 winning 20  
turn07_gameplay_fixes.dat 55 winning 55  
party_equip.dat 3 winning 3  
combat_ballistics.dat 14 winning 14  
loose:data 66 winning 66  
Fallout2_HD unique 51056 collisions 10913 layers 35 listed 30
master.dat 23138 winning 16867  root
mods\f2_res.dat 25 winning 22  root
critter.dat 7120 winning 4587  root
sfall.dat 16 winning 11  root
rpu.dat 13365 winning 11962  
rpu_alternative_explosions.dat 11 winning 11  
rpu_enhanced_worldmap.dat 23 winning 23  
rpu_extended_flamer.dat 16 winning 13  
rpu_improved_mysterious_stranger.dat 10 winning 10  
rpu_rifle_animations.dat 436 winning 398  
rpu_wakizashi_animations.dat 407 winning 393  
fo2_interface_upscaled.dat 88 winning 72 dir 
fo2_pip_timers.dat 9 winning 9 dir 
DB_MapBlurFX.dat 2 winning 2  
cassidy_head.dat 17 winning 0  
cassidy_voice_joey_bracken_hq.dat 183 winning 183  
talking_heads.dat 2392 winning 2268  
armored_talking_heads_speech.dat 5486 winning 5486  
npc_armor.dat 2797 winning 2795  
DB_Enchanced_Miria.dat 522 winning 513  
party_orders.dat 10 winning 10  
fo2tweaks.dat 60 winning 59  
InventoryFilter.dat 36 winning 35 dir 
rpu_russian.dat 1546 winning 1381  
upu_russian_sound.dat 2134 winning 2134  
talking_heads_that_rpu_map_update_patch.dat 172 winning 121  
foxx_rebuild_tribute.dat 1286 winning 522  
rpu_russian_uncensored.dat 1104 winning 734 dir 
KeysHelp.dat 5 winning 4  
english_female_dialog_fix.dat 359 winning 351  
english_intro_captions_fix.dat 2 winning 2  
qa_phase4_fidgets.dat 2 winning 1  
arroyo_nagor_fix.dat 1 winning 1  
turn07_hd_common_fixes.dat 43 winning 43  
loose:data 33 winning 33  
```

### 4.3. Перекрытия целевых DAT (требуемый конфликтный граф)
GP 48 INT, 794 MSG, 12 PRO, 7 FRM, 4 PCX, 2 LST, 2 TXT с пересечением как минимум двух требуемых слоёв; HD 13 INT, 740 MSG, 7 FRM, 4 PCX. Ни одно совпадение имён само по себе не доказывает конфликт поведения. Ниже цепочки INT и PRO, включая CB, в порядке от слабого к сильному, конец = победитель. Для MSG важны подтверждённые 517/517, EN исправления и общий режимный паритет, не массовый переставленный порядок.
```text
Fallout2_Gameplay unique 53409 collisions 11192 layers 50 listed 43
patch098.dat [('scripts\\gl_zzvicguard.int', ['patch098.dat'])]
patch099.dat [('scripts\\gl_zzuwestat.int', ['patch099.dat'])]
cross collisions Counter({'.msg': 794, '.int': 48, '.pro': 12, '.frm': 7, '.pcx': 4, '.lst': 2, '.txt': 2})
proto\items\00000045.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
proto\items\00000094.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
proto\items\00000095.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
proto\items\00000242.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
proto\items\00000268.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
proto\items\00000350.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
proto\items\00000354.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
proto\items\00000385.pro master.dat > rpu_y_ecco.dat > combat_ballistics.dat
scripts\dcmom.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\dcsmitty.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > rpu_russian_uncensored.dat > ecco_top_compat.dat
scripts\dcvic.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\eckaga1.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\eckaga2.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\eckaga3.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\eckaga4.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\ecrogue.int master.dat > rpu.dat > rpu_y_ecco.dat > turn07_gameplay_fixes.dat
scripts\fcdrfung.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\fclaocho.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\gcbrain.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\gcskeetr.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\kcardin.int master.dat > rpu.dat > talking_heads.dat > talking_heads_that_rpu_map_update_patch.dat > rpu_russian_uncensored.dat > qa_medicine_nagor_revive.dat
scripts\kcmaida.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\kctorr.int master.dat > rpu.dat > talking_heads.dat > talking_heads_that_rpu_map_update_patch.dat > rpu_russian_uncensored.dat > qa_medicine_nagor_revive.dat
scripts\mcbaltha.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > rpu_russian_uncensored.dat > ecco_top_compat.dat
scripts\mcvegeir.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > rpu_russian_uncensored.dat > ecco_top_compat.dat
scripts\ncalgern.int master.dat > rpu.dat > rpu_y_ecco.dat > turn07_gameplay_fixes.dat
scripts\nceldrid.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\niabissf.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\nibasdor.int master.dat > rpu.dat > rpu_y_ecco.dat > ecco_top_compat.dat > turn07_gameplay_fixes.dat
scripts\nimrbsf.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\nimrsbsf.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\ocgrutha.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\qcgranit.int master.dat > rpu.dat > talking_heads.dat > talking_heads_that_rpu_map_update_patch.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\qcmartin.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\rcascort.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\rcdrjohn.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\rcmarge.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\vcconnar.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > foxx_rebuild_tribute.dat > ecco_top_compat.dat
scripts\vcdrtroy.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > rpu_russian_uncensored.dat > ecco_top_compat.dat
scripts\vcdwnbar.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\vcmainwk.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\vcmclure.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\vcstark.int master.dat > rpu.dat > talking_heads.dat > rpu_y_ecco.dat > talking_heads_that_rpu_map_update_patch.dat > ecco_top_compat.dat
scripts\tribec7.int rpu.dat > talking_heads.dat > talking_heads_that_rpu_map_update_patch.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
proto\items\00000639.pro rpu_y_ecco.dat > combat_ballistics.dat
scripts\gl_pbs_ai.int rpu_y_ecco.dat > qa_balance_phase3.dat > combat_ballistics.dat
scripts\gl_pbs_apcost.int rpu_y_ecco.dat > qa_ecCo_apcost_fix.dat
scripts\gl_pbs_barter.int rpu_y_ecco.dat > qa_balance_phase3.dat > qa_medicine_nagor_revive.dat
scripts\gl_pbs_craft.int rpu_y_ecco.dat > qa_balance_phase3.dat
scripts\gl_pbs_critical_table.int rpu_y_ecco.dat > combat_ballistics.dat
scripts\gl_pbs_damage_mod.int rpu_y_ecco.dat > qa_balance_phase3.dat
scripts\gl_pbs_healing_skills.int rpu_y_ecco.dat > qa_medicine_nagor_revive.dat
scripts\gl_pbs_steal.int rpu_y_ecco.dat > ecco_top_compat.dat
scripts\gl_pbs_useobjon_sneak.int rpu_y_ecco.dat > ecco_top_compat.dat
scripts\gl_weapon_sfx_variation.int rpu_y_ecco.dat > turn07_gameplay_fixes.dat
scripts\gl_glasses.int foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\gl_keyshelp.int foxx_rebuild_tribute.dat > KeysHelp.dat > turn07_gameplay_fixes.dat
Fallout2_HD unique 51056 collisions 10913 layers 35 listed 30
cross collisions Counter({'.msg': 740, '.int': 13, '.frm': 7, '.pcx': 4})
scripts\eckaga1.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\eckaga2.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\eckaga3.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\eckaga4.int master.dat > rpu.dat > talking_heads.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\niabissf.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\nimrbsf.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\nimrsbsf.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\qcgranit.int master.dat > rpu.dat > talking_heads.dat > talking_heads_that_rpu_map_update_patch.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\qcmartin.int master.dat > rpu.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\vcconnar.int master.dat > rpu.dat > talking_heads.dat > talking_heads_that_rpu_map_update_patch.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\tribec7.int rpu.dat > talking_heads.dat > talking_heads_that_rpu_map_update_patch.dat > foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\gl_glasses.int foxx_rebuild_tribute.dat > rpu_russian_uncensored.dat
scripts\gl_keyshelp.int foxx_rebuild_tribute.dat > KeysHelp.dat > turn07_hd_common_fixes.dat
```
Ключевые последствия: dcsmitty/vcdrtroy/mcbaltha/mcvegeir в GP из ecco_top_compat, kcardin/kctorr и barter/healing из medicine, AP из qa_ecCo_apcost_fix, craft/damage из phase3, gl_pbs_ai и critical_table из CB (при Classic из Phase3/EcCo). KeysHelp INT из turn07 обоих, с этим же источником head list. gl_npcarmor, gl_invenfilter переопределены turn07; rpu_russian перекрывает часть апскейла. Числа и конкретные приоритеты см. карточки 04/09/11/13/16/18/21/36/37/39/40–46. Не переносить GP DAT в HD и не переставлять весь порядок для устранения одного ресурса.


### 4.4. RU/EN и CHANGELOG
- 56 уникальных ID. У каждого присутствуют id/title/title_en/category/category_en/badge/badge_en/version/version_en/author/statusType/desc/desc_en/cancels/cancels_en/specs/specs_en. У всех одинаковое число пунктов specs и specs_en, однако это не гарантия смыслового паритета. Различия version/version_en в проверенном перечне лингвистические (переведённые единицы/статусы); отдельной числовой версии из одного языка не выявлено. Для Miria разрыв со своим CHANGELOG v1.1 vs v2.0 остаётся.
- 01 ядро EN i18n:61–62 добавляет 1200+ RPU, RU нет; 03 «0 ошибок» опровергнута логом. 04 Смитти EN конкретная установка Fuel Cell Regulator vs RU собственный ремонт. 11 EN «for every armor tier» особенно ошибочно. 14 EN однократный EMP 1-turn, RU сбой, срок требует теста. 16 RU «везде» vs более узкий EN. 19 2–3 звука на любое оружие неверно, 20 обе карточки не упоминают WAV GP (CHANGELOG:24). 27 RU шрифт опущен EN. 30 RU «5486 фраз», EN files; CHANGELOG89 спрайтов включает 16 базовых. 31 4/13 в RU, не в EN; 32 порог400 RU отсутствует EN. 33 CHANGELOG:18 устаревшие 100+, 224–225 происхождение гулей. 36 EN обещание 100% и RU20% отличаются, фактическое лечение/порог/смерть см. карточку; 38 EN grenades шире конкретных PID. 39 CHANGELOG:9 обещает «атомарно», уточнить предел. 41 EN примешал KeysHelp. 43 EN нет явной оговорки Classic, RU есть, а книги сохранены. 48 RU штурм+отход, EN только retreat. 49 RU экономика EcCo, EN канон1998. 51 EN specs не упомянул вес; обе desc упоминают. 53 4+ vs >4. 56 EN 233 новые головы не следует из арифметики строк. В каждой детальной карточке процитированы исходные RU/EN поля; цифры, которые были недоказуемы, не объявлены истинными.
- CHANGELOG заголовок 1.1.3, L8–11 «В работе для 1.1.4», L13+ 1.1.3; обязательно различать уже опубликованное и dev. Текущий EXE соответствует исходнику 56, релизный EXE 54. При подготовке нового релиза синхронизировать канал/version.json и карточки, не переписывать историю.
- FIX203 после прошлого аудита действительно исправил английские три победителя и последний vcrandal ID105. Не открывать заново закрытый дефект без новой регрессии. 517/517 не равно всем русским диалогам и 100% липсинку.

### 4.5. Привязка тумблеров и настроек UI к файлам
Источники: index.html L239–314 quick, L356–697 settings, app.js L553–578 (язык), L590–640 (движок/баланс), L682–844 (привязки), L1500–1568 и L1632–1702 (состояние/сохранение), main.py:1660–2108. JS присылает независимый снимок настроек в save_config, очередью. Никаких кликов не совершалось; это трассировка кода и текущих файлов. GP/HD ниже относятся к sFall, если не указано иначе.

| UI | Фактический потребитель/путь записи | Текущее значение GP / HD | Заключение |
|---|---|---|---|
| AlwaysRun (quick/full) | fallout2.cfg [preferences] running; main1915 | 1 / 1 | реальная связь |
| AutoReload (quick/full) | fo2tweaks.ini [main] auto_reload main1939, gl_g_auto_reload | 1 / 1 | реальная связь |
| TempleTutorial (quick/full) | ddraw.ini [Misc] TempleTutorial main1888,1897 | 1 / 1 | связь, фактический туториал LIVE |
| AutoDoors | fo2tweaks.ini autodoors main1940 | 1 / 1 | реальная связь, не в бою |
| ClickOutside (quick/full) | gl_qol_interface.ini ClickOutsideClosesInventory main1971 | 1 / 1 | реальная, GP и HD разные INT |
| CloseOnTakeAll | AutoCloseEmptyContainers + CloseOnTakeAllKey main1972–73 | 1 / 1 | одно UI значение связывает два ключа, не любое окно |
| MapBlur | gl_map_blur_fx.ini Enable main1980–85 | 0 / 0 | реально выключен, тумблер не пустышка |
| Wasteland Voices | wasteland_voices.ini EnableMod main1989–94 | 1 / нет | GP only, в HD принудительно 0 при наличии |
| Last Stand surrender | gl_laststand.ini EnableSurrender main1996–2001; Enabled отдельный | 1 / 0 | сдача, не весь AI, HD выключен |
| Dynamic Theft | dynamic_theft.ini Enabled main2003–08 | 1 / нет | GP only |
| NPC Variety | npc_variety.ini Enabled main2010–15 | 1 / нет | GP only |
| Smooth Arrow | smooth_arrow.ini Enabled main2017–22 | 1 / нет | GP only |
| Tactical Encounters | tactical_encounters.ini Enabled main2024–29 | 1 / нет | GP only |
| Party Equip | party_equip.ini Enabled main2031–36 | 1 / нет | GP only |
| RunSpeed | fo2tweaks.ini run_speed main1802–03,1941 | 1 / 0 | GP only, Canon принудительно 0 |
| SmoothScroll/input | main1586,1682,1787,1831 ProcessorIdle=1 | 1 / 1 | UI disabled (index577), намеренная константа, НЕ интерактивный тумблер и не доказательство FPS |
| Target Highlight (quick/full) | fallout2.cfg target_highlight main1916 | 2 / 2 | реальная связь |
| HL master | fallout2.cfg item_highlight main1917; master_mult main1950–58,1960 | 1 / 1 | множитель категорий, но не всей отдельной LOF ветки |
| HL CheckLOS | gl_highlighting.ini CheckLOS + fo2tweaks.ini check_los main1943,1959 | 1 / 1 | реальная связь |
| HL Critters | gl_highlighting.ini Critters main1960 | 0 / 0 | опция отключена, GP/HD |
| HL CombatLof | gl_highlighting.ini CombatLofHighlight main1961 | 1 / 1 | независимая от общего множителя ветка |
| HL SkipEmpty | gl_highlighting.ini SkipEmpty + fo2tweaks skip_empty main1944,1962 | 0 / 0 | при включении отключает EmptyContainers и EmptyCorpses |
| HL Items | gl_highlighting.ini Items main1952 | 1 / 1 | работает по привязке |
| HL Containers | gl_highlighting.ini Containers main1953 | 1 / 1 | работает по привязке |
| HL EmptyContainers | gl_highlighting.ini EmptyContainers main1954 | 1 / 1 | работает по привязке |
| HL Corpses | gl_highlighting.ini Corpses main1955 | 1 / 1 | работает по привязке |
| HL EmptyCorpses | gl_highlighting.ini EmptyCorpses main1956 | 0 / 0 | опция выключена |
| HL Scenery | gl_highlighting.ini Scenery main1957 | 0 / 0 | терминалы/лестницы выключены |
| HL Doors | gl_highlighting.ini Doors main1958 | 0 / 0 | подсветка запертых дверей выключена |
| Game language / header LANG | fallout2.cfg [system] language main1903–06; app553–571 | russian / russian | общий язык текста и UI; переключение отдельной речи ниже |
| Voice language | app573–579, main338–349/380–400/1932–33; update_scope15–16/208–253 | match (RU) / RU | реальные RU/EN DAT переключаются; если custom order/невалидный, main387–395 тихо возвращается; UI должен сообщить причину, а не только сохранение preferences |
| Game speed | ddraw.ini SpeedMultiInitial main1788–89,1802,1832 | 175 / 100 | GP only, HD фиксированная100 |
| QuickSave | app687–698 main1667,1889 [Misc] AutoQuickSave/AutoQuickSavePage, changed guard | 0/page1 / 0/page1 | реальная связь, не путать с SaveInCombatFix |
| Mouse | app811–819 main1668–73,1853 MouseSensitivity | 65 / 65 | 10–200, сохраняется только при изменении |
| Resolution / scale / Window mode | main1709–77,1804–22,1828/1847–49; f2_res и ddraw | 2560×1440, logical1280×720, borderless / то же | связь, CE scale mapping/windowed иной |
| Filtering | main1747/1849 TextureFilter | 2 / 2 | фактически bilinear (выбрано пользователем), не баг |
| ReShade | main1692–1708,2045–2096 d3d9.dll rename/copy/preset/shaders | off, .dll.off / нет | GP only; код не исполнялся |
| FPS cap | main1715–19/1724–28 LimitFPS0, REFRESH_RATE0; 2101/783+ NVIDIA DRS | prefs 0 | NVAPI реальный путь, результат привязки драйвера зависит от платформы, в этом аудите не вызывался |
| Music/SFX | main1748–49,1909–11 fallout2.cfg music_volume/sndfx_volume/speech_volume | 26213 / 26213 (80%) | связь; не прослушивалось |
| HD sFall / Dustlight | app590–614; main1034–1046 | hdEngine=dustlight | выбор реального EXE; sFall VFS не следует автоматически переносить на Dustlight |
| Gameplay balance | app616–640/281; main417–705/1017–1030 | uwe | работает по коду; условия 39 |
| CRT/sound/hum/motion | app430–436, main167–177 save_panel -> launcher_config.json | new / sound off/hum on/motion on | только оболочка, не игровые INI |
| Poster/compact view, фильтры | app642–659/1089–1132, renderCatalog | оболочка | намеренно не влияют на игру |
| Report attach diagnostic | index856, app1894 | интерфейс отчёта | не игровая опция |

**Вывод по тумблерам:** не найдено обыкновенного интерактивного игрового чекбокса, у которого вообще нет обработчика записи. Но есть принципиальное отличие между «записал» и «сработал»: HD-only пользователь видит GP-only элементы (app.js354–428 отключает launch/saves/HDengine/report, не эти чекбоксы), main.py1080–82 читает один установленный профиль; main.py1989–2036 пишет только при существующем INI и в Canon ставит 0. Поэтому UI может отображать true при отсутствующем моде/только HD, а сохранение успешно. Включение поддержки по каждому профилю и фактическое чтение effective INI/DAT должны быть явно видны в UI. У SmoothScroll постоянный ProcessorIdle=1 и disabled, не фальшивый переключатель. HL master не выключает CombatLofHighlight; либо пояснить независимость, либо изменить семантику только после согласования. Нельзя объявить звук/графику/движение рабочими по одному INI; живые проверки не проведены.


### 4.6. Локальные наложения Astra
- GP root patch098.dat 4608 B SHA 300a1bf73a0481afbf6b215df5316a6581fa2f32bdfbb62cfbb5d87404cad6c5: единственный scripts/gl_zzvicguard.int 4554 B. GP root patch099.dat 12913 B SHA 18ff859a100bfe0b9a0fb8696603a575761ccc6495d0a8a959e829377884a44b: scripts/gl_zzuwestat.int 12860 B. Ни один путь не переопределяет проверенные публичные ресурсы; наличие скрипта может менять поведение в живой игре независимо от VFS-коллизий. Журнал GP L120 подтверждал patch099, но не актуальный patch098; не выдавать его наличие на диске за запуск.
- UWE_Analytics только GP (обнаружены 14 INI и 1 CMD по метаданным). Содержимое игровых сессий/сейвов не просмотрено. Не запускать CMD, не зачитывать телеметрию в отчёт, не включать в публичную поставку, не принимать результаты за проверку текущего каталога. HD root patch098/099 и Analytics отсутствуют.
- Текущий режим UWE с отдельным guard/analytics, а тестовые результаты не атрибутировать публичному DAT без изоляции.

## 5. Приоритетный план (рекомендации, не внесённые изменения)
| Приоритет | Работа | Как закрыть |
|---|---|---|
| P0 | Не подтверждён полностью сломанный мод-карточка. Не раздувать P0 из устаревшего текста. | Если runtime VM ошибка воспроизводится в исходной ветке, локализовать процедуру отдельно, не объявлять UPU виновным без источника. |
| P1 | HD ItemInstantMoveKey, №16 | Минимальная правка корректного ключа в проектном шаблоне/HD после согласования; Ctrl/Shift/торговля/инвентарь на тестовой копии. |
| P1 | UI профили/CE, №06/25/26 и опции | Отображать подтверждённые effective-state GP/HD-sFall/HD-CE, отключать GP-only элементы без GP; не приписывать CE поддержку всех хуков. |
| P1 | Гласный профиль лута/автодверей/подсветки/MapBlur, №15/18/42/45 | Сохранить личные настройки, указать что выключено и зачем; не включать конкурирующие VFS/хуки без отдельной проверки. Локализованный апскейл точечно. |
| P1 | Согласованность multi-file переключателя и сбой питания, №39 | Уже добавлен откат/блокировка; отдельный тест fault injection/kill между всеми тремя записями вне текущей игры. Не отключать обязательные слои; не исправлять работающую механику без необходимости. |
| P2 | Точные числа и фактический scope 30 карточек | 248 записей/246 префиксов, 89 FRM, 2743 пар вместо 5486 фраз, 692 текстовых ID, 92 SCR, 44 рецепта, 65% лекарства, реальные диапазоны/пороги/суммы. Согласовать RU/EN/CHANGELOG. |
| P2 | 11 planned | 6 частично перенесённых компонентов отметить отдельно, 5 чистых оставить планами. Разделить уже присутствующие тексты/основу и реальную новую механику. |
| P2 | Каталог как проверяемая карта | Ввести поля supportedProfiles/sFall/CE, mode, enabledByIni, sources, verifiedStatic/runtimeStatus, source SHA; счётчик активных из фактической матрицы, а не statusType. Служебные DAT не обязательно рекламировать отдельными карточками. |
| P2 | Релизное описание | Разделить local 56 и 1.1.3 54; для следующего релиза заново извлечь UI из готового EXE, сверить двуязычные поля и changelog; no release без отдельного разрешения. |
| P3 | Живая приемка; только с разрешения, копия игры/сейвов, не рабочий сейв | По одному сценарию для боёв/ОД, AI napарников/бегство, переход UWE↔EcCo вне боя, звук/Lip, FRM, карты, меню и хоткеи, квесты и торговля. Отдельно sFall GP, sFall Canon, Dustlight Canon. Сбор статистики не считать доказательством баланса до целевого теста. |

**Заключение:** файлы подтверждают богатую работающую основу, а не готовность всех рекламных обещаний. Значительная часть расхождений устраняется честным, коротким описанием и маркировкой профилей, а не перекройкой боевой системы. Предлагается сначала исправить каталог и точечные настройки, потом отдельный живой тест. Никаких изменений игровых файлов в рамках аудита. 

