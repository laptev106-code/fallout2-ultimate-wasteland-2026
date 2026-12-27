# Fallout 2 Ultimate Wasteland Edition v1.1.0 — Turn 07
17 декабря 2026 г. • Dot • 6 встроенных GPT‑6.3 Astra (persistent).

## Результат и граница
**Кандидаты Gameplay и HD, новый EXE и схема чистой упаковки подготовлены и проверены. Установка рабочих бинарников не выполнена: автоматическая защита отклонила транзакцию до первого изменения.** Финальный план содержит 96 путей (обновлены два чистых defaults для ddraw.ini пресетов и два файла сведений установщика). Пользователю предложено отдельно подтвердить локальную установку после статической проверки. Живые игровые сцены не пройдены, выпуск как публичный релиз не объявлен.

Сверка после отказа подтвердила, что действующие EXE, checksums и DAT Медицины V2 сохранили SHA до начала транзакции. Новые overlay DAT в L отсутствуют. На момент проверки не было открытых процессов Fallout/Dustlight/лаунчера. Ранее HD открывался внешним процессом; Dot его не закрывал и не запускал. Пользовательские сейвы не открывали и не меняли, системные параметры и профиль NVIDIA не применяли. Для проверки не создавали копии целой игры.

**Отдельно применён в мастер:** FIX‑179, восемь проверенных бинарных зеркал и четыре файла документации. FIX‑177 (квест Бальтаза) и внешний FIX‑178 (игровой changelog и очистка карточек) сохранены. Три DAT в P/mods: dynamic_theft, npc_variety, tactical_encounters. Пять INT: gl_pbs_steal (DYN_BLK1), gl_highlighting, gl_qol_interface, gl_laststand в tools и в каталоге мода. P/mods/ecco_top_compat.dat уже совпал с актуальным Gameplay и rework_2026; его не заменяли. История не перезаписывалась; FIX‑179 добавлен в PATCHES_REGISTRY.md, MASTER_CHANGELOG.md, Fallout.md, в PRODUCT.md согласован FRL=0. Точные исходные и итоговые SHA этой применённой части — в конце, раздел «Записано в мастер». У актуального gl_laststand есть разница с историческим исходником SSL; зеркало INT не выдаётся за её восстановление.

## Блок 1 — игры, локализация и архивы
- **Медицина V2 (только Gameplay):** в L67 восстановлен Торр из зафиксированного L38 с 49 процедурами и сохранён прежний точечный jump вместо незапрошенного лечения. USEOBJON возвращает управление движку до перехвата инструментов, если пользователь/цель не critter. FINDTARGET при исчерпании живых целей возвращает 4 нуля. 17 записей, ровно 3 изменены, 14 совпали даже по сжатым байтам; повторная компиляция нативным tools/compile.exe воспроизвела результат; 1875 комбинаций поиска, из них 80 all-KO, и 480 вариантов защитных проверок. Боевой AP DAT и INI не заменяются. Робопёс и ncangbra статически изучены; их собственные квестовые сценарии не переписаны. [НЕ ПРОВЕРЕНО ВЖИВУЮ] прямой Repair и инструмент по KO-роботу, завершение лечения ncangbra.
- **Точечный квестовый оверлей:** Алджернон в Gameplay использует безопасный 8-ASCII sFall ключ ncalgern, новый scripts.lst сохраняет индексы и объявляет два слота, старая карта не читает чужой LVAR. Старый остаток времени не переносится из потенциально чужой ячейки: услуга может однажды открыться раньше. Jotisz читает LVAR 8 вместо 20122. nibasdor не использует отсутствующий слот 6; GP и HD опираются на разные подтверждённые доноры. Старый сохранённый случай ловушки может один раз дать 25 XP, затем собственный флаг должен соблюдаться. animfrvr защищает self_obj от NULL до анимации/таймера. EPASL скорректирован с Map158 на реальную цель; штатный лифт сохранён. У ранее посещённой EPA может действовать сохранённая копия карты. HD не получает ALGERNON/EcCo INT или общий Gameplay scripts.lst.
- **Диалоги/кадры:** целевые TROY1/WEST1 восстановлены, добавлена подтверждённая вызываемая EN реплика WEST9 (ID 7700); конфликт ID 813 в GP очищен, исправлены однозначные лишние открывающие скобки в RU female. LipTag перенесены только по совпадениям оригинальных текстов и парных тегов, без вымышленного аудио. В heads.lst согласованы счётчики с FRM и исправлено имя badg→badge, без сдвига ID. 1260/1260 заявленных fidget в строгом аудите. Полный межъязыковой паритет всех исторических файлов не доказан: GP EN M/F 772→2 различия полей, HD 1066→195. В отдельной сверке 193 из 195 HD-различий имеют сильные кандидаты для исправления, но их нет в данной проверенной версии; ещё 2 — служебные поля. Вне оговорённого патча ещё 28 доказанных обращений к общему формату EN 77xx без найденной строки у восьми героев; достижимость не проверялась. Есть унаследованные предупреждения про 13 имён без арта и отдельные фонемы.
- **Модули:** музыканты Нью‑Рено исключены из замены NV5, подсчёт учитывает оставшиеся, карта не маркируется как изменённая при changed=0, без глобальной перетасовки старых карт. npcarmor отфильтровывает конкретные несовместимые пары, не целые классы оружия. FO2tweaks по гранатам проверяет фактическое снижение HP вместо массовой агрессии в случайном радиусе. InventoryFilter D блокируется в COUNTERWIN, отпускание сохранено. KeysHelp вынесен в RU/EN MSG, в поставляемом 5.1.5.1 SFX использует #60 вместо #61 (в INT ровно один байт). В HD идут только шесть общих ресурсов, без NPC Variety и EcCo SFX. Модели исполняли ветки настоящих INT: по 2592 FID×класс/345 строк матрицы в каждом профиле, 420 сценариев пулов, 24 карты, по 12 сценариев D и урона. Это не результаты живой игры.

## Блок 2 — инструменты, лаунчер и апдейтер
- H4: белый список 207 ключей из 10 балансных INI; ни одного DAT, личных графических параметров, мыши, скорости, AutoQuickSave или квестовых тел. Dry-run, минимальный резерв, атомарные замены, проверка выбранного пресета, откат при инъекции ошибки; QoL только в snapshot rework. 11/11 групп тестов: round-trip baseline→rework 10/10 побайтно, авария на третьей замене, постпроверка и обратимость. Старые pack_dat/build_run3_balance/deploy_kcyellow помечены/закрыты защитами в кандидатах.
- H2: одна страница = AutoQuickSave=1 + AutoQuickSavePage, OFF сохраняет старт, custom/mixed не затираются без нового выбора. Старый golden 7/1 не включает ротацию при восстановлении; отдельный кандидат дефолта 0/1 меняет ровно 1 байт. H5: интерфейс честно показывает состояние четырёх частей, **не** предлагает небезопасное частичное OFF при старых KO. Реальный общий выключатель с миграцией KO не реализован без живой проверки.
- Минимум логического экрана 640×480 и windowed round-trip; только флаг сдачи, одно сохранение SkipEmpty, запрет записи при активном процессе, диагностика по обнаруженному компоненту. NVAPI DestroySession/finally, профиль и результат Save проверяются; живой драйвер не трогали. Ссылки: [NVIDIA interface table](https://github.com/NVIDIA/nvapi/blob/main/nvapi_interface.h), [NVIDIA status codes](https://docs.nvidia.com/nvapi/group__nvapistatus.html). 13/13 Python, JS mock DOM, ty и критические правила Ruff прошли; полный Ruff main ранее имел 133 замечания и не заявлен чистым. Исторический внешний FIX‑178 в mods_data.js не заменяется.
- Апдейтер: Ed25519/pins не ослаблены, защита процессов через Win32 Toolhelp также проверена на фактическом видимом PID. Отложена запись DRS до commit, расширено резервирование ранних INI/ReShade/шейдеров, отслеживается присутствие компонентов. Публикация исключает runtime/save-пути и требует release stage allowlist; внешних обновлений/публикаций и доступа к производственным приватным ключам не было. Офлайн-тесты синтетических подписей, журналирования/отката и компонентов: 37/37. EXE собран PyInstaller с excludes=['System']; 136 встроенных ресурсов совпали байт-в-байт, 5 модулей совпали по скомпилированному байткоду (без путей имени файла).
 
## Блок 3 — результат строгой проекции и выпуск
| Проверка | Gameplay | HD |
|---|---:|---:|
| Проекция, engine_full_audit.py | 44 PASS, 7 WARN, 0 FAIL | 44 PASS, 7 WARN, 0 FAIL |
| Строго разобрано VFS записей | 63 730 | 62 809 |
| Эффективных путей | 51 371 | 51 056 |
| Активных модов / источников | 42 / 47 | 30 / 35 |
| deep_balance_audit.py | rc=0 и до, и на проекции | rc=0 и до, и на проекции |
| Контрольные файлы кандидата | 72 | 57 |

Дефолты Dragon Skin 612/Psycho 110 NumEffects=1 сохранены; исправлены проверки по PID. И исходный строгий и кандидатский аудиты явно предупреждают о границах. В CI теперь проверяются размер/каталог/порядок/zlib DAT2, активная VFS, EN/RU normal+female, целевые теги, индексы/головы, выходные PID, профиль HD и прозрачный итог WARN/FAIL. 7 предупреждений на каждом профиле не скрыты. Проекция использует фактическое дерево только для чтения, добавляет 2 порядка и 3 маленьких DAT, не копирует игровой профиль. В установленном состоянии **после** применения аудит ещё не запускался, поскольку применения не было.

Чистый preview: **2894/2894 SHA** (1408 Gameplay, 1336 HD, 150 launcher), **129/129** контрольной таблицы, 44 чистых дефолта, 2670 допустимых для дельты. Проецируемые 6 268 140 581 Б не копировались: 2892 индивидуальных Source + Hash, ни одного шаблона рекурсивного копирования живой Gameplay. Исключены SAVEGAME, *.sav, AUTOMAP.DB, временные PRO и другие runtime-файлы. Внешние изменения Bob FRM и старого changelog отдельно сверены по P/L и ресурсному формату, входят только доказанные байты. Inno 6.7.3 на микрофикстуре: корректный пакет компилируется, подмена входа при чужом SHA отклоняется. Полный инсталлятор и установка не запускались, подписанный публичный релиз не создавался.

## Контрольные точки и ручная приёмка
- DAT Медицины V2: 50 342 Б, 74d2250f4d361b13c4807cd39ab3a0d7adfcf6f667d333892f95d42892b10a18.
- Gameplay overlay: 41 ресурс, 239 142 Б, e1fb83081109bec26b55a4644bbe75f05026b7c2e62517e6b7fe0060a3944c78.
- HD overlay: 32 ресурса, 183 127 Б, 624b8e09215ad066fd6798c324c8acd7432dff751b92c099dec7e5b36b90ac02.
- EXE: 68e8d356dd6c1c777c48fd74af34143f08e588ae05a0108c75d9589d494c9518.
- 129 entries checksums: de2edbf8af21d00f5f94ff1395ffc649df7de415a81830f40274bd000c6507bd.
- Чистый allowlist: c14c8b05a4bb74518436b2a720e9c29e6863bfd98fd245de5bf4699fd597969f.
- Preview release_baseline: 19463cab6adf8a9b119bece57297ac83d87776ee8bf22c1affa37fee07e49632. Если файлы изменятся после подтверждения, повторить сверку, не утверждать действительность старого baseline.

**[НЕ ПРОВЕРЕНО ВЖИВУЮ]** На отдельном тестовом слоте, не открывая пользовательские сейвы при автоматическом тесте: Торр в обеих ветках IQ, Doctor/Repair на декорации (EPA и Кламат), робот в KO и после лечения, список последнего KO, Алджернон после ожидания и F5/F9, Jotisz и ловушка, GSTCAV2, переход EPA, граната за стеной, D во вводе количества, внешность и лор NPC, клики/пресеты/графика лаунчера, реальные шесть каналов CRT, чистая установка только Gameplay или только HD и откат изолированного обновления. Проверка обоих профилей относится к sFall/VFS; фактический рендер Dustlight/CE, GPU/FPS и клики не проверены.

Откат текущей применённой части: `Integration/MasterSync/sync-rollback/Rollback.cmd` и `Integration/Docs179/docs-rollback/Rollback.cmd`. Системные и проектные URL из отчёта являются источниками, не каналами публикации. Предлагаемая транзакция `Integration/apply_turn07_final.json` содержит только проверенные цели, но **не применена**. Не запускать повторно до явного одобрения пользователя, новой сверки SHA и отсутствия игры/лаунчера. После разрешённого переноса выполнить физические аудиты Gameplay/HD и prepare/verify чистой упаковки; шаблон сам откажется от неизвестных изменений.

В ходе параллельной правки появились внешний FIX-180 (голова Виски Боба и настройки CE). Его изменения в профилях не отменены. Не откатывать целиком общие журналы на старую версию после внешних записей: для них снимать только собственную запись вручную; защита не заменит файл с неизвестным SHA.

## Записано в мастер — 12 файлов, SHA‑256

FIX-179 бинарные зеркала

| Путь | До | После записи | Текущая SHA, если изменена извне |
|---|---|---|---|
| mods/dynamic_theft.dat | 0cbedd0a1142ae1e91216f066d764e212f7e3a33f45d7fe95ee81379e4b3d34e | 5a3ff188a4ec696b5dfe284fa0cbf429a9b3e8e571d3ccfc9fc56a81b44ea02a |  |
| mods/npc_variety.dat | 47d0169a587195809faa0f5fb035b2f5c0a68bc98e571e154c62065702ad9ad1 | 5987795f121ae1171c7087734eac7214baca7f01c2f9d255532468974ac4ea6c |  |
| mods/tactical_encounters.dat | 143000e04bda70f1ab99a2e91d1690fc2f85f1332d249e041331b2debd8e09af | 501cd73c3826ca124cf546fd1dcc1b40c5959be3bfb471ba1f9a47d72b82bfa6 |  |
| tools/gl_pbs_steal.int | 5ebde83ec4f882e03538e6bb6b31893ad15b30db8f962e82b1a0311b93b6fdfc | 41770fcf98668d8315dba4e32388c6fa085d78350315c862a95520440f725b05 |  |
| tools/gl_highlighting.int | 986a988269ab6f3a163c1dc695fe0578c93dcf3d4ccbb4f3f0d751e77a3038d6 | 7c956734c9029a370a14c3426bcce9730cb246fed059241427b5bbfe3cc59721 |  |
| tools/gl_qol_interface.int | 58a76e38daa12f3a9d96189250489ee0b94a156dd7e0b6b24d6f3e54547c84e7 | 382e4cff9c73b13adc0dd53a1ef0a59e315b4400579ff503fe1c9116e6537399 |  |
| tools/gl_laststand.int | 04406d1a4144a8fe7ce9b64d3ec489a1224e49c370840aa9003d2bf17bb3efbf | 4706917f26ab6ec268d5ffbd22cf9cffd74a56db7b69a50ed85e49870bf87526 |  |
| mods/rpu_russian_uncensored.dat/scripts/gl_laststand.int | 04406d1a4144a8fe7ce9b64d3ec489a1224e49c370840aa9003d2bf17bb3efbf | 4706917f26ab6ec268d5ffbd22cf9cffd74a56db7b69a50ed85e49870bf87526 |  |

FIX-179 документация

| Путь | До | После записи | Текущая SHA, если изменена извне |
|---|---|---|---|
| PATCHES_REGISTRY.md | 50bbf15192f534d0731932d2622cf04f352b31aebc64ab99e560e7148e0ee3f9 | feaf331a61404736333dc0c47122cebc7098db591c2be94dbf4c0efcc36280be | 6e50ef93b178ccc2375673dab065d43d69179d16ca034d51e9641b42ca1d0d0d |
| MASTER_CHANGELOG.md | bd81bc9f33270a924c99a9b93816b54718e7ffbcbec973ea80d9fe40906e2c1e | 4adeb84a65ba8328b27b0c3d952e7eb961c8c151fe75622edb938b1b05bf7ef6 | 19089528664b928088f4d141aa1cebd7fd70834b87e7cd09f2a817513b0bbb1a |
| Fallout.md | 0abbc3391a3f105f908a8e9231141322d485ea944b38b392babb7217b7ae3c80 | 370088abbafd4534612cdf8c6d04497d7093755890436605753e6ed52c71c7c8 | a914f51261e3de3c8ca7f4bde75ca0dd870d060fe5ecee768b78f65f766294d5 |
| PRODUCT.md | 3ac97746682636ed8484a7be5a9578bc3f3363762c198c6928c962e8cd09342a | 90a1587fd274e05ebcffd268dc2c6ab7d839ef6de651e464d59bda155a854cee |  |

## Кандидат, не применён — точный список 96 путей

| Корень | Цель | Текущая SHA (до) | SHA кандидата |
|---|---|---|---|
| project | mods/qa_medicine_nagor_revive.dat | 355c9e437de04f2902ad766e0cd452236e644397ee270c0dd866e24c62fad1b0 | 74d2250f4d361b13c4807cd39ab3a0d7adfcf6f667d333892f95d42892b10a18 |
| project | tools/_pbs_fork/gl_pbs_healing_skills.ssl | c651ec25a6d84c0466a39d8637f23ac29f9217e2928b675dc4150719381f3b25 | 3a348c470d4163ed01cb172a11a1eefdab8799e924b30e46b637be2a6ae41dd0 |
| project | tools/gl_companion_revive.int | baa3916d1040d4ce6332fe64578e996ee35ff02cd4ce4d0fb851afb62f0ee7e9 | 82e01befa3dae8fbbf05db4ae01ef731ec4f7a9904c18f04ae9352e3a5a42b30 |
| project | tools/gl_companion_revive.ssl | dcdda517796af9088888b7840e344387f7b42bdccfa3da37ced7a0aeb1a10fbd | 387eb33bc210d7798f6f7861c920e09f49dd8497971bf4f15715d235c3a0ae8c |
| project | tools/gl_pbs_healing_skills.int | dc0d65ea0d794332cfd25668e97edc67e09bb077f8a1f73e02758fc7c5d084ac | fbe85d3e4bd614137b7f9b6c81bad6275f6247d119760bb7975e898408a49c47 |
| project | tools/gl_survival_rest.int | 256f8f8d0b8a382394a580ea984c13e546911b4ae5c791fc8928b538e4d560e0 | b7d297ce45f1b8e43effb72e4b4a0e15b8cb9f9689afda38343e37f6d29c6ee5 |
| project | tools/kctorr.int | 4ea29b5b350deb8e3b727914d7cecd59c3b27355fc8e8271a76b7cca2a43677d | 7b037a9966f3547f7bf3a404215cccf22e049c224f0f65bd31c7ba921a43ebd9 |
| project | tools/pack_qa_medicine_revive.py | a86e167c96b0e5597c11190402f497f4519fb27fd1dc6821a670db2e886b5cca | 41ddf74c6a6ccc91b0cec961c8769cd7f23db6ec05530e5c52eae887568941fb |
| project | launcher_nextgen/main.py | 47d7f444f0115b9c6b05d1ec2660f0cc55b6615f1e0286468b839d0603266d45 | 1f498cedf8c4ff9f360db655687354b2442920068c5d9bdfac4cefeaea37d448 |
| project | launcher_nextgen/ui/js/app.js | c0653cf0b0debba6891670c052a6aab41857c1c3b64c25bdce6c10b08a234d4f | 4713098be8c03f9854aaeb3ed637225b68fa9ac3349168040eb51cd6e7d0244e |
| project | launcher_nextgen/ui/index.html | 2e0bc39354158f643eab2bb0a950d42c77051a4c203b4f14dca68950a5309df1 | e985df3386ad9d707d1dc1b472b7e9cbb35a4a20ade1b59cefe4765090519ca7 |
| project | launcher_nextgen/ui/js/i18n.js | b82280e0ad737e84459df593592fe41b515258c3fc909e1f1caf5fcd21e35a34 | 6ecdf3decde8057cc921d9c353091de685bab7a57b19b15f9fc4f207bc4c21ee |
| project | tools/headers/sfall.h | ec427be2612cb36a9c4626234115de9b92b3f3b1b3996f3adb7c978d4b47686b | 04396c2f80be319c98be360024e271835ca96fc5ec10c3326f866f2273c590d6 |
| project | tools/headers/sfall/sfall.h | ec427be2612cb36a9c4626234115de9b92b3f3b1b3996f3adb7c978d4b47686b | 04396c2f80be319c98be360024e271835ca96fc5ec10c3326f866f2273c590d6 |
| project | templates/golden_configs/ddraw.ini | 3e0767762531537bfd9ffa33272c653a8668d0679c445e3d933d8206a1f85f22 | 305db0aa479966ecbdea86ac9f03ebb88f73e8d2cf8a6659f7282ff0c95fb519 |
| project | mods/turn07_gameplay_fixes.dat | не было | e1fb83081109bec26b55a4644bbe75f05026b7c2e62517e6b7fe0060a3944c78 |
| project | mods/turn07_hd_common_fixes.dat | не было | 624b8e09215ad066fd6798c324c8acd7432dff751b92c099dec7e5b36b90ac02 |
| project | tools/engine_full_audit.py | 8b282019a28e55b479fc0c25460a00b173074466869e1f376bd354e432029955 | 52dfd2366b009915146e8b297c945ff3285e3e41fb1be8b030be77c4d49c2a84 |
| project | tools/deep_balance_audit.py | a57092b6442d61a11c783894f14075fb5f2e40dc3fa783a3d894907e6546d4cb | 17cfb519c9a4b0906f28b73150d115bf2894825eb372dae4bc945e3763c7dd72 |
| project | tools/switch_balance_preset.py | ecc08a69f9aea5c76b66fbe9ac2c00776be1ccab7cabfcdafc2bd38676077b69 | ad2cb3131a71b4f501a44d6b910fdb36df7498e5dea3de02e2f2bd43bf1e13dd |
| project | tools/pack_dat.py | e019c41f216b24fd218260e75e2e1252472b2e24e3331130b48bafdbed626906 | ecb6c2f3ad7f72a918ff06145248b08cb8dd11d6b4c131654963b0886f266d17 |
| project | tools/deploy_kcyellow_fix.py | 2e64828212f035749ee1d341dadb5807e1ea158ddcea7373f08e1e5d5d2ebd48 | 0be5fed9861cd71992d762063533d85537ab867cc4e71074f120f1b96158137d |
| project | tools/build_run3_balance.py | 8758f2282847455482a2e0dd74883be20ecfa3e6c293fde1e15800d2248d54a5 | 1389dddac7743c60b47fb647618d8e56600fc288f486dcd61001d1e3f360dea9 |
| project | launcher_nextgen/update_scope.py | не было | 904481a58fdf541daddf2238b6027ef251aa6dda2ca0cc7e4b21c642da8843b7 |
| project | launcher_nextgen/updater.py | 895edb058378fe724067b8d89f53ffcbb325d027f73ea61272bf486802ee39a3 | f3cb7e9db2b43ab61cd8426ac9467e3d815d2b584cf53546bcef8c940795d7f9 |
| project | launcher_nextgen/Fallout2_NextGen_Launcher.spec | b9cd287fc3fb7f7fc82069ebc50744d30b432dc552e7fcad637aa2a90827cdb0 | 829885b6f57d1188338864e79ce165f16f1c7f4f0e8a1f690d46d297c49d4fc2 |
| project | tools/publish_update.py | be87dc55a4b504cf49b6dd9c489cb2065de042934dfe55bd969aa512386917c8 | 3f6a6e7209c3324ad69f01d3fdcdc48674bff6258179622f55541118dbfc6ff2 |
| project | tools/release_staging.py | не было | 3bb27929c546e99233ce853db748a2ad256683e4730f609372a88a8407b2c1a5 |
| project | installer/setup_script.iss | 061e8e55d2645b87228449c0b7b881fcbef3ff536adef034258424db25755c90 | 204a5a236afbc27d310faf1a8e7e3f8fdfccd06a0c0deefab481fc316fceb6da |
| project | launcher_nextgen/checksums.json | a13caf848ec523c8e216ba40f252411f233cd0285d5a5bb325eee5b3eedd51b0 | de2edbf8af21d00f5f94ff1395ffc649df7de415a81830f40274bd000c6507bd |
| project | launcher_nextgen/version.json | не было | 854ba8b367bc818d7c3b447e97fea079c1c83c5c55310dbecc74cd6c5d84eefe |
| project | Fallout2_NextGen_Launcher.exe | a61d65b64e2d45bf0bea5105c957638f7dfdcc81d30822d7ac2e40b6e95ab35a | 68e8d356dd6c1c777c48fd74af34143f08e588ae05a0108c75d9589d494c9518 |
| project | dist/Fallout2_NextGen_Launcher.exe | a61d65b64e2d45bf0bea5105c957638f7dfdcc81d30822d7ac2e40b6e95ab35a | 68e8d356dd6c1c777c48fd74af34143f08e588ae05a0108c75d9589d494c9518 |
| project | installer/release_allowlist.json | не было | c14c8b05a4bb74518436b2a720e9c29e6863bfd98fd245de5bf4699fd597969f |
| project | release_baseline.json | 9c0be3893a6ccfadf93306b843015879d8df6109f18bd889eeb1ff5254194c59 | 19463cab6adf8a9b119bece57297ac83d87776ee8bf22c1affa37fee07e49632 |
| project | tools/test_release_stage.py | не было | 5be9ddde92bbc3fd98d059ba76ac97bcb06acb42ee41891880ae3ee609a2e5e5 |
| project | tools/test_update_signatures.py | 1248c4c3a275c77b1c01bffdd6281dc1d7262e6758d4ff266356b0841c656bad | ad1b55c8d2db3a1fe141d4f929906d2193169270428e635c307cd0e49a64f2f8 |
| project | installer/release_defaults/Fallout2_Gameplay/ddraw.ini | не было | fbe46ec6c59913db59db7e5b71e8161e8199ba702beb380c53afbd9cf330ee29 |
| project | installer/release_defaults/Fallout2_Gameplay/f2_res.ini | не было | 0a65fcfa2ae8b4285c213d7dd3d09d7432bd9f960d0dd132b4ed08aa8d0b7a22 |
| project | installer/release_defaults/Fallout2_Gameplay/fallout2.cfg | не было | 0f87c099a4ee66977fe86742beb001d643e9bee8d908d695171ffc8c95634070 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/AmmoGlovz.ini | не было | 74280fcf08e76b58707cbfd8e32724b5d1abae792ee988490c9d54b4571bfdeb |
| project | installer/release_defaults/Fallout2_Gameplay/mods/AmmoYAAM.ini | не было | ae360dd2419764f80912c48367d9655306ca9b3b186444cf11e93a685ac6210b |
| project | installer/release_defaults/Fallout2_Gameplay/mods/companion_revive.ini | не было | 56cd63953714d1d712ad584dc18a7f9ab4bd4cbc4d207702e876b2f41e269249 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/dynamic_theft.ini | не было | ca1f5966f572c73d3a1bc34025d3184d483860211bdddb76974c8009d5a28506 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/elevators.ini | не было | 8b3f7bb53a1d96c5810e71c0d7b891b873ac85a8ab7f6e58d57efc9556e6d8b7 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/fo2tweaks.ini | не было | 1019ef2e18f0bca83f5d8a4a3fc684cff498165902358f7f0aca83e51c3b8d93 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/foxx_rebuild_tribute.ini | не было | 456100dd24f6c4aaae60e72bbd02cfccde408a481ae99656e403db9f74c86ee6 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/gl_highlighting.ini | не было | e61b2707c02c69d20014e0dc95c8f93c1fd5c5e4ba377a9fb16baa1321a38cc7 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/gl_laststand.ini | не было | 2d7ea28b2770c31707becbad5cc24326d581d93af36540ff7928e9bbf3a25a23 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/gl_map_blur_fx.ini | не было | e0052f1154e2a441b5688cb37bee7d9e231f4ea27d659a5df0101702630441ad |
| project | installer/release_defaults/Fallout2_Gameplay/mods/gl_qol_interface.ini | не было | 07e83d4ad29842943a1f03b5331b71388829fe4c5f63b7543b3eaa0dbe0af218 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/InventoryFilter.dat/InvenFilter.ini | не было | 73ae406c56b8958c0ba1596da924988d0b300b3bd33fb5cb75513f5fa3f52b4f |
| project | installer/release_defaults/Fallout2_Gameplay/mods/npc_variety.ini | не было | 849c044242dec1d30e61c38648245cac1347b1e11df2804f2638b47fd8b9a6e6 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/npcarmor.ini | не было | e3caeae69a25c43b840fe06a6dd1b996e6bc9fea8fc6d627f4d94b2c1cbde088 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/party_orders.ini | не было | e1ea5e2f460b76a1742186af3da2e620ec75be31b6b95a7688499a79bc4c0226 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/rpg_balance_2026.ini | не было | cda971d7f7c66b768de7aead776db57d41b42babc6db2933c9a37da161b8f07e |
| project | installer/release_defaults/Fallout2_Gameplay/mods/rpu.ini | не было | 0191462a6614b294bff5bb7ca7426e9a7a330e2132b353a19e742dbde43b27bd |
| project | installer/release_defaults/Fallout2_Gameplay/mods/sfall-mods.ini | не было | 0e6c9d6b45784574fd91941d355d08f6ad9e1d4595145f3486f4474c3231ae0d |
| project | installer/release_defaults/Fallout2_Gameplay/mods/smooth_arrow.ini | не было | 5c188afa93b461783fb82692bf53546e121424235204e8ad65957a47f3860327 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/survival_rest.ini | не было | 308f83763ee6c70a52328b939e9c5ffb9886b1ada9c3d3e808160d2b9cd63f51 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/tactical_encounters.ini | не было | 3d694e95291b97280bab51a61340a72c1fe53396e35bb6864f36af1d59270610 |
| project | installer/release_defaults/Fallout2_Gameplay/mods/upu.ini | не было | 9e55b758d73d22b0eb6f252cd5b3dfe5d276cccc09c036713232b8408ee7636d |
| project | installer/release_defaults/Fallout2_Gameplay/mods/wasteland_voices.ini | не было | d9f62cd1963fe0a0b4499d322156e12552d76c700b3cdaa153baffb498f87503 |
| project | installer/release_defaults/Fallout2_HD/ddraw.ini | не было | fa2f0594b1aad02eed8f1bd8cd80344dc855d2e9d9524d63d8f5b4fa33479f89 |
| project | installer/release_defaults/Fallout2_HD/f2_res.ini | не было | 0a65fcfa2ae8b4285c213d7dd3d09d7432bd9f960d0dd132b4ed08aa8d0b7a22 |
| project | installer/release_defaults/Fallout2_HD/fallout2.cfg | не было | 0328a7e6c560575ea5d16b31fe97fccb9039949aa2b131e0ac42d7d05720cc82 |
| project | installer/release_defaults/Fallout2_HD/mods/elevators.ini | не было | 8b3f7bb53a1d96c5810e71c0d7b891b873ac85a8ab7f6e58d57efc9556e6d8b7 |
| project | installer/release_defaults/Fallout2_HD/mods/fo2tweaks.ini | не было | f152838518da136113039bdef92297367fe0525a7cbf99b387a977417913eafe |
| project | installer/release_defaults/Fallout2_HD/mods/foxx_rebuild_tribute.ini | не было | 456100dd24f6c4aaae60e72bbd02cfccde408a481ae99656e403db9f74c86ee6 |
| project | installer/release_defaults/Fallout2_HD/mods/gl_highlighting.ini | не было | e711a19072ea03c0f832dbdab1cb1b42797df18b3f18e7a45993681c2e265a8c |
| project | installer/release_defaults/Fallout2_HD/mods/gl_laststand.ini | не было | 2272dbaf53b2f98af5aee40afdb42c4cfbc2c6cb0c9fa058e52f441420c5d1a4 |
| project | installer/release_defaults/Fallout2_HD/mods/gl_map_blur_fx.ini | не было | e0052f1154e2a441b5688cb37bee7d9e231f4ea27d659a5df0101702630441ad |
| project | installer/release_defaults/Fallout2_HD/mods/gl_qol_interface.ini | не было | 07e83d4ad29842943a1f03b5331b71388829fe4c5f63b7543b3eaa0dbe0af218 |
| project | installer/release_defaults/Fallout2_HD/mods/InventoryFilter.dat/InvenFilter.ini | не было | 73ae406c56b8958c0ba1596da924988d0b300b3bd33fb5cb75513f5fa3f52b4f |
| project | installer/release_defaults/Fallout2_HD/mods/npcarmor.ini | не было | e3caeae69a25c43b840fe06a6dd1b996e6bc9fea8fc6d627f4d94b2c1cbde088 |
| project | installer/release_defaults/Fallout2_HD/mods/party_orders.ini | не было | e1ea5e2f460b76a1742186af3da2e620ec75be31b6b95a7688499a79bc4c0226 |
| project | installer/release_defaults/Fallout2_HD/mods/rpu.ini | не было | 0191462a6614b294bff5bb7ca7426e9a7a330e2132b353a19e742dbde43b27bd |
| project | installer/release_defaults/Fallout2_HD/mods/sfall-mods.ini | не было | 0e6c9d6b45784574fd91941d355d08f6ad9e1d4595145f3486f4474c3231ae0d |
| project | installer/release_defaults/Fallout2_HD/mods/upu.ini | не было | 9e55b758d73d22b0eb6f252cd5b3dfe5d276cccc09c036713232b8408ee7636d |
| project | installer/info_before_ru.txt | 28b9d93ca126ffc9862295252d2a6ecbc331dd1cabe28a02ac40cd7d8e27ef2b | 001b6e4cc8e78c44b518c414b8eaf10aa331f041c0954653cf865fbd40af1e44 |
| project | installer/info_before_en.txt | 7197b5f678a069e98b47e4c143309e9c1ed3c7b81555a2cdd95c329c7de27d7a | f4128fb4861b06e92a108382b94cc57f30d9e85639c2f575bd956a3122bbb1f9 |
| project | installer/release_defaults/balance_presets/baseline_verified/ddraw.ini | не было | b8b97ed8e7aa843ded13585275ab7d6751b875a87d53ff6be1942877512d8ffa |
| project | installer/release_defaults/balance_presets/rework_2026/ddraw.ini | не было | 92f6bffa9d051b79b432705415c9e2035a2d34c8bbbb059ee66b6db70e5274cb |
| installed | Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat | 355c9e437de04f2902ad766e0cd452236e644397ee270c0dd866e24c62fad1b0 | 74d2250f4d361b13c4807cd39ab3a0d7adfcf6f667d333892f95d42892b10a18 |
| installed | launcher_nextgen/main.py | 47d7f444f0115b9c6b05d1ec2660f0cc55b6615f1e0286468b839d0603266d45 | 1f498cedf8c4ff9f360db655687354b2442920068c5d9bdfac4cefeaea37d448 |
| installed | launcher_nextgen/ui/js/app.js | c0653cf0b0debba6891670c052a6aab41857c1c3b64c25bdce6c10b08a234d4f | 4713098be8c03f9854aaeb3ed637225b68fa9ac3349168040eb51cd6e7d0244e |
| installed | launcher_nextgen/ui/index.html | 2e0bc39354158f643eab2bb0a950d42c77051a4c203b4f14dca68950a5309df1 | e985df3386ad9d707d1dc1b472b7e9cbb35a4a20ade1b59cefe4765090519ca7 |
| installed | launcher_nextgen/ui/js/i18n.js | b82280e0ad737e84459df593592fe41b515258c3fc909e1f1caf5fcd21e35a34 | 6ecdf3decde8057cc921d9c353091de685bab7a57b19b15f9fc4f207bc4c21ee |
| installed | Fallout2_Gameplay/mods/turn07_gameplay_fixes.dat | не было | e1fb83081109bec26b55a4644bbe75f05026b7c2e62517e6b7fe0060a3944c78 |
| installed | Fallout2_HD/mods/turn07_hd_common_fixes.dat | не было | 624b8e09215ad066fd6798c324c8acd7432dff751b92c099dec7e5b36b90ac02 |
| installed | launcher_nextgen/update_scope.py | не было | 904481a58fdf541daddf2238b6027ef251aa6dda2ca0cc7e4b21c642da8843b7 |
| installed | launcher_nextgen/updater.py | не было | f3cb7e9db2b43ab61cd8426ac9467e3d815d2b584cf53546bcef8c940795d7f9 |
| installed | Fallout2_Gameplay/mods/mods_order.txt | a5e41f32305737aea94e28a2d43bdb628b7d5cf6162715aa6d56b2b048bba9a6 | 068837f73cdad6434d707618f2ac9a2d0bfdcdf0d6c8129283ab77b91819f974 |
| installed | Fallout2_HD/mods/mods_order.txt | c9844bf571a7039d7e4b0395960c31509b36f4919343f1ed222cb3e45c18215a | cf5c2ca66040dd2d61d8506b7a3bd6ae4d0d7607285ac8324c825e216ac008ec |
| installed | checksums.json | a13caf848ec523c8e216ba40f252411f233cd0285d5a5bb325eee5b3eedd51b0 | de2edbf8af21d00f5f94ff1395ffc649df7de415a81830f40274bd000c6507bd |
| installed | Fallout2_NextGen_Launcher.exe | a61d65b64e2d45bf0bea5105c957638f7dfdcc81d30822d7ac2e40b6e95ab35a | 68e8d356dd6c1c777c48fd74af34143f08e588ae05a0108c75d9589d494c9518 |

Временная рабочая папка PyInstaller удалена после сверки контрольных сумм финального EXE (131 542 662 Б). Нет полной игровой копии и нет публичного релиза.
