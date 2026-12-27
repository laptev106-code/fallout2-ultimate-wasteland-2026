# Fallout 2 UWE: FIX-187 и FIX-188 · [ТЕСТИРУЕТСЯ]

17 декабря 2026 г. Изменения установлены только в `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay`; исходники синхронизированы в `E:\FALLOUT Ult pjt`. Два стандарта и отчёт FIX‑186 сверены до установки. Work, Codex, git push, сборка лаунчера и установщика не использовались. Запуск шести Astra 6.3 `persistent` был недоступен: среда отклонила все шесть назначений; работу и стенды выполнил внутри Dot без подмены модели субагентов.

## FIX-187: позиционные укрытия V2

- Укрытие даёт первый простреливаемый блок движения на линии к цели, непосредственно в первом кольце перед ней. Центральная проверка `SHOOT` должна вернуть саму цель. Если преграда рядом со стрелком, за другим блокером, на другом уровне, скрыта или не блокирует движение, поправки нет. Двери и переходы, персонажи, трупы, предметы, S244 и S641 исключены. Для стен с подтверждённым прострелом класс 6; для известных столов, бочек и ящиков S4/396/401/402 класс 12. Остальные допустимые S определяются списком полного типа и PID из победивших PRO/LST по subtype 5 и материалам 1/3, без чтения предполагаемого смещения памяти. Список 1702 PRO ограничивается флагами живого объекта и геометрией. S275 не переведён в тяжёлый класс без визуальной проверки; 15 оставлен параметром расчёта, но не присвоен объектам этого пилота.
- Владелец `HOOK_TOHIT` один. Фактический предмет берётся из руки по режиму; ближний бой, очереди, огнемёты, гранаты, взрывные режимы и `arg6=0` в V2 не получают штраф. Прогноз ИИ с другой клетки не трассируется с места актёра. Прицел и рука из FIX-186 дают исходный законный результат, геометрия вычитается один раз. Торс получает 4/8/10 вместо 6/12/15; ограничение при слабом шансе не поднимает исходный процент и не оживляет запрещённые глаза. Чистое укрытие меняет только ret0/arg0. Если прицельный расчёт сам меняет raw, arg7 синхронизируется до геометрии, arg8 не меняется. AI #55 по-прежнему возвращает только индекс зоны.
- `Algorithm=1` оставляет прежнюю геометрию, `Enabled=0` отключает там только вклад укрытия. Секции читаются независимо от наличия `ShotgunFalloff.Enabled`. Эксперименты с углами, вторым кольцом, очередью, броском, крупными целями, прогнозом с другой клетки и перемещением напарников выключены; ненулевой запрос этих ключей не включает непроверенный режим. Старые настройки дробовиков и обхода линии огня сохранены.

## FIX-188: воровство и свидетели v1.3

- Событие открытия кармана считает свидетелей без смены фазы и выводит краткую сводку. Радиус карманного воровства 7 гексов, боковой обзор без Стелса возвращён на 1–3 гексах. Прямая видимость берётся по `BLOCKING_TYPE_SHOOT`, за криттером допускается частичный обзор только после проверки оставшегося луча. Свет берётся с гекса через `tile_light`, а не по времени суток. Стелс, Стелс-бой и «Карманник» применяются в предусмотренных местах; штраф толпы ограничен 45 п.п. Проверка Удачи передаёт половину штрафа вместо полного обнуления.
- `DYN_BLK1`, `DYN_WPEN`, `DYN_WCNT`, `DYN_CAUG` имеют ровно восемь ASCII-символов. Потребитель читает и очищает их до ранних выходов. Штраф толпы вычитается из успеха один раз, отдельно к риску поимки применяется 40% эффективного штрафа при успехе и 100% при провале; не добавляется в старый `stealModifier`. На лежачей цели подтверждённая поимка передаётся ближайшему подходящему живому свидетелю после закрытия окна. Сводка показывает суммарное влияние толпы до персональной скидки Карманника. Фазы 1–2 называют свидетеля, Фаза 3 с назначенным арестом отправляет Escape модальному окну. Добавлены только MSG 7046–7048; прежние строки, кодировки и теги сохранены.
- Действующие скрипты до правки воспроизведены побайтно из архивных исходников с заменой DYN_BLK на DYN_BLK1. Тем самым сохранены ранее разошедшиеся с мастером операции возврата патронов, исходного оружия и городской репутации. В v1.3 `dynamic_theft.dat` владеет своим INT и RU/EN MSG, `ecco_top_compat.dat` владеет `gl_pbs_steal.int`; временный `qa_dyn_blk.dat` выведен из порядка и индекса, сам файл оставлен на диске нетронутым. Для Gameplay-источников обновлены соответствующие INI и текущий шаблон rework_2026; исторический `baseline_verified` и слепок собранного установщика `release_baseline.json` не изменены.

## Приёмка и пределы

- Компиляция выполнена штатным `E:\FALLOUT Ult pjt\tools\compile.exe -p -q -s -Iheaders -O2`. У `gl_pbs_steal` сохранились предупреждения разворачивания старых макросов; ошибок компиляции нет.
- `verify_fix186_vfs.py --live` перед установкой прошёл. В новом `combat_ballistics.dat` 15/16 записей остались побайтно прежними; заменён только объединённый INT. В финальном байткоде режим `Algorithm=1` прошёл 43 960/43 960 прежних проверок, включая ИИ, оружие, руку, точечные зоны, нокаут и сообщения. Новая геометрия и математика: 5 578/5 578 проверок в стенде с подменёнными лучами и API. Для воровства отдельно прошли 16 проверок байткода геометрии/сброса; 743 проверок независимой арифметики и контракта EcCo, включая фактический сброс в INT до раннего выхода. Это не симулятор целого боя или модального окна.
- В VFS осталось 51 377 имён, изменены пять активных ресурсов: общий баллистический INT, два INT воровства и две версии его MSG. Нет loose-файлов в `DATA/scripts` и `data/text`. Оба индекса лаунчера синхронны. Старый снимок инсталлятора не выдаётся за новый релиз.

- `engine_full_audit.py`: Gameplay и HD, по 44 PASS, 0 FAIL, по 7 прежних предупреждений; `L8_CANON_ISOLATION` PASS. `deep_balance_audit.py`: оба профиля, 0 FAIL.
- `verify_engine_launch.py --seconds 50`: RC 0. В свежем sfall-log.txt смонтированы 43/43 архива в точном порядке; `qa_dyn_blk.dat` отсутствует. Новых `Script Error`, `Bad opcode` и `INTERRUPTED` нет; осталась известная строка Mouse set shape. Свежий debug.log не появился. Снимок главного меню и игровые сценарии не проверялись.
- 34 поставленных файла совпали со staging SHA; 133/133 записей индекса совпали с установленными файлами. Повторно совпали 1 415 файлов HD, 2 536 файлов сейвов, 9 защищённых программных файлов Gameplay, включая ddraw.ini, Медицина V2, Perks.ini и незагружаемый старый QA DAT. `fallout2.cfg` сохранил исходный SHA. Полной копии игры нет.

## Ручная приёмка на отдельном тестовом слоте

1. Укрытия: Наварро/Нью-Рино. Сравнить S401/S402 у цели, ту же преграду у стрелка, боковую стену, закрытую и открытую дверь, второй блокер. Проверить торс и голову; цель за стеной не должна стать доступной.
2. Укрытия: d=1/2/3/6, низкий шанс 15–20%, глаза на недоступной дальности, смена рук и режимов, очередь/граната, большая цель. Сравнить `Algorithm=1` и `2` и цену ОД. На одном фиксированном патруле проверить, не зацикливается ли ИИ при выборе позиции.
3. Воровство: бар Дыры или НКР, без Стелса. Проверить сводку при открытии; боковой свидетель на 1–3 гексах, имя при предупреждении, закрытие кармана и диалог на Фазе 3.
4. Воровство: один на один в тёмном углу и яркое казино ночью. Сравнить ноль свидетелей, частичное перекрытие телом, закрытую дверь и свет. Проверить Стелс, Стелс-бой, Карманника и подкладку.
5. Лежачий NPC и сторонний свидетель. Проверить, кто реагирует после закрытия кармана; затем восстановление оригинального оружия и патронов, отсутствие штрафа на напарниках/трупах, F5/F9 и сброс каналов.

## Откат

Закрыть Fallout 2. Запустить команду PowerShell:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -B "E:\FALLOUT Ult pjt\Backups\FIX-187_188_cover_v2_and_theft_v1_3\rollback.py" rollback all
```

Резерв сохранён только для заменённых файлов, раздельно по корням проекта, Gameplay и индекса установки. Журналы `manifest-payload.json` и `manifest-docs.json` содержат исходный и новый SHA-256. Откат откажется затирать более позднюю стороннюю правку.

## Изменённые и проверенные файлы

| Область | Файл | Байт | SHA-256 исходный → новый |
|---|---|---:|---|
| project | mods/combat_ballistics.dat | 79778 | 10d1b1478aaae352541c0ee5dc5cc612035533907970c90783e9348ef6afda83 → d49966936509be43758f7b5843f3a56ee247e706c8a6a4b6335bd429633468f2 |
| project | standalone_mods/combat_ballistics/dist/combat_ballistics.dat | 79778 | 10d1b1478aaae352541c0ee5dc5cc612035533907970c90783e9348ef6afda83 → d49966936509be43758f7b5843f3a56ee247e706c8a6a4b6335bd429633468f2 |
| project | mods/dynamic_theft.dat | 25592 | 5a3ff188a4ec696b5dfe284fa0cbf429a9b3e8e571d3ccfc9fc56a81b44ea02a → d9fa7f5a16be7d065bd655630b14f22d043801cb92d17403ea3a61430cb4b8e3 |
| project | standalone_mods/dynamic_theft/dist/dynamic_theft.dat | 25592 | 0cbedd0a1142ae1e91216f066d764e212f7e3a33f45d7fe95ee81379e4b3d34e → d9fa7f5a16be7d065bd655630b14f22d043801cb92d17403ea3a61430cb4b8e3 |
| project | mods/ecco_top_compat.dat | 270732 | 4d2b62e854403d620c8f1ec68faee30cac70ea84d88c81f9b6098cfc8301632c → dba1b29b8406b285298d71d7db2ec1c72260f35611d02946f15cd3832b2fb4c0 |
| project | balance_presets/rework_2026/mods/ecco_top_compat.dat | 270732 | 4d2b62e854403d620c8f1ec68faee30cac70ea84d88c81f9b6098cfc8301632c → dba1b29b8406b285298d71d7db2ec1c72260f35611d02946f15cd3832b2fb4c0 |
| project | standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl | 55016 | 4c8a211bae42041ed35a9c3a2fc36ef16adf301c2c86cd7ed0a491389381f90e → 270ff405abff64e1e1cbfe3a1f45153611357a09e22fde69becef487c0d1dbef |
| project | standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.int | 46834 | 76f46ebb87600a625e126687a101c0663ba149537b11ce8591585f756c13a1f3 → f23ad86ec0110a08d5bb77c870b859d511d7097e86aedd8b20ff5b84cf6f6f0f |
| project | standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.ssl | 90614 | 3c7989344de6af592ffe4580f2c43551e85f0822908bc2eb0f63c6cca7d1e274 → ffc29dcbda4a345146257ae7e811b31ce1ab5ef517b17afde67656b05924ac1e |
| project | standalone_mods/dynamic_theft/scripts/gl_dynamic_theft.int | 59762 | 134b504e44da023e0dc316eb4627c5a64b1d498bf9e456729b96ed03775facea → 565ce2a1555208a093193f531bf6c5c08fb362145cc8ef41602c487b6aad26ae |
| project | tools/gl_pbs_steal.ssl | 25519 | f55d52410ab79a8d85c98db246efbae595c30a63899ac71845d2e6ef97e91cc3 → 01fc5e4301928dcde0a29d91f94250018f9cfc714b646e0751ebdfcd69375b99 |
| project | tools/gl_pbs_steal.int | 18976 | 41770fcf98668d8315dba4e32388c6fa085d78350315c862a95520440f725b05 → 829f9c39e81eace40ea38cfe48edfcab26fefd962c4e7477981a2020a0df07bb |
| project | standalone_mods/dynamic_theft/text/english/game/dynamic_theft.msg | 11981 | b491423b615a9fc6a3a967ea49f10121107d12bbee59c712191ff781cd00d81c → c037fbd9f995cc27606bc0db0c297a0b08b8b8205773b98a1bc30868b0c04c44 |
| project | standalone_mods/dynamic_theft/text/russian/game/dynamic_theft.msg | 11489 | 7951e998ab8caba379ca59001b961ac1ce17f0e04f613e3befe6f635c03d5cfe → eb5a2c95cb35a930bebc48b8571acb2efa4b84dff29d8830bd8140cd5d6b9bac |
| project | mods/combat_ballistics.ini | 2744 | 6f18164e8b14ead7ba46a51d40e3170ae31d4ae67f651d0073bb8c314c712dcf → 106ab73ae43863f737febec9ef13840d63e251056b6ea4dff534ae66417d0295 |
| project | standalone_mods/combat_ballistics/combat_ballistics.ini | 2744 | 6f18164e8b14ead7ba46a51d40e3170ae31d4ae67f651d0073bb8c314c712dcf → 106ab73ae43863f737febec9ef13840d63e251056b6ea4dff534ae66417d0295 |
| project | mods/dynamic_theft.ini | 2756 | ca1f5966f572c73d3a1bc34025d3184d483860211bdddb76974c8009d5a28506 → 1c685ec85d506911c9a93d647e90631bc87c05eb288cdb6a209fc0a868161a53 |
| project | standalone_mods/dynamic_theft/dynamic_theft.ini | 2756 | ca1f5966f572c73d3a1bc34025d3184d483860211bdddb76974c8009d5a28506 → 1c685ec85d506911c9a93d647e90631bc87c05eb288cdb6a209fc0a868161a53 |
| project | balance_presets/rework_2026/mods/dynamic_theft.ini | 2756 | ca1f5966f572c73d3a1bc34025d3184d483860211bdddb76974c8009d5a28506 → 1c685ec85d506911c9a93d647e90631bc87c05eb288cdb6a209fc0a868161a53 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/dynamic_theft.ini | 2756 | ca1f5966f572c73d3a1bc34025d3184d483860211bdddb76974c8009d5a28506 → 1c685ec85d506911c9a93d647e90631bc87c05eb288cdb6a209fc0a868161a53 |
| project | ecco_config/misc.ini | 7361 | 7919c7df95283fa1f0cc5a7f43dc81aa62b4c5d74892bad1227f47cbcb102be5 → 141a16a8fbdc94dfb4258f6fbbe05d9cbff57a1c5102a0aa12b96c3740dc9bc7 |
| project | balance_presets/rework_2026/ecco_config/misc.ini | 7361 | 7919c7df95283fa1f0cc5a7f43dc81aa62b4c5d74892bad1227f47cbcb102be5 → 141a16a8fbdc94dfb4258f6fbbe05d9cbff57a1c5102a0aa12b96c3740dc9bc7 |
| project | CHANGELOG_2026.txt | 18321 | 197958ccb620238ab15ce8f879f129e97133d1d20db8740973a021d73eeb88c4 → d3c9c4611d50faca0f4102f7918d0087bd88f86f4b17ffe1fe4efbabf16fa25d |
| install | checksums.json | 22028 | 76a1b218d9ebab1f382170174ba7c68a9f0cacaac4bf45f48595b04f6b61b3d7 → 2d5462268169de129700500d770af321ab169d2c02c642df5f206d26db68e84d |
| project | launcher_nextgen/checksums.json | 22028 | 76a1b218d9ebab1f382170174ba7c68a9f0cacaac4bf45f48595b04f6b61b3d7 → 2d5462268169de129700500d770af321ab169d2c02c642df5f206d26db68e84d |
| project | mods/mods_order.txt | 2042 | 3522e8d3fc5564319717247189331c1574675727f95b22a396f2d8533394eb09 → 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f |
| gameplay | mods/combat_ballistics.dat | 79778 | 10d1b1478aaae352541c0ee5dc5cc612035533907970c90783e9348ef6afda83 → d49966936509be43758f7b5843f3a56ee247e706c8a6a4b6335bd429633468f2 |
| gameplay | mods/dynamic_theft.dat | 25592 | 5a3ff188a4ec696b5dfe284fa0cbf429a9b3e8e571d3ccfc9fc56a81b44ea02a → d9fa7f5a16be7d065bd655630b14f22d043801cb92d17403ea3a61430cb4b8e3 |
| gameplay | mods/ecco_top_compat.dat | 270732 | 4d2b62e854403d620c8f1ec68faee30cac70ea84d88c81f9b6098cfc8301632c → dba1b29b8406b285298d71d7db2ec1c72260f35611d02946f15cd3832b2fb4c0 |
| gameplay | mods/combat_ballistics.ini | 2744 | 6f18164e8b14ead7ba46a51d40e3170ae31d4ae67f651d0073bb8c314c712dcf → 106ab73ae43863f737febec9ef13840d63e251056b6ea4dff534ae66417d0295 |
| gameplay | mods/dynamic_theft.ini | 2756 | ca1f5966f572c73d3a1bc34025d3184d483860211bdddb76974c8009d5a28506 → 1c685ec85d506911c9a93d647e90631bc87c05eb288cdb6a209fc0a868161a53 |
| gameplay | ecco_config/misc.ini | 7361 | 7919c7df95283fa1f0cc5a7f43dc81aa62b4c5d74892bad1227f47cbcb102be5 → 141a16a8fbdc94dfb4258f6fbbe05d9cbff57a1c5102a0aa12b96c3740dc9bc7 |
| gameplay | CHANGELOG_2026.txt | 18321 | 197958ccb620238ab15ce8f879f129e97133d1d20db8740973a021d73eeb88c4 → d3c9c4611d50faca0f4102f7918d0087bd88f86f4b17ffe1fe4efbabf16fa25d |
| gameplay | mods/mods_order.txt | 2042 | 3522e8d3fc5564319717247189331c1574675727f95b22a396f2d8533394eb09 → 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f |

SHA-256 дополнений к журналам и самого отчёта записаны отдельно в manifest-docs.json.
