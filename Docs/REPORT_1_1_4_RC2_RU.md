# UWE 1.1.4 RC2: итоговый отчёт исправлений и 4 каналов поставки

**Дата:** 2026-12-30 UTC
**Статус:** `CANDIDATE_RC2 · RELEASE_HOLD: YES` (на независимую проверку Astra)
**Границы соблюдены:** игра, лаунчер, `verify_engine_launch.py`, графические приложения и установщики не запускались. Подпись, публикация, загрузка в сеть и `git push` не выполнялись. Живая игра `E:\Games\Fallout2_Ultimate\`, диск `D:`, сейвы, старый `Candidates\v1.1.4\` (ручной ZIP `383fbac5864c017ec49f52736921f8b786ce2320aae386ade446ed3e9274ad7c` проверен нетронутым), `Updates\v1.1.3\` и закрытые ключи не изменялись.

---

## 1. Комплекты поставки RC2 (`E:\Projects\Fallout2_Dist\Candidates\v1.1.4_RC2\`)

| Канал | Файл | Размер (Б) | SHA-256 |
| --- | --- | ---: | --- |
| Автообновление (неподписанный) | `auto_update/manifest.unsigned.json` | 2 454 | `d262fdcb9ce0a6d199d6f3ee0e1acb40900d4a83f1eb109bd4df0323c0362a98` |
| Автообновление | `auto_update/Fallout2_NextGen_Launcher.exe` | 24 867 920 | `210f7cde64839af9fe483a1dcff4567b6e1443dc7d5de9340ec2a2811da052da` |
| Автообновление | `auto_update/patch_core_v1.1.4.zip` | 18 737 | `d6d85a9db3161bfb726a525935e492d9dc4ccac7439936c531cc7307a95416a9` |
| Автообновление | `auto_update/patch_core_v1.1.4_2.zip` | 8 096 681 | `a8ff9c102242c6343511e6f7326cf59fa8842aa118496f1dc4220142630c9a44` |
| Автообновление | `auto_update/patch_core_v1.1.4_3.zip` | 7 625 234 | `3da150c3b7adf50c7d3e0591812aad1e4a3c4ac8902cdc28a568d0280d37cbcb` |
| Автообновление | `auto_update/asset_0000_v1.1.4.zip` | 70 266 518 | `1c344b5a2691a795395d1831430926ed9583a5b72ba0c38a72e0a5060bf7d7c7` |
| Ручной накопительный ZIP | `manual_patch/Patch_UWE_v1.1.4_Manual.zip` | 109 887 652 | `e4d56b4787ce78ba256097684f1fc7f326f70271c71b1c1c3ce794951067550c` |
| Модпак без лаунчера | `modpack_no_launcher/UWE_v1.1.4_Modpack_NoLauncher.zip` | 2 964 068 192 | `91c50652361e6e211c903e3cbef3814b7c4d8c99173080c1b5ceaf63244d1602` |
| Полный установщик (`lzma2/fast`) | `installer/Setup_Fallout2_Ultimate_2026_v1.1.4_RC2.exe` | 5 485 212 | `552d35d820976fec8b897f9d295cbb9b6ef9a47c11452153cc54b311434fd68c` |
| Полный установщик (`lzma2/fast`) | `installer/Setup_Fallout2_Ultimate_2026_v1.1.4_RC2-1.bin` | 4 902 315 107 | `40fe5d78cfd62b5acc3bb98033829a83f0f664abad205ffe1bcb2a4e5d617679` |

Сверка каналов:
- `stage`: `2 919` файлов, `157` кумулятивная дельта к `1.1.0`, `1` удаление (`Fallout2_Gameplay/mods/qa_dyn_blk.dat`), `18` изменений относительно `RC1` (список: `Docs/PATCH_INPUTS_1_1_4_RC2.json`).
- `CH1 vs CH2`: единственное отличие в `payload/` — `version.json` (штатно: автообновление пишет его отдельно после замены EXE).
- Поиск запрещённых путей (`patch098`, `patch099`, `uwe_analytics`, `uwe_voice_1c_override`, `savegame`, `.pem`, `.key`, `.pfx`, `.p12`): `CH1 = 0`, `CH2 = 0`, `CH3 = 0`, `CH4 (innounp -s -a, exit=0, 2926 строк) = 0`.
- Встроенный публичный ключ RC2 EXE: `fcbada4fc855b1a1` (совпадает с `Updates\v1.1.3\`).
- `manifest.unsigned.json` намеренно отвергается `update_manifest_auth.authenticate()` (`Missing or unsupported manifest signature`); локальный подписанный `Updates\v1.1.3\manifest.json` принимается.
- Изменения в `Fallout2_HD` ограничены строго двумя общими исправлениями: `talking_heads_that_rpu_map_update_patch.dat` (`scmerk.int` R01, `1` изменённый байт `0x52CF`, команда `0x52CE: 80CA -> 80AA`, без EcCo) и отсортированным выключенным `resurrection_interface.dat` (`54/54` идентичных payload SHA-256).


---

## 2. Статус всех 25 идентификаторов Dot

| # | ID | Статус | Доказательство (до -> после) и проверка |
| --- | --- | --- | --- |
| 1 | `REL-MANUAL-COLLISION` | Исправлено | `tools/publish_update.py` (`_manual_patch_ps1`): перебор только 31 штатного WAV из `release_baseline.json` с проверкой SHA-256. Чужие WAV не трогаются; `A!=B` сохраняет обе копии и держит `version.json` (`exit 2`); `A=A` удаляет только дубль в корне после бэкапа; `tx_journal.json` и `Rollback-Patch` откатывают перенос. `test_manual_ps1.py`: кейсы 4, 6, 7, 8, 11 `PASS`. |
| 2 | `REL-MANUAL-PROFILE` | Исправлено | `Test-InstalledProfile` проверяет маркеры (`fallout2.exe`/`master.dat`/`critter.dat`/`ddraw.dll`/`mods_order.txt`/`dustlight.exe`) и отклоняет `ReparsePoint`. Кейсы 1, 2, 4, 10 `PASS`. |
| 3 | `REL-MANUAL-DELETE` | Исправлено | В `apply_patch.ps1` и `updater.py:_migrate_v112_music_and_cleanup` удаление `qa_dyn_blk.dat` разрешено только при SHA `0c92afad73429018f086ed7d0bd44eb8634e60d1cae24d01b1f8ea31a3b5821c`. Чужой файл сохраняется (`exit 2`, `version.json` не меняется). В `updater.py` отличающийся файл в `Backups/pre_v1_1_2_cleanup/` не перезаписывается. Кейс 9 `PASS`. |
| 4 | `REL-KEY-EPOCH` | Проверено, задокументировано | Подтверждены отпечатки: `Dist/Patch_UWE_v1.1.3_Manual.zip` (`c279cdb3`) -> `dc204732cdfdf7c4`; `Updates/v1.1.3` (`204a77fa`), живой `E:`, `RC1` и `RC2` EXE -> `fcbada4fc855b1a1`. В `README_RU.txt` ручного ZIP добавлена инструкция однократного ручного перехода. Подпись не отключалась. |
| 5 | `REL-UNSIGNED` | Проверено, намеренно | `manifest.unsigned.json` отвергнут `update_manifest_auth.authenticate()`. Подпись RC не выполнялась. |
| 6 | `REL-CARD-COUNT` | Исправлено | В `launcher_nextgen/ui/index.html` (`L157`, `L328`) и `mods_data.js` (`L2`) убраны устаревшие статические `56`/`44`. Внутри RC2 EXE проверено через `CArchiveReader` (без запуска). `57` WebP постеров (`29` active + `16` testing + `1` experiment + `11` planned). |
| 7 | `ECO-MERK` (`R01`) | Исправлено, нужен тест в игре | В `talking_heads_that_rpu_map_update_patch.dat` (оба профиля, `19173dad3f5f -> 0070f0383949`) заменён ровно 1 байт `scripts\scmerk.int` (`10bb3dfcbc91 -> c7d28ad0e6b0`, `0x52CF: 0xCA -> 0xAA` в команде `0x52CE: 80CA -> 80AA`, `opGetCritterStat -> opHasSkill`). Голова, фон, озвучка и переводы сохранены. Границы `59/60/61` (`>60`) проверены. |
| 8 | `ECO-TROY` (`R02`) | Исправлено, нужен тест в игре | `tools/ecco_top_vcdrtroy.ssl` (`9194fe83d48f -> 66c73dd92d42`, внутри `ecco_top_compat.dat 1a76f46cbca9`): введён отдельный флаг `LVAR_TROY_CONSULT_BIT (1024)` для `Node020/Node021/Node021a`; бит `512` сохранён строго за выплатой образца. Матрица `59/60/61 × IQ 6/7/8 × 4 комбинации флагов` (`36/36`) `PASS`. |
| 9 | `ECO-BAG` (`R03`) | Исправлено, нужен тест в игре | `tools/_pbs_fork/gl_pbs_barter.ssl:404` (`eaa68c65c498 -> 621b0f991aac`, внутри `qa_medicine_nagor_revive.dat 81cf6d8d5112`): `container_total_cost(item, typeMultList)` передаёт активные множители рекурсивно без двойного умножения. Модель `M60/B80`, `PID16=1400`: `loose=314.45`, `bag_new - empty = 314.45` (было `1400.00`). |
| 10 | `ECO-Q0` (`R04`) | Исправлено, нужен тест в игре | `tools/_pbs_fork/gl_pbs_barter.ssl:421`: `charges > 0` -> `charges >= 0` (`charges < 0` оставлен как сентинел новых предметов из `gl_pbs_healing_skills.ssl:94-100`). Монотонность `PID 47/91/408/409` проверена: `0 <= 1 <= half <= full`. |
| 11 | `SV-FA-CRITFAIL` | Исправлено, нужен тест в игре | `tools/_pbs_fork/gl_pbs_healing_skills.ssl` (`2619e9a47caf -> f6aeac601c53`, внутри `qa_medicine_nagor_revive.dat 81cf6d8d5112`): добавлен флаг `healSucceeded`, выставляется только при починке конечности или `gained > 0`. Критпровал тратит заряд, но не сбрасывает `BL_WND` и таймеры. Логика `3/3 PASS`. |
| 12 | `SV-LOWBP-ORDER` | Исправлено | `tools/gl_status_bleeding.ssl:198-206` (`ff2f68cabc72 -> 5cff78b5d97e`, внутри `status_hud_bleeding.dat a25ff3596d85`): при `lbp < base` ставится `max(base, default)`. Тесты `4/7`, `30/60`, `10/9->10/10`, `90/89->90/90`, `10/10`, `0/0` (`7/7 PASS`). |
| 13 | `SV-CFG-CONTRACT` | Исправлено | `installer/release_defaults/Fallout2_Gameplay/mods/companion_revive.ini` (`3ce3684a5393 -> 53983bdc97be`): добавлены явные комментарии о фиксированной политике `CombatFirstAidAp` и 6 ключей без динамического чтения. Поведение и совместимость INI сохранены. |
| 14 | `COMBAT-SOURCE-DRIFT` | Исправлено | Воспроизведён точный живой `gl_combat_ballistics.int` (`cb8160f5adda`, `129 864` Б) из `standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl` через `compile.exe -p -q -s -Itools/headers -O2`. Устаревший `standalone_mods/.../gl_combat_ballistics.int` (`0fc3acbdb9e1`, `129 090` Б) сохранён в `Backups/pre_RC2_20261229/` и обновлён свежим `9ca568d79009` (`130 128` Б, с фиксом #15). |
| 15 | `COMBAT-LAST-CHARGE` | Исправлено, нужен тест в игре | В `gl_combat_ballistics.ssl` (`L638-640` и `L1790-1793`) список `ammo_cost` синхронизирован с `ecco_config/combat.ini [AMMOCOST]`: `15/24/233/399/406/407/648 = 2`, `396/397 = 3` (подтверждено по `fo2_ecco/scripts_src/_pbs_main/gl_ammocost_mod.ssl:26`). `combat_ballistics.dat`: `30428d6bb01a -> 630e5cfb4b95`. |
| 16 | `COMBAT-NPC-TRAIT` | Исправлено | `tools/_pbs_fork/gl_pbs_apcost.ssl:497,500` (`e58e72e89e97 -> 65ae4e662a97`, внутри `qa_ecCo_apcost_fix.dat d2aff429a433`): заменено `dude_obj` на `critter` в проверке `PERK_bonus_hth_attacks`. Перезарядка `2/3/4` и `1/1/2` не затронута. |
| 17 | `RPG-HEAVE-DESC` | Исправлено | В `ecco_top_compat.dat` (`1a76f46cbca9`) обновлена строка `{1136}` в RU (`CP1251`) и EN (`Latin-1`) `game/perk.msg` по точному условию `gl_combat_ballistics.ssl:1900-1904` (анатомическая цель, прицел кроме глаз, предел дальности броска достиг максимума оружия, `+2/+4`, потолок `+4` до укрытий/ограничений). |
| 18 | `RPG-BOOKS-CAP` | Исправлено | В `gl_rpg26.ssl:384` добавлен комментарий (байткод `c2165fe3f1e7` не изменился), в `ecco_top_compat.dat` обновлена строка `{101}` в RU/EN `game/rpg26.msg` с явным упоминанием эффективного навыка (`>=85%`) перед чтением. |
| 19 | `ECO-GUARD` | Проверено, дефект не подтвердился | В `gl_dynamic_theft.ssl:1164-1172, 1219, 1465-1482` ветка без охраны штатно ставит `pending_arrest_unarmed = 1` (что открывает запугивание без охраны); новая полиция/тюрьма Реддинга вынесена в отдельный проект `WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md`. |
| 20 | `ECO-MASTER-DRIFT` | Проверено, защищено | Корневой `ecco_config/barter.ini` (`61706d69c968`, `0.55/0.48`) оставлен как старый эталон; `balance_presets/rework_2026/ecco_config/barter.ini` и живой GP совпадают (`cb049771398e`, `0.50/0.43`). В сборщик `build_114_rc2.py` добавлена проверка `assert` на `cb049771398e`. |
| 21 | `VFS-RESURRECTION` | Исправлено | Выключенный `resurrection_interface.dat` перепакован с алфавитной сортировкой (`b93618f6c698 -> f3c0882acc7b`, оба профиля, `54/54` идентичных SHA-256 содержимого, `bsearch` находит `hr_ifacerht2.frm`, `hr_iface_800.frm`, `hr_iface_select.frm`). В `mods_order.txt` остаётся выключенным. |
| 22 | `AUDIT-TOOLS` | Исправлено | Переписаны `tools/audit_map_pro_scripts.py` (PRO SID `0x1C`/`0x14`, MAP `+0x24`, `9/9` self-tests; `GP/HD`: `176/176` карт, `172` script refs, `134` positive SID, отмечен ванильный `00000230.pro -> reserved.int #860`) и `tools/audit_item_proto_fids.py` (`g_type=0`, `4/4` self-tests; `0 OOB` в `GP` и `HD`). |
| 23 | `LOG-LOAD` | Проверено, требуется игровой тест | Подтверждены апстрим-источники ошибок из старого лога: `vientdor.ssl:148-154` (`rpu.dat`, нет `is_loading_game`), `hcchad.ssl:163` (`MVAR_House_Encounter=25` из `broken2.h` читается на других картах), `vcjoshua.ssl:88-103`, `vcoldjoe.ssl:115`, `rcwade.ssl:134-138`. Без удаления квестовой логики и без живой проверки старого сейва апстрим `rpu.dat`/`talking_heads.dat` не трогался. |
| 24 | `LOG-AUDIO` | Проверено, требуется игровой тест | `slk65.acm`/`.lip` присутствуют в `armored_talking_heads_speech.dat` (все 7 броней) и `en_Voice.dat` (включая `sound\speech\sulik\slk65.acm`). Копирование аудио в обход штатных путей не делалось; нужен живой тест реплики Сулика RU/EN. |
| 25 | `HISTORY-DRIFT` | Синхронизировано (с сохранением `HOLD`) | Создана отдельная ведомость `Docs/PATCH_INPUTS_1_1_4_RC2.json` (`PATCH_INPUTS.json` и `PATCH_INPUTS_1_1_4.json` не перезаписывались). Обновлены `Fallout.md §0` и примечание в `NEXT_PATCH.md`. `RELEASE_HOLD: YES` сохранён; старые задачи не помечались `READY`. `check_patch_board.py`: exit `0`. |

---

## 3. Короткий список проверок в игре (после разрешения владельца)
1. **Мерк (`R01`)**: реплика 155 при Бартере `60` vs `61` и разном крит-шансе.
2. **Доктор Трой (`R02`)**: сдача винта через `017b`/`017c`, проверка реплики `750` при Докторе `59/60` и ИН `6/7`, отсутствие повторных `1200` крышек / `500` XP / `5` репутации.
3. **Бартер (`R03`/`R04`)**: продажа полной сумки минус пустая vs оружие россыпью; пустая vs частичная vs новая аптечка.
4. **Первая помощь (`SV-FA-CRITFAIL`)**: критпровал с аптечкой при активном кровотечении — заряд тратится, кровь продолжает идти.
5. **Оружие `PID 399`/`407` (`COMBAT-LAST-CHARGE`)**: `1` заряд при цене `2`.
6. **Старый сейв (`LOG-LOAD`, `LOG-AUDIO`)**: переход в ГУ / Брокен-Хиллс (проверка логов `vientdor`, `hcchad`), реплика Сулика RU/EN.

---

## 4. Откат и инструкция для пользователей старой ручной `v1.1.4` / ранней `v1.1.3`
- **Пользователям опубликованного ручного архива `v1.1.4` (`383fbac5864c017e`):** автоматическое обновление `1.1.4 -> 1.1.4` не предложится (в `updater.py` строгое сравнение `>`). После снятия `HOLD` и выпуска — либо выпустить следующий номер (`1.1.5`), либо выполнить безопасное повторное ручное применение `Patch_UWE_v1.1.4_Manual.zip` из `RC2` (`1.1.4 -> 1.1.4` разрешено, понижение более новой версии запрещено).
- **Пользователям самого первого ручного архива `v1.1.3` (`c279cdb3`, ключ `dc204732cdfdf7c4`):** нужен один ручной переход новым архивом (`fcbada4fc855b1a1`), после него автообновление работает штатно.
- **Откат ручного патча:** закрыть игру и лаунчер, восстановить изменённые/перемещённые файлы из `Backups\pre_patch_v1.1.4_<дата>\` по `tx_journal.json` (если был конфликт `exit 2`, `version.json` не менялся и обе копии сохранены на месте).

---

## 5. Результаты автоматических проверок
- `py -B -m unittest discover -s tools -p "test_*.py"`: `63/63 PASS` (`10.048s`)
- `py -B _tmp_114_rc2/test_manual_ps1.py` (реальный `apply_patch.ps1` из `RC2` ZIP): `11/11 PASS`
- `py -B tools/audit_map_pro_scripts.py`: `9/9` self-tests, `GP/HD`: `176/176` карт, `172` script refs, `134` positive SID (`1` ванильный `00000230.pro -> reserved.int #860`)
- `py -B tools/audit_item_proto_fids.py`: `4/4` self-tests, `0 OOB` в `GP` и `HD`
- `node --check launcher_nextgen/ui/js/mods_data.js`: `exit 0`
- `innounp -s -a Setup_Fallout2_Ultimate_2026_v1.1.4_RC2.exe`: `exit 0`, `2926` строк, `0` запрещённых путей
- `py -B tools/check_patch_board.py`: `exit 0`
