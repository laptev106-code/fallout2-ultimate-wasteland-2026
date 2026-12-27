# UWE 1.1.1 — независимый предрелизный аудит DOT (turn_15)
Дата: 18.12.2026. Только статическое чтение. Шесть независимых проходов внутри Dot.  
Мастер M = `E:\FALLOUT Ult pjt`; живой профиль L = `E:\Games\Fallout2_Ultimate`; S = `M\installer\release_stage`; D = `E:\Projects\Fallout2_Dist\UWE_1.1.1`.

## 1. Вердикт
* **CONDITIONAL GO для тестового Setup**, только для изолированной чистой Windows 10/11 x64 и с оговоркой, что это RC для QA, а не релиз. Фактически Setup уже собран 18:46; повторять сборку только по причине старого отчёта не требуется. Условие перед новым тестовым Setup: устранить P1 упаковки/запуска ниже, переутвердить хеши и оставить существующий RC как контрольный экземпляр.
* **NO-GO для публичного релиза**: есть реальные ошибки в последнем игровом журнале, непроверенная установка/миграция, проблемы поведения лаунчера и зависимости чистой системы. Отсутствие ошибок хешей не доказывает полноценную работоспособность. Не подтверждены чистая VM, фактическое распакованное содержимое Setup и боевой/квестовый рантайм.
* **P0 доказанных разрывов состава/хешей нет**. Не путать запрет публичного выпуска с доказанным блокером компиляции Setup. Ни один файл игры/установщика/реестра/сейвов не изменялся, ничего не запускалось и не публиковалось.

| Ворота | Результат | Ограничение |
|---|---|---|
| G1 | PASS для реально включённого EXE | WebView2, чистый ПК, устаревшие дубли |
| G2 | PASS 2900/2900; 135/135 | Setup payload не извлекался; настройки живого корня и staging различаются осознанно/частично устарели |
| G3 | CONDITIONAL GO | архитектура, тихая установка, права и миграция |
| G4 | CONDITIONAL / NO-GO public | логи Gameplay, аудио/женские LipTag, потребность CE в VC++ |
| G5 | CONDITIONAL | матрица статических хуков и проверка победителей VFS; выполнение сFall не проверялось |
| G6 | CONDITIONAL | безопасный отказ подписи статически; восстановление/миграция конфигурации требуют исправления |
| G7 | CONDITIONAL | x64/Win10+, WebView2, VC++ для CE; в документах остались пути автора |
| G8 | RC CONDITIONAL GO / публичный NO-GO | обязательная ручная приёмка |

## 2. Таблица дефектов и рисков (по критичности)
| ID | Приоритет / ворота | Доказательство | Последствие / точный план исправления |
|---|---|---|---|
| D-01 | P1 G4/G5 | L\Fallout2_Gameplay\sfall-log.txt, SHA `ae5e91705b3a105183dd1389dc5463842e2c5bc7ca6f034dfaf641906acbd0ed`, 17.12 20:19:06, 34 строки `Script Error: scripts\gl_combat_ballistics.int: opcode critter_state - obj is NULL` (1120–1122, 1150–52, 1187–89, 1203–05, 1270–72, 1292–94, 1380–82, 1462–64, 1540–42, 1642–44, 2101–04). Текущий DAT 17.12 13:57:12, то есть предшествует журналу. | Реально наблюдавшиеся ошибки скрипта в бою, точная причина и эффект каждого вызова не установлены. В M\standalone_mods\combat_ballistics\scripts\gl_combat_ballistics.ssl проверить refs источника/цели/преграды перед `is_critter_dead/prone` (1492–1504, 1532–1546, 1570–76, 1647–50, 1795–1808); define_lite.h:430–431 разворачивает их в critter_state. INT lof3_party 0xFC5A и lof3_hostile 0xFA56 содержат условные переходы между операндами OR: не объявлять eager OR доказанной причиной. Инструментировать #27/#2/#5/hover, проверить раздельные guards, воспроизвести на изолированной копии; добиться 0 ошибок в журнале без изменения баланса. |
| D-02 | P1 G6 | M\launcher_nextgen\main.py:65–68, 1324–1330, 1543–1558; 644–651. Старые prefs JSON поверх `read_config()` применяются обоим профилям; music/sounds/speech форсируются в 1. | При миграции могут потеряться индивидуальные параметры и выключенный звук. На текущем ПК значения совпадают, не доказано фактическое повреждение. Отделить guard-ключи от игровых предпочтений, сохранять значения каждого INI; менять только явно выбранные пользователем настройки, тест отката. |
| D-03 | P1 G6 | main.py:2681 создаёт LauncherBridge до try:2697; _sync_saved_drs:119–122 -> updater.py:555–556; шаблоны миграции 623–628,675–689. | Битый JSON/невалидный INI/отсутствие шаблона могут прервать старт до UI. Локально обработать parse/IO errors, сохранить повреждённый файл, восстановить безопасные defaults только с осознанным отказом; проверить повреждённые/отсутствующие настройки и отказ записи. Непроверено в рантайме. |
| D-04 | P1 G3/G7 | M\installer\setup_script.iss:71–72: PrivilegesRequired=lowest, ArchitecturesInstallIn64BitMode=x64compatible, нет ArchitecturesAllowed и MinVersion. Setup PE32 machine 0x14c; обязательный Launcher PE32+ 0x8664. | На x86 Windows или неподдерживаемой старой ОС может установиться неработающий продукт. Установить ArchitecturesAllowed=x64compatible, явный MinVersion=10.0 (уточнить поддерживаемые сборки), проверить Win10/11 x64; ARM64 отдельно, не обещать без теста. |
| D-05 | P1 G3 | setup_script.iss:378,390 обычный MsgBox в NextButtonClick. Inno вызывает событие и в silent; PrepareToInstall:363–368 уже запрещает нулевую комплектацию. | /VERYSILENT /SUPPRESSMSGBOXES может зависнуть на пользовательском MsgBox. При WizardSilent не выводить интерактивные окна, результат ошибки возвращать из PrepareToInstall либо SuppressibleMsgBox; проверить нулевой выбор, Program Files, коды выхода. |
| D-06 | P1 G3/G7 | setup_script.iss:335–341 выбирает D: по DirExists, иначе {sd}\Games; :71 lowest. | D: может быть недоступен на запись, системный диск тоже ограничен ACL. Проверять доступность каталога/место и предложить пользовательский путь, не требуя администратора без причины. Проверить чистую учетку без прав администратора, недоступный D:, мало места. |
| D-07 | P1 G1/G3/G7 | setup_script.iss:343–361 WebView2 только предупреждение и подавление при WizardSilent; main.py:2633–2650,2778–2826 требует edgechromium. | На Windows без Runtime установка формально успешна, лаунчер не откроется. Явная проверка/понятный отказ или согласованная офлайн-поставка официального Evergreen Runtime, инструкция и код выхода silent; не скачивать автоматически без решения. |
| D-08 | P1 G4/G7 | L\Fallout2_HD\fallout2-ce.exe SHA `fbc59df6a4eef2c516b56538db3eb16131efc9ee77d8616faf8328f36979ea01` PE imports MSVCP140.dll/VCRUNTIME140.dll/VCRUNTIME140_1.dll + 11 api-ms-win-crt-*; рядом эти VC CRT не поставляются. | Дополнительный CE-движок может не запуститься на чистой системе. Декларировать/проверить Microsoft VC++ x64 redist или легально поставляемый runtime. Dustlight/классика отдельные движки; не считать, что CE обязательный для дефолта. |
| D-09 | P1 G4 | GP sfall-log.txt:617,622,627 Couldn't open SOUND\russian\SPEECH\hakun\HAK001.ACM/HAK014.ACM/HAK001A.ACM; 617–629 lips_make_speech/soundLoad failure. Файлы ACM/LIP найдены в upu_russian_sound.dat под sound\speech\hakun (ACM offsets 11436484/12986911/11523344). | Русская озвучка Hakunin локализованным путём не загрузилась в записанном запуске. Проследить порядок поиска, RU/RU, RU/EN, EN/RU, EN/EN, не копировать звук механически; подтвердить восстановление существующей корректной озвучки. |
| D-10 | P1 G4 (условный) | HD EN female dcmom/fclaocho/gcbrain/schenry содержит 193 дополнительных LipTag (55/52/61/25); примеры MOM46/LAO1/BRAIN31/HENRY10 не найдены в HD архивах и loose sound. | Риск отсутствующих фонем/звука в соответствующих ветках; проверка появления в игре обязательна. Сопоставить весь набор тегов с аудио и логикой веток, восстановить правильные записи или снять ошибочные теги, не копировать тексты/голоса между профилями. Не доказано, что 193 тега реально достижимы. |
| D-11 | P1/P2 G3 | setup_script.iss нет [InstallDelete]; update_scope.py:19–28 определяет установленные профили по маркерам файлов, а не выбору нового Setup. | Full→HD-only при обновлении оставляет GP, и launcher может видеть его. Безопасное сохранение профиля допустимо, но не обещать его удаление; явно описать поведение, если потребуется удалить — только управляемые файлы с отдельным согласием, сейвы/настройки сохранять. |
| D-12 | P1 текущая живая игра / G5 | S\files.iss:21,24,33 rework_2026 актуален в поставке, но L\balance_presets\rework_2026\ecco_config\misc.ini, mods\dynamic_theft.ini, sfall\perks.ini старые (см. таблицу расхождений). | Применение старого пресета в текущей живой игре может вернуть ранние конфиги. Для новой установки staging уже содержит исправленные шаблоны; проверить обновление, миграцию и переключение туда/обратно, синхронизировать живые пресеты отдельно при разрешении. |
| D-13 | P2 G1 | M\Fallout2_NextGen_Launcher.exe 17:34, M\launcher_nextgen\dist\... 18:08 отличаются от реально поставляемого M\dist\... 18:23. Живые loose main.py/updater.py старые. | Риск ручного выбора старого EXE из неверного корня; рабочий Setup выбирает правильный. Назначить один каноничный артефакт сборки, прочие явно маркировать историческими; сверить source mirrors. |
| D-14 | P2 G6 | main.py:699–718: HD выбирает dustlight.exe либо fallout2.exe, если выбранный отсутствует, ошибка; CE не является fallback. | При повреждении выбранного файла не переключается на имеющийся другой. Сделать явный безопасный порядок и показать пользователю выбранный движок, не смешивать профили. |
| D-15 | P2 G6 | app.js:1477–1483 quickSaveChanged сброшен до подтверждения записи; index.html:579–580 и i18n.js:283–284 «F5», ddraw.ini:1049 «F6». | Ошибка записи может сохранить ложное состояние UI; обозначение клавиши неоднозначно. Сброс dirty только после успеха; согласовать подсказки после проверки фактической клавиши в обоих движках. |
| D-16 | P2 G2/G5 | M\ecco_config\barter.ini SHA 61706d69... против L/stage cb049771...; loot.ini f0d0ca3b... против L/stage 1764ef70... . | Мастер отстаёт от реально включённых цен/лут-конфигурации; текущая поставка корректно берёт L. Свести источник правды, не менять реальные балансные значения без проверки. |
| D-17 | P2 G2/G7 | S\files.iss:307 qa_dyn_blk.dat SHA `0c92afad73429018f086ed7d0bd44eb8634e60d1cae24d01b1f8ea31a3b5821c` (17 479 Б) не активен FIX-188. ENGINE_AUDIT_PROTOCOL.md:85, FALLOUT_LORE_CANON.md:5–14, MASTER_CHANGELOG.md:5–14, PROJECT_MAP.md:319–321 содержат dev-пути/ссылки. | Неактивный архив и внутренние документы/ссылки увеличивают шум и раскрывают локальные пути. Оставить только нужные игровые руководства и чистые release-notes, исключить orphan после подтверждения, не удалять работающие qa-архивы по имени. |
| D-18 | P2 G3 | info_after_ru.txt:18 / en:20: 135 на все установки, но main.py:2191–2198,2216 фильтрует отсутствующие профили. | Путаница при установке только Gameplay/HD; написать до 135 (78 GP, 57 HD), динамическая проверка. |
| D-20 | P2 G5 | L\Fallout2_Gameplay\mods\companion_revive.ini:1 — Medicine V2 в комментарии при фактической V3; main.py:1313 сообщение для устаревшего ключа survivalMedicineRevive тоже V2. | Путаница в названиях; исправить только текст, встроенная карточка V3 уже актуальна, не менять механику. |
| D-21 | P2 G5 (условный) | tools/switch_balance_preset.py:19,24+ whitelist INI и защита DAT; baseline_verified меняет CRITICALS.enable_tweaks/DAMAGE.enabled/AI.called_tweaks, а gl_pbs_critical_table.ssl:434–436 требует oldTweaks AND DAMAGE.enabled. | Если вручную применить baseline проекцию, новые aimed-limb crit выключаются даже при AimedLimbCritTableEnabled=1. Это может быть сознательным выбором baseline, не доказанная регрессия; определить семантику и явно тестировать оба пресета. Не копировать старый DAT целиком. |
| D-22 | Предупреждение G4 | resurrection_interface.dat в обоих профилях, каталог offset 730151: art\\intrface\\hr_ifacerht2.frm > art\\intrface\\hr_iface_800.frm. Оба архива отключены. | При включении потенциальный bsearch miss. Не активировать в релизе; при возвращении модуля пересортировать каталог и проверить. |
| D-19 | Предупреждение G7 | Setup security directory 0x198=(0,0), Launcher 0x1a8=(0,0); SHA256SUMS совпали. | Оба неподписанные PE — хеши подтверждают целостность, не издателя. Для публичного выпуска решить стратегию доверия/SmartScreen, документировать отсутствие Authenticode. Права на распространение оригинальных ресурсов/сторонних модов и документации отдельная непроверенная предпосылка; юридическое разрешение этим аудитом не устанавливается. |

## 3. G1 — копии EXE и CArchive
| Путь | Время | Размер (байты) | SHA-256 | CArchive / UI / версия |
|---|---|---:|---|---|
| M\Fallout2_NextGen_Launcher.exe | 18.12 17:34 | 127354735 | df791af45b96419056054c6ee871017581bda001da0b75c08ba4c4e6af670b6b | 263 записи с PYZ (262 без PYZ), 108/112 UI, 1.1.1, старый |
| M\launcher_nextgen\dist\Fallout2_NextGen_Launcher.exe | 18.12 18:08 | 126324372 | 02ca9716aea749de992a58282292f8d4e48b0d95aa667f9d0c52832bcbddcac3 | 220 (219 без PYZ), 109/112 UI, 1.1.1, старый |
| M\dist\Fallout2_NextGen_Launcher.exe | 18.12 18:23 | 126328494 | d738ea5419fff3339f9a122bf3c77d2ec0567ee772f05d1b625c36c29ae86365 | 220 (219 без PYZ), 112/112 UI, 1.1.1, источник Setup |
| L\Fallout2_NextGen_Launcher.exe | 18.12 18:23 | 126328494 | d738ea5419fff3339f9a122bf3c77d2ec0567ee772f05d1b625c36c29ae86365 | совпадает |
| M\Agent_Bridge\Turn07\Integration\launcher_dist\... | 17.12 01:37 | 123720859 | 68e8d356dd6c1c777c48fd74af34143f08e588ae05a0108c75d9589d494c9518 | 256, 1.1.0, архив |
| M\Agent_Bridge\Turn08\LauncherFinal\dist\... | 17.12 02:24 | 122687837 | 46c38d247d84bd8c7c2e3bc65dbd22a2623cba5ee73009e744f1fec6bd4b88c5 | 213, 1.1.0, архив |
| M\_old_files\launchers\Fallout2_NextGen_Launcher.exe | 19.11 20:05 | 5628626 | ec71bb342cf1ae94073f2b88edb88ddfcc6b4c3d7395e63bae915e3517eb2896 | 14, исторический onedir, версии PE нет |

S — не физическая копия всех файлов, а манифест источников. S\files.iss:2759, manifest.json:10896 и allowlist:2726 указывают именно M\dist\... SHA d738..., поэтому старый EXE не попадает в текущую сборку по этим источникам. Отдельных EXE в installer/release_stage нет.

Прямой разбор CArchive/PYZ: последние 112/112 UI-ресурсов, в том числе index/app/i18n/mods_data и постеры, byte-identical мастеру и зеркалу L. Скомпилированный main/updater и модули сопоставлены структурно (co_code, recursive co_consts, args/flags/names; исключены filename, line metadata и marshal ref differences). Актуальный master main.py SHA 24951156d3d3d80725677381c0ece3cb6830e5f589873a1383d8bcd48a9d8794, updater.py SHA 9d028777c52b5ced227061d5f354352a5c8fb31f723f58469906cf778e3c85bf. Loose L main 4c2f8aaf667f8cce9478638822d979fa91d438face37b1cd4f531dea6c3d7f55, updater f3cb7e9db2b43ab61cd8426ac9467e3d815d2b584cf53546bcef8c940795d7f9. Frozen EXE импортирует встроенный updater/main, UI из _MEIPASS (main.py:30–33,2684–2689); loose дрейф не является доказательством stale EXE. update_manifest_auth.py в loose L отсутствует, встроенный актуален.

Выпало 43 записи = 42 API-set DLL + ucrtbase.dll (не 43 api-ms-win DLL). Python313.dll, VCRUNTIME140.dll/VCRUNTIME140_1.dll сохранились; таблицы импорта/отложенного импорта 39 PE-объектов: 21 системная DLL присутствует на хосте, 15 API-set contracts, очевидного отсутствующего стороннего модуля не выявлено. UCRT встроен в Windows 10/11, поэтому отсутствие прежних локальных копий не является доказанным дефектом. Новые TOC 18:07–18:08 не содержат старых API-set/UCRT, точный источник/причина изменения старого TOC не установлен. НЕ ПРОВЕРЕНО В РАНТАЙМЕ. 

## 4. G2 — текущие хеши, staging и состав
Снимок источников 18:25:23, а не 17:34. Проверены 2900/2900 реальных файлов, 6 274 634 227 байт; манифесты совпали по пути, SHA, размеру. 3130 уникальных фактических файлов прочитаны при сравнении с live, 2886 идентичных, 14 отличий ниже. В текущих источниках нет мtime позже stage; 135/135 checksums.json live, stage; 4 case-only различия путей, два voice_variants штатные.
 
| Артефакт | SHA-256 | Примечание |
|---|---|---|
| M\installer\release_allowlist.json | 5f00e0471e5094a61db91df89df267567838e0f9e9e85f15ce3bd1c02e59eb89 | 2900 записей |
| S\manifest.json | 6a2f50ef5ed845a899928194fabc3277cec94a293ee09df8926d916755530d18 | version game/launcher 1.1.1, allowlist_sha совпал |
| S\files.iss | 31f3a7cba7d3f1850763922cc22a76a180918c54080a832b00a5edea513c4481 | 2900 источников, 1412 GP / 1336 HD / 152 launcher |
| M\launcher_nextgen\checksums.json и L\checksums.json | 664620312a30dcd5cee8723261847c38b2a8ce691823ef536e19bab3268cea5e | 135 записей, полное совпадение |
| M\release_baseline.json и S\release_baseline.json | 5b682283937a8df3889ab5f35e0a2b805b9902033bceb69c642b7250735bcb75 | равны; 1.1.0/2893 валидных, 7 новых и 21 изменённый хеш по stage; не затёрты |
| M\launcher_nextgen\version.json и L\version.json | e9ba449c55f0fabcba192ede8a84005281e558b7e12e883cec04c2b75789b694 | 1.1.1 |
| M\installer\setup_script.iss | 52965576f5fb526ffe61c630925a8ec82d992073d5250bfe3de78fbdd485477e | source |

Реальный текущий дистрибутив: D, PE-версия Setup 1.1.1.194. Все 3 SHA256SUMS записи подтверждены чтением файлов (двойная проверка Setup/BIN). Физическое распакованное содержимое не проверено.
| Файл D | Размер | SHA-256 |
|---|---:|---|
| Setup_Fallout2_Ultimate_2026.exe | 5483075 | 475dda5ac350159329b373e076a34c26d0022e009ec63c89f3b553f12b80d44f |
| Setup_Fallout2_Ultimate_2026-1.bin | 4983504728 | fec5d4a090aa82052c1cab430178879e8adcdc17e5fcf8f3a1c632448df57e61 |
| README_RU_EN.txt | 4626 | ddd0254815b0c282f0bd137e356c931c5abdf45dd625887b720449c1e1c3f3bf |

14 расхождений stage→live, включая допустимые проекции персональных INI, корректировки устаревших живых пресетов и свежие master docs. Ни одно не является несоответствием source→manifest.
| files.iss строка | Path | Stage→Live SHA prefix |
|---:|---|---|
| 2 | balance_presets/baseline_verified/ddraw.ini | b8b97ed8e7aa→235ab0352091 |
| 17 | balance_presets/rework_2026/ddraw.ini | 92f6bffa9d05→475b8d8100ff |
| 21 | rework_2026/ecco_config/misc.ini | 141a16a8fbdc→7919c7df9528 |
| 24 | rework_2026/mods/dynamic_theft.ini | 1c685ec85d50→ca1f5966f572 |
| 33 | rework_2026/sfall/perks.ini | c59770f80580→52908b3f8504 |
| 122 | GP/ddraw.ini | fbe46ec6c599→4bd0a0011421 |
| 129 | GP/f2_res.ini | b15ddcdafd6c→26bf413a9de1 |
| 131 | GP/fallout2.cfg | 0f87c099a4ee→b939ef3a28fe |
| 256 | GP/mods/gl_highlighting.ini | 4034ddb1761e→b0f68bdba376 |
| 1473 | HD/ddraw.ini | fa2f0594b1aa→83d0e5b560dd |
| 1480 | HD/fallout2.cfg | f257110b1c4d→2c4723b2225c |
| 1615 | HD/mods/gl_highlighting.ini | e10df6af168e→9bfe33ef060f |
| 2897 | MASTER_CHANGELOG.md | 33df1655157f→07c24fd0ea06 |
| 2898 | PRODUCT.md | 90a1587fd274→3ac977466826 |

Ключевые текущие GP FIX-183..193 хеши (проверены live==источник/manifest):
| Path GP | Bytes | SHA-256 |
|---|---:|---|
| mods/combat_ballistics.dat | 98512 | b71c17aabf0b676d0f616029b121cb498125e0625387b3f3a1dea6174732ed0a |
| mods/combat_ballistics.ini | 3944 | 76651fc610814c7ccbf8f1f30f361e73c29cecd20e51e8f69ce68b328365e07d |
| mods/companion_revive.ini | 1005 | 1c056e8e53b2e9196849506e4f0deaaecc249d2ce0ff1b8be72a857686e46ed4 |
| mods/dynamic_theft.dat | 25592 | d9fa7f5a16be7d065bd655630b14f22d043801cb92d17403ea3a61430cb4b8e3 |
| mods/dynamic_theft.ini | 2756 | 1c685ec85d506911c9a93d647e90631bc87c05eb288cdb6a209fc0a868161a53 |
| mods/ecco_top_compat.dat | 270732 | 3d1f37b88171983cf1b3ab0052619e0979588ddf0f191f493d0d633946384ab4 |
| mods/mods_order.txt | 2042 | 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f |
| mods/party_equip.dat | 4971 | daba93fbb0c32a29d46e7e6fb1355649eec10c527987d718a3b4ec94851d5492 |
| mods/party_equip.ini | 700 | 3876e6bab9ee510beb434d182c2f9d24e0abcc8194c8092a728a612d286486a4 |
| mods/qa_medicine_nagor_revive.dat | 56501 | 2d45959e70267da0efcd9d75010b9ad352f127c957f5477f0333f86a186c7644 |
| mods/qa_phase4_input.dat | 4981 | f7645709d72beea7904700bb8a57c70a72fe090832273777fb31bbbb56b7a060 |
| ecco_config/barter.ini | 3191 | cb049771398ec6384046853dcd5e1c022b3963ef5e58d08ec9cf2eaed23d25c9 |
| ecco_config/combat.ini | 4316 | 17ccb14089ed1be2d87c36e543bad045fdafda6ad69a179dcf2706ef610e3ebe |
| ecco_config/loot.ini | 1782 | 1764ef7006bd5cb68191280aa7013d5fbf0f44cb6a98b0fd0d727991c778dd7f |
| ecco_config/misc.ini | 7361 | 141a16a8fbdc94dfb4258f6fbbe05d9cbff57a1c5102a0aa12b96c3740dc9bc7 |
| sfall/perks.ini | 1560 | c59770f80580b188fc44c5d261cce7ab34a2f220d12ac328f96fd33f669813c6 |
| CHANGELOG_2026.txt | 23844 | e30c593c44a2e54091ba7233426dff542fbd1cace4fb786bc6b8b0998c11ed7f |

Сейвы, имена secret/.env/key/private cert, логи/дампы, бэкапы, build, Agent_Bridge не обнаружены в destinations. Секреты не читались; отсутствие назв. не доказывает отсутствие ключей внутри произвольного бинарника. Пять Docs (Fallout2_Manual, Fallout_Bible, Nearly Ultimate guide, RPU walkthrough EN/RU) предусмотрены allowlist; личные dev paths в shipped Markdown (D-17), а не реальные зависимости. 
## 5. G3 — статическая проверка установщика
Все четыре старых замечания turn_14 фактически устранены в текущем ISS/info: 127→135; NoProfile/CmpHelpNone согласованы с запретом нулевой комплектации (:135,146,165,176,363–368); D: fallback :335–341; описания Wasteland Voices больше не выделены как обязательные. Поправка к прежнему отчёту: официальный Inno Setup документирует вызов NextButtonClick даже в silent режиме (см. ссылки). 5 файлов успешно декодированы UTF-8 BOM, версия 1.1.1. Все изображения, иконки и источники files.iss существуют. Full 2900, GP-only 1564, HD-only 1488; size Full 6 274 634 227 B / GP 3 786 645 839 B / HD 2 746 295 668 B. 
- AppId стабилен :24, ярлыки per-user lowest :71, режимы :78–90, :105–112. [Run] :114–115 nowait postinstall skipifsilent — интерактивная финальная галочка запуска лаунчера, не игра; при /VERYSILENT запуск пропускается. Не запускалось.
- 44 персональных INI с onlyifdoesntexist uninsneveruninstall, в том числе GP/HD ddraw.ini, f2_res.ini, fallout2.cfg. SAVEGAME и launcher_config.json отсутствуют в источниках, [InstallDelete]/[UninstallDelete] нет. Это подтверждает намерение не стирать сейвы, но не поведение старых uninstall logs/обновления/аварийного прерывания. На Full→HD сохраняются существующие файлы GP.
- ISCC конфиг :51–57 LZMA2 ultra64, solid, отдельный process, DiskSpanning=yes, DiskSliceSize=max; существующая EXE+BIN пара подтверждена SHA. Inno native space check; дополнительный запас на распаковку не рассчитан отдельно. Никакой ISCC не запускался.
- В setup-script отсутствуют ограничения MinVersion/ArchitecturesAllowed (D04), проверка writable path (D06), а WebView2 не обязателен для успешного silent (D07). Это остаточные дефекты, не причина возвращать старый 17:34 EXE.

## 6. G4 — канон, VFS, архивы, локализация
1. GP mods_order 43 активных слоя SHA 2d0cea6a81633ba98973430cca36d4ed6bfaa61980c40b43f0cb73d7cffdf40f; HD 30 SHA cf5c2ca66040dd2d61d8506b7a3bd6ae4d0d7607285ac8324c825e216ac008ec. CRLF, без лишних CR, NUL/BOM, дублей или отсутствующих архивов. Четыре пути с расширением DAT являются действительными каталогами VFS: UI upscaled, pip timers, InventoryFilter, rpu_russian_uncensored (GP 1062/HD 1068 файлов). DATA/scripts и DATA/text отсутствуют. 
2. HD запрещённых EcCo и FIX183..193 DAT нет в живом order, allowlist и files.iss; 3 EXE HD включены. В модели победителей sFall отсутствуют gl_combat_ballistics, gl_party_equip, gl_dynamic_theft, gl_companion_revive, gl_uwe_travel_recovery и EcCo top globals. Общие acdog/acnagor/argarden byte-identical старым общим квестовым исправлениям HD, не перенос Medicine. HD gl_highlighting/gl_qol_interface в rpu_russian_uncensored отличаются от GP QA input. Не доказано фактическое исполнение VFS Dustlight.
3. Каталоги 48 GP DAT / 73 046 записей и 35 HD / 72 124 записи; свежие 13 GP /505 и 5 HD /407 полностью распакованы в памяти с проверкой zlib eof, size, offset, overlap и сортировки. 0 ошибок свежих. Отключённый resurrection_interface.dat обоих профилей: единственная инверсия (D22). Остальные архивы каталог проверен, не все 145170 payloads распакованы.
4. Свежие физические MSG: 1275 GP, 1248 HD, включая перекрытые слои. Эффективные MSG: GP 2911 (890 свежих), HD 2889 (873 свежих). Проверка русской CP1251, отсутствия BOM/non-ASCII UTF8 и структуры {ID}{LipTag}{Text}: 0 ошибок. Не доказывает идеальную художественную локализацию/достижимость каждого ID. Активные повторные ID vcrandal#113/vcskeeve#108 EN female одинаковые, старые конфликтующие версии перекрыты english_female_dialog_fix.dat. Legacy ncheli/ncpitbox#0 и female copies остаются (не переписывать слепо). Female-only ID: GP EN 10 пар, RU9; HD EN11 RU9. RU female ncheli нет соответствующего RU male, fallback неизвестен. Общие пустые male/female несовпадения tag newr1#465 made_man_name, vcrandal#146 low_iq_thank_you без совпадающего audio asset. Не объявлять каждое расхождение багом без проверки ветки.
5. HD english_female_dialog_fix.dat SHA 703ccdf88b58a07a815e5ee9676f84391c52436135766162caa3da260e492822: dcmom.msg offset112276 55 тегов, fclaocho offset223631 52, gcbrain offset262425 59 уникальных (61 строки), schenry offset873300 25, итого 193 строки/191 уникальный тег. Во всех регулярных/каталожных активных и неактивных HD архивах + DATA/SOUND 0 ACM/LIP соответствий. GP counterpart эти дополнительные теги очищены. D10 — доказанные отсутствующие ресурсы, не доказанное прохождение каждой ветки.
6. GP журнал содержит 34 ошибки криттеров D01 и три ошибки речи D09, HD существующий sfall-log/debug — 0 таких сообщений. Журналы не обновлялись. Не считать старый нулевой лог доказательством полностью чистой игры.
7. sFall обе DLL FileVersion5.1.5.1 SHA 6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22; f2_res4.1.8 SHA 2d3c52cf624b22958db7fa44e3db71c2d0478503da5ceb40f0636dea1202fb5a. DX9 d3dx9_31.dll/d3dx9_43.dll обе присутствуют (SHA e2065619fe6eb0034833b1dc0369deb4a6edc3110e38a1132eeafcf430c578a5/0b28546be22c71834501f7d7185ede5d79742457331c7ee09efc14490dd64f5f; exact import names подтверждены). HD Dustlight 0.9.4-beta SHA 4f62daebe63567eebf28a5c5f4602ad26d87fefd6dcdeb62f6c1d21df372f5ab; CE SHA fbc59df6a4eef2c516b56538db3eb16131efc9ee77d8616faf8328f36979ea01; FALLOUT2.EXE SHA b3b100fd6fe447bd187604ebb516edfbde767340c3695d22327227d33cac80ae. Dustlight x64 imports d3d11/D3DCOMPILER_47/Windows libs, no direct MSVC. CE external VC++ x64 dependencies D08. 

## 7. G5 — проверенные прямые регистрации sFall, переключатели и баланс
Метод: VFS-model 135 gl_/hs_ уникальных активных ресурсов и 1803 .int по широкому подсчёту (отдельный G4 подсчёт эффективных INT 1802 GP/1751 HD; разницу в одном входе GP не считать ошибкой без сведения фильтров). 15 фактических INT в текущих DAT побайтно совпали с найденными локальными compiled artifacts (ballistics3, party1, theft1, medicine 4/5, EcCo top4, input2); отдельные исходные barter/apcost без retained artifacts, не объявлять source-to-binary proof абсолютным. Direct literal register signature (normal 0x8262, spec 0x827d) из реальных INT; ниже все обнаруженные прямые регистрации, префиксы gl_ опущены, N=normal, S=spec, число в скобках — несколько sites; условные ветки могут отключать регистрацию. Не доказаны динамические регистрации либо фактический порядок возвратов в игре.

| Hook | Скрипты прямых регистраций |
|---|---|
| 0 | combat_ballistics S; g_grenades_tohit, pbs_hitchance_mod, rpg26, spray_settings N |
| 1 | g_molotov, molotov, pbs_sneak_attack, pbs_weapons |
| 2 | g_ammobox, pbs_apcost |
| 4 | g_no_drop_items_on_death, melee_gore_unlock, pbs_critter_loot, pbs_damage_mod, pbs_traps, pbs_weapons |
| 5 | combat_ballistics S, companion_revive S, rpg26 S, expforkill_mod, g_damage_mod, g_grenades_anywhere, g_knockback, k_wpnchk(2), pbs_critical_table(2), pbs_damage_mod, pbs_sneak_knockout, pbs_weapons, wv_core |
| 6 | companion_revive, expforkill_mod, g_hp_over_head, g_no_drop_items_on_death, pariah_fix, pbs_critter_loot, pbs_monster_parts, pbs_traps |
| 7 | combat_ballistics S, companion_revive N |
| 8 | car_charge_amount_fix, companion_revive S, dynamic_theft, g_hp_over_head, glasses, k_alcohl, pbs_apcost, pbs_healing_drugs, pbs_healing_skills, pbs_useobjon_sneak |
| 9 | dynamic_theft, glasses, invenfilter(2), pbs_apcost, throwing_bonus |
| 10 | invenfilter S+N, pbs_barter |
| 11 | pbs_traps |
| 16 | g_molotov, pbs_damage_mod, pbs_weapons, throwing_bonus |
| 17 | ammocost_mod, pbs_weapons |
| 18 | g_hp_over_head, glasses, k_alcohl, pbs_apcost, pbs_craft, pbs_traps, rpg26 |
| 19 | g_auto_cursor, g_highlighting, g_hp_over_head, g_keymap, g_map_hotkey, highlighting, invenfilter, p_party_orders, party_equip, pbs_craft, pbs_traps, qol_interface |
| 20 | g_auto_cursor, invenfilter(2), pbs_craft, qol_interface, smooth_arrow |
| 21 | companion_revive S, g_healing_revision, pbs_healing_skills |
| 22 | dynamic_theft N, pbs_steal S |
| 24 | dynamic_theft, glasses, highlighting, invenfilter(2), npcarmor, pbs_apcost, pbs_healing_skills |
| 25/26 | npcarmor |
| 27 | combat_ballistics, companion_revive, g_ap_rollover, g_grenades_anywhere, g_hp_over_head, g_modoc_brahmin, highlighting, laststand, pbs_apcost, pbs_bonus_move, pbs_traps, temple_hints, throwing_bonus |
| 28 | pbs_car_rebalance |
| 29 | g_gigolo, pipboytimer |
| 30 | companion_revive, g_healing_revision, pipboytimer, survival_rest |
| 31 | combat_ballistics, companion_revive, dynamic_theft, g_ammobox, g_ap_rollover, g_auto_cursor, g_auto_reload, g_autodoors, g_grenades_anywhere, g_hp_over_head, g_party_level_match, g_unlimited_party, highlighting, invenfilter, k_dogmeat_fix, map_blur_fx, p_party_orders, pbs_apcost, pbs_radiation, pbs_sneak_attack, pbs_steal, pipboytimer, qol_interface, smooth_arrow, survival_rest, uwe_travel_recovery, wv_core, wv_extended |
| 34 | companion_revive S, dynamic_theft, pbs_craft, pbs_description_ext, pbs_healing_drugs, pbs_healing_skills, pbs_traps |
| 35 | dynamic_theft, pbs_healing_skills, pbs_steal, pbs_traps |
| 36 | g_grenades_anywhere |
| 38 | g_light_level |
| 40 | companion_revive, dynamic_theft, g_gigolo, g_unlimited_party, pbs_bonus_move, pbs_description_ext, pbs_steal, wv_core, wv_extended |
| 41 | pbs_description_ext, wv_core, wv_extended |
| 42 | g_grenades_anywhere |
| 43 | pbs_random_encounters, tactical_encounters |
| 46 | throwing_bonus |
| 47 | party_equip S, pbs_ai N |
| 48 | npcarmor S, party_equip S |
| 49 | pbs_apcost, survival_rest |
| 50 | invenfilter S+N |
| 55 | combat_ballistics @0x2e60, companion_revive @0x18f2, pbs_critical_table @0x40ba |
| 56 | combat_ballistics @0x2ecc, pbs_critical_table @0x40c8 |
| 57 | companion_revive @0x190e, survival_rest @0x814 |
| 60 | weapon_sfx_variation @0xe28 |

Ключевые прямые offsets: #5 ballistics 0x2f68 S, companion_revive 0x1946 S, rpg26 0x6e6 S, pbs_critical_table 0x38d4/0x40ee N; #7 ballistics 0x2e7e S, companion_revive 0x1954 N; #47 party_equip 0xc28 S, pbs_ai 0x1536 N; #48 npcarmor 0x1f0a S, party_equip 0xc36 S. #55–57 номера выведены из bytecode, версия старых headers не включает все константы. Не путать несколько обработчиков с дефектом: #5 предыдущие returns учитываются перед falloff/Medicine KO (ballistics :1174–1191/1238–1245; revive :618–622/655–659/681–685); #47 spec party lock после native EcCo ranking; #48 оба spec veto-only (npcarmor :287–306, party_equip :252–274), нет положительного override. #8/21 Medicine spec после PBS normal по замыслу. #22 dynamic_theft :616–623 normal, pbs_steal :629–633 spec; :363–371 читает/сбрасывает DYN_BLK1/WPEN/WCNT/CAUG, :477–478 штраф свидетелей, :490–507 catch/rep, :581–585 reset on load. Отключение спроектировано, но фактические комбинации не прогонялись. 84 прямых literal/constant set_sfall_global ≤8 ASCII; прямых literal GVAR вне 0..790 не найдено; сложные выражения и динамические индексы этим сканом не доказаны.
 
Live: GP ddraw.ini:222 LimitFPS=0, :529 ProcessorIdle=1; f2_res.ini:149 IFACE_BAR_WIDTH=800; mods/gl_highlighting.ini Doors=0 Containers=1; gl_map_blur_fx.ini Enable=0; Fo2Tweaks duplicate highlighting/healing/damage/AP rollover отключены. Medicine V2/V3 старый launcher toggle intentionally removed: main.py:1312–13 rejects legacy survivalMedicineRevive, :835–857 observation state; игровая конфигурация INI и DAT актуальны, UI статус без прежнего переключателя. Карточка V3 говорит 300/550,+0/+2/+4, field25% food70% travel50%; две оставшиеся метки V2 D20. 
- Master/live baseline_verified/ecco_config/combat.ini отсутствует; старые snapshot DAT отличаются, но tools/switch_balance_preset.py whitelist INI-only (protected ecco_top_compat.dat/mods_order/drugs), launcher этот скрипт не вызывает, installer не берёт старые DAT. Старый live rework/новый staged rework: D12; условное отключение aimed-limb crit baseline: D21. Уточнить, какие механики baseline должен отключать, тестировать без глобальной переделки.
- Source UI JS содержит 54 уникальных mod IDs и 54 непустых posters, статические ссылки ресурсов существуют. CHANGELOG_2026.txt/index.html/i18n.js/mods_data.js strict UTF-8, no U+FFFD/внутренних FIX-numeric. 135 контрольных записей, старая непонятная карточка исправлена в latest EXE. Не претендует на литературную проверку каждого перевода.
- Реальный NULL log D01 исключает публичный GO, несмотря на статический PASS. Не объявлять причину eager OR без воспроизведения.

## 8. G6/G7 — обновление, настройки, машины игроков
- updater.py:224–226 проверка подписи до validate, :262–265 fail при отсутствии pins, :268–289 безопасный offline/auth error, :251–254/339–343/510–515 reauth/replan перед установкой, :501–503 размер и SHA перед записью. update_manifest_auth.py:60–87 отклоняет отсутствие crypto, неподдерживаемую подпись, чужой pin, невалидную/истёкшую Ed25519; секреты/реальный ключ не читались. publish_update.py:117–165 сравнивает embedded EXE, PYZ, UI/settings templates; :168–184 preflight live==dist, :192–196 исключает расположение ключа внутри проекта/игры/выхода. Никакой publish не выполнялся. Статическое основание fail-closed есть, фактическое обновление НЕ ПРОВЕРЕНО В РАНТАЙМЕ. 
- updater.py:623–672 merge writes only missing keys, ASCII/comment preservation; :675–719 insertion/update exact stock hash from 1.1.0, atomic rollback; 5 шаблонов присутствуют. update_scope.py:11–16,76–87 и updater.py:38–50,76–84 исключают профили персональных INI и saves из delta. Но запуск main.py D02/D03 требует отдельной проверки.
- Быстрые сохранения: main.py:812–833 корректно сохраняет disk per-profile range при quickSaveChanged=False (1–10 pages, start 0–99, sum<=100, old 7/8/9 shorthand -> 1 page, zero retains start); 1314 persist=False, 1527/1536–7 scoped [Misc]; UI app.js:495–502,1169–1178 mixed/custom. Release defaults обоих AutoQuickSave/page=0/0 (ddraw.ini:1057/1063), live 0/1 disabled. UI dirty+F5/F6 D15. Dustlight CE не следует автоматически считать sFall-compatible rotation.
- 186 shipped text configs проверены на активные author-specific paths, активных runtime абсолютных путей разработчика не найдено. 29 буквальных совпадений персональных путей в документации плюс URL-encoded links; build-time абсолютные пути в files.iss допустимы только как источники, не runtime dest. Установочные defaults обеих ddraw.ini:139/141 GraphicsWidth/Height=1280×720, f2_res.ini:28/29 SCR_WIDTH/HEIGHT=1280×720. Live 2560×1440 не уходит в fresh Setup. 
- NVIDIA DRS в main.py:457–462 gracefully handles missing nvapi64.dll, AMD/Intel runtime ещё проверить. DX legacy DLL обе включены. WebView2 prerequisite, CE VC++ и OS gating D04/D07/D08.
- Официальные источники по техническим выводам: [Inno Setup events](https://jrsoftware.org/inno-setup/documentation/topic_scriptevents.htm), [ArchitecturesInstallIn64BitMode](https://jrsoftware.org/inno-setup/documentation/topic_setup_architecturesinstallin64bitmode.htm), [MinVersion](https://jrsoftware.org/inno-setup/documentation/topic_setup_minversion.htm), [SuppressibleMsgBox](https://jrsoftware.org/ishelp/topic_isxfunc_suppressiblemsgbox.htm), [Microsoft WebView2 distribution](https://learn.microsoft.com/microsoft-edge/webview2/concepts/distribution), [UCRT](https://learn.microsoft.com/cpp/porting/upgrade-your-code-to-the-universal-crt).

## 9. G8 — обязательная приёмка, НЕ ПРОВЕРЕНО В РАНТАЙМЕ
1. Чистые Windows 10 и 11 x64 (отдельные снимки VM), MSVC/WebView2 отсутствуют, затем присутствуют; launcher startup, диагностика и отказ при неподдерживаемой архитектуре/ОС, затем AMD/Intel host при наличии.
2. Установить Full, GP-only, HD-only на чистой VM, C: only, обычная учетная запись, русские имена/пробелы, write-prohibited path, мало свободного места; проверить полный распакованный payload SHA/manifest, отсутствие личных файлов и невыбранных профилей.
3. /VERYSILENT /SUPPRESSMSGBOXES: никакой интерактивной блокировки, zero-profile отказ с ненулевым кодом, normal install codes и отсутствие автозапуска; перезапуск после прерывания. 
4. Обновление 1.0/1.1.0→1.1.1 с тестовыми сейвами/индивидуальными GP/HD INI, кастомным range и выключенными аудио; Full→один профиль без потери данных, uninstall сохраняет данные; сравнить исходные hashes. Не использовать реальные сохранения автора.
5. Launcher перевод RU/EN, все сочетания text/voice, только выбранный профиль; UI при 1366×768/1920×1080 DPI100/125/150, клавиши и клики, offline WebView2. Проверить F5/F6, range 7/8/9 и custom/mixed; failed write retry; не изменять HD активацией GP.
6. Проверить обновление в изолированном тесте с синтетическим подписанным манифестом, отсутствие pin и offline, истёкшая/невалидная подпись, corrupt payload, partial download, отказ записи и rollback; ничего не публиковать.
7. Gameplay бой: группы Сулика/Вика, пустая клетка под курсором, блокер, напарники KO, движение/line of fire, крит, melee, shotgun distance, aimed normal/crit+CQB, theft/городская репутация, медицина и отдых, гибель/переход карты, F8/F9/load и cutoff; 0 новых Script Error. Переключение пресетов без отката FIX-183..193.
8. HD Dustlight/sFall и отдельно CE, квестовые развилки, линии RU/EN female/male, Hakunin, Mom/Lao/Brain/Henry, прыжки между картами, никаких EcCo механик, сохранения независимы. 
9. Сверка проверок integrity: Full 135/135, частичные профили 78/78 и 57/57, после обновления и переключения голосов. Не путать hash SUCCESS с подтверждением батла/квеста.
10. Проверить фактический payload Setup без модификации источников (авторизованный распаковщик в отдельной VM), доверие к подписи/лицензиям выпуска, итоговый release acceptance checklist.

## 10. Очередность следующего исправляющего прохода (план, не исполнение)
1. D01/D09/D10: точное воспроизведение и устранение реально записанных боевых/аудио ошибок; безопасность null, затем только затронутые DAT/MSG. HD не получает GP скрипты. Свежие журналы + проверка 193 тегов.
2. D02/D03/D15: безопасный старт и перенос INI, пользовательские значения обоих профилей, отмена/ошибка сохранения настройки, тесты обновления.
3. D04–D08/D11: адресное исправление ISS для x64/Win10+, silent, ACL/free space, WebView2/CE prerequisite и политика выбора компонентов. Уточнить README по частичным профилям.
4. D12/D13/D16/D17/D20/D21: единый актуальный источник EXE и балансных конфигов; проверить baseline семантику, убрать dev-пути/неактивный архив из поставки без затрагивания живой игры; переутвердить manifest/checksums только после правок; исторический baseline сохранять.
5. Собрать новый тестовый RC отдельно, проверить payload и чистую VM, затем бой/квесты и оба профиля; публичный GO только после ручной приёмки. Не сливать с текущим master/живой игрой самовольно.

**Итог:** не обнаружено причины бессмысленно возвращаться к старому EXE/перекраивать всю сборку. Текущий набор целостен. Самые серьёзные остаточные риски находятся на границе игры/скриптов, миграции настроек и чужого ПК. Никаких исправлений в этой сессии не внесено.
