# Актуальный статус · кандидат UWE 1.1.1

**Блокеры состава, обновления и воспроизводимости QOL устранены. По статическим и стендовым проверкам состав готов к тестовой упаковке. Допуск к публикации не выдан.** Отдельное разрешение требуется на установщик, видимые приложения и игру. Ниже сохранена история предыдущего отказа для 1.1.0. Актуальны окончательные результаты в этом разделе и в конце файла.

| Узел | Результат |
|---|---|
| Поставка | 2900 входов вместо 2894. Проверены 22 обновлённые позиции и шесть новых, включая 4 файла модов и 2 постера. release.prepare(verify=True), preflight и сверка 135/135 записей прошли. Модель full 2900, Gameplay 1564, HD 1488. Пользовательский выбор остаётся функцией Inno, вживую не проверен |
| EXE | dist, мастер и живой корень SHA-256 df791af45b96419056054c6ee871017581bda001da0b75c08ba4c4e6af670b6b. Версия игры, лаунчера и текст установки 1.1.1. Проверены исходники main/updater и модули доверия в архиве, 138 ресурсов и 5 INI. Без запуска |
| Миграция | При старте до применения настроек после регистрации отката. Только установленные пакеты Gameplay. Для трёх точных старых хешей 1.1.0 используются обновлённые шаблоны, иначе добавляются отсутствующие ключи, без перезаписи явных значений. Откат и сбой на втором файле проверены синтетически. Выбор языка разрешает вычисленные варианты хешей порядка модов. Несовпадение пользовательского INI отмечается отдельно, грубое нарушение структуры — ошибка. Проверка структуры не доказывает допустимость каждого значения |
| Обновление | Публикующий инструмент проверяет персональные INI по источнику поставки, исключает их передачу в дельте. 21 тест подписи, 8 тестов докачки и 11 тестов поставки/отката пройдены. Дельта 1.1.0 → 1.1.1 рассчитана, не публиковалась. Историческая база не изменена |
| Игра | По каждому профилю 44 проверки и 7 предупреждений. Баланс по обоим профилям, 29 FID и пять карт, константы GVAR в 1802 INT — без блокирующих результатов. Активные игровые DAT и HD не менялись |
| Следующий рубеж | W7.3. Создание тестового Setup, проверка установки и перехода с прежней версии отдельно. Последующая визуальная и боевая приёмка по карте обязательна. Потребуется согласование, автоматический запуск игры запрещён |

## Классификация предупреждений

- По одному L3_REPEAT_IDS на профиль. В vcrandal 113 и vcskeeve 108 повторён идентичный ответ EN female, конфликта текста нет. Старые 000 в ncheli и ncpitbox учитываются по известным хешам. Прямых ссылок проверка не нашла. Архивы не перепаковывались для удаления повторов.
- Четыре L3_VARIANT_DELTA на профиль. В Gameplay разница наборов ID в 10, 9, 31 и 25 парах, в HD — 11, 9, 40 и 30 соответственно. Конкретные файлы и числа приведены в конце. Общие теги newr1 465 и vcrandal 146 в мужских таблицах — made_man_name и low_iq_thank_you, у женских вариантов пусто. Одноимённых аудиоресурсов VFS не обнаружено. Насильственно привязывать звук и копировать ID между языками или профилями оснований нет. Все расхождения не объявлены безопасными, остаётся проверка достижимости узлов диалогов в игре.
- Один L4_UNRESOLVED_HEADS на профиль. Для 13 индексов нет именованных наборов, прямые константы и PRO не показали обращения к этим слотам. Позиции LST сохранять. Вычисляемые индексы этим сканированием не исключены.
- Один L4_PHONEMES на профиль. Для franc нет bp и для cat нет gp. Индексы 47 и 63 найдены у hcfranci и epac11. В четырёх вариантах каждой таблицы на обоих профилях 113 и 93 строки соответственно, без заполненных звуковых полей. Работа разных настроений в игре не подтверждена. Не заменять недостающее движение губ чужим кадром.
- Два предупреждения сборщика о pycparser.lextab и pycparser.yacctab. В установленном pycparser 3.11 этих модулей нет, тест разбора строки int x; проходит без них. Предупреждения сохранены, фактический WebView2 ещё не проверен.

## Откат кандидата

Раздел «Повторная приёмка 1.1.1» содержит исходные файлы для отката 30 заменённых путей в Backups/UWE_RC_111. Проверены 24 уникальных оригинала, 130182263 байта. Два новых постера в живом дереве отмечены отдельно. Промежуточные резервные копии исключены. Исполняемые файлы не подписаны для внешнего выпуска.

---

# UWE · приёмка 1.1.0 · 18.12.2026
**Историческое решение по 1.1.0 до корректировок — к упаковке не допускать.** Пройдены доступные этапы семи волн. Полная приёмка не завершена. Последний шаг W7.1, следующий W7.2 — разобрать и отдельно утвердить состав поставки после устранения блокеров. Не запускать игру, видимый UI или установщик. HD только чтение. Не утверждать хеши и не публиковать.

| Волна | Доказано | Что открыто |
|---|---|---|
| 1 | Индекс 194 номеров реестра, 2 профиля, 2894 входа текущего списка | Индекс не подтверждает работоспособность каждого FIX, включая старые и заменённые |
| 2 | 55 уникальных карточек, парные поля, декодирование PNG, 5 JS, 138 вложений EXE, 21+8+8 тестов, локальный HTTP | WebView2, корректность каждого перевода и действия UI, визуальный CRT, целевая среда, реальное самообновление и миграция персональных INI |
| 3 | 44/44 проверок каждого профиля, 7+7 предупреждений, 43 и 30 активных слоёв модов. Поиск констант GVAR в 1802 INT Gameplay без выхода за границы 791 переменной | gl_qol_interface, динамические индексы, порядок всех сторонних хуков, фактическое использование голов и фонем. VFS HD ниже относится к sFall, не доказывает путь ресурсов dustlight |
| 4 | 176 карт каждого профиля учтены. На пяти проверены выборки NPC. Проверены таблицы INT, отдельные диалоги и маркеры скриптов | Исполнение заданий и событий, совместимость старых слотов, пользовательские комбинации и квестовые развилки |
| 5 | Оба статических аудита баланса прошли. Проверены первичные поля 129 и 114 записей оружия, две обратимые смены пресетов, 5200 расчётных случаев | Фактический результат урона и выбора ИИ, экономика, все перки и навыки, полный расчёт по боеприпасам, броне и вторичным атакам, независимые серии боёв |
| 6 | Синтетические проверки маршрутизации, записи, контрольных сумм и отказов, повторные проверки затронутых тестов | FPS, CPU, холодный старт, утечки, замеры сейвов, задержки интерфейса и ходов |
| 7 | 135/135 записей живого манифеста. Виртуальный состав 2900 проходит check_payload | Действующий список отклонён. Нет утверждения новых хешей, реального Setup, проверки на чистой Windows и разрешения на выпуск |

Ниже журнал в порядке выполнения. Ранние ошибки и хеши сохранены для сопоставления, итог по упаковке приведён в W7. Изменены 22 пути, до изменений сохранено 18 уникальных оригиналов (249 519 528 байт). Все 18 сверены по SHA-256. В строках «Откат» слева назначение, справа резерв относительно мастера. Не восстанавливать поверх последующих изменений. Сохранения и HD не изменялись.

Git 820d8e6, 250 отличий отслеживаемых путей. Это локальный кандидат, не чистый коммит. Обе DLL 5.1.5.1. Реестр до FIX-194. Исходная карта UWE_FINAL_AUDIT_MAP.md. Все строки требуют живой проверки, если явно не указано иное.

## W1.1 Источники поставки
installer/release_allowlist.json, 2894 файлов. Исходный SHA 64e7791ef47c5541de801d3e822eca1c160cd9ed0c532bcc6aceafed37686500, вычисленный ebe1ddfbe03e8ec06a70728fe9195692fb1c6390499c2c10edeae8820d689792, различий 18. Без утверждения.

- balance_presets/rework_2026/ecco_config/misc.ini 7919c7df9528 → 141a16a8fbdc
- balance_presets/rework_2026/mods/dynamic_theft.ini ca1f5966f572 → 1c685ec85d50
- balance_presets/rework_2026/sfall/perks.ini 52908b3f8504 → c59770f80580
- CHANGELOG_2026.txt 197958ccb620 → 199e36eab67f
- checksums.json 18f57ad65019 → eff2eb1a1d0a
- Fallout2_Gameplay/CHANGELOG_2026.txt 197958ccb620 → 199e36eab67f
- Fallout2_Gameplay/ecco_config/misc.ini 7919c7df9528 → 141a16a8fbdc
- Fallout2_Gameplay/mods/dynamic_theft.dat 5a3ff188a4ec → d9fa7f5a16be
- Fallout2_Gameplay/mods/dynamic_theft.ini ca1f5966f572 → 1c685ec85d50
- Fallout2_Gameplay/mods/ecco_top_compat.dat 4d2b62e85440 → 3d1f37b88171
- Fallout2_Gameplay/mods/mods_order.txt 068837f73cda → 2d0cea6a8163
- Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat 74d2250f4d36 → 2d45959e7026
- Fallout2_Gameplay/sfall/perks.ini 52908b3f8504 → c59770f80580
- launcher_nextgen/ui/index.html e985df3386ad → 4d47544eafff
- launcher_nextgen/ui/js/app.js 4713098be8c0 → c9105fef65da
- launcher_nextgen/ui/js/i18n.js 6ecdf3decde8 → 36c81b85885b
- launcher_nextgen/ui/js/mods_data.js f7d2bec09d5a → 33e6e3d887df
- MASTER_CHANGELOG.md 40830f007b9b → 33df1655157f
Missing ordered mod: fallout2_gameplay/mods/party_equip.dat
- Fallout2_NextGen_Launcher.exe поставка 46c38d247d84bd8c7c2e3bc65dbd22a2623cba5ee73009e744f1fec6bd4b88c5, живой 31e9ad6b0cb6bb36caf2112da20aea351b65aa1af547571a4f7086ace2e4d02f
- version.json поставка 854ba8b367bc818d7c3b447e97fea079c1c83c5c55310dbecc74cd6c5d84eefe, живой 854ba8b367bc818d7c3b447e97fea079c1c83c5c55310dbecc74cd6c5d84eefe
- checksums.json поставка eff2eb1a1d0a5415828402784d5be2c3fd25455894b8ef19aaf07a72bceed0ab, живой eff2eb1a1d0a5415828402784d5be2c3fd25455894b8ef19aaf07a72bceed0ab
- CHANGELOG_2026.txt поставка 199e36eab67f017673e246982ab8606ba6393283abbfd5ff96340566344e9932, живой 199e36eab67f017673e246982ab8606ba6393283abbfd5ff96340566344e9932
- Fallout2_Gameplay/fallout2.exe поставка b3b100fd6fe447bd187604ebb516edfbde767340c3695d22327227d33cac80ae, живой тот же источник
- Fallout2_Gameplay/ddraw.dll поставка 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22, живой тот же источник
- Fallout2_Gameplay/mods/mods_order.txt поставка 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f, живой тот же источник
- Fallout2_Gameplay/ddraw.ini поставка fbe46ec6c59913db59db7e5b71e8161e8199ba702beb380c53afbd9cf330ee29, живой 4bd0a00114219bb2ad64c7d4693b3ec663094a676ba7375a3292ecf7ac74320f
- Fallout2_Gameplay/f2_res.ini поставка b15ddcdafd6c06f0e258fd0c05b85934553568f1dd1043a5f326062c5311b6bb, живой 26bf413a9de184f3b2d44bcd7d8261c706a08a4be3923386c7eed0a5366b2811
- Fallout2_Gameplay/fallout2.cfg поставка 0f87c099a4ee66977fe86742beb001d643e9bee8d908d695171ffc8c95634070, живой b939ef3a28fe1111e82e1ed7aa01d7868225724da91306ca1a7df81c977fde5c
Для HD учтён регистр FALLOUT2.EXE. HD по сохранённому hdEngine=dustlight выбирает dustlight.exe, sfall выбирает FALLOUT2.EXE. При отсутствии действует fallback (main.py 640–659). Gameplay запускает fallout2.exe.
- Fallout2_HD/FALLOUT2.EXE поставка b3b100fd6fe447bd187604ebb516edfbde767340c3695d22327227d33cac80ae, живой b3b100fd6fe447bd187604ebb516edfbde767340c3695d22327227d33cac80ae
- Fallout2_HD/dustlight.exe поставка 4f62daebe63567eebf28a5c5f4602ad26d87fefd6dcdeb62f6c1d21df372f5ab, живой 4f62daebe63567eebf28a5c5f4602ad26d87fefd6dcdeb62f6c1d21df372f5ab
- Fallout2_HD/fallout2-ce.exe поставка fbc59df6a4eef2c516b56538db3eb16131efc9ee77d8616faf8328f36979ea01, живой fbc59df6a4eef2c516b56538db3eb16131efc9ee77d8616faf8328f36979ea01
- Fallout2_HD/ddraw.dll поставка 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22, живой 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22
- Fallout2_HD/mods/mods_order.txt поставка cf5c2ca66040dd2d61d8506b7a3bd6ae4d0d7607285ac8324c825e216ac008ec, живой cf5c2ca66040dd2d61d8506b7a3bd6ae4d0d7607285ac8324c825e216ac008ec
- Fallout2_HD/ddraw.ini поставка fa2f0594b1aad02eed8f1bd8cd80344dc855d2e9d9524d63d8f5b4fa33479f89, живой 83d0e5b560dde44a857f6fe990504c3297b0edf21325410c850e07e16890a27e
- Fallout2_HD/f2_res.ini поставка b15ddcdafd6c06f0e258fd0c05b85934553568f1dd1043a5f326062c5311b6bb, живой b15ddcdafd6c06f0e258fd0c05b85934553568f1dd1043a5f326062c5311b6bb
- Fallout2_HD/fallout2.cfg поставка f257110b1c4dc7f8cbae2bb30cdacbdef6efec93c1096a0cc8581eadbdec44d6, живой 2c4723b2225c4bdf70135afde51de2d9a47f32e648b98d6d8fa89a8ccf613f36
### W1.2 Индекс FIX по PATCHES_REGISTRY.md, T = требует предметной проверки
Привязка подтверждает наличие строки, а не действие функции. Дополнительные доказательства по ID ниже.
- T FIX-01 L32 Дверь Храма (Anti-Softlock) 
- T FIX-02 L33 Собака-неудачница (Pariah Dog) 
- T FIX-03 L34 Очки и бонус Восприятия 
- T FIX-04 L35 Подсказки в Храме Испытаний 
- T FIX-05 L36 Постоянная подсветка (Статус: Отключена) 
- T FIX-06 L37 Двуязычный мастер-пак диалогов 
- T FIX-07 L38 Полный интерфейс Resurrection (Dark Metal HUD & UI) 
- T FIX-08 L39 Раскладка и устранение конфликтов клавиш 
- T FIX-09 L40 Защита видеорежима и подавление аварийных окон (Zero-Prompt Video Init) 
- T FIX-10 L41 Восстановление липсинка (Трой и Мария) 
- T FIX-11 L42 Регистрация MapBlurFX в HD Visual 
- T FIX-12 L43 Панель быстрых настроек QoL и сохранение лаунчера 
- T FIX-13 L44 Лимиты скриптов, слоты карты и CRC (Enhanced Worldmap, Talking Heads & sFall) 
- T FIX-14 L45 Аудио-движок Pip-Boy и модуль проверки целостности (Integrity Doctor) 
- T FIX-15 L46 Грамматический фикс боевого лога (Род глаголов и промахи) 
- T FIX-16 L47 Красная подсветка врагов в бою и привязка к ядру CPU (Combat Target Highlight & SingleCore
- T FIX-17 L48 Калибровка скорости закрытия боевой панели (CombatPanelAnimDelay) 
- T FIX-18 L49 Восстановление нативной подсветки предметов и врагов по Shift (fo2tweaks Highlighting) 
- T FIX-19 L50 Кумулятивный монолит Master Patch и интеграция в картотеку лаунчера 
- T FIX-20 L51 Калибровка скорости анимации диалоговой панели и бартера (DialogPanelAnimDelay) 
- T FIX-21 L52 Металлический широкоформатный интерфейс и боковые консоли (HiRes Side Art & Widescreen Win
- T FIX-22 L53 Высокодетализированный арт двигателя робота (Robot Motor Art) 
- T FIX-23 L54 Интеграция расширенной боевой напарницы Мирии v1.1 (Enhanced Miria v1.1) 
- T FIX-24 L55 Патч стыковки квеста Сестры Сулика (Sulik's Sister Dialogue & Quest Progression) 
- T FIX-25 L56 Стабилизация пошагового боя и ликвидация вылетов/миганий (Combat Heap, Opcode & Flicker Fi
- T FIX-26 L57 Эргономика инвентаря и сундуков: клик вне окна и кнопка ГОТОВО (Inventory & Container QoL 
- T FIX-27 L58 Синхронизация профиля HD и калибровка кэша текстур (HD Engine Input & Cache Optimization) 
- T FIX-28 L59 Разрешение VFS-коллизии ИИ Мирии и ребаланса EcCo (AI.TXT, PARTY.TXT & Protos) 
- T FIX-29 L60 Восстановление кастомных анимаций винтовок и боевых реплик Мирии (Rifle Animations & Miria
- T FIX-30 L61 Восстановление 3D Talking Heads ключевых NPC при сохранении квестовых фиксов (Talking Head
- T FIX-31 L62 Унификация таблицы анимаций спутников и скриптовая гигиена VFS (Critter Animations & Scrip
- T FIX-32 L63 Липсинк Шамана Примитивного Племени (Primitive Tribe Shaman Lip-Sync) 
- T FIX-33 L64 Восстановление диалоговых механик EcCo и VFS-иерархии (EcCo Mechanics & Dialog VFS Parity)
- T FIX-34 L65 Ликвидация утечек английского текста в 7700+ озвученных репликах Talking Heads (7700+ Voic
- T FIX-35 L66 Полная реставрация диалогов EcCo и крафта трапперов Кламата (EcCo Full Dialogue & Script U
- T FIX-36 L67 Локализация декораций и окружения пустошей (Scenery Descriptions Translation in `pro_scen.
- T FIX-37 L68 Устранение конфликта клавиш Party Orders и карты города (PickUpKey Isolation) 
- T FIX-38 L69 Исправление синтаксического сбоя парсера диалогов и грамматическая вычитка (Dialogue Synta
- T FIX-39 L70 Синхронизация калибров EcCo и изоляция монтировки от гранат (Ammo PID Synchronization & Cr
- T FIX-40 L71 Очистка фильтра инвентаря от чужих ID оружия и наркотиков (InvenFilter Non-Tool PIDs Clean
- T FIX-41 L72 Синергия мода брони напарников с крафтовой броней из шкуры гекко (NPC Armor & Fire Gecko L
- T FIX-42 L73 Синхронизация липсинка 3D-головы Мирии и расширенных реплик спутника (Miria Talking Head L
- T FIX-43 L74 Синхронизация реестра квестов Пип-Боя и разведки сержанта Старка (Pip-Boy Quests Registry 
- T FIX-44 L75 Синхронизация монолита Master Patch в рабочем репозитории (Master Patch Workspace Parity) 
- T FIX-45 L76 Полировка боевых и крафтовых сообщений (Combat & Crafting Text Polish) 
- T FIX-46 L77 Интеграция боевых реплик Мирии, уровней напарницы и очистка настроек экрана от реликтов Ne
- T FIX-47 L78 Каноничная стилистическая вычитка диалогов братьев Дантонов (Dunton Brothers Authentic 199
- T FIX-48 L79 Ликвидация диалогового капкана Желтой собаки в Кламате (Klamath Yellow Dog Dialogue Trap F
- T FIX-49 L80 Активация многоуровневых лифтов EPA и синхронизация прогрессии Мирии в fo2tweaks (Custom E
- T FIX-50 L81 Двухколоночный расширенный инвентарь (Dual-Column Expanded Inventory & LOOT2 Parity) 
- T FIX-51 L82 Безопасная зона клика вне окна и поддержка фильтра категорий (Safe Bounding Box for Invent
- T FIX-52 L83 Универсальный движок размытия фона и устранение писка видеокарты (Universal MapBlurFX Engi
- T FIX-53 L84 Каноничный диалог на пастбище братьев Дантонов (Dunton Pasture Canonical Dialogue Restorat
- T FIX-54 L85 Автономный нарративный модуль «Живые Голоса Пустоши» (Wasteland Voices v1.0.0 Deployment) 
- T FIX-55 L86 Интерактивные сейфы семьи Бишоп в Нью-Рино (Bishop Safes RPG Overhaul) 
- T FIX-56 L87 Пакет модернизации Фокса: Кага, Алкоголь, Анклав, Гендерный слой и KeysHelp (Foxx Moderniz
- T FIX-57 L88 [ТЕСТИРУЕТСЯ] Динамическое воровство, стелс и лестница эскалации свидетелей (Dynamic Theft
- T FIX-58 L89 Выделение и упаковка автономного модуля-трибьюта «Foxx ReBuild Legacy: Ultimate Tribute Pa
- T FIX-59 L90 [ТЕСТИРУЕТСЯ] Тактический боевой ИИ: отчаянный последний бой и позиционный отход стрелков 
- T FIX-60 L91 Интеграция UI внешности ГГ и геометрии уровней АЗОС из наследия Фокса (Hero Appearance UI 
- T FIX-61 L92 Финальный пакет наследия Фокса: арт Skilldex Sonora, прототип Крома и чистка 1С-грамматики
- T FIX-62 L93 Анимации жестоких смертей супермутантов (Pixote), тайминги снов Хакуина и оверлей клавиш F
- T FIX-63 L94 Говорящие головы Кэссиди в броне, 5 486 реплик озвучки напарников и иконки курсоров Skilld
- T FIX-64 L95 Изоляция экрана торговли и свободный выбор количества предметов (Safe Barter & Quantity Se
- T FIX-65 L96 Универсальный радар подсветки предметов Shift & Caps Lock (Zero-Flicker D3D9 Highlighting 
- T FIX-66 L97 Авторский квест-пак Дэна: Инженерное восстановление Хайвеймена и детектив кулона Анны (Den
- T FIX-67 L98 Авторский квест-пак Нью-Рино и ветерана Кэссиди: Тюнинг Хайвеймена Ти-Рэя и лор ветерана П
- T FIX-68 L99 Плавный аппаратный курсор и разгон скорости боя/существ по эталону Foxx (Hardware Cursor 1
- T FIX-69 L100 Строгая 8-символьная переменная sFall радара, защита от стекового сбоя KeysHelp и полнота 
- T FIX-70 L101 Авто-закрытие контейнеров при клике «Забрать все» и вход в боевой режим по Пробелу вне боя
- T FIX-71 L102 Глубокая ревизия и устранение скрытых дефектов профилей, VFS, женских диалогов, радара под
- T FIX-72 L103 Восстановление и оптимизация размытия фона MapBlurFX без ошибок опкодов и перегрева GPU (N
- T FIX-73 L104 Финальная зачистка диалогов, лора Wasteland Voices и NULL-защиты хуков (vcdrtroy 750..773,
- T FIX-74 L105 Атомарная запись INI, золотое самовосстановление конфигов, русский язык и плавность курсор
- T FIX-75 L106 Восстановление курсоров навыков Фокса, скорости анимаций и Level 8 Regression Lock в автоа
- T FIX-76 L107 Калибровка мыши, анимации смены оружия/атаки и возврат оригинального DB_MapBlurFX.dat Фокс
- T FIX-77 L108 Аудит и закрытие 4 дыр баланса/логики (`nimrbsf`, `gl_glasses`, `gl_laststand` [ТЕСТИРУЕТС
- T FIX-78 L109 Этап v1.1: разделение режимов Canon / Clean и Ultimate / Expanded в лаунчере, универсальны
- T FIX-79 L110 Восстановление музыки в игре (`music_path1=data\sound\music\`, `OverrideMusicDir=2`), зачи
- T FIX-80 L111 Калибровка баланса EcCo, закрытие эксплойтов XP/сдачи и полная изоляция Canon-профиля 
- T FIX-81 L112 Подсветка ящиков, лестниц/люков и врагов заранее (`gl_highlighting`), работающее выключени
- T FIX-82 L113 Включение реального GPU-сглаживания (`GraphicsWidth=w, GraphicsHeight=h` + `TextureFilter=
- T FIX-83 L114 Сквозной аудит сборки: восстановление 9 стёртых 3D-голов Talking Heads, изоляция 26 файлов
- T FIX-84 L115 Полировка базы (Feature Freeze): DPI-определение разрешения при холодном старте лаунчера, 
- T FIX-85 L116 Второй круг аудита и полировки (Feature Freeze): память `gl_dynamic_theft`, защита диалого
- T FIX-86 L117 [ТЕСТИРУЕТСЯ] Ребаланс 2026 — Прогон 1 из 3: Ролевой фундамент (`SPECIAL`, навыки, лимиты 
- T FIX-87 L118 [ТЕСТИРУЕТСЯ] Ребаланс 2026 — Прогон 2 из 3: Боевая система, баллистика DT/DR, расход энер
- T FIX-88 L119 [ТЕСТИРУЕТСЯ] Ребаланс 2026 — Прогон 3 из 3: Экономика, лут, крафт, перки, анти-стак химии
- T FIX-89 L120 [ТЕСТИРУЕТСЯ] Сквозной интеграционный аудит Прогонов 1–3 и всех 29 слоёв VFS: фикс `gl_g_a
- T FIX-90 L121 Ликвидация 94% нагрузки и нагрева GPU (`RTX 2060 Super` 171 Вт): перенос `[System]` в `ddr
- T FIX-91 L122 Восстановление активации размытия фона (`DB_MapBlurFX.dat` / `activate_shader`) 
- T FIX-92 L123 Релизная подготовка v1.0 (Release Freeze): чистые пути, инсталлятор, Clean-Install Smoke T
- T FIX-93 L124 Исправление инверсии `DB_MapBlurFX.dat` (`HOOK_GAMEMODECHANGE`) и русской локализации `APP
- T FIX-94 L125 Исправление побега покалеченных напарников (`ai.txt` / `gl_laststand.ssl`) и отключение де
- T FIX-95 L126 [ТЕСТИРУЕТСЯ] Честный лут (0% уничтожения оружия и неизрасходованных патронов) и смягчение
- T FIX-96 L127 [ТЕСТИРУЕТСЯ] Этап 1: калибровка экономики под честный лут (`barter.ini`) и воровство оруж
- T FIX-97 L128 [ТЕСТИРУЕТСЯ] Этап 3: аудит и доводка уже стоящих авторских модулей (`gl_wv_core`, `gl_las
- T FIX-98 L129 Механика и описание перка «Быстрый доступ» (`inventory_cost_per_action=1`, `perk.msg` `{11
- T FIX-99 L130 Каноничные описания 6 перков под актуальные механики (`perk.msg` в `ecco_top_compat.dat`) 
- T FIX-100 L131 [ТЕСТИРУЕТСЯ] Пакет 5 фиксов по итогам ЛЛБ-аудита (`Wasteland Voices`, `gl_laststand`, `gl
- T FIX-101 L132 [ТЕСТИРУЕТСЯ] Живой тест в Дыре: кража оружия строго по нокауту и защита от краша при Load
- T FIX-102 L133 [ТЕСТИРУЕТСЯ] Плавность скролла/города, быстрый бег + настройки скорости в лаунчере и фикс
- T FIX-103 L134 [ТЕСТИРУЕТСЯ] Баланс и лор по итогам ЛЛБ-аудита (`barter.ini`, `combat.ini`, `loot.ini`, `
- T FIX-104 L135 [ТЕСТИРУЕТСЯ] Закрытие блокеров из аудита Buffy (`ai.txt`, `gl_laststand`, `gl_wv_*`, `gl_
- T FIX-105 L136 Восстановление учёта веса всего инвентаря (`CritterInvSizeLimitMode=0`) 
- T FIX-106 L138 Исправление графического пайплайна: нормировка `MapBlur.fx`, очистка ReShade и резкость 2×
- T FIX-107 L139 Технические исправления по аудиту `Docs/INDEPENDENT_AUDIT_OPUS_TECH.md`: VFS-скрипты, `gl_
- T FIX-108 L140 Устранение трёх ошибок `Message string #107/108/109 not found` в `sfall-log.txt` (доп. бок
- T FIX-109 L142 Двуязычный лаунчер RU/EN, 41 карточка и постеры модов, разделение статусов [ВКЛЮЧЁН · ТЕСТ
- T FIX-110 L144 Полный перечень будущих модулей `v1.1+` в лаунчере (48 карточек) и все 48/48 постеров 
- T FIX-111 L146 Аудит и исправление точности, грамотности и лорности текстов лаунчера 
- T FIX-112 L148 Актуализация релизной документации и усиление исключений в `setup_script.iss` (без сборки 
- T FIX-113 L150 Глубокий аудит `Fallout2_HD`: возврат озвученных EN-строк Троя, снятие коллизии клавиши «0
- T FIX-114 L151 Глубокий аудит игрового профиля `Fallout2_Gameplay` (Ultimate/Expanded + EcCo): восстановл
- T FIX-115 L152 Reality-Check планов `v1.1+` по живым конфигам и `sFall 5.1.5.1`, добавление карточки `key
- T FIX-116 L153 Автопоиск `E:\Games\Fallout2_Ultimate` при запуске `.exe` из корня репозитория и починка я
- T FIX-117 L154 Скрытие врагов за стенами (`FOG_OF_WAR=1`), фикс зависания на End Combat (`gl_g_auto_reloa
- T FIX-118 L155 Ликвидация лага на End Combat, плавная камера и бег (`CPU_USAGE_FIX=0`, `FOG_OF_WAR=0`, `M
- T FIX-119 L156 План полной нейро-озвучки всех 248 говорящих 3D-голов (`VaultVox` RU/EN, Voice Cloning + `
- T FIX-120 L157 Фиксация в плане `v1.1` бага реакции безоружных горожан на стрельбу и закрытие боя (без из
- T FIX-121 L158 [ТЕСТИРУЕТСЯ] Расширение фильтра `Wasteland Voices` на наркоманов, гулей-жителей и прохожи
- T FIX-122 L159 Фиксация в плане `v1.1` сценария правопорядка через существующую охрану в радиусе + вариат
- T FIX-123 L160 Добавление в план `v1.1` разнообразия внешности массовки (`gl_npc_variety`) и точечного ре
- T FIX-124 L161 Перенос английской озвучки (`en_Voice.dat`, `en_Cassidy_Voice.dat`), `intro.sve` и 106 бро
- T FIX-125 L162 Глобальный план ребаланса `v1.1`: переработка слабых перков (`Perks.ini` + `gl_*`) в связк
- T FIX-126 L163 План тактического входа в случайные встречи для `v1.1` (край карты, старт в Стелсе, инициа
- T FIX-127 L164 [ТЕСТИРУЕТСЯ] Математический аудит и ребаланс карты мира и случайных встреч (`WorldMapEnco
- T FIX-128 L165 Устранение тормозов курсора и просадки FPS в прицеливании (`CURSOR_TARGETING`): `Processor
- T FIX-129 L166 Разбор вылета `0x100b257f` (`crash_12062026_040041.dmp`) + восстановление битой кодировки 
- T FIX-130 L167 Включение полноэкранной широкой карты мира (`ExpandWorldMap=1`, `WideWorldMap=1`, `WorldMa
- T FIX-131 L168 Лечение `Fallout2_HD` (`sfall.dat`, `AllowUnsafeScripting=2`, чистка `gl_laststand.int`), 
- T FIX-132 L169 `[ТЕСТИРУЕТСЯ]` Модуль разнообразия внешности массовки `gl_npc_variety` (только `Fallout2_
- T FIX-133 L170 Фиксация плана `v1.1` по аудиту Nevada/Sonora и механике «Опасные ловушки и сапёрка» (код 
- T FIX-134 L171 `[ТЕСТИРУЕТСЯ]` Расширение собственности ящиков и открытых вещей (`dynamic_theft v1.1`: `H
- T FIX-135 L172 Оптимизация производительности в 2K/4K (`fpsLock=0` NVIDIA DRS, `SCALE_2X=0`, `Mode=6`, `g
- T FIX-136 L173 `[ТЕСТИРУЕТСЯ]` Модуль «Плавная стрелка и бег по клику вне боя» (`standalone_mods/smooth_a
- T FIX-137 L174 `[ТЕСТИРУЕТСЯ]` Фикс гонки тика `gl_smooth_arrow.ssl` и доработка пулов/шанса `gl_npc_vari
- T FIX-138 L175 `[ТЕСТИРУЕТСЯ]` Перенос 4 гулей Sonora в `npc_variety` + `CombatLofHighlight` в `gl_highli
- T FIX-139 L176 Автообновление лаунчера и игры через GitHub Releases с докачкой (`updater.py`) + публикато
- T FIX-140 L177 `[ТЕСТИРУЕТСЯ]` Диалог при поимке на воровстве, тюрьма по городам и подворотня (`dynamic_t
- T FIX-141 L178 Фикс сортировки DAT2 (`bsearch`) в `npc_variety.dat`/`tactical_encounters.dat` и словарей 
- T FIX-142 L179 Фикс ложной ошибки `Требуется WebView2` при запуске `Fallout2_NextGen_Launcher.exe` 
- T FIX-143 L180 Восстановление 3D-головы Дантонов (`kcdunton.int`) и `{LipTag}` в `dialog_female/*.msg` (а
- T FIX-144 L181 `[ТЕСТИРУЕТСЯ]` Перенос `nmchld` из `Nevada`, расширение whitelist `gl_npc_variety` до 66 
- T FIX-145 L182 `[ТЕСТИРУЕТСЯ]` Полная система ареста, вызова охраны, тюрем НКР/БХ/Реддинга/ГУ, защиты кве
- T FIX-146 L183 Комплексная доработка NextGen Launcher: натуральный ЭЛТ-кинескоп (с откатом), синхронизаци
- T FIX-147 L184 [ТЕСТИРУЕТСЯ] Волны P0–P2 
- T FIX-148 L185 Актуализация лаунчера и автообновления (FIX-01..147) 
- T FIX-149 L186 Закрепление глубокого аудита спорных механик (GPT-6.3 Astra / Google Неон / Карбон) в план
- T FIX-150 L187 Инвариант открытого репозитория и перестраховки автообновления в проектной документации 
- T FIX-151 L188,216,315 `[ТЕСТИРУЕТСЯ]` Устранение тупиков квеста Модока / Фермы Призраков и выделение Джонни 
- T FIX-152 L189 Надёжная докачка файлов автообновления 
- T FIX-153 L190 Сопоставление путей Windows в сборщике обновлений 
- T FIX-154 L191 Разовый переход со старого лаунчера без самозамены 
- T FIX-155 L192 Каталог модов: точные статусы и доступное окно карточки 
- T FIX-156 L193 Проверка обязательных файлов перед сохранением настроек 
- T FIX-157 L194 Резервные копии сейвов строго по профилям 
- T FIX-158 L195 Сборка лаунчера из корня проекта и вложенного spec 
- T FIX-159 L215 Modoc archive parity (Gameplay)
- T FIX-160 L220 English female dialog overlay (Gameplay and HD)
- T FIX-161 L224 Launcher integrity manifest parity
- T FIX-162 L228 Require a signed update manifest
- T FIX-163 L232 English intro captions
- T FIX-164 L236 Activate the verified 1.0.2 Local launcher
- T FIX-165 L241 Local QA installer and archive verification
- T FIX-166 L246 Restore authentic Pip-Boy launcher motion and navigation
- T FIX-167 L251 CRT finish: soft sweep and tuned interference
- T FIX-168 L255 Six illustrated Pip-Boy TV channels
- T FIX-169 L259 [ТЕСТИРУЕТСЯ] Survival rest, medicine overhaul, Arroyo Nagor/Smoke & companion post-combat
- T FIX-170 L265 [ТЕСТИРУЕТСЯ] Medicine V2, updater Windows 8.3/Cyrillic path fix, QA-to-Ultimate promotion
- T FIX-171 L276 Clean Arroyo Nagor/Smoke & dialog parity fixes ported to Fallout2_HD (Canon / Clean)
- T FIX-172 L283 Main-screen Canon/Clean engine selector (Dustlight CE vs sFall 5.1.5.1) in NextGen Launche
- T FIX-173 L289 Release v1.1.0 preflight: checksums.json repair (127/127 OK) & installer metadata sync
- T FIX-174 L295 Medicine V2 & Companion Revive: FLAG_MULTIHEX adjacency fix (Modoc Bess / multi-hex critte
- T FIX-175 L301 RPU skill/quest conflict audit + Launcher CRT persistence & 6 clean Vault Boy PNG channels
- T FIX-176 L308 Fix severe DX9 lag caused by NVIDIA DRS FRL=60 & f2_res.ini REFRESH_RATE=60 leak
- T FIX-177 L314 Modoc Balthas Jonny BB gun state-chain fix & peaceful return reward (Gameplay + HD)
- T FIX-178 L326 Player-facing CHANGELOG_2026.txt & Launcher UI sanitization (no FIX-XX / no fix-of-fix dup
- T FIX-179 L331 Reconcile master build inputs without reverting FIX-177
- T FIX-180 L320 Fix Whiskey Bob black talking head in Dustlight CE (`kcbob*.frm`) & HD combat animation sp
- T FIX-181 L335 Turn 07 stabilization apply + IFACE_BAR_WIDTH=800 + locked-chest highlighting fix + MapBlu
- T FIX-182 L340 2026-12-17 
- T FIX-183 L347 2026-12-17 
- T FIX-184 L354 2026-12-17 
- T FIX-185 L364 2026-12-17 
- T FIX-186 L374 2026-12-17 
- T FIX-187 L382 [ТЕСТИРУЕТСЯ] Укрытия V2
- T FIX-188 L386 [ТЕСТИРУЕТСЯ] Динамическое воровство v1.3
- T FIX-189 L390 [ТЕСТИРУЕТСЯ] · Guarded Critical Scatter
- T FIX-190 L395 [ТЕСТИРУЕТСЯ] — Медицина V3 и линия огня V3 (2026-12-17)
- T FIX-191 L400,408 [ТЕСТИРУЕТСЯ] — повторные попадания и ИИ напарников (2026-12-17)
- T FIX-192 L406 [ТЕСТИРУЕТСЯ] — прицельные криты и анатомия русской локали (2026-12-17)
- T FIX-193 L411 `[ТЕСТИРУЕТСЯ]` · Обычный урон по голове/глазам и ближний бой CQB V1 (2026-12-17, только G
- T FIX-194 L420 [ТЕСТИРУЕТСЯ] — спасение напарников и заживление в пути (2026-12-17)
W1.3 P1. В утверждённом составе отсутствуют gameplay mods/party_equip.dat, party_equip.ini, combat_ballistics.dat и combat_ballistics.ini. Ещё четыре имени DAT в каждом профиле являются каталогами с включёнными файлами. FIX-194 в конце Fallout.md и в реестре L420, в начале §0 остался 193. Карта архитектуры находится в Docs/.

## W2 Лаунчер и обновление
E:\FALLOUT Ult pjt\dist CArchiveReader. Из 114 ресурсов отличаются или отсутствуют 7 — ['ui/index.html', 'ui/js/app.js', 'ui/js/i18n.js', 'ui/js/mods_data.js', 'ui/assets/posters/combat_ballistics.png', 'ui/assets/posters/party_equip.png', 'checksums.json']
E:\Games\Fallout2_Ultimate CArchiveReader. Из 114 ресурсов отличаются или отсутствуют 1 — ['checksums.json']
test_update_signatures (стенд) exit 1 directed output: release_allowlist.json



----------------------------------------------------------------------

Ran 21 tests in 0.743s



FAILED (errors=1)


test_updater_resume (стенд) exit 0 _strong_range (__main__.Tests.test_strong_range) ... ok



----------------------------------------------------------------------

Ran 8 tests in 0.047s



OK


test_release_stage (стенд) exit 1 edirected output: release_allowlist.json



----------------------------------------------------------------------

Ran 8 tests in 0.407s



FAILED (errors=5)


test_update_signatures (стенд с полным путём) exit 1 private signing key outside the project



----------------------------------------------------------------------

Ran 21 tests in 0.263s



FAILED (errors=1)


test_release_stage (стенд с полным путём) exit 0 ilter (__main__.ReleaseTests.test_strict_filter) ... ok



----------------------------------------------------------------------

Ran 8 tests in 0.761s



OK


- Откат E:\FALLOUT Ult pjt\tools\test_update_signatures.py из Backups\UWE_final_audit_194\ad1b55c8d2db3a1fe141d4f929906d2193169270428e635c307cd0e49a64f2f8
test_update_signatures после resolve временного корня при штатном TEMP --------------------------------------------------------------------

Ran 21 tests in 0.404s



OK


- Откат E:\FALLOUT Ult pjt\tools\test_release_stage.py из Backups\UWE_final_audit_194\5be9ddde92bbc3fd98d059ba76ac97bcb06acb42ee41891880ae3ee609a2e5e5
test_release_stage после resolve временного корня при штатном TEMP ---------------------------------------------------------------------

Ran 8 tests in 0.893s



OK


W2.1 Пять JS прошли node --check. Каталог RU/EN и PNG (декодирование), UI и смысл переводов ещё требуют очной проверки.
- master_patch active OK
- rpu active OK
- upu active OK
- community_fixes active OK
- talking_heads active OK
- sfall active OK
- weapons active OK
- rpu_explosions_stranger active OK
- armor active OK
- marcus active OK
- cassidy active OK
- angela planned OK
- miria active OK
- damage active OK
- doors active OK
- inventory active OK
- pip_timers active OK
- mapblur active OK
- audio_unlocked active OK
- music active OK
- crafting active OK
- hunting active OK
- highwayman active OK
- encounters active OK
- graphics active OK
- dustlight experiment OK
- worldmap active OK
- glasses_mod active OK
- last_stand_ai testing OK
- uncensored active OK
- foxx_pack active OK
- wasteland_voices testing OK
- dynamic_theft testing OK
- npc_variety testing OK
- smooth_arrow testing OK
- tactical_encounters testing OK
- survival_medicine_revive testing OK
- combat_ballistics testing OK
- party_equip testing OK
- qol_interface testing OK
- tactical_highlight testing OK
- rpg_balance_2026 testing OK
- honest_loot_barter testing OK
- party_orders active OK
- keys_help active OK
- tactical_lootable_armor planned OK
- tactical_combat_ai planned OK
- llb_skills_quests planned OK
- perks_special_revival planned OK
- companion_roles_expansion planned OK
- town_law_nonlethal planned OK
- tactical_hud_qol planned OK
- world_replayability_v11 planned OK
- dlc_locations_craft planned OK
- track_b_vaultvox planned OK
- API confirm_ui_ready L74 JS вызов найден
- API save_panel L124 JS вызов найден
- API set_window L136 JS прямая связь не найдена
- API launch_profile L630 JS вызов найден
- API read_config L806 JS вызов найден
- API save_config L1250 JS вызов найден
- API get_saves_info L1692 JS вызов найден
- API backup_saves L1781 JS вызов найден
- API list_backups L1819 JS вызов найден
- API restore_save_backup L1840 JS вызов найден
- API get_mod_passport L1895 JS вызов найден
- API generate_diagnostic_report L2005 JS вызов найден
- API verify_integrity L2102 JS вызов найден
- API check_smart_health L2150 JS вызов найден
- API isolate_legacy_conflicts L2394 JS вызов найден
- API open_saves_folder L2445 JS вызов найден
- API get_changelog_text L2457 JS вызов найден
- API open_changelog_file L2473 JS вызов найден
- API open_external_url L2489 JS вызов найден
- API get_app_version L2493 JS вызов найден
- API check_for_updates L2497 JS вызов найден
- API start_game_update L2501 JS вызов найден
- API pause_game_update L2507 JS вызов найден
- API get_update_status L2511 JS вызов найден
- Откат E:\FALLOUT Ult pjt\standalone_mods\combat_ballistics\scripts\gl_combat_ballistics.int из Backups\UWE_final_audit_194\cd3439dab365aafc70ff73fbc93b743fbde96c343c0110aef0469caaf441485a
- Откат E:\FALLOUT Ult pjt\mods\combat_ballistics.dat из Backups\UWE_final_audit_194\7bdeb81115cd50e4789e4145f82b25c30568b1bc51ff506729148785eb15425a
- Откат E:\FALLOUT Ult pjt\standalone_mods\combat_ballistics\dist\combat_ballistics.dat из Backups\UWE_final_audit_194\7bdeb81115cd50e4789e4145f82b25c30568b1bc51ff506729148785eb15425a
- Откат E:\FALLOUT Ult pjt\mods\combat_ballistics.ini из Backups\UWE_final_audit_194\21d72cc8a44b466e64b36585320163c56700284dc1d7bbb367552251534cf190
- Откат E:\FALLOUT Ult pjt\standalone_mods\combat_ballistics\combat_ballistics.ini из Backups\UWE_final_audit_194\21d72cc8a44b466e64b36585320163c56700284dc1d7bbb367552251534cf190
- Откат E:\FALLOUT Ult pjt\installer\release_defaults\Fallout2_Gameplay\mods\combat_ballistics.ini из Backups\UWE_final_audit_194\0c0f7ad59051e31e0d44e348551f18e167ab2f113faacd0979a0eede3a27d9c8
- Откат E:\FALLOUT Ult pjt\installer\release_defaults\Fallout2_Gameplay\mods\companion_revive.ini из Backups\UWE_final_audit_194\56cd63953714d1d712ad584dc18a7f9ab4bd4cbc4d207702e876b2f41e269249
- Откат E:\FALLOUT Ult pjt\installer\release_defaults\Fallout2_Gameplay\mods\survival_rest.ini из Backups\UWE_final_audit_194\308f83763ee6c70a52328b939e9c5ffb9886b1ada9c3d3e808160d2b9cd63f51
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\checksums.json из Backups\UWE_final_audit_194\eff2eb1a1d0a5415828402784d5be2c3fd25455894b8ef19aaf07a72bceed0ab
- Откат E:\Games\Fallout2_Ultimate\checksums.json из Backups\UWE_final_audit_194\eff2eb1a1d0a5415828402784d5be2c3fd25455894b8ef19aaf07a72bceed0ab
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\ui\js\mods_data.js из Backups\UWE_final_audit_194\33e6e3d887df9e7cf25ac80ab91a46b2b922b0d8415b6f2cf74c80f6fd786c0e
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\main.py из Backups\UWE_final_audit_194\7eadca985020331e79a358a27a87083556b98178c486bcc73bd49f3c9646095c
W2.2 FIX-193. Мастер до правки равен pre_FIX193. В DAT отличается только gl_combat_ballistics.int. Сборка из SSL compile.exe -p -q -s -Iheaders -O2 дала SHA-256 70d76a762706a0fdc339c9c6ba15dc240f687e5709ba559ff042318f40c4e509 как в игре. Восстановлены мастер, standalone и две суммы. W2.3 В шаблонах отсутствовали BleedoutV3 (по умолчанию выключено), TravelRecovery и CqbPenalty. Сверены и обновлены по авторским INI. Карточка лечения RU/EN обещала 0 в пути и старые сроки. Исправлено.
W2.4 Подставной backend с отключёнными DRS и процессами. Gameplay, HD и оба вместе, 960x540 сохранено и перечитано, partyEquip=False в конфигурации. Чужой архив отклонён. До исправления после успешного восстановления оставался AFTER.SAV, теперь 4/4 восстановлений вернули исходный SAVE.DAT без примеси. Ошибка переименования на втором слоте вернула оба новых файла, неполный, пустой и выходящий за корень архивы отклонены. Живые SAVEGAME не трогались. На тестовых файлах Ruff 12 замечаний и ty 14 диагностик, статический долг не закрыт.
## W3 Движок и ресурсы
- Откат E:\FALLOUT Ult pjt\dist\Fallout2_NextGen_Launcher.exe из Backups\UWE_final_audit_194\46c38d247d84bd8c7c2e3bc65dbd22a2623cba5ee73009e744f1fec6bd4b88c5
- Откат E:\FALLOUT Ult pjt\Fallout2_NextGen_Launcher.exe из Backups\UWE_final_audit_194\31e9ad6b0cb6bb36caf2112da20aea351b65aa1af547571a4f7086ace2e4d02f
### engine_full_audit Fallout2_Gameplay,Fallout2_HD exit 0
 AUDITING PROFILE: Fallout2_Gameplay
 Path: E:\Games\Fallout2_Ultimate\Fallout2_Gameplay
[*] Parsing VFS layers and priority order from mods/mods_order.txt...
    - Mode: Ultimate / Expanded (EcCo)
    - Validated 63756 VFS records / 51380 winners / 48 sources (43 ordered mods).
    - Scope: sFall incl. base, loose assets and all archive payloads. SAVEGAME, *.sav, automap.db, worldmap.dat excluded.
    - No live testing of CE/Dustlight, speech audio, scripted paths, game or saves.
    - Detected 11151 layered overrides.
[*] Running Level 0: Infrastructure & Configs...
[*] Running Level 1: VFS Loading Order & Watchdog Sanitization...
[*] Running Level 2: Script Registries...
[*] Running Level 3: Dialogues, CP1251 & Lip-Sync Tags...
[*] Running Level 4: Talking Heads LST & Art Assets...
[*] Running Level 5: Scancode Matrix & Hotkey Isolation...
[*] Running Level 6: Deep Armor Bounds, Scripts Hygiene & Craft Integrity...
[*] Running Level 7: Linguistic Integrity & EcCo Mechanics...
[*] Running Level 8: Regression Lock (Approved Invariants)...
--- AUDIT RESULTS FOR: Fallout2_Gameplay ---
 [STATIC] Passing assertions: 44
 [WARN] Findings requiring review: 7
   ⚠ [L3_REPEAT_IDS] Identical duplicates: [('text\\english\\dialog_female\\vcrandal.msg', 113), ('text\\english\\dialog_female\\vcskeeve.msg', 108)]; legacy ID 000 repeats with no direct script references, dynamic use unproven: {'text\\english\\dialog\\ncheli.msg': 27, 'text\\english\\dialog\\ncpitbox.msg': 103, 'text\\english\\dialog_female\\ncheli.msg': 27, 'text\\russian\\dialog_female\\ncheli.msg': 27}
   ⚠ [L3_VARIANT_DELTA] enM/enF: 359 paired files, only left/right=682/0; ID-set deltas: 10 files; differing common tag fields: 2 across 2 files [('newr1.msg', 1, 465), ('vcrandal.msg', 1, 146)]
   ⚠ [L3_VARIANT_DELTA] ruM/ruF: 373 paired files, only left/right=666/1; ID-set deltas: 9 files; differing common tag fields: 2 across 2 files [('newr1.msg', 1, 465), ('vcrandal.msg', 1, 146)]
   ⚠ [L3_VARIANT_DELTA] ruM/enM: 1039 paired files, only left/right=0/2; ID-set deltas: 31 files; differing common tag fields: 451 across 19 files [('ccdoctor.msg', 23, 103), ('cck9.msg', 21, 166), ('dctyler.msg', 51, 250), ('fcdragon.msg', 34, 103), ('fcfmatt.msg', 26, 109)]
   ⚠ [L3_VARIANT_DELTA] ruF/enF: 359 paired files, only left/right=15/0; ID-set deltas: 25 files; differing common tag fields: 275 across 13 files [('cck9.msg', 21, 166), ('dctyler.msg', 51, 250), ('fcoz9.msg', 36, 106), ('hcsteve.msg', 3, 7700), ('hctyphon.msg', 28, 103)]
   ⚠ [L4_UNRESOLVED_HEADS] No matching art, use unresolved: [(149, 'casun'), (195, 'ceri'), (196, 'rhea'), (198, 'hangm'), (209, 'cindy'), (210, 'rodny'), (211, 'guzz'), (212, 'slvf1'), (213, 'slvf2'), (214, 'slvf3'), (215, 'slvm1'), (216, 'slvm2'), (217, 'slvm3')]
   ⚠ [L4_PHONEMES] No corresponding phoneme frames for: [(47, 'franc', 'bp'), (63, 'cat', 'gp')]
 [STATIC] Fallout2_Gameplay: 44 checks passed; 7 warnings. Live play not tested.
 AUDITING PROFILE: Fallout2_HD
 Path: E:\Games\Fallout2_Ultimate\Fallout2_HD
[*] Parsing VFS layers and priority order from mods/mods_order.txt...
    - Mode: Canon / Clean (RPU without EcCo)
    - Validated 62820 VFS records / 51056 winners / 35 sources (30 ordered mods).
    - Scope: sFall incl. base, loose assets and all archive payloads. SAVEGAME, *.sav, automap.db, worldmap.dat excluded.
    - No live testing of CE/Dustlight, speech audio, scripted paths, game or saves.
    - CE-only ce.dat: 20 records separately verified. Not merged into sFall winners.
    - Detected 10879 layered overrides.
[*] Running Level 0: Infrastructure & Configs...
[*] Running Level 1: VFS Loading Order & Watchdog Sanitization...
[*] Running Level 2: Script Registries...
[*] Running Level 3: Dialogues, CP1251 & Lip-Sync Tags...
[*] Running Level 4: Talking Heads LST & Art Assets...
[*] Running Level 5: Scancode Matrix & Hotkey Isolation...
[*] Running Level 6: Deep Armor Bounds, Scripts Hygiene & Craft Integrity...
[*] Running Level 7: Linguistic Integrity & EcCo Mechanics...
[*] Running Level 8: Regression Lock (Approved Invariants)...
--- AUDIT RESULTS FOR: Fallout2_HD ---
 [STATIC] Passing assertions: 44
 [WARN] Findings requiring review: 7
   ⚠ [L3_REPEAT_IDS] Identical duplicates: [('text\\english\\dialog_female\\vcrandal.msg', 113), ('text\\english\\dialog_female\\vcskeeve.msg', 108)]; legacy ID 000 repeats with no direct script references, dynamic use unproven: {'text\\english\\dialog\\ncheli.msg': 27, 'text\\english\\dialog\\ncpitbox.msg': 103, 'text\\english\\dialog_female\\ncheli.msg': 27, 'text\\russian\\dialog_female\\ncheli.msg': 27}
   ⚠ [L3_VARIANT_DELTA] enM/enF: 359 paired files, only left/right=679/0; ID-set deltas: 11 files; differing common tag fields: 195 across 6 files [('dcmom.msg', 55, 200), ('fclaocho.msg', 52, 103), ('gcbrain.msg', 61, 140), ('newr1.msg', 1, 465), ('schenry.msg', 25, 103)]
   ⚠ [L3_VARIANT_DELTA] ruM/ruF: 373 paired files, only left/right=663/1; ID-set deltas: 9 files; differing common tag fields: 2 across 2 files [('newr1.msg', 1, 465), ('vcrandal.msg', 1, 146)]
   ⚠ [L3_VARIANT_DELTA] ruM/enM: 1036 paired files, only left/right=0/2; ID-set deltas: 40 files; differing common tag fields: 746 across 26 files [('acmynoc.msg', 51, 152), ('ccdoctor.msg', 23, 103), ('cck9.msg', 21, 166), ('dcmom.msg', 55, 200), ('dctyler.msg', 51, 250)]
   ⚠ [L3_VARIANT_DELTA] ruF/enF: 359 paired files, only left/right=15/0; ID-set deltas: 30 files; differing common tag fields: 331 across 15 files [('acmynoc.msg', 51, 152), ('cck9.msg', 21, 166), ('dctyler.msg', 51, 250), ('fcoz9.msg', 36, 106), ('hcsteve.msg', 3, 7700)]
   ⚠ [L4_UNRESOLVED_HEADS] No matching art, use unresolved: [(149, 'casun'), (195, 'ceri'), (196, 'rhea'), (198, 'hangm'), (209, 'cindy'), (210, 'rodny'), (211, 'guzz'), (212, 'slvf1'), (213, 'slvf2'), (214, 'slvf3'), (215, 'slvm1'), (216, 'slvm2'), (217, 'slvm3')]
   ⚠ [L4_PHONEMES] No corresponding phoneme frames for: [(47, 'franc', 'bp'), (63, 'cat', 'gp')]
 [STATIC] Fallout2_HD: 44 checks passed; 7 warnings. Live play not tested.
 FINAL STATIC VERDICT: no blocking assertions failed; profiles=2, warnings=14. Not a release or gameplay certification.
### test_npc_variety_pools Fallout2_Gameplay exit 1
Traceback (most recent call last):
  File "E:\FALLOUT Ult pjt\tools\test_npc_variety_pools.py", line 126, in <module>
    main()
    ~~~~^^
  File "E:\FALLOUT Ult pjt\tools\test_npc_variety_pools.py", line 57, in main
    assert script == Path(SSL_PATH).with_suffix('.int').read_bytes()
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
- Откат E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe из Backups\UWE_final_audit_194\31e9ad6b0cb6bb36caf2112da20aea351b65aa1af547571a4f7086ace2e4d02f
Лаунчер пересобран из spec, dist, мастер и живая копия 3f85e68aa5da30f8f55bd03acc4aa10eb7dff8764fb7d79cf8c66a008c043f7d. Проверено вложений 138 и наличие нового обработчика слотов. EXE не запускался.
### Fallout2_Gameplay VFS. 51380 ресурсов, 11151 путей с перекрытиями. Порядок и число записей по источникам, статически.
- master.dat 16651/23138 итоговых
- mods\f2_res.dat 22/25 итоговых
- critter.dat 4587/7120 итоговых
- sfall.dat 11/16 итоговых
- rpu.dat 11734/13365 итоговых
- rpu_alternative_explosions.dat 11/11 итоговых
- rpu_enhanced_worldmap.dat 23/23 итоговых
- rpu_extended_flamer.dat 13/16 итоговых
- rpu_improved_mysterious_stranger.dat 10/10 итоговых
- rpu_rifle_animations.dat 392/436 итоговых
- rpu_wakizashi_animations.dat 392/407 итоговых
- fo2_interface_upscaled.dat 72/88 итоговых
- fo2_pip_timers.dat 9/9 итоговых
- DB_MapBlurFX.dat 2/2 итоговых
- cassidy_head.dat 0/17 итоговых
- cassidy_voice_joey_bracken_hq.dat 183/183 итоговых
- talking_heads.dat 2257/2392 итоговых
- armored_talking_heads_speech.dat 5486/5486 итоговых
- npc_armor.dat 2795/2797 итоговых
- DB_Enchanced_Miria.dat 512/522 итоговых
- party_orders.dat 10/10 итоговых
- fo2tweaks.dat 59/60 итоговых
- InventoryFilter.dat 35/36 итоговых
- rpu_y_ecco.dat 601/706 итоговых
- rpu_russian.dat 1413/1546 итоговых
- upu_russian_sound.dat 2134/2134 итоговых
- talking_heads_that_rpu_map_update_patch.dat 105/172 итоговых
- foxx_rebuild_tribute.dat 522/1286 итоговых
- rpu_russian_uncensored.dat 676/1062 итоговых
- ecco_top_compat.dat 38/43 итоговых
- KeysHelp.dat 4/5 итоговых
- wasteland_voices.dat 6/6 итоговых
- dynamic_theft.dat 3/3 итоговых
- npc_variety.dat 125/126 итоговых
- smooth_arrow.dat 1/1 итоговых
- tactical_encounters.dat 3/3 итоговых
- english_female_dialog_fix.dat 352/359 итоговых
- english_intro_captions_fix.dat 2/2 итоговых
- qa_ecCo_apcost_fix.dat 1/1 итоговых
- qa_balance_phase3.dat 4/6 итоговых
- tray_head_fix.dat 0/1 итоговых
- qa_phase4_input.dat 2/2 итоговых
- qa_phase4_fidgets.dat 1/2 итоговых
- qa_medicine_nagor_revive.dat 20/20 итоговых
- turn07_gameplay_fixes.dat 46/46 итоговых
- party_equip.dat 3/3 итоговых
- combat_ballistics.dat 17/17 итоговых
- loose:data 35/35 итоговых
- data/ai.txt master.dat → rpu.dat → DB_Enchanced_Miria.dat → rpu_y_ecco.dat → ecco_top_compat.dat
- data/party.txt master.dat → rpu.dat → DB_Enchanced_Miria.dat
- scripts/aibkdor.int master.dat → rpu.dat → rpu_russian_uncensored.dat
- scripts/gl_companion_revive.int qa_medicine_nagor_revive.dat
- scripts/gl_uwe_travel_recovery.int qa_medicine_nagor_revive.dat
- scripts/gl_survival_rest.int qa_medicine_nagor_revive.dat
- scripts/gl_combat_ballistics.int combat_ballistics.dat
- scripts/gl_party_equip.int party_equip.dat
- scripts/gl_laststand.int rpu_russian_uncensored.dat
- scripts/gl_highlighting.int rpu_russian_uncensored.dat → qa_phase4_input.dat
- scripts/gl_g_auto_reload.int fo2tweaks.dat
- scripts/gl_glasses.int foxx_rebuild_tribute.dat → rpu_russian_uncensored.dat
- scripts/gl_pbs_ai.int rpu_y_ecco.dat → qa_balance_phase3.dat → combat_ballistics.dat
- scripts/gl_pbs_critical_table.int rpu_y_ecco.dat → combat_ballistics.dat
- scripts/gl_dynamic_theft.int dynamic_theft.dat
- scripts/gl_npc_variety.int npc_variety.dat → turn07_gameplay_fixes.dat
- scripts/gl_tactical_encounters.int tactical_encounters.dat
- scripts/gl_qol_interface.int rpu_russian_uncensored.dat → qa_phase4_input.dat
- scripts/acnagor.int master.dat → rpu.dat → qa_medicine_nagor_revive.dat
- scripts/acdog.int master.dat → rpu.dat → qa_medicine_nagor_revive.dat
- scripts/argarden.int master.dat → rpu.dat → qa_medicine_nagor_revive.dat
- gl_companion_revive.ssl compile -O2 vs VFS True
- gl_g_auto_reload.ssl compile -O2 vs VFS True
- gl_highlighting.ssl compile -O2 vs VFS True
- gl_laststand.ssl compile -O2 vs VFS False
- gl_molotov.ssl compile -O2 vs VFS True
- gl_qol_interface.ssl compile -O2 vs VFS False
- gl_survival_rest.ssl compile -O2 vs VFS True
- gl_uwe_travel_recovery.ssl compile -O2 vs VFS True
- gl_dynamic_theft.ssl compile -O2 vs VFS True
- gl_npc_variety.ssl compile -O2 vs VFS False
- gl_party_equip.ssl compile -O2 vs VFS True
- gl_smooth_arrow.ssl compile -O2 vs VFS True
- gl_tactical_encounters.ssl compile -O2 vs VFS False
### Fallout2_HD VFS. 51056 ресурсов, 10879 путей с перекрытиями. Порядок и число записей по источникам, статически.
- master.dat 16867/23138 итоговых
- mods\f2_res.dat 22/25 итоговых
- critter.dat 4587/7120 итоговых
- sfall.dat 11/16 итоговых
- rpu.dat 11962/13365 итоговых
- rpu_alternative_explosions.dat 11/11 итоговых
- rpu_enhanced_worldmap.dat 23/23 итоговых
- rpu_extended_flamer.dat 13/16 итоговых
- rpu_improved_mysterious_stranger.dat 10/10 итоговых
- rpu_rifle_animations.dat 398/436 итоговых
- rpu_wakizashi_animations.dat 393/407 итоговых
- fo2_interface_upscaled.dat 72/88 итоговых
- fo2_pip_timers.dat 9/9 итоговых
- DB_MapBlurFX.dat 2/2 итоговых
- cassidy_head.dat 0/17 итоговых
- cassidy_voice_joey_bracken_hq.dat 183/183 итоговых
- talking_heads.dat 2268/2392 итоговых
- armored_talking_heads_speech.dat 5486/5486 итоговых
- npc_armor.dat 2795/2797 итоговых
- DB_Enchanced_Miria.dat 513/522 итоговых
- party_orders.dat 10/10 итоговых
- fo2tweaks.dat 59/60 итоговых
- InventoryFilter.dat 35/36 итоговых
- rpu_russian.dat 1415/1546 итоговых
- upu_russian_sound.dat 2134/2134 итоговых
- talking_heads_that_rpu_map_update_patch.dat 123/172 итоговых
- foxx_rebuild_tribute.dat 522/1286 итоговых
- rpu_russian_uncensored.dat 698/1068 итоговых
- KeysHelp.dat 4/5 итоговых
- english_female_dialog_fix.dat 351/359 итоговых
- english_intro_captions_fix.dat 2/2 итоговых
- qa_phase4_fidgets.dat 1/2 итоговых
- arroyo_nagor_fix.dat 1/1 итоговых
- turn07_hd_common_fixes.dat 43/43 итоговых
- loose:data 33/33 итоговых
- data/ai.txt master.dat → rpu.dat → DB_Enchanced_Miria.dat
- data/party.txt master.dat → rpu.dat → DB_Enchanced_Miria.dat
- scripts/aibkdor.int master.dat → rpu.dat → rpu_russian_uncensored.dat
- scripts/gl_companion_revive.int отсутствует
- scripts/gl_uwe_travel_recovery.int отсутствует
- scripts/gl_survival_rest.int отсутствует
- scripts/gl_combat_ballistics.int отсутствует
- scripts/gl_party_equip.int отсутствует
- scripts/gl_laststand.int отсутствует
- scripts/gl_highlighting.int rpu_russian_uncensored.dat
- scripts/gl_g_auto_reload.int fo2tweaks.dat
- scripts/gl_glasses.int foxx_rebuild_tribute.dat → rpu_russian_uncensored.dat
- scripts/gl_pbs_ai.int отсутствует
- scripts/gl_pbs_critical_table.int отсутствует
- scripts/gl_dynamic_theft.int отсутствует
- scripts/gl_npc_variety.int отсутствует
- scripts/gl_tactical_encounters.int отсутствует
- scripts/gl_qol_interface.int rpu_russian_uncensored.dat
- scripts/acnagor.int master.dat → rpu.dat → rpu_russian_uncensored.dat
- scripts/acdog.int master.dat → rpu.dat → rpu_russian_uncensored.dat
- scripts/argarden.int master.dat → rpu.dat → rpu_russian_uncensored.dat
- Откат E:\FALLOUT Ult pjt\tools\test_npc_variety_pools.py из Backups\UWE_final_audit_194\f0a7ee50b829f5d6b4cacde939787b7d5f31493228109b1b18ea44746bb79bab
### test_npc_variety_pools Fallout2_Gameplay exit 1
Traceback (most recent call last):
  File "E:\FALLOUT Ult pjt\tools\test_npc_variety_pools.py", line 132, in <module>
    main()
    ~~~~^^
  File "E:\FALLOUT Ult pjt\tools\test_npc_variety_pools.py", line 77, in main
    assert len(pool)==12
           ^^^^^^^^^^^^^
AssertionError
### test_npc_variety_pools Fallout2_Gameplay exit 0
[MAP] whitelist/FID candidates kladwtwn 12
[MAP] whitelist/FID candidates modmain 5
[MAP] whitelist/FID candidates vctyctyd 12
[MAP] whitelist/FID candidates gecksetl 21
[MAP] whitelist/FID candidates denbus1 50
[PASS] Verified 29 pool FIDs in critters.lst and VFS FRMs (0 errors).
gl_tactical_encounters активный INT совпадает с INT возле SSL — False, пересборка без O2 — False.
gl_laststand активный INT совпадает с INT возле SSL — True, пересборка без O2 — False.
gl_qol_interface активный INT совпадает с INT возле SSL — True, пересборка без O2 — False.
- Откат E:\FALLOUT Ult pjt\standalone_mods\tactical_encounters\scripts\gl_tactical_encounters.ssl из Backups\UWE_final_audit_194\055aaa80000438b998300142d65a2749f41e49e23a3716a209b5180e0f7bf8de
- Откат E:\FALLOUT Ult pjt\standalone_mods\tactical_encounters\scripts\gl_tactical_encounters.int из Backups\UWE_final_audit_194\af0ceebd218e31ef0deb616baaa949e9a02a7f65a4d4611207c9eb4aec5ceda7
W3 E:\Projects\QA_Archive_20261216\Fallout2_QA_Three_20261215\phase3_world\scripts\gl_tactical_encounters.ssl восстановлен как источник gl_tactical_encounters.ssl после побайтного совпадения сборки с действующим INT. Сам Gameplay без изменений.
- Откат E:\FALLOUT Ult pjt\tools\gl_laststand.ssl из Backups\UWE_final_audit_194\da485035301ebbbd547fa7e63494ba18e4ceaae072fcc6c4740663dbb69c7e37
W3 E:\Projects\QA_Archive_20261216\Fallout2_QA_Three_20261215\phase3_combat\candidate\gl_laststand.ssl восстановлен как источник gl_laststand.ssl после побайтного совпадения сборки с действующим INT. Сам Gameplay без изменений.
- Откат E:\FALLOUT Ult pjt\standalone_mods\tactical_encounters\dist\tactical_encounters.dat из Backups\UWE_final_audit_194\143000e04bda70f1ab99a2e91d1690fc2f85f1332d249e041331b2debd8e09af
W3 NPC. Изначально тест сверял с перекрытым standalone-модом. Turn07/Mods/src компилируется в активный INT, сверка с overlay/scripts и точным пулом 5+4. Пройдено 5 карт и 29 FID. Старое ожидание 12 моделей сохранено для отдельного мода. По gl_qol_interface активен qa_phase4_input.dat. Текущий SSL не воспроизводит INT, нет space_owned, замена без доказательства запрещена.

## W4 Игровые механики. Структурный контроль, без выполнения INT
Fallout2_Gameplay {'map': 176, 'INT': 1800, 'MSG': 2813, 'female': 733}. Разбор таблицы процедур INT, ошибки 2 [('scripts\\mijerky.int', 'zero bodies'), ('scripts\\mijoshlf.int', 'zero bodies')]. Число карт и MSG — инвентарь.
- scripts\acdog.int 6 тел, примеры .............., start, critter_p_proc, destroy_p_proc, map_enter_p_proc, come_home
- scripts\acnagor.int 41 тел, примеры Node015, Node016, Node017, Node018, end_escort, show_home, finish_smoke
- scripts\argarden.int 7 тел, примеры .............., start, map_enter_p_proc, map_update_p_proc, Make_Geckos, Make_Plants, Kill_Brat
- scripts\gl_laststand.int 19 тел, примеры get_last_stand_phrase, get_surrender_phrase, get_closest_player_target, has_usable_ranged_weapon, is_civilian_or_coward, is_fanatic_or_boss, is_random_encounter_map
- scripts\gl_dynamic_theft.int 69 тел, примеры arrest_node_bribe, arrest_node_intimidate, arrest_node_surrender, arrest_node_combat, arrest_node_exit, arrest_node_done, apply_arrest_consequence
- scripts\gl_tactical_encounters.int 13 тел, примеры qa_slot_open, qa_stage_party, qa_place_party, relocate_party_to_edge, encounter_hook, map_enter_p_proc, start
- scripts\gl_companion_revive.int 57 тел, примеры before_actual_rescue, revive_companion, f191_confirm, f191_commit, earlier_ownership, rescue_allowed, accept_rest_end
- scripts\gl_uwe_travel_recovery.int 4 тел, примеры .............., travel_reset, travel_mode, start
- scripts\gl_party_equip.int 40 тел, примеры slot_party_5, slot_item_0, slot_item_1, slot_item_2, slot_item_3, slot_item_4, slot_item_5
- scripts\gl_combat_ballistics.int 76 тел, примеры c189_attack, f191_single, cb_attack_phase, lof3_get, lof3_clear_hover, lof3_ballistic, f191_find
- english acnagor муж/жен ID 53/58. Различия непустых LipTag общих ID 0
- english acdog муж/жен ID 0/0. Различия непустых LipTag общих ID 0
- russian acnagor муж/жен ID 53/58. Различия непустых LipTag общих ID 0
- russian acdog муж/жен ID 0/0. Различия непустых LipTag общих ID 0
Fallout2_HD {'map': 176, 'INT': 1749, 'MSG': 2807, 'female': 733}. Разбор таблицы процедур INT, ошибки 2 [('scripts\\mijerky.int', 'zero bodies'), ('scripts\\mijoshlf.int', 'zero bodies')]. Число карт и MSG — инвентарь.
- scripts\acdog.int 6 тел, примеры .............., start, critter_p_proc, destroy_p_proc, map_enter_p_proc, come_home
- scripts\acnagor.int 41 тел, примеры Node015, Node016, Node017, Node018, end_escort, show_home, finish_smoke
- scripts\argarden.int 7 тел, примеры .............., start, map_enter_p_proc, map_update_p_proc, Make_Geckos, Make_Plants, Kill_Brat
- english acnagor муж/жен ID 53/58. Различия непустых LipTag общих ID 0
- english acdog муж/жен ID 0/0. Различия непустых LipTag общих ID 0
- russian acnagor муж/жен ID 53/58. Различия непустых LipTag общих ID 0
- russian acdog муж/жен ID 0/0. Различия непустых LipTag общих ID 0
Не считать перекрытия сами по себе дефектом. heads.lst из tray_head_fix.dat перекрыт qa_phase4_fidgets и Turn07. Предупреждения обеих VFS по повторам MSG, различиям ID вариантов, ссылкам на головы и фонемам franc/bp и cat/gp требуют проверки использования. Статус открытый.
## W5 Баланс
### deep_balance_audit Fallout2_Gameplay,Fallout2_HD exit 0
  PROFILE: Gameplay (Path: E:\Games\Fallout2_Ultimate\Fallout2_Gameplay)
[*] Total VFS indexed files: 51380 | Mode: EcCo (Gameplay)
  [INT] mcvegeir via ecco_top_compat.dat valid bodies=48 SHA256=8ee4fd4399c18022de967cdd705ff36597f627750bbf2b5a00436bc1c2a54156
  [INT] mcbaltha via ecco_top_compat.dat valid bodies=65 SHA256=a60b56fc179a9b61c019362aeead2e64ef158a47c11f000afa78204aa0aa4c2b
  [INT] dcsmitty via ecco_top_compat.dat valid bodies=59 SHA256=5e2068a51857726db14a659174a746728755b8d80b031620d04024b799c7f881
[*] Indexed 653 item prototypes from items.lst
--- 1. WEAPON BALLISTICS (ECCO OVERHAUL) ---
  [PASS] 10mm Pistol        (PID 008): Dmg=5-10 (exp 5-10), Rng=18 (exp 18), AP=4 (exp 4) | Source: rpu_y_ecco.dat
  [PASS] Hunting Rifle      (PID 010): Dmg=12-20 (exp 12-20), Rng=40 (exp 40), AP=5 (exp 5) | Source: ecco_top_compat.dat
  [PASS] Assault Rifle      (PID 023): Dmg=10-16 (exp 10-16), Rng=40 (exp 40), AP=5 (exp 5) | Source: rpu_y_ecco.dat
  [PASS] Combat Shotgun     (PID 242): Dmg=14-26 (exp 14-26), Rng=26 (exp 26), AP=5 (exp 5) | Source: combat_ballistics.dat
  [PASS] Laser Rifle        (PID 016): Dmg=16-26 (exp 16-26), Rng=30 (exp 30), AP=4 (exp 4) | Source: rpu_y_ecco.dat
  [PASS] Super Sledge       (PID 115): Dmg=22-54 (exp 22-54), Rng=2 (exp 2), AP=4 (exp 4) | Source: rpu_y_ecco.dat
  [PASS] Pistol/Weapon 299  (PID 299): Dmg=7-15 (exp 7-15), Rng=25 (exp 25), AP=5 (exp 5) | Source: rpu_y_ecco.dat
-> Weapons audit: 7/7 verified matching EcCo Overhaul.
--- 2. ARMOR AC & CAR TRUNK (ECCO OVERHAUL) ---
  [PASS] Leather Armor      (PID 001): AC=15 (exp 15) | Source: rpu_y_ecco.dat
  [PASS] Metal Armor        (PID 002): AC=5 (exp 5) | Source: rpu_y_ecco.dat
  [PASS] Power Armor        (PID 003): AC=10 (exp 10) | Source: rpu_y_ecco.dat
  [PASS] Car Trunk          (PID 455): MaxSize=300 (exp 300) | Source: rpu_y_ecco.dat
--- 3. SYSTEM BALANCE, SFALL INIs & ISOLATION ---
  [INFO] ddraw.ini [Misc] DamageFormula=0
  [INFO] Active sFall options: {'DerivedStats': 'sfall\\Stats.ini', 'SkillsFile': 'sfall\\Skills.ini', 'PerksFile': 'sfall\\Perks.ini', 'BooksFile': 'sfall\\Books.ini', 'DrugsFile': 'sfall\\Drugs.ini'}
  [INFO] fo2tweaks.ini [damage_mod] ammo_pids has 642=True
  [PASS] upu.ini repeatable_brahmin_drive=0
  [INFO] Active gl_pbs_* / XP scripts: 27
--- 4. ACTIVE INI PROJECTION: rework_2026 ---
  [PASS] Gameplay: checked static invariants only
  PROFILE: HD (Path: E:\Games\Fallout2_Ultimate\Fallout2_HD)
[*] Total VFS indexed files: 51056 | Mode: Canon/Clean (Vanilla RPU)
[*] Indexed 596 item prototypes from items.lst
--- 1. WEAPON BALLISTICS (VANILLA RPU CANON) ---
  [PASS] 10mm Pistol        (PID 008): Dmg=5-12 (exp 5-12), Rng=25 (exp 25), AP=5 (exp 5) | Source: master.dat
  [PASS] Hunting Rifle      (PID 010): Dmg=8-20 (exp 8-20), Rng=40 (exp 40), AP=5 (exp 5) | Source: rpu_rifle_animations.dat
  [PASS] Assault Rifle      (PID 023): Dmg=8-16 (exp 8-16), Rng=45 (exp 45), AP=5 (exp 5) | Source: master.dat
  [PASS] Combat Shotgun     (PID 242): Dmg=15-25 (exp 15-25), Rng=22 (exp 22), AP=5 (exp 5) | Source: master.dat
  [PASS] Laser Rifle        (PID 016): Dmg=10-22 (exp 10-22), Rng=35 (exp 35), AP=5 (exp 5) | Source: master.dat
  [PASS] Super Sledge       (PID 115): Dmg=18-36 (exp 18-36), Rng=2 (exp 2), AP=3 (exp 3) | Source: master.dat
  [PASS] Pistol/Weapon 299  (PID 299): Dmg=5-12 (exp 5-12), Rng=20 (exp 20), AP=5 (exp 5) | Source: master.dat
-> Weapons audit: 7/7 verified matching Vanilla RPU Canon.
--- 2. ARMOR AC & CAR TRUNK (VANILLA RPU CANON) ---
  [PASS] Leather Armor      (PID 001): AC=15 (exp 15) | Source: master.dat
  [PASS] Metal Armor        (PID 002): AC=10 (exp 10) | Source: master.dat
  [PASS] Power Armor        (PID 003): AC=25 (exp 25) | Source: master.dat
  [PASS] Car Trunk          (PID 455): MaxSize=250 (exp 250) | Source: master.dat
--- 3. SYSTEM BALANCE, SFALL INIs & ISOLATION ---
  [INFO] ddraw.ini [Misc] DamageFormula=0
  [INFO] Active sFall options: {'DerivedStats': None, 'SkillsFile': None, 'PerksFile': None, 'BooksFile': None, 'DrugsFile': None}
  [PASS] upu.ini repeatable_brahmin_drive=0
  [INFO] No gl_pbs_* / gl_expforkill_mod.int or installed rework config detected in HD
  [PASS] HD: checked static invariants only
FINAL STATIC BALANCE VERDICT: checked invariants passed on 2 profile(s). No gameplay test.
Fallout2_Gameplay типы PRO {0: 23, 3: 129, 4: 33, 2: 34, 5: 299, 1: 124, 6: 11}. Оружейных записей 129. Подозрительные диапазоны, ОД или PID [(205, 1, 1, 15, 0, 205)].
Fallout2_HD типы PRO {0: 22, 3: 114, 4: 25, 2: 30, 5: 271, 1: 124, 6: 10}. Оружейных записей 114. Подозрительные диапазоны, ОД или PID [(205, 1, 1, 15, 0, 205)].
Отличия базы оружия Gameplay от HD по урону, дистанции или цене ОД 84 записей. Это сравнение профилей, не двух пресетов.
Два пустых INT mijerky/mijoshlf в Gameplay из master.dat, 118 байт, адрес тела равен EOF, в активном scripts.lst имена не найдены. Не патчить без доказательства использования. PID 205 Flare с 0 ОД в обоих профилях, специальный предмет, не доказан дефект.
Смена пресета в памяти реальными reference/render/project, 10 файлов и 207 ключей, два круга rework → baseline → rework. Полный возврат исходных байтов, шаблоны мастера и игры совпадают по проекции. Нет HEALING и INI V3 в проекции. BAT на ПК вызывают внешний путь мастера без --apply (по умолчанию просмотр), в поставку не входят. Не добавлять автоматическую запись.
FIX-193. Три непересекающиеся группы PID [23, 7, 32]. Офлайн-сопоставление округления и потолков с десятичным эталоном 2002 случаев. CQB модель при пороге 15 и шансах −5…150, 3 дистанции и 3 типа стрелка, 2808 случаев без повышения исходного шанса. Без моделирования ветвей выбора оружия в VM.
FIX-194 EN 1…10, 390 комбинаций, окно по тяжести не растёт. При EN 10 ходы [32, 21, 12]. Движение по коду даёт 2 HP за 6 ч до 50%, при heal_time_travel=-1. Смена режима сбрасывает накопитель, проверить короткие переходы. Нужен бой и поход.

## W6 Регрессии без UI
Подмена Popen, потоков и DRS, пустые маркеры. 3/3 ветки маршрутизации EXE и cwd, отказ для unknown. 10 циклов чтения и сохранения partyEquip, три INI сохранили хеш. Медиана 123.7 мс для стенда. Не оценка FPS или настоящего интерфейса.
## W7 Состав пакета после исправлений
Текущий утверждённый список без изменений. Расхождений SHA-256 21.
- balance_presets/rework_2026/ecco_config/misc.ini 7919c7df9528 → 141a16a8fbdc
- balance_presets/rework_2026/mods/dynamic_theft.ini ca1f5966f572 → 1c685ec85d50
- balance_presets/rework_2026/sfall/perks.ini 52908b3f8504 → c59770f80580
- CHANGELOG_2026.txt 197958ccb620 → 199e36eab67f
- checksums.json 18f57ad65019 → 56e65e78b277
- Fallout2_Gameplay/CHANGELOG_2026.txt 197958ccb620 → 199e36eab67f
- Fallout2_Gameplay/ecco_config/misc.ini 7919c7df9528 → 141a16a8fbdc
- Fallout2_Gameplay/mods/companion_revive.ini 56cd63953714 → 1c056e8e53b2
- Fallout2_Gameplay/mods/dynamic_theft.dat 5a3ff188a4ec → d9fa7f5a16be
- Fallout2_Gameplay/mods/dynamic_theft.ini ca1f5966f572 → 1c685ec85d50
- Fallout2_Gameplay/mods/ecco_top_compat.dat 4d2b62e85440 → 3d1f37b88171
- Fallout2_Gameplay/mods/mods_order.txt 068837f73cda → 2d0cea6a8163
- Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat 74d2250f4d36 → 2d45959e7026
- Fallout2_Gameplay/mods/survival_rest.ini 308f83763ee6 → 91ab292c7fc3
- Fallout2_Gameplay/sfall/perks.ini 52908b3f8504 → c59770f80580
- Fallout2_NextGen_Launcher.exe 46c38d247d84 → 3f85e68aa5da
- launcher_nextgen/ui/index.html e985df3386ad → 4d47544eafff
- launcher_nextgen/ui/js/app.js 4713098be8c0 → c9105fef65da
- launcher_nextgen/ui/js/i18n.js 6ecdf3decde8 → 36c81b85885b
- launcher_nextgen/ui/js/mods_data.js f7d2bec09d5a → 733a73ce8246
- MASTER_CHANGELOG.md 40830f007b9b → 33df1655157f
P1 отказ фактического check_payload — Missing ordered mod: fallout2_gameplay/mods/party_equip.dat
- Вне списка Fallout2_Gameplay/mods/party_equip.ini SHA-256 3876e6bab9ee510beb434d182c2f9d24e0abcc8194c8092a728a612d286486a4
- Вне списка Fallout2_Gameplay/mods/party_equip.dat SHA-256 daba93fbb0c32a29d46e7e6fb1355649eec10c527987d718a3b4ec94851d5492
- Вне списка Fallout2_Gameplay/mods/combat_ballistics.ini SHA-256 76651fc610814c7ccbf8f1f30f361e73c29cecd20e51e8f69ce68b328365e07d
- Вне списка Fallout2_Gameplay/mods/combat_ballistics.dat SHA-256 b71c17aabf0b676d0f616029b121cb498125e0625387b3f3a1dea6174732ed0a
- Вне списка launcher_nextgen/ui/assets/posters/party_equip.png SHA-256 127eed88eee8b5072bc82db39d89a17204af2869fcde343cb49ec817ec5fc0d4
- Вне списка launcher_nextgen/ui/assets/posters/combat_ballistics.png SHA-256 c1feebb82ea58d64c9340272c934d4997c3eec5ccd9b402b5459bc739fee46ad
Модель с шестью дополнениями в памяти проходит check_payload. Ничего не утверждено и не записано в release_stage.
Живой checksums.json, проверено 135, расхождения [].
- Модель состава gameplay 1564 файлов, запуск и чистая установка не проводились.
- Модель состава hd 1488 файлов, запуск и чистая установка не проводились.
- Модель состава full 2900 файлов, запуск и чистая установка не проводились.
W6 HTTP loopback на кириллическом пути с пробелом. Настоящие HEAD и GET 206, Range bytes=3-, If-Range "v1", 3+5 байт и SHA совпали. Внешний сервер и фактический перезапуск EXE не проверялись.
### audit_gvar_strict  exit 0
Total GVARs in vault13.gam: 791
Audited 1802 scripts with strict opcode layout.
Verified Out-Of-Bounds GVAR accesses: 0
W6 verify_integrity различает изменённый и отсутствующий файл на трёх составах. В update_trust один 32-байтный публичный ключ. Обновление зависит от строго большей game_version, updater.py 291–303 и tools/publish_update.py 205. Повторное 1.1.0 поверх 1.1.0 автоматически предложено не будет.

## Открытые решения и следующий маршрут

1. **P1, упаковка.** Не использовать старые files.iss и manifest.json. По W7 сверить 21 замену и 6 новых путей с владельцем. Не включать пользовательские INI из живой установки. После явного решения о составе пересчитать список на актуальных источниках, выполнить review, подготовку согласованного списка и verify. Предыдущий release_baseline не заменять. Новая версия должна быть выше распространяемой при обновлении существующих 1.1.0.
2. **P1, совместимость обновления.** update_scope исключает персональные mods/*.ini из дельты. Одного обновления DAT недостаточно для старых конфигов без BleedoutV3, TravelRecovery и боевых ключей. На отдельном стенде проверить добавление только отсутствующих ключей из чистых шаблонов без перезаписи явных пользовательских значений. Не обещать совпадение чистой установки и обновления до проверки.
3. **Сборка.** У PyInstaller предупреждения pycparser.lextab и pycparser.yacctab. Наличие Python-ресурсов в EXE не подтверждает старт WebView2. Проверить на чистой машине. gl_qol_interface не перепаковывать из старого SSL. Проверить клавишу пробела, Take All, бартер и выбор количества. Предупреждения движка относятся к повторам MSG, локализациям, головам и фонемам. Не удалять ресурсы на основании одного предупреждения.
4. **Живой маршрут только после разрешения.** Открыть именно итоговый EXE, оба языка, карточки лечения и баллистики, масштаб и диагностику, переключить и вернуть опцию. Проверить звуки, сохранение, возврат, отсутствие двойного старта. В тестовом Gameplay новая игра и Арройо, ветка отказа Нагора с быстрым выходом и возвратом, отсутствие двойников. Проверить Кламат и Модок, затем на тестовом слоте ночной Город Убежища. E, Party Orders, Вик и Сулик, свободный и перекрытый луч, торс и глаза на 1–4 гексах, ход противника и подсветка. Записать оружие, освещение, шанс и остаток ОД. Нокаут, повторный одиночный и побочный урон, #5/#55, один текст и отсутствие продления. Сохранить только тестовый слот и загрузить его. Сравнить 6 ч стоянки и движения ниже половины HP, проверить остановку у лимита. Проверить на пограничном переходе. Не считать маршрут заменой полного прохождения.
5. **HD и Setup.** В отдельной среде после разрешения проверить full/gameplay/hd/custom, отклонение пустого выбора, путь без D, RU/EN, отсутствие второго профиля, обновление, откат, удаление с сохранением тестовых слотов. Для HD проверить оба варианта движка и отсутствие чужих модов. Записать отдельные результаты установки. Текущий статус Setup — не проверен.

# Повторная приёмка 1.1.1 · 2026-12-18
Далее изменения относительно первого аудита. Исходная база 1.1.0, без подписи, публикации или запуска.
- Откат E:\FALLOUT Ult pjt\tools\gl_qol_interface.ssl из Backups\UWE_RC_111\39b41e773e960be632092451f956bd3ec4c913ef3fe6ab23aab06ee78b5ba6b3
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\updater.py из Backups\UWE_RC_111\f3cb7e9db2b43ab61cd8426ac9467e3d815d2b584cf53546bcef8c940795d7f9
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\main.py из Backups\UWE_RC_111\72279929c4939a6276d2472f2c8b41b14de8a855e792d1788aea7dec19592f2f
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\Fallout2_NextGen_Launcher.spec из Backups\UWE_RC_111\829885b6f57d1188338864e79ce165f16f1c7f4f0e8a1f690d46d297c49d4fc2
- Откат E:\FALLOUT Ult pjt\tools\publish_update.py из Backups\UWE_RC_111\3f6a6e7209c3324ad69f01d3fdcdc48674bff6258179622f55541118dbfc6ff2
- Откат E:\FALLOUT Ult pjt\installer\setup_script.iss из Backups\UWE_RC_111\204a5a236afbc27d310faf1a8e7e3f8fdfccd06a0c0deefab481fc316fceb6da
- Откат E:\FALLOUT Ult pjt\installer\info_before_en.txt из Backups\UWE_RC_111\f4128fb4861b06e92a108382b94cc57f30d9e85639c2f575bd956a3122bbb1f9
- Откат E:\FALLOUT Ult pjt\installer\info_before_ru.txt из Backups\UWE_RC_111\001b6e4cc8e78c44b518c414b8eaf10aa331f041c0954653cf865fbd40af1e44
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\ui\js\mods_data.js из Backups\UWE_RC_111\733a73ce824636ac9eaa69d908f6d84e035036237c181f19500179900df2ecc6
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\ui\index.html из Backups\UWE_RC_111\4d47544eafff61f0bf0081041985f221072f9367b4397fd81114d7a7ee902899
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\version.json из Backups\UWE_RC_111\854ba8b367bc818d7c3b447e97fea079c1c83c5c55310dbecc74cd6c5d84eefe
- Откат E:\Games\Fallout2_Ultimate\version.json из Backups\UWE_RC_111\854ba8b367bc818d7c3b447e97fea079c1c83c5c55310dbecc74cd6c5d84eefe
- Откат E:\FALLOUT Ult pjt\CHANGELOG_2026.txt из Backups\UWE_RC_111\199e36eab67f017673e246982ab8606ba6393283abbfd5ff96340566344e9932
- Откат E:\Games\Fallout2_Ultimate\CHANGELOG_2026.txt из Backups\UWE_RC_111\199e36eab67f017673e246982ab8606ba6393283abbfd5ff96340566344e9932
- Откат E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\CHANGELOG_2026.txt из Backups\UWE_RC_111\199e36eab67f017673e246982ab8606ba6393283abbfd5ff96340566344e9932
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\checksums.json из Backups\UWE_RC_111\56e65e78b27705398871f4571506b8e10c4b907e6feeebfb4b5e7ead2148cf9d
- Откат E:\Games\Fallout2_Ultimate\checksums.json из Backups\UWE_RC_111\56e65e78b27705398871f4571506b8e10c4b907e6feeebfb4b5e7ead2148cf9d
- Откат E:\FALLOUT Ult pjt\launcher_nextgen\ui\js\app.js из Backups\UWE_RC_111\c9105fef65da58ae83b04860ad04017aace823789e2bbaef5a1d20ace508672e
- Откат E:\FALLOUT Ult pjt\tools\test_release_stage.py из Backups\UWE_RC_111\8875ea2b1fd78cec6cc03112dca3f9622bf490dd7c5412b2959631e9dd7013e5
### test_release_stage  exit 0
test_enlist_abort_keeps_original_transaction (__main__.ReleaseTests.test_enlist_abort_keeps_original_transaction) ... ok
test_hash_changes_require_explicit_review (__main__.ReleaseTests.test_hash_changes_require_explicit_review) ... ok
test_large_asset_and_scope (__main__.ReleaseTests.test_large_asset_and_scope) ... ok
test_legacy_enlist_and_rollback (__main__.ReleaseTests.test_legacy_enlist_and_rollback) ... ok
test_merge_rc_ini (__main__.ReleaseTests.test_merge_rc_ini) ... ok
test_migrate_rc_and_rollback (__main__.ReleaseTests.test_migrate_rc_and_rollback) ... ok
test_profile_detection_and_mixed_legacy_zip (__main__.ReleaseTests.test_profile_detection_and_mixed_legacy_zip) ... ok
test_rc_atomic_failure (__main__.ReleaseTests.test_rc_atomic_failure) ... ok
test_rollback_all_side_effects (__main__.ReleaseTests.test_rollback_all_side_effects) ... ok
test_staging_reproducibility_and_publisher (__main__.ReleaseTests.test_staging_reproducibility_and_publisher) ... ok
test_strict_filter (__main__.ReleaseTests.test_strict_filter) ... ok
----------------------------------------------------------------------
Ran 11 tests in 1.156s
OK
- Откат E:\Games\Fallout2_Ultimate\launcher_nextgen\ui\index.html из Backups\UWE_RC_111\e985df3386ad9d707d1dc1b472b7e9cbb35a4a20ade1b59cefe4765090519ca7
- Откат E:\Games\Fallout2_Ultimate\launcher_nextgen\ui\js\app.js из Backups\UWE_RC_111\4713098be8c03f9854aaeb3ed637225b68fa9ac3349168040eb51cd6e7d0244e
- Откат E:\Games\Fallout2_Ultimate\launcher_nextgen\ui\js\i18n.js из Backups\UWE_RC_111\6ecdf3decde8057cc921d9c353091de685bab7a57b19b15f9fc4f207bc4c21ee
- Откат E:\Games\Fallout2_Ultimate\launcher_nextgen\ui\js\mods_data.js из Backups\UWE_RC_111\f7d2bec09d5a5cb62cfc2a5abbab11c216b929c74fe43976c68a2238a2f9a211
- Новый ресурс E:\Games\Fallout2_Ultimate\launcher_nextgen\ui\assets\posters\combat_ballistics.png, c1feebb82ea58d64c9340272c934d4997c3eec5ccd9b402b5459bc739fee46ad
- Новый ресурс E:\Games\Fallout2_Ultimate\launcher_nextgen\ui\assets\posters\party_equip.png, 127eed88eee8b5072bc82db39d89a17204af2869fcde343cb49ec817ec5fc0d4
- Откат E:\FALLOUT Ult pjt\dist\Fallout2_NextGen_Launcher.exe из Backups\UWE_RC_111\3f85e68aa5da30f8f55bd03acc4aa10eb7dff8764fb7d79cf8c66a008c043f7d
- Откат E:\FALLOUT Ult pjt\Fallout2_NextGen_Launcher.exe из Backups\UWE_RC_111\3f85e68aa5da30f8f55bd03acc4aa10eb7dff8764fb7d79cf8c66a008c043f7d
- Откат E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe из Backups\UWE_RC_111\3f85e68aa5da30f8f55bd03acc4aa10eb7dff8764fb7d79cf8c66a008c043f7d
Лаунчер пересобран из spec, dist, мастер и живая копия 880039c4b6894db626d35f5dc0d1146552b4fedd0ae1639e827b08b034c45191. Проверено вложений 138 и наличие нового обработчика слотов. EXE не запускался.
### Fallout2_Gameplay · разбор предупреждений
13 пустых индексов, плюс 47 и 63. PRO headFid (диск +32), найдено {}. Явные вызовы start_gdialog по шаблону компилятора с двумя конечными константами {47: ['hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci'], 63: ['epac11', 'epac11']}. Непосредственные 0x080Axxxx для 13 индексов {}. Динамические вычисления не исключены.
- eng/ene (g — dialog, e — dialog_female). Различия наборов ID {'acnagor.msg': 5, 'acvillgr.msg': 2, 'ahelder.msg': 1, 'dcjoey.msg': 3, 'dcmetzge.msg': 3, 'kcslim.msg': 1, 'ncftully.msg': 1, 'ncperson.msg': 1, 'ncwritee.msg': 10, 'rcascgrd.msg': 1}. Общие ID с разными тегами {'newr1.msg': 1, 'vcrandal.msg': 1}.
- rug/rue (g — dialog, e — dialog_female). Различия наборов ID {'acnagor.msg': 5, 'acvillgr.msg': 2, 'ahelder.msg': 1, 'dcjoey.msg': 3, 'dcmetzge.msg': 3, 'kcslim.msg': 1, 'ncperson.msg': 1, 'ncwritee.msg': 10, 'rcascgrd.msg': 1}. Общие ID с разными тегами {'newr1.msg': 1, 'vcrandal.msg': 1}.
- rug/eng (g — dialog, e — dialog_female). Различия наборов ID {'acklint.msg': 3, 'ecbandit.msg': 1, 'fcfmatt.msg': 5, 'fcronmey.msg': 2, 'gcbrain.msg': 2, 'hcjacob.msg': 2, 'kctrapr.msg': 17, 'ncangbis.msg': 7, 'ncftully.msg': 7, 'nckitty.msg': 36, 'ncliljes.msg': 17, 'ncmason.msg': 15, 'ncrenesc.msg': 12, 'ncsalvat.msg': 4, 'ncstulit.msg': 22, 'ocdalia.msg': 2, 'rcascort.msg': 12, 'rcdrjohn.msg': 16, 'scelise.msg': 7, 'schenry.msg': 1, 'sckarl.msg': 2, 'scsherif.msg': 1, 'vcdrtroy.msg': 7, 'vcdwnbar.msg': 8, 'vckohl.msg': 1, 'vcmainwk.msg': 1, 'vcmclure.msg': 11, 'vcoldjoe.msg': 1, 'vcstark.msg': 24, 'vcwalace.msg': 5, 'test2.msg': 1}. Общие ID с разными тегами {'ccdoctor.msg': 23, 'cck9.msg': 21, 'dctyler.msg': 51, 'fcdragon.msg': 34, 'fcfmatt.msg': 26, 'fckenlee.msg': 42, 'fcoz9.msg': 36, 'hcsteve.msg': 3, 'hctyphon.msg': 28, 'kcslim.msg': 38, 'kcsmiley.msg': 22, 'ncangbis.msg': 44, 'ncftully.msg': 2, 'ncstulit.msg': 1, 'ocdalia.msg': 8, 'rcmarion.msg': 61, 'vcbarkus.msg': 5, 'vcgreg.msg': 5, 'tribec4.msg': 1}.
- rue/ene (g — dialog, e — dialog_female). Различия наборов ID {'acklint.msg': 3, 'fcronmey.msg': 2, 'gcbrain.msg': 2, 'hcjacob.msg': 2, 'kctrapr.msg': 17, 'ncftully.msg': 6, 'nckitty.msg': 36, 'ncliljes.msg': 17, 'ncmason.msg': 15, 'ncrenesc.msg': 12, 'ncsalvat.msg': 4, 'ncstulit.msg': 22, 'rcascort.msg': 12, 'rcdrjohn.msg': 16, 'scelise.msg': 7, 'schenry.msg': 1, 'sckarl.msg': 2, 'scsherif.msg': 1, 'vcdrtroy.msg': 7, 'vcdwnbar.msg': 8, 'vckohl.msg': 1, 'vcmclure.msg': 11, 'vcoldjoe.msg': 1, 'vcstark.msg': 24, 'vcwalace.msg': 5}. Общие ID с разными тегами {'cck9.msg': 21, 'dctyler.msg': 51, 'fcoz9.msg': 36, 'hcsteve.msg': 3, 'hctyphon.msg': 28, 'kcslim.msg': 38, 'kcsmiley.msg': 22, 'ncftully.msg': 3, 'ncstulit.msg': 1, 'rcmarion.msg': 61, 'vcbarkus.msg': 5, 'vcgreg.msg': 5, 'tribec4.msg': 1}.
### Fallout2_HD · разбор предупреждений
13 пустых индексов, плюс 47 и 63. PRO headFid (диск +32), найдено {}. Явные вызовы start_gdialog по шаблону компилятора с двумя конечными константами {47: ['hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci', 'hcfranci'], 63: ['epac11', 'epac11']}. Непосредственные 0x080Axxxx для 13 индексов {}. Динамические вычисления не исключены.
- eng/ene (g — dialog, e — dialog_female). Различия наборов ID {'acnagor.msg': 5, 'acvillgr.msg': 2, 'ahelder.msg': 1, 'dcjoey.msg': 3, 'dcmetzge.msg': 3, 'kcslim.msg': 1, 'ncftully.msg': 1, 'ncperson.msg': 1, 'ncwritee.msg': 10, 'rcascgrd.msg': 1, 'vcmclure.msg': 8}. Общие ID с разными тегами {'dcmom.msg': 55, 'fclaocho.msg': 52, 'gcbrain.msg': 61, 'newr1.msg': 1, 'schenry.msg': 25, 'vcrandal.msg': 1}.
- rug/rue (g — dialog, e — dialog_female). Различия наборов ID {'acnagor.msg': 5, 'acvillgr.msg': 2, 'ahelder.msg': 1, 'dcjoey.msg': 3, 'dcmetzge.msg': 3, 'kcslim.msg': 1, 'ncperson.msg': 1, 'ncwritee.msg': 10, 'rcascgrd.msg': 1}. Общие ID с разными тегами {'newr1.msg': 1, 'vcrandal.msg': 1}.
- rug/eng (g — dialog, e — dialog_female). Различия наборов ID {'acklint.msg': 3, 'bscomp1.msg': 2, 'dcmom.msg': 14, 'dcvic.msg': 27, 'ecbandit.msg': 5, 'fcfmatt.msg': 5, 'fcronmey.msg': 2, 'gcbrain.msg': 4, 'gcskeetr.msg': 13, 'hcjacob.msg': 2, 'kcmaida.msg': 4, 'kctrapr.msg': 44, 'ncalgern.msg': 1, 'ncangbis.msg': 7, 'ncftully.msg': 7, 'nckitty.msg': 36, 'ncliljes.msg': 17, 'ncmason.msg': 15, 'ncrenesc.msg': 12, 'ncsalvat.msg': 4, 'ncstulit.msg': 22, 'ocdalia.msg': 2, 'rcascort.msg': 41, 'rcdrjohn.msg': 36, 'scelise.msg': 7, 'schenry.msg': 14, 'sckarl.msg': 31, 'scsherif.msg': 1, 'vcconnar.msg': 20, 'vcdrtroy.msg': 20, 'vcdwnbar.msg': 11, 'vckohl.msg': 1, 'vcmainwk.msg': 13, 'vcmclure.msg': 11, 'vcoldjoe.msg': 5, 'vcstark.msg': 55, 'vcwalace.msg': 5, 'zidcegrl.msg': 1, 'epai7.msg': 7, 'slvcc1.msg': 10}. Общие ID с разными тегами {'acmynoc.msg': 51, 'ccdoctor.msg': 23, 'cck9.msg': 21, 'dcmom.msg': 55, 'dctyler.msg': 51, 'fcdragon.msg': 34, 'fcfmatt.msg': 26, 'fckenlee.msg': 42, 'fclaocho.msg': 52, 'fcoz9.msg': 36, 'gcbrain.msg': 61, 'hcsteve.msg': 3, 'hctyphon.msg': 28, 'kcslim.msg': 38, 'kcsmiley.msg': 22, 'ncangbis.msg': 44, 'ncftully.msg': 2, 'ncstulit.msg': 1, 'ocdalia.msg': 8, 'rcmarion.msg': 61, 'schenry.msg': 25, 'vcbarkus.msg': 5, 'vcgreg.msg': 5, 'vcmainwk.msg': 46, 'vcstark.msg': 5, 'tribec4.msg': 1}.
- rue/ene (g — dialog, e — dialog_female). Различия наборов ID {'acklint.msg': 3, 'dcmom.msg': 14, 'fcronmey.msg': 2, 'gcbrain.msg': 4, 'gcskeetr.msg': 13, 'hcjacob.msg': 2, 'kcmaida.msg': 4, 'kctrapr.msg': 44, 'ncftully.msg': 6, 'nckitty.msg': 36, 'ncliljes.msg': 17, 'ncmason.msg': 15, 'ncrenesc.msg': 12, 'ncsalvat.msg': 4, 'ncstulit.msg': 22, 'rcascort.msg': 41, 'rcdrjohn.msg': 36, 'scelise.msg': 7, 'schenry.msg': 14, 'sckarl.msg': 31, 'scsherif.msg': 1, 'vcconnar.msg': 20, 'vcdrtroy.msg': 20, 'vcdwnbar.msg': 11, 'vckohl.msg': 1, 'vcmclure.msg': 19, 'vcoldjoe.msg': 5, 'vcstark.msg': 55, 'vcwalace.msg': 5, 'slvcc1.msg': 10}. Общие ID с разными тегами {'acmynoc.msg': 51, 'cck9.msg': 21, 'dctyler.msg': 51, 'fcoz9.msg': 36, 'hcsteve.msg': 3, 'hctyphon.msg': 28, 'kcslim.msg': 38, 'kcsmiley.msg': 22, 'ncftully.msg': 3, 'ncstulit.msg': 1, 'rcmarion.msg': 61, 'vcbarkus.msg': 5, 'vcgreg.msg': 5, 'vcstark.msg': 5, 'tribec4.msg': 1}.
- Откат E:\FALLOUT Ult pjt\installer\release_allowlist.json из Backups\UWE_RC_111\64e7791ef47c5541de801d3e822eca1c160cd9ed0c532bcc6aceafed37686500
- Откат E:\FALLOUT Ult pjt\installer\release_stage\manifest.json из Backups\UWE_RC_111\0f800b30722b9450188e23d3f43f09eab6eeaa4c82d992953d41a91384d01a62
- Откат E:\FALLOUT Ult pjt\installer\release_stage\files.iss из Backups\UWE_RC_111\e567d5223f9d01d3c7e1178c46f447e3b62bf96706a82c71c205112d937a4b59
W7.2 Обновлён проверенный список, изменений 22 и 6 новых путей. Всего 2900. SHA-256 allowlist ebb9d1fa8f1fc2c7137127c2f8d157e8967aba106f129010c747b046cbe5894c. База 1.1.0 сохранена.
### test_update_signatures  exit 0
test_signing_requires_matching_key (__main__.SignedUpdateQA.test_signing_requires_matching_key) ... ok
test_strict_json_and_size_bound (__main__.SignedUpdateQA.test_strict_json_and_size_bound) ... ok
test_synthetic_zip_end_to_end (__main__.SignedUpdateQA.test_synthetic_zip_end_to_end) ... ok
test_worker_rechecks_before_install (__main__.SignedUpdateQA.test_worker_rechecks_before_install) ... ok
----------------------------------------------------------------------
Ran 21 tests in 0.429s
OK
### test_updater_resume  exit 0
test_interrupted_response_kept_as_partial (__main__.Tests.test_interrupted_response_kept_as_partial) ... ok
test_range_mismatch_restarts (__main__.Tests.test_range_mismatch_restarts) ... ok
test_server_returns_full (__main__.Tests.test_server_returns_full) ... ok
test_strong_range (__main__.Tests.test_strong_range) ... ok
----------------------------------------------------------------------
Ran 8 tests in 0.033s
OK
### test_release_stage  exit 0
test_rc_atomic_failure (__main__.ReleaseTests.test_rc_atomic_failure) ... ok
test_rollback_all_side_effects (__main__.ReleaseTests.test_rollback_all_side_effects) ... ok
test_staging_reproducibility_and_publisher (__main__.ReleaseTests.test_staging_reproducibility_and_publisher) ... ok
test_strict_filter (__main__.ReleaseTests.test_strict_filter) ... ok
----------------------------------------------------------------------
Ran 11 tests in 1.216s
OK
### test_npc_variety_pools Fallout2_Gameplay exit 0
[MAP] whitelist/FID candidates kladwtwn 12
[MAP] whitelist/FID candidates modmain 5
[MAP] whitelist/FID candidates vctyctyd 12
[MAP] whitelist/FID candidates gecksetl 21
[MAP] whitelist/FID candidates denbus1 50
[PASS] Verified 29 pool FIDs in critters.lst and VFS FRMs (0 errors).
### audit_gvar_strict  exit 0
Total GVARs in vault13.gam: 791
Audited 1802 scripts with strict opcode layout.
Verified Out-Of-Bounds GVAR accesses: 0
### deep_balance_audit Fallout2_Gameplay,Fallout2_HD exit 0
--- 3. SYSTEM BALANCE, SFALL INIs & ISOLATION ---
  [INFO] ddraw.ini [Misc] DamageFormula=0
  [INFO] Active sFall options: {'DerivedStats': None, 'SkillsFile': None, 'PerksFile': None, 'BooksFile': None, 'DrugsFile': None}
  [PASS] upu.ini repeatable_brahmin_drive=0
  [INFO] No gl_pbs_* / gl_expforkill_mod.int or installed rework config detected in HD
  [PASS] HD: checked static invariants only
FINAL STATIC BALANCE VERDICT: checked invariants passed on 2 profile(s). No gameplay test.
QOL. Найден E:/Games/Fallout2_QA_Artifacts_20261216/staging/phase4_input/candidate/gl_qol_interface.ssl. Восстановлен в tools. Повторная компиляция -O2 дала 382e4cff9c73b13adc0dd53a1ef0a59e315b4400579ff503fe1c9116e6537399, 4786 байт, совпадает с INT мастера и qa_phase4_input.dat. Восстановлено состояние space_owned. Gameplay DAT не перезаписывался.
Финальный release.prepare(verify=True) через publish_update.scan_game_tree и preflight успешны. Версия 1.1.1, проверены 2900 источников, файлы Inno и манифест, контрольные суммы 135. Локальная база 1.1.0 SHA-256 5b682283937a8df3889ab5f35e0a2b805b9902033bceb69c642b7250735bcb75. Расчёт дельты без создания пакета и подписи. Изменены 11 файлов плюс EXE — CHANGELOG_2026.txt, checksums.json, Fallout2_Gameplay/CHANGELOG_2026.txt, Fallout2_Gameplay/ecco_config/misc.ini, Fallout2_Gameplay/mods/combat_ballistics.dat, Fallout2_Gameplay/mods/dynamic_theft.dat, Fallout2_Gameplay/mods/ecco_top_compat.dat, Fallout2_Gameplay/mods/mods_order.txt, Fallout2_Gameplay/mods/party_equip.dat, Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat, Fallout2_Gameplay/sfall/perks.ini
Стенд с извлечёнными из конечного EXE четырьмя шаблонами и двумя подлинными шаблонами 1.1.0 по SHA. Проверено добавление V3 и TravelRecovery, создание отсутствующего party_equip, сохранение Algorithm=1, повтор без записи, раздельный статус повреждённого и пользовательского INI.
### engine_full_audit Fallout2_Gameplay,Fallout2_HD exit 0
   ⚠ [L3_VARIANT_DELTA] ruM/ruF: 373 paired files, only left/right=663/1; ID-set deltas: 9 files; differing common tag fields: 2 across 2 files [('newr1.msg', 1, 465), ('vcrandal.msg', 1, 146)]
   ⚠ [L3_VARIANT_DELTA] ruM/enM: 1036 paired files, only left/right=0/2; ID-set deltas: 40 files; differing common tag fields: 746 across 26 files [('acmynoc.msg', 51, 152), ('ccdoctor.msg', 23, 103), ('cck9.msg', 21, 166), ('dcmom.msg', 55, 200), ('dctyler.msg', 51, 250)]
   ⚠ [L3_VARIANT_DELTA] ruF/enF: 359 paired files, only left/right=15/0; ID-set deltas: 30 files; differing common tag fields: 331 across 15 files [('acmynoc.msg', 51, 152), ('cck9.msg', 21, 166), ('dctyler.msg', 51, 250), ('fcoz9.msg', 36, 106), ('hcsteve.msg', 3, 7700)]
   ⚠ [L4_UNRESOLVED_HEADS] No matching art, use unresolved: [(149, 'casun'), (195, 'ceri'), (196, 'rhea'), (198, 'hangm'), (209, 'cindy'), (210, 'rodny'), (211, 'guzz'), (212, 'slvf1'), (213, 'slvf2'), (214, 'slvf3'), (215, 'slvm1'), (216, 'slvm2'), (217, 'slvm3')]
   ⚠ [L4_PHONEMES] No corresponding phoneme frames for: [(47, 'franc', 'bp'), (63, 'cat', 'gp')]
 [STATIC] Fallout2_HD: 44 checks passed; 7 warnings. Live play not tested.
 FINAL STATIC VERDICT: no blocking assertions failed; profiles=2, warnings=14. Not a release or gameplay certification.
### test_release_stage  exit 0
test_enlist_abort_keeps_original_transaction (__main__.ReleaseTests.test_enlist_abort_keeps_original_transaction) ... ok
test_hash_changes_require_explicit_review (__main__.ReleaseTests.test_hash_changes_require_explicit_review) ... ok
test_large_asset_and_scope (__main__.ReleaseTests.test_large_asset_and_scope) ... ok
test_legacy_enlist_and_rollback (__main__.ReleaseTests.test_legacy_enlist_and_rollback) ... ok
test_merge_rc_ini (__main__.ReleaseTests.test_merge_rc_ini) ... ok
test_migrate_rc_and_rollback (__main__.ReleaseTests.test_migrate_rc_and_rollback) ... ok
test_profile_detection_and_mixed_legacy_zip (__main__.ReleaseTests.test_profile_detection_and_mixed_legacy_zip) ... ok
test_rc_atomic_failure (__main__.ReleaseTests.test_rc_atomic_failure) ... ok
test_rollback_all_side_effects (__main__.ReleaseTests.test_rollback_all_side_effects) ... ok
test_staging_reproducibility_and_publisher (__main__.ReleaseTests.test_staging_reproducibility_and_publisher) ... ok
test_strict_filter (__main__.ReleaseTests.test_strict_filter) ... ok
----------------------------------------------------------------------
Ran 11 tests in 1.366s
OK
- Откат E:\FALLOUT Ult pjt\tools\test_update_signatures.py из Backups\UWE_RC_111\e90e67f43ae3682de57ac711013b83062346a8e804d06369d8fd73dc60b56f68
### test_update_signatures  exit 0
test_bad_base64_and_unknown_header_version (__main__.SignedUpdateQA.test_bad_base64_and_unknown_header_version) ... ok
test_empty_trust_stops_before_network_without_changing_client (__main__.SignedUpdateQA.test_empty_trust_stops_before_network_without_changing_client) ... ok
test_expired_on_arrival_and_at_resume (__main__.SignedUpdateQA.test_expired_on_arrival_and_at_resume) ... ok
test_key_rotation_and_signer_separation (__main__.SignedUpdateQA.test_key_rotation_and_signer_separation) ... ok
test_lifetime_boundaries (__main__.SignedUpdateQA.test_lifetime_boundaries) ... ok
test_mirror_fallback_still_requires_signature (__main__.SignedUpdateQA.test_mirror_fallback_still_requires_signature) ... ok
test_release_cli_refuses_qa_trust (__main__.SignedUpdateQA.test_release_cli_refuses_qa_trust) ... ok
test_release_tool_signs_synthetic_delta_for_legacy_schema (__main__.SignedUpdateQA.test_release_tool_signs_synthetic_delta_for_legacy_schema) ... ok
test_requires_matching_pinned_key (__main__.SignedUpdateQA.test_requires_matching_pinned_key) ... ok
test_signature_is_independent_of_json_whitespace (__main__.SignedUpdateQA.test_signature_is_independent_of_json_whitespace) ... ok
test_signed_accepted_and_unsigned_rejected (__main__.SignedUpdateQA.test_signed_accepted_and_unsigned_rejected) ... ok
test_signed_component_selection_and_recheck (__main__.SignedUpdateQA.test_signed_component_selection_and_recheck) ... ok
test_signed_content_mismatch_rejected (__main__.SignedUpdateQA.test_signed_content_mismatch_rejected) ... ok
test_signed_dedup_plan_revalidated (__main__.SignedUpdateQA.test_signed_dedup_plan_revalidated) ... ok
test_signed_header_is_bound (__main__.SignedUpdateQA.test_signed_header_is_bound) ... ok
test_signed_older_release_is_not_an_update (__main__.SignedUpdateQA.test_signed_older_release_is_not_an_update) ... ok
test_signed_schema_still_checked (__main__.SignedUpdateQA.test_signed_schema_still_checked) ... ok
test_signing_requires_matching_key (__main__.SignedUpdateQA.test_signing_requires_matching_key) ... ok
test_strict_json_and_size_bound (__main__.SignedUpdateQA.test_strict_json_and_size_bound) ... ok
test_synthetic_zip_end_to_end (__main__.SignedUpdateQA.test_synthetic_zip_end_to_end) ... ok
test_worker_rechecks_before_install (__main__.SignedUpdateQA.test_worker_rechecks_before_install) ... ok
----------------------------------------------------------------------
Ran 21 tests in 0.414s
OK
### test_updater_resume  exit 0
test_bound_size (__main__.Tests.test_bound_size) ... ok
test_complete_corrupt_partial_restarts (__main__.Tests.test_complete_corrupt_partial_restarts) ... ok
test_complete_valid_partial_needs_no_get (__main__.Tests.test_complete_valid_partial_needs_no_get) ... ok
test_etag_changed_restarts (__main__.Tests.test_etag_changed_restarts) ... ok
test_interrupted_response_kept_as_partial (__main__.Tests.test_interrupted_response_kept_as_partial) ... ok
test_range_mismatch_restarts (__main__.Tests.test_range_mismatch_restarts) ... ok
test_server_returns_full (__main__.Tests.test_server_returns_full) ... ok
test_strong_range (__main__.Tests.test_strong_range) ... ok
----------------------------------------------------------------------
Ran 8 tests in 0.047s
OK
Лаунчер пересобран из spec, dist, мастер и живая копия df791af45b96419056054c6ee871017581bda001da0b75c08ba4c4e6af670b6b. Проверено вложений 138 и наличие нового обработчика слотов. EXE не запускался.
Финальный EXE, 5 шаблонов извлечены через CArchiveReader. На временном стенде 3 неизменённых INI предыдущего релиза (проверены по SHA-256 базы 1.1.0) и два отсутствующих файла → 5/5 полностью совпали с поставкой. Повторный запуск миграции без записи. Сохранены пользовательские Enabled=0 и ScanRadius=49, добавлен UseTileLight=1. Целостность различает штатные, изменённые и структурно повреждённые INI.
Финальный release.prepare(verify=True) через publish_update.scan_game_tree и preflight успешны. Версия 1.1.1, проверены 2900 источников, файлы Inno и манифест, контрольные суммы 135. Локальная база 1.1.0 SHA-256 5b682283937a8df3889ab5f35e0a2b805b9902033bceb69c642b7250735bcb75. Расчёт дельты без создания пакета и подписи. Изменены 11 файлов плюс EXE — CHANGELOG_2026.txt, checksums.json, Fallout2_Gameplay/CHANGELOG_2026.txt, Fallout2_Gameplay/ecco_config/misc.ini, Fallout2_Gameplay/mods/combat_ballistics.dat, Fallout2_Gameplay/mods/dynamic_theft.dat, Fallout2_Gameplay/mods/ecco_top_compat.dat, Fallout2_Gameplay/mods/mods_order.txt, Fallout2_Gameplay/mods/party_equip.dat, Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat, Fallout2_Gameplay/sfall/perks.ini

Итоговый SHA-256 release_allowlist.json — 3345fc13b758151d4fffeb68749302f021aa115ef24dc7c33d4cdadcfb174589. Промежуточные SHA ранее в журнале относятся к сборкам до добавления пятого шаблона dynamic_theft.ini. Финальная версия EXE указана в заголовке.
