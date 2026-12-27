# UWE 1.1.1 · Упаковка, лаунчер и приёмка Windows (turn_14)

Дата старта: 2026-12-18 (UTC-05:00).
Роль: ведущий инженер выпуска, разработчик лаунчера и тестировщик.
Язык: русский.

## Ограничения сессии
- Игру не запускать ни разу (`fallout2.exe`, `dustlight.exe`, `fallout2-ce.exe`, `verify_engine_launch.py`, кнопки Play, автозапуск).
- Ничего не публиковать (`git push`, теги, GitHub Releases, загрузка, телеметрия).
- Не подписывать реальными ключами, не читать/не выводить секреты.
- Не менять живую игру, её сейвы, пользовательские INI, драйверные профили, настройки Windows, ярлыки пользователя и содержимое живого `Fallout2_HD`.
- Не открывать видимые окна на рабочем столе без отдельного разрешения.
- Не вызывать `baseline` / `--init-baseline`. Обе копии `release_baseline.json` сохраняются побайтно.

## Исходная фиксация (Baseline)
- Git HEAD: `820d8e6` (366 изменённых/неотслеживаемых путей в рабочем дереве).
- ОС: Windows 10 Pro `10.0.19045`, права администратора: `False`.
- Диски: `C:` свободно `23.76 GB`, `D:` `15.22 GB`, `E:` `134.80 GB`.
- Инструменты: Python `3.13.15`, PyInstaller `6.22.3`, Node `v26.7.0`, PIL `12.3.0`, cryptography `50.0.2`, pywebview OK, ISCC `C:\Users\Геннадий\AppData\Local\Programs\Inno Setup 6\ISCC.exe` (уточняется версия по баннеру/сборке). Playwright/Selenium отсутствуют; установлены Chrome и Edge.
- Изоляция гостевой ОС: **ОТСУТСТВУЕТ** (`HypervisorPresent=False`, `WindowsSandbox.exe=False`, `vmms.exe=False`, VirtualBox и VMware не найдены). AppId `{{5E285641-7FEA-4C2E-8E5A-7C5BD58EA920}` на хосте не зарегистрирован. По §3.2 тихая установка `Setup` на хост **запрещена** (обязательно не портить реестр/ярлыки/меню «Пуск»); будут выполнены сборка, анализ, модели, безоконный UI, тесты обновления/миграции и явно отмечены блокировки I01–I12 / живого перехода.
- Входные хеши (SHA-256):
  - `E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe`: `127 354 735` Б, `df791af45b96419056054c6ee871017581bda001da0b75c08ba4c4e6af670b6b` (262 записи CArchive, включая 43 `api-ms-win-*.dll` из `System32\downlevel`).
  - `E:\FALLOUT Ult pjt\launcher_nextgen\dist\Fallout2_NextGen_Launcher.exe`: `126 324 372` Б, `02ca9716aea749de992a58282292f8d4e48b0d95aa667f9d0c52832bcbddcac3` (219 записей CArchive — пересобран в предыдущем ходе после правки описаний модов в `mods_data.js` и `index.html`, без 43 UCRT DLL).
  - `E:\FALLOUT Ult pjt\installer\release_allowlist.json`: `433 211` Б, `3345fc13b758151d4fffeb68749302f021aa115ef24dc7c33d4cdadcfb174589`.
  - `E:\FALLOUT Ult pjt\release_baseline.json`: `561 916` Б, `5b682283937a8df3889ab5f35e0a2b805b9902033bceb69c642b7250735bcb75`.
  - `E:\FALLOUT Ult pjt\installer\release_stage\release_baseline.json`: `561 916` Б, `5b682283937a8df3889ab5f35e0a2b805b9902033bceb69c642b7250735bcb75`.
- Бэкап описаний до правок: `D:\Backups\Launcher_Mods_Backup_20261218_1747` (122 файла, включая оба исходных `.exe` как `.bak`) и `E:\FALLOUT Ult pjt\Backups\UWE_111_mod_descriptions_before`.
- Выход `E:\Projects\Fallout2_Dist\`: сейчас есть только `_legacy_v1.0` (`Setup_Fallout2_Ultimate_2026.exe` + `-1.bin` от `09.12.2026`). Подлинный `Setup` 1.1.0 в `Fallout2_Dist`, `E:\Games`, `D:\Backups`, `D:\Games` не обнаружен.
- Параллельно в этом ходе получена прямая правка владельца: переписать непонятное описание карточки профиля Ultimate/Expanded («Тестируем голоса городов...») в нормальный человеческий вид (RU/EN) и пересобрать живой `E:\Games\Fallout2_Ultimate\Fallout2_NextGen_Launcher.exe`.
- Найдены первичные дефекты в `installer/`:
  1. `info_after_ru.txt` / `info_after_en.txt` указывают `127` контрольных сумм вместо `135`.
  2. `setup_script.iss` `NoProfile` / `CmpHelpNone` пишут «иначе установится только лаунчер», хотя `NextButtonClick` блокирует переход; для `/VERYSILENT` (`I07`) `NextButtonClick` не вызывается — нужна проверка в `PrepareToInstall`.
  3. `setup_script.iss` жёстко использует `D:\Games\Fallout2_Ultimate` (на ПК без диска `D:` требуется fallback).
  4. `setup_script.iss` и `info_before_*.txt` упоминают `Wasteland Voices` как фичу первого плана.

## Журнал этапов
- **Этап 1 (завершён):** Проверены среда, права, изоляция, диски, ключевые хеши, `UWE_FINAL_AUDIT_RESULTS.md`, `UWE_FINAL_AUDIT_MAP.md`, `LAUNCHER_RELEASE_GUIDE.md`, `LAUNCHER_SETTINGS_MATRIX.md`, `LAUNCHER_ARCHITECTURE_MAP.md`, `Fallout.md` §0, `PATCHES_REGISTRY.md` (до FIX-194), `setup_script.iss` и `info_before/after`. Следующий шаг: аудит языков, озвучки и VFS в обоих профилях + разбор `release_staging.py` / `main.py` / `updater.py`.


## Этап 2. Карта языков, озвучки и VFS (обе профильные папки)
Проверены все 5 речевых архивов и `master.dat` (идентичные SHA-256 в `Fallout2_Gameplay` и `Fallout2_HD`):
- `upu_russian_sound.dat` (`11b008f4f4eb511f`, 92.31 МБ): 14 базовых папок, 1098 ACM (`22050 Гц`, `ch=2`), 1016 LIP (82 ACM без LIP). Отсутствуют `sulik\slk52a.acm` (1) и `narrator\nar_*.acm` (32, из них 31 совпадают с `master.dat == en_Voice.dat`).
- `armored_talking_heads_speech.dat` (`5d43cf100ddad0b1`, 158.36 МБ): 17 папок в броне, 2743 ACM + 2743 LIP. Побайтово подтверждён русский язык для Myron/Sulik (`myn1003a/b`, `myn1004a`, `slk1`, `slk10a`, `slk11a` совпадают с `upu_russian_sound.dat`). У Кэссиди в броне 66 файлов (на 5 больше, чем в `en_Cassidy_Voice.dat`).
- `cassidy_voice_joey_bracken_hq.dat` (`ff605f3c114ec06f`, 32.63 МБ): `casdy`, 61 ACM + 61 LIP + 61 пустых `.txt`, `44100 Гц`. **Ограничение верификации:** фактический разговорный язык аудиодорожки без прослушивания/STT **не подтверждён** (`не проверено`); файл оставлен в штатной RU-группе `mods_order.txt`.
- `en_Voice.dat` (`f72798a9e7aaa6fb`, 274.65 МБ): 25 папок (14 базовых + 11 броне-папок Myron/Sulik), 3478 ACM, 3396 LIP, 7 `.mve` (все 7 по размеру равны `master.dat`).
- `en_Cassidy_Voice.dat` (`347c0f59289d679e`, 50.16 МБ): 7 папок (`casdy` + 6 броне-папок), 427 ACM + 427 LIP.
- `master.dat`: 2473 ACM (571 заглушка `<10 КБ`), 13 `.mve`, 11 EN `.sve`. Субтитры `.sve` управляются ключом `fallout2.cfg [system] language=`.
- Бинарные строки `dustlight.exe` подтверждают чтение `mods_order`, `sound\speech`, `language`, `f2_res.ini`, `fallout2.cfg`, `text/%s/`.

| Комбинация (текст / озвучка) | Gameplay | HD | Результат проверки логики и SHA `mods_order.txt` | Статус |
|---|---|---|---|---|
| RU / RU | Поддерживается | Поддерживается | Включены `upu_russian_sound.dat`, `cassidy_voice_joey_bracken_hq.dat`; SHA из `checksums.json` | прошло (модель) |
| RU / EN | Поддерживается | Поддерживается | Включены `en_Voice.dat`, `en_Cassidy_Voice.dat`; текст `language=russian`; SHA из `checksums.json` | прошло (модель) |
| EN / RU | Поддерживается | Поддерживается | Включены RU-архивы; текст `language=english`; SHA из `checksums.json` | прошло (модель) |
| EN / EN | Поддерживается | Поддерживается | Включены EN-архивы; текст `language=english`; SHA из `checksums.json` | прошло (модель) |
| Отдельный переключатель голоса Кэссиди | Не добавлен | Не добавлен | Без утверждённых хешей `mods_order.txt` нарушает проверку целостности и не имеет подтверждённой пары для RU/EN | пропущено обоснованно |

## Этап 3. Внесённые изменения
1. **Лаунчер (`launcher_nextgen/main.py`):**
   - Добавлен независимый параметр `voiceLanguage` (`match` | `russian` | `english`), валидация старых/битых `launcher_config.json`, `_voice_availability()`, откат на доступный архив при отсутствии `en_Voice.dat`/`upu_russian_sound.dat`.
   - Исправлен `_enforce_hardware_thermal_guards()`: при запуске читает `voiceLanguage` из `launcher_config.json`, не сбрасывая явный выбор озвучки обратно к языку текста.
   - Добавлен `_installed_profiles_map()` / `get_installed_profiles()`; `launch_profile`, `get_saves_info`, `get_mod_passport` проверяют реальное наличие профиля; выбор движка `HD` стал строгим (`sfall` → `fallout2.exe`, `dustlight` → `dustlight.exe`, без тихой подмены чужим движком при отсутствии EXE).
2. **UI лаунчера (`index.html`, `js/i18n.js`, `js/app.js`, `js/mods_data.js`):**
   - По прямой правке владельца полностью переписаны описания профиля `ULTIMATE / EXPANDED` и `CANON / CLEAN` в `index.html` и `i18n.js` (убрана фраза «Тестируем голоса городов...», описаны реальные переработки: перестрелки/баллистика/укрытия, экономика и 44 рецепта, медицина и спасение напарников, стелс со свидетелями и охраной, ручная экипировка спутников и квестовые исправления).
   - Под `#select-game-language` добавлен компактный `#select-voice-language` (`match`, `russian`, `english`) с честной подсказкой про fallback 32 реплик диктора / 1 Сулика на `master.dat` и отдельное включение `Wasteland Voices`. Смягчена подпись пункта `Wasteland Voices`.
   - В `app.js` добавлены `updateVoiceLanguageUI()`, `applyInstalledProfilesUI()` (отключение кнопок/вкладок отсутствующего профиля на RU/EN) и блокировка двойного клика на обеих кнопках запуска.
   - Каталог `mods_data.js`: 54 карточки (не 55 — дубль `glasses_mod` объединён с `foxx_pack`, `tactical_combat_ai` переработан).
3. **Установщик (`installer/setup_script.iss`, `info_before_*.txt`, `info_after_*.txt`):**
   - `info_after_ru.txt` / `info_after_en.txt`: `127 → 135` контрольных сумм SHA-256.
   - `info_before_ru.txt` / `info_before_en.txt` и `CmpHelpGameplay`: описание приведено к тексту лаунчера без акцента на `Wasteland Voices`.
   - `CmpHelpNone` / `NoProfile` (RU/EN): честная формулировка о невозможности установки без игрового профиля.
   - Добавлена функция `PrepareToInstall` с блокировкой нулевого выбора профилей в `/VERYSILENT` (`I07`).
   - Добавлена функция `GetDefaultInstallDir` с fallback при отсутствии диска `D:` (`{sd}\Games\Fallout2_Ultimate`).
   - Добавлена неблокирующая диагностика отсутствия `Microsoft Edge WebView2 Runtime` (без автоскачивания; подавляется в `/VERYSILENT`).
4. **Пересборка и синхронизация лаунчера:**
   - Временная сборка из корня `E:\FALLOUT Ult pjt` (`PyInstaller 6.22.3`, 219 записей CArchive — без 43 `api-ms-win-*.dll`/`ucrtbase.dll` из `System32\downlevel`; на Windows 10/11 UCRT встроен в ОС, а WebView2 и так не поддерживает Windows 7/8). Внутри `CArchive` проверены байты `ui\index.html`, `ui\js\i18n.js`, `ui\js\app.js`, `ui\js\mods_data.js` (`old_bad: False`, `voice_sel: True`) и все 5 `ini_defaults`.
   - Синхронизирован `Fallout2_NextGen_Launcher.exe` (`126 328 494` Б, SHA-256 `d738ea5419fff3339f9a122bf3c77d2ec0567ee772f05d1b625c36c29ae86365`) в `E:\FALLOUT Ult pjt\dist\` и `E:\Games\Fallout2_Ultimate\`.
   - Зеркала `launcher_nextgen\ui\` обновлены в `E:\Games\Fallout2_Ultimate\launcher_nextgen\ui\` и `D:\Games\_Mods\fallout2-ultimate-wasteland-2026\launcher_nextgen\ui\`.
   - `publish_update.preflight()` — OK (135 записей).

## Этап 4. Безоконная проверка UI (Chromium/Edge Headless + Mock `pywebview`)
- Метод: Microsoft Edge `--headless=new` через CDP (`verify_ui_headless.js`), статический сервер на `127.0.0.1`, подставной `window.pywebview.api` (без запуска игры, без сети).
- Ограничение: проверена модель Chromium, а **не** живой процесс `WebView2` (`не проверено`).

| Сценарий | Размер / DPI | Ожидаемое | Фактическое | Статус |
|---|---|---|---|---|
| Двухпрофильный RU/EN + интеракции | 1280×720, 100% | Новое описание, 54 карточки без битых постеров, без скролла X, сохранение `voice=english` при RU→EN→RU, 1 вызов `launch_profile` при двойном клике, 135/135 Integrity | `hasOldBadPhrase=false`, `catalogCards=54`, `catalogBrokenImgs=[]`, `overflowX=false`, `settingsOverflowEn=false`, `voice=english` сохранился, `launchCallsAfterDoubleClick=1` | прошло |
| Двухпрофильный RU | 1920×1080, 100% | Без скролла X и наложений | `overflowX=false`, визуально чисто (`launch_1920.png`) | прошло |
| Двухпрофильный RU | 1280×720, 125% | Без скролла X | `overflowX=false` | прошло |
| Двухпрофильный RU | 1920×1080, 150% | Без скролла X | `overflowX=false` | прошло |
| Только Gameplay | 1280×720, 100% | Кнопки HD, Dustlight/sFall, вкладка сейвов HD отключены | `gpDisabled=false`, `hdDisabled=true`, `savesHdDisabled=true`, `hdOptDustDisabled=true`, `hdOptSfallDisabled=true` | прошло |
| Только HD | 1280×720, 100% | Кнопка Gameplay и вкладка сейвов Gameplay отключены | `gpDisabled=true`, `hdDisabled=false`, `savesGpDisabled=true` | прошло |

(Примечание: `brokenImgs: [""]` в общем селекторе относится к скрытому `<img>` модального окна с пустым `src=""` до открытия карточки.)

## Этап 5. Предсборочные проверки (§5) и `release_staging`
- `release_staging.py review` выявил ровно 5 изменённых файлов (`lock=5f00e0471e5094a61db91df89df267567838e0f9e9e85f15ce3bd1c02e59eb89`).
- `release_staging.py prepare --approve 5f00e047...`: `2900 files, 6274634227 bytes; 2672 delta-eligible; 1.1.1`.
- Сканирование `manifest.json` на секреты/сейвы/логи/дампы/личные пути: `0` подозрений.
- База `release_baseline.json` (корень и `release_stage`): не изменена (`5b682283937a8df3889ab5f35e0a2b805b9902033bceb69c642b7250735bcb75`).

| Команда | Ожидаемое | Фактическое | Exit | Статус |
|---|---|---|---|---|
| `release_staging.py verify` | 2900 файлов, 1.1.1 | `2900 files, 6274634227 bytes; 2672 delta-eligible; 1.1.1` | 0 | прошло |
| `test_release_stage.py` | Все тесты OK | `Ran 11 tests ... OK` | 0 | прошло |
| `test_update_signatures.py` | Все тесты OK | `Ran 21 tests ... OK` | 0 | прошло |
| `test_updater_resume.py` | Все тесты OK | `Ran 8 tests ... OK` | 0 | прошло |
| `engine_full_audit.py` | Без блокирующих ошибок | `44 passed; 7 warnings` на профиль (`14` всего, известные по MSG/головам/фонемам) | 0 | прошло |
| `deep_balance_audit.py` | Статические инварианты на 2 профилях | `checked invariants passed on 2 profile(s)` | 0 | прошло |
| `test_npc_variety_pools.py` | Пулы без ошибок | `Verified 29 pool FIDs ... (0 errors)` | 0 | прошло |
| `audit_gvar_strict.py` | 0 выходов за границы | `1802 scripts ... Verified Out-Of-Bounds GVAR accesses: 0` | 0 | прошло |
| `test_voice_and_profiles.py` | 4 комбинации, fallback, single-profile, маршруты запуска | Все 4 блока PASS | 0 | прошло |

## Этап 6. Сборка установщика UWE 1.1.1
- Компилятор: `Inno Setup 6.7.3` (`ISCC.exe`).
- Лог (вне папки выдачи): `E:\FALLOUT Ult pjt\Agent_Bridge\iscc_UWE_111.log`.
- Время сборки: `1142,578 сек` (код возврата `0`).
- Предупреждения: 1 (`WizardResizable` obsolete and ignored in Inno Setup 6.7.3).
- Выходной каталог: `E:\Projects\Fallout2_Dist\UWE_1.1.1\` (`_legacy_v1.0` сохранён).
  - `Setup_Fallout2_Ultimate_2026.exe`: `5 483 075` Б, SHA-256 `475dda5ac350159329b373e076a34c26d0022e009ec63c89f3b553f12b80d44f`, `FileVersion=1.1.1.194`, `ProductVersion=1.1.1.194`, Authenticode: `NotSigned`.
  - `Setup_Fallout2_Ultimate_2026-1.bin`: `4 983 504 728` Б, SHA-256 `fec5d4a090aa82052c1cab430178879e8adcdc17e5fcf8f3a1c632448df57e61`.
  - `SHA256SUMS.txt` и `README_RU_EN.txt`.
- Статический состав `installer\release_stage\files.iss`: `gameplay=1412`, `hd=1336`, `launcher=152` → `full=2900`, `gameplay=1564`, `hd=1488`.

## Этап 7. Матрица I01–I12, переход 1.1.0 → 1.1.1 и удаление
Причина блокировок живых установок: на ПК отсутствует изолированная гостевая Windows-среда (нет Hyper-V, Windows Sandbox, VirtualBox, VMware; права `IsAdmin=False`). По §3.2 установка `Setup` на рабочий хост с постоянным `AppId {{5E285641-7FEA-4C2E-8E5A-7C5BD58EA920}` запрещена. Также подлинный инсталлятор `1.1.0` локально отсутствует (`_legacy_v1.0\Setup_Fallout2_Ultimate_2026.exe` имеет `FileVersion=1.0.135.0`, SHA-256 `393574209d33aa9b414261e77a9a81bd89dac44b053f4c9c23ac0b8523c36005`).

| ID | Метод | Ожидаемое | Фактическое | Доказательство | Статус |
|---|---|---|---|---|---|
| I01 | Статический анализ `files.iss` / живая установка `full` | 2900 входов | В `files.iss` 2900 входов (`1412+1336+152`); живой прогон в госте недоступен | `files.iss`, отсутствие VM/Sandbox | заблокировано (статич. состав: прошло) |
| I02 | Статический анализ / живая установка `gameplay` | 1564 входа без HD | В `files.iss` 1564 входа (`1412+152`); живой прогон недоступен | `files.iss` | заблокировано (статич. состав: прошло) |
| I03 | Статический анализ / живая установка `hd` | 1488 входов без Gameplay | В `files.iss` 1488 входов (`1336+152`); живой прогон недоступен | `files.iss` | заблокировано (статич. состав: прошло) |
| I04–I06 | Живой прогон `custom` | Совпадение с `gameplay`/`hd`/`full` | Не запускался (нет гостевой ОС) | Отсутствие VM/Sandbox | заблокировано |
| I07 | Аудит кода ISS / тихий `custom` без профилей | Отказ до установки (GUI и `/VERYSILENT`) | Код проверен: `NextButtonClick` + добавленный `PrepareToInstall` блокируют; живой `/VERYSILENT` не запускался | `setup_script.iss` | заблокировано (правка кода: прошло) |
| I08 | Повторная установка 1.1.1 / восстановление | Восстановление ресурса | Не запускался (нет гостевой ОС) | Отсутствие VM/Sandbox | заблокировано |
| I09 | Расширение/уменьшение комплектации | Без потери прогресса | Не запускался (нет гостевой ОС) | Отсутствие VM/Sandbox | заблокировано |
| I10 | Кириллица/пробелы/без `D:`/RU-EN/ярлыки | Fallback пути, корректные `.lnk` | `GetDefaultInstallDir` добавлен в ISS; живой прогон недоступен | `setup_script.iss` | заблокировано (правка кода: прошло) |
| I11 | Неполный комплект / отмена / ошибка записи | Нет ложного успеха | Не запускался (нет гостевой ОС) | Отсутствие VM/Sandbox | заблокировано |
| I12 | Удаление `unins*.exe` и сохранение данных | Удаляется только установленное | Не запускался (нет гостевой ОС) | Отсутствие VM/Sandbox | заблокировано |
| U1 (1.1.0→1.1.1 поверх Setup) | Поиск 1.1.0 + установка поверх | Подлинный Setup 1.1.0 и установка поверх | `_legacy_v1.0` = `v1.0.135.0`, Setup `1.1.0` отсутствует; VM/Sandbox нет | Проверка PE VersionInfo `_legacy_v1.0` | заблокировано |
| U2 (1.1.0→1.1.1 автообновление, дельта) | Diff `manifest.json` vs `release_baseline.json` + unit-тесты | 11 delta-eligible файлов + EXE | Ровно `28` отличий (`7` добавлено, `21` изменён), из них **11 delta-eligible** + `Fallout2_NextGen_Launcher.exe` (UI встроен в `_MEIPASS`) + 5 INI из `ini_defaults` | Сравнение SHA, `test_update_signatures` (21/21), `test_updater_resume` (8/8) | прошло (модель/локально; без реального ключа и сети) |
| U2-откат | `test_update_rollback_sim.py` | Откат при `PermissionError` на `version.json` | Восстановлены `CHANGELOG_2026.txt`, `version.json=1.1.0`, старый EXE цел, `transaction.json` удалён | Вывод скрипта | прошло |
| Миграция 5 INI (4 сценария) | `test_migrations_and_update.py` | Чистая, шаблон 1.1.0 (`companion_revive`, `dynamic_theft` из `Backups`), пользовательский (`Enabled=0`, коммент CP1251), отсутствие | Все 4 сценария PASS, идемпотентны, `Fallout2_HD` не затронут | Вывод скрипта (exact SHA `release_defaults` на 1.1.0) | прошло |
| Удаление и сохранность сейвов | Реальный `unins*.exe` | Сейвы/бэкапы/чужие файлы целы | Не запускался (нет гостевой ОС) | Отсутствие VM/Sandbox | заблокировано |

## Способы отката
- **Лаунчер и UI:** исходные `Fallout2_NextGen_Launcher.exe` (`df791af4...`) и 122 файла UI/описаний сохранены в `D:\Backups\Launcher_Mods_Backup_20261218_1747` (плюс `E:\FALLOUT Ult pjt\Backups\UWE_111_mod_descriptions_before`).
- **Сборка дистрибутива:** новый комплект изолирован в `E:\Projects\Fallout2_Dist\UWE_1.1.1\`; `_legacy_v1.0` и `release_baseline.json` не изменялись.

## Оставшиеся риски и пробелы
1. Живые установки, обновления поверх и деинсталляция `I01–I12` / `U1` / `unins*.exe` не проверены из-за отсутствия изолированной VM/Windows Sandbox.
2. Фактический разговорный язык `cassidy_voice_joey_bracken_hq.dat` (`44100 Гц`) не подтверждён прослушиванием/STT.
3. Интерфейс проверен в headless Edge (Chromium), не в нативном окне `WebView2`.
4. `Setup_Fallout2_Ultimate_2026.exe` не имеет цифровой подписи (`NotSigned`) — при распространении SmartScreen выдаст предупреждение.
5. Установочный лаунчер пересобран без 43 `api-ms-win-*.dll`/`ucrtbase.dll` (на Windows 10/11 UCRT встроен; Windows 7/8 не поддерживается и WebView2).
6. 14 статических предупреждений `engine_full_audit.py` (по 7 на профиль, ранее разобраны в `UWE_FINAL_AUDIT_RESULTS.md`).
7. Подлинный установщик `1.1.0` отсутствует; автообновление проверено синтетически, без боевых ключей и реального GitHub Release.
8. Несущественное предупреждение ISCC 6.7.3: директива `WizardResizable` устарела.

## Итоговые решения
- **Собранный комплект Setup (`UWE_1.1.1`):** ГОТОВ ЛОКАЛЬНО (`ISCC_EXIT=0`, `SHA256SUMS.txt`, `README_RU_EN.txt`, `verify` 2900/2900).
- **Установка (I01–I12):** НЕ ПРИНЯТА (заблокировано: нет изолированной VM/Windows Sandbox; статический состав и проверки кода — прошли).
- **Обновление (1.1.0 → 1.1.1):** ЧАСТИЧНО (автообновление/дельта/откат/миграция 5 INI — прошли локально на моделях; установка поверх подлинного `Setup 1.1.0` — заблокирована).
- **Удаление (`unins*.exe`):** НЕ ПРОВЕРЕНО (заблокировано: нет изолированной VM/Windows Sandbox).
- **Готовность к дальнейшей ручной приёмке:** ГОТОВ К РУЧНОЙ ПРИЁМКЕ В ИЗОЛИРОВАННОЙ VM/SANDBOX. Полная релизная готовность НЕ присвоена до прогона `I01–I12`, `U1` и `unins*.exe` в гостевой Windows и ручного осмотра WebView2.
- **Публикация / запуск игры:** НЕ ВЫПОЛНЯЛИСЬ (`running_games=0`).

## Дополнение по ручному тесту владельца (2026-12-18 19:00)
- **Дефект `DefaultGroupName`:** в [setup_script.iss](file:///E:/FALLOUT%20Ult%20pjt/installer/setup_script.iss#L41) стояло `DefaultGroupName={#MyAppName}` (`Fallout 2: Ultimate Wasteland Edition`), из-за двоеточия `:` Windows запрещает имя папки в меню «Пуск». Исправлено в исходнике на `DefaultGroupName=Fallout 2 Ultimate Wasteland Edition` (уже собранный `Setup_Fallout2_Ultimate_2026.exe` в `UWE_1.1.1\` пока содержит старую строку — требуется пересборка ISCC, если нужен обновлённый пакет).
