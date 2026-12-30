# Передача контекста проекта на 30.12.2026 (GitHub Handoff)

Единая сводка состояния **Fallout 2: Ultimate Wasteland Edition (2026)** для продолжения работы с другого ПК и синхронизации всех чатов (`Antigravity`, `Astra / Codex`, `Dot`).

**Дата фиксации:** `2026-12-30 UTC`
**Репозиторий:** `https://github.com/laptev106-code/fallout2-ultimate-wasteland-2026` (`Public`, ветка `main`)
**Статус релиза:** `RELEASE_HOLD: YES` (не подписывать и не выпускать `v1.1.4_RC2` до закрытия двух багов из живого теста `2026-12-30`).

---

## 1. Где сейчас какая версия

| Контур | Версия / файл | Статус |
| --- | --- | --- |
| GitHub `Latest` (автообновление) | `v1.1.3` (`2026-12-29T01:40:27Z`) | Действует для всех игроков с лаунчером |
| GitHub `Pre-release` (ручной патч) | `v1.1.4-manual` (`Patch_UWE_v1.1.4_Manual.zip`, `106 749 591` Б, SHA-256 `383fbac5864c017ec49f52736921f8b786ce2320aae386ade446ed3e9274ad7c`) | Выложен раньше `RC2`; содержит опасный `Move-Item -Force` для WAV |
| Google Drive / Boosty | База `1.1.1` + ручной патч `1.1.4` (`383fbac5864c017e...`), пост Boosty `2a1d5183-7845-43b9-8b29-b34d121926f0` | Опубликовано до аудита `Dot` и живого теста `2026-12-30` |
| Локальный кандидат `RC2` (только на домашнем ПК) | `E:\Projects\Fallout2_Dist\Candidates\v1.1.4_RC2\` | Закрывает `25/25` замечаний аудита `Dot`, но **держит `RELEASE_HOLD: YES`** из-за живых багов №1 и №2 ниже |
| Живая игра на домашнем ПК | `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` (`RC1`, EXE `0eca492fd070...`, `combat_ballistics.dat 30428d6bb01a...`) | Плюс локальная телеметрия `patch099.dat` (`UWE_Analytics/`) и `patch098.dat` (`gl_zzvicguard`) |

Подробный отчёт по `RC2`: [Docs/REPORT_1_1_4_RC2_RU.md](REPORT_1_1_4_RC2_RU.md). Ведомость изменений `RC2`: [Docs/PATCH_INPUTS_1_1_4_RC2.json](PATCH_INPUTS_1_1_4_RC2.json).

---

## 2. Критические находки живого теста 30.12.2026 (Нью-Рино `SLOT49` и Город Убежище)

Полная проверка по файлам `UWE_Analytics/p14..p32.ini`, `sfall-log.txt`, `SLOT49/sfallgv.sav`, исходникам `fallout2-ce` (`art.cc`, `actions.cc`) и `mods/npc_variety.dat`. Игровые файлы пока не менялись.

### Баг 1 (P0, блокирует выпуск `1.1.4`): нельзя убить часть NPC в Нью-Рино
* **Симптом:** отображается `95%` попадания, клик мышкой ничего не делает, патроны и здоровье цели не меняются.
* **Причина:** в `mods/npc_variety.dat` (`FIX-197`, затрагивает и `RC1`, и `RC2`) лежит `2 128` файлов `.frm` и **`0` файлов `.fr0`** (многонаправленные анимации падения/смерти `ba, bb, bd, bo, bp`).
  * **17 моделей без `ba, bb, bd, bo, bp`:** `162 nmlalh`, `163 nmraid`, `164 hmlthb`, `165 hmmax1`, `166 hmlmk2`, `167 hflmk2`, `168 hfcabl`, `171 hmmet2`, `172 hmmax2`, `173 nmblec`, `174 nmevca`, `175 nmucas`, `176 nmkhan`, `177 nfmred`, `178 nfmiri` (у `nfmiri` нет ещё и `ch, cj`), `184 glcmbt`, `186 nfchl2`.
  * **3 модели с частичными пропусками:** `169 hmcmbl` (`bb`), `170 hmcmbr` (`bb, bp`), `188 hmwar2` (`bd`).
* **Доказательство:**
  * `sfall-log.txt:629-631`: `[ERROR] Art file not found: art\critters\nfmiriba.frm` -> `Something went wrong with a ranged attack sequence!`.
  * `p25..p32`: **41 из 41** оборванных атак (игрок, Вик, Сулик) пришлись на `PID 16777663` («Шлюха обыкновенная 1», пул `NVFID_NFMIRI` в [gl_npc_variety.ssl](../standalone_mods/npc_variety/scripts/gl_npc_variety.ssl)).
  * На одном и том же враге `95096` (`45 HP`): выстрел на `47` урона сорвался, выстрел на `29` урона прошёл (`45 -> 16 HP`).
* **Что делать:** доукомплектовать недостающие `ba..bp` (и `ch, cj` для `nfmiri`) или временно исключить неполные модели из активных пулов `gl_npc_variety.ssl`, и добавить в [tools/test_npc_variety_pools.py](../tools/test_npc_variety_pools.py) проверку всех анимаций падения/смерти и подъёма.

### Баг 2 (P1): Сулик лежит без сознания с `75/77 HP`
* **Симптом:** в `SLOT49` после первого боя Сулик падает/лежит. В боях его нельзя поднять и с ним нельзя говорить. После конца боя Доктор поднимает его сразу с `75/77 HP`.
* **Причина:** в `SLOT49/sfallgv.sav` уже записано `med4.down.v1[18097] = 29` (`turncap=30`, `dep=1`, `postcap=600000`, `ms.v2` пуст).
  * `is_critter_downed()` в [tools/gl_companion_revive.ssl](../tools/gl_companion_revive.ssl) не проверяет `cur_hp > 1`.
  * `hold_pose()` каждый тик заново вешает `DAM_KNOCKED_OUT | DAM_KNOCKED_DOWN` и кладёт напарника на пол.
  * `revive_companion()` лечит только до `10-20%` (`~15 HP`), поэтому `75/77 HP` в `p31#94` подтверждают, что Сулик уже был почти здоров до нажатия Доктора.
  * Точный источник лечения до сохранения `SLOT49` пока не доказан; в коде есть незащищённые прямые вызовы `critter_heal` (например, [tools/ecco_top_vcdrtroy.ssl](../tools/ecco_top_vcdrtroy.ssl)).
* **Что делать:** добавить в `gl_companion_revive.ssl` сброс нокаута при восстановлении HP выше `1` внешним лечением/скриптом и закрыть прямые `critter_heal` у врачей.

### Попутная находка: `Heap Warning`
* В `sfall-log.txt` перед выстрелом Сулика трижды записано: `Heap Warning: Could not allocate block of 9115 bytes.` Причину отдельно не проверяли.

### Запрос 3: охрана Города Убежища с дробовиками и ИИ от оружия
* В `p14..p24` (карта `15`) `Охранник 1` (`459`) и `Охранник 3` (`461`) стреляли боевым дробовиком (`ITEM 242`) с дистанций `1..9` гексов; игрок бил из охотничьего ружья (`ITEM 10`). Какой пакет ИИ назначен картой, из лога не видно (`ai_pkt=-1` в `master.dat`, переопределение идёт на карте).
* В [gl_pbs_ai.ssl](../standalone_mods/combat_ballistics/scripts/gl_pbs_ai.ssl) уже есть `HOOK_BESTWEAPON`.
* Для поведения от оружия в рамках `sFall 5.1.5.1` (без правки `combat_difficulty` в `fallout2.cfg`): менять `AI_CAP_DISTANCE` / `AI_CAP_ATTACK_WHO` в `HOOK_COMBATTURN` и доработать `HOOK_BESTWEAPON` + `HOOK_FINDTARGET` (дробовики: сближение / уязвимая цель / смена оружия при высоком `DT/DR`; винтовки: дистанция).

---

## 3. Очередь задач после этой фиксации

1. **Собрать `v1.1.4_RC3` (или `1.1.5`):**
   - Починить `npc_variety.dat` (анимации `ba..bp` + `ch, cj` для `nfmiri` + тест в `test_npc_variety_pools.py`).
   - Починить `gl_companion_revive.ssl` (защита от «лежит с полным HP») и врачей с `critter_heal`.
   - Разобрать `Heap Warning` (`9115` Б), если воспроизводится после правки `npc_variety.dat`.
   - Добавить тактический ИИ от оружия (`HOOK_COMBATTURN` + `HOOK_BESTWEAPON` + `HOOK_FINDTARGET`).
   - Пересобрать 4 канала и отдать на независимую проверку `Astra`, затем после теста владельца и ввода пароля Ed25519 выпустить `Latest`.
2. **Первая крупная ветка после `1.1.4`:** воровство, задержание и камера в Реддинге (`dynamic_theft`, [Docs/WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md](WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md), [Docs/MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md](MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md)).
3. **Вторая крупная ветка:** небоевые навыки, перки и квестовые применения ([Docs/MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md](MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md), [Docs/UWE_115_SYSTEMS_RU.md](UWE_115_SYSTEMS_RU.md), [Docs/UWE_115_QUESTS_RU.md](UWE_115_QUESTS_RU.md)).

---

## 4. Что есть на GitHub и что лежит только на домашнем ПК

### Есть в этом репозитории на GitHub
* Правила и навигация: `GEMINI.md`, `AGENTS.md`, `DOCS_INDEX.md`, `NEXT_PATCH.md`, `Fallout.md` (с ротацией старого журнала в `Docs/_archive_unused/2026-12/sync_logs/FALLOUT_SYNC_LOG_2026_12_13_TO_26.md`), `IDEAS_BACKLOG.md`, `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `CHANGELOG_2026.txt`, `PRODUCT.md`, `PROJECT_MAP.md`.
* Актуальные аудиты и планы в `Docs/` (включая `MR_*`, `UWE_*`, `BALANCE_SWITCH_*`, `WASTELAND_LAW_*`, `MODS_CATALOG_VERIFICATION_REPORT_RU.md`, `PATCH_INPUTS_1_1_4*.json`, `REPORT_1_1_4_RC2_RU.md`, этот файл).
* Мост и воспроизводимые модели в `Agent_Bridge/`:
  * `Agent_Bridge/Dot_System_Audit_20261230T0158Z/` (`REPORT_RU.md`, `findings.csv`, `coverage.csv`, `combat_modes.csv`, `combat_numbers.json`, 5 `.py` скриптов).
  * `Agent_Bridge/Balance_Master_2026/` (без `.bak`).
  * Задания `ANTIGRAVITY_1_1_4_RC_FOUR_CHANNELS_RU.md`, `ANTIGRAVITY_DOT_114_RC2_RU.md`, `ANTIGRAVITY_FIX207_R3_PATCH_1_1_4_RU.md`, `DOT_MR_THEFT_STEALTH_LAW_PROMPT_RU.md`, `DOT_UWE_FULL_SYSTEM_AUDIT_RU.md`.
* Исходный код и конфиги:
  * `launcher_nextgen/` (`main.py`, `updater.py`, `update_scope.py`, `update_trust.py`, `checksums.json`, `version.json`, `ui/` уже на WebP, `-80%` веса EXE).
  * `tools/` (`publish_update.py`, `release_staging.py`, `build_114_candidates.py`, `gl_status_bleeding.ssl`, `gl_weapon_glow.ssl`, `ecco_top_vcdrtroy.ssl`, `_pbs_fork/*.ssl`, `audit_map_pro_scripts.py`, `audit_item_proto_fids.py`, `test_*.py`, `boosty_publish.py`, `sign_and_publish_114_from_candidates.py`, `build_115_range.py`, `test_115_range.py`).
  * `tools/uwe_analytics/` (только исходники разработчика `.ssl`/`.py`, без `.dat` и без данных `UWE_Analytics/`).
  * `standalone_mods/` (`combat_ballistics/`, `status_hud_bleeding/`, `npc_variety/` без новых бинарных `.frm`, а также `critters.lst`, `npc_variety.ini`, `gl_npc_variety.ssl/.int`).
  * `installer/` (`setup_script.iss`, `release_allowlist.json`, `release_defaults/`, `release_stage/`, `info_*.txt`), `balance_presets/`, `mods/*.ini`, `ddraw.ini`, `templates/golden_configs/ddraw.ini`, `Sign_*.cmd`.

### Намеренно НЕ залито на GitHub (только на домашнем ПК)
* `standalone_mods/npc_variety/art/critters/*.frm` (`2 004` новых бинарных файла, `219.69 МБ`, донорская графика и при этом неполные анимации).
* `_tmp_114_rc2/` (`146` временных файлов песочницы сборки `RC2`, `8.26 МБ`).
* `*.dat`, `*.exe`, `*.dll`, `*.zip`, `*.bin`, `*.sav`, `Backups/`, `dist/`, `build/`, `fallout_data.db`.
* Локальные тестовые артефакты `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\{patch098.dat,patch099.dat,UWE_Analytics/}`.
* Приватный ключ подписи `D:\Fallout2_Release_Keys\release_signer_ed25519.pem`.

---

## 5. Контрольные суммы локального `v1.1.4_RC2` (`E:\Projects\Fallout2_Dist\Candidates\v1.1.4_RC2\`)

```text
1c344b5a2691a795395d1831430926ed9583a5b72ba0c38a72e0a5060bf7d7c7  70266518    auto_update/asset_0000_v1.1.4.zip
210f7cde64839af9fe483a1dcff4567b6e1443dc7d5de9340ec2a2811da052da  24867920    auto_update/Fallout2_NextGen_Launcher.exe
d262fdcb9ce0a6d199d6f3ee0e1acb40900d4a83f1eb109bd4df0323c0362a98  2454        auto_update/manifest.unsigned.json
d6d85a9db3161bfb726a525935e492d9dc4ccac7439936c531cc7307a95416a9  18737       auto_update/patch_core_v1.1.4.zip
a8ff9c102242c6343511e6f7326cf59fa8842aa118496f1dc4220142630c9a44  8096681     auto_update/patch_core_v1.1.4_2.zip
3da150c3b7adf50c7d3e0591812aad1e4a3c4ac8902cdc28a568d0280d37cbcb  7625234     auto_update/patch_core_v1.1.4_3.zip
0bf871efc54596a81e20e7f5085fb166493d94068866b48807ac2aad6e6a3816  510         auto_update/README_UNSIGNED_RU.txt
40fe5d78cfd62b5acc3bb98033829a83f0f664abad205ffe1bcb2a4e5d617679  4902315107  installer/Setup_Fallout2_Ultimate_2026_v1.1.4_RC2-1.bin
552d35d820976fec8b897f9d295cbb9b6ef9a47c11452153cc54b311434fd68c  5485212     installer/Setup_Fallout2_Ultimate_2026_v1.1.4_RC2.exe
e4d56b4787ce78ba256097684f1fc7f326f70271c71b1c1c3ce794951067550c  109887652   manual_patch/Patch_UWE_v1.1.4_Manual.zip
22ab8d96672e49c5ca7af759b8c3b82d0abc224e9d8cdab032fb797deb760b84  693         modpack_no_launcher/README_RU.md
91c50652361e6e211c903e3cbef3814b7c4d8c99173080c1b5ceaf63244d1602  2964068192  modpack_no_launcher/UWE_v1.1.4_Modpack_NoLauncher.zip
```
