# Передача контекста проекта на 30.12.2026 (GitHub Handoff)

## 2026-12-30 20:33 UTC · Astra · AI-115 · TESTING / HOLD. Локальный 1.1.5 AI RC2 на базе 1.1.4 RC2. Шаг стрелков, ограничение погони напарников, картечь, анимации жителей, устаревшие отметки ранений. В игру не ставили, не подписывали. См. Docs/WORK_HANDOFF_20261230_RU.md и Docs/PATCH_INPUTS_1_1_5_AI.json.
- Рабочая игра остаётся прежней. Каталог E:/Projects/Fallout2_Dist/Candidates/v1.1.5_AI_RC2. Версия игры 1.1.5, лаунчер 1.1.4. Четвёртый компонент номера лаунчер не принимает. RC1 снят. Не собирать из старых INT. Сборщик tools/build_115_range.py применяет tools/ai115/revive.diff к базе из _e_live_patch_20261225/build и читает локальные FR0–5. До включения в основной конвейер перенести эти входы в каноническую сборку. Не выпускать 1.1.4 поверх 1.1.5.
- 32 страницы, 2128 событий. Город Убежище, загрузки 14/18, 43 из 58 пригодных атак PID 242/95 с 13+ гексов. Сулик 5→17 при заряженном оружии. Картечь смягчена на 9–18 при штатной настройке. Проверить доступный шаг к видимой цели без потери выстрела, удержание укрытия, запрет сближения при ранениях, раздельно пулю 614. Один шаг move_to требует игровой проверки на препятствия, анимацию, скрипты клетки. Проверить пользовательский приоритет стрельбы, пустой магазин, отступление и отсутствие блокировки других ходов. В классическом режиме архив баллистики отключён.
- Нью-Рино 25/31, 41 из 89 атак без завершения, все по 16777663, в обоих режимах. В логе отсутствует nfmiriba.frm. В архиве объединены 165 шестинаправленных анимаций, 6 замен движений той же модели, nfchl2 заменён на штатного nfchld с прежним индексом. Проверить очередь и одиночную атаку, расход ОД, падение и смерть. Не считать каждый обрыв доказанной ошибкой анимации.
- SLOT49 прочитан без изменений. med4.down.v1[18097]=29, привязка 16777313. Снять старую отметку при HP>1, проверить загрузку и конец боя без урона, реальное падение на 1 HP, Доктора и обычный нокаут. Момент появления старой метки не установлен.
- tools/test_115_range.py PASS, 144000 модельных комбинаций, паритет двух каналов, пробная установка баллистики с резервированием в temp. Проверка подписи отклоняет неподписанный манифест штатно. Сеть и бой не проверялись. До распространения проверить право распространения добавленной графики, согласовать номер и актуальность базы, протестировать, подписать отдельно.
- Приватный сборщик v5 отдельно Backups/pre_115_range/private_v5/patch099.dat, фаза 2 сохраняет наблюдение, J для дробовиков вне партии. Не включать 098/099 в релиз. 23 теста отчёта. В игре ещё прежний сборщик.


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

Подробный отчёт по `RC2`: [Docs/REPORT_1_1_4_RC2_RU.md](REPORT_1_1_4_RC2_RU.md). Ведомость изменений `RC2`: [PATCH_INPUTS_1_1_4_RC2.json](_archive_unused/2026-12/release_manifests/PATCH_INPUTS_1_1_4_RC2.json).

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


---

## 6. Обновление с рабочего ПК (30.12.2026 15:40 UTC · `FIX-208` · цель `v1.1.5`)

**Статус:** `TESTING · RELEASE_HOLD: YES` (требуется пересборка 4 каналов `1.1.5` на домашнем ПК, живой тест `SLOT49`, проверка `Heap Warning 9115 Б`, ревью `Astra` и подпись `Ed25519`).

### Что исправлено и проверено локально на рабочем ПК
1. **Локальный анализатор `UWE Analytics` (`patch099.dat`, вне Git и релизов):** пересобран `tools/uwe_analytics/build.py` (точный SHA-256 `692ee8b22de81bca8f25319dff369482878296600e2efcc67b6c66b4b3cd24d9`), установлен в `C:\AG Projekt\Fallout2_Ultimate\Fallout2_Gameplay\patch099.dat`, создан `UWE_Analytics\Refresh.cmd` (`--folder "%~dp0."`). `test_report.py`: `22/22 OK`.
2. **P0 `npc_variety.dat` (`17cd569ba3ad6e037a87ce90215a515ca5186b554b91d99ae38d39d45673f1cc`, `2 592` записи, `73 202 656` Б):** добавлены `462` донорских анимации `ba, bb, bd, bo, bp` (+ `ch, cj` для `nfmiri`, `.fr0..fr5`/`.frm`) из `Mutants Rising v1.0.2` для `15` моделей; из активных `add_pool` в `standalone_mods/npc_variety/scripts/gl_npc_variety.ssl` (`0f0e7163abbf`) временно убраны `8` моделей с неустранимыми пропусками (`HMCMBL`, `HMCMBR`, `HMWAR2`, `NFCHL2`, `NMRAID`, `NMBRSR`, `NFD2GL`, `NFDGLW`). В `tools/test_npc_variety_pools.py` добавлена проверка `ba..bp` + `ch/cj` для `nfmiri` -> `[PASS] (74 FID, 0 ошибок)`.
3. **P1 `tools/gl_companion_revive.ssl` (`d7db7fa9334c`, `qa_medicine_nagor_revive.dat 87879d2a5105c6b37281bb8a298760f427cde6e879b77436bacdfdcc1654f228`) + `tools/ecco_top_vcdrtroy.ssl` (`5cc733f1be10`, `ecco_top_compat.dat f05da54c7df6ba15466e4d0a1b1b4468b388c770444c76f4fc7cd94c1e9b199d`):** добавлены `cur_hp > 1` гард в `is_critter_downed()`, `wake_if_externally_healed(c)` и `TROY_CLEAR_KO` (`OBJ_DATA_DAMAGE_FLAGS = 0x44`) для всех `17` спутников у Доктора Троя.
4. **Weapon-role AI (`standalone_mods/combat_ballistics/scripts/gl_pbs_ai.ssl` -> `697f3d517cb7`, `combat_ballistics.dat 6c4b54fbac36e7866341f89cb31afea42d815ed73f4cbe0ca569bd57e7406821`):** добавлены `HOOK_COMBATTURN` (без мутации `OBJECT_AI_PACKET`), `HOOK_FINDTARGET` и весовые поправки `HOOK_BESTWEAPON` для дробовиков (`caliber=11`, PID `94, 242, 268, 354, 385`) и винтовок (`range >= 25`). Новый ключ `ecco_config/combat.ini [AI] weapon_role_ai=1` (выкл. при `ClassicCombat=1`).
5. **`tools/publish_update.py:298-301`:** добавлен `Test-Path -LiteralPath $c -PathType Container -ErrorAction SilentlyContinue` перед `Join-Path` (исправлен `DriveNotFoundException` на ПК без диска `E:`; проверено в PS 5.1).
6. **`tools/release_staging.py` + `installer/release_allowlist.json` (`2 919 -> 2 914`):** исключены `5` внутренних `.md` (`ENGINE_AUDIT_PROTOCOL.md`, `PROJECT_MAP.md`, `PRODUCT.md`, `FALLOUT_LORE_CANON.md`, `MASTER_CHANGELOG.md`) из поставки игрокам (в Git оставлены).

### Что осталось сделать на домашнем ПК
- Перенести/пересобрать `npc_variety.dat` (импортировать те же `462` `.fr0..fr5`/`.frm` из `Mutants Rising v1.0.2`), `qa_medicine_nagor_revive.dat`, `ecco_top_compat.dat`, `combat_ballistics.dat`.
- Проверить `Heap Warning: Could not allocate block of 9115 bytes` после правки `npc_variety.dat`.
- Прогнать полный `unittest discover` (на рабочем ПК нет `cryptography`, `webview`, `PyInstaller`), пересобрать 4 канала **`v1.1.5`**, провести живой тест (`SLOT49`, Сулик `75/77 HP`, охрана ГУ с дробовиками), отдать на ревью `Astra` и подписать `Ed25519`.

### 7. Дополнение `FIX-209` (30.12.2026 17:10 UTC · цель `v1.1.5`)
- **R1 Initiative (`standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl` -> `gl_combat_ballistics.int` `132 414` Б `66ad31e8ae3d906f4e3f63c7dbec8b8c5359dfc0ef50cf0b75de74c37961fb21`, `combat_ballistics.dat` `42 165` Б `9f80ae31e97cf02222829e8e58b39956dd05abd8c7bdef39f71ff1d734418189`):** убраны пропуск полного хода (`set_sfall_return(1)`) и двойной учёт `STAT_ag * 2`. Новые правила по умолчанию: `IgnoreCreatures=1` (только `men/women/children/super_mutant/ghoul/robot`), `RequireSneakOrRange=1` (скрытность или дистанция `>= MinInterceptDist=6`), учёт `ClassicCombat=1`, штраф ОД `ApPenalty=2` с полом `MinEnemyAP=2` через `set_critter_current_ap` (старый пропуск только при `ApPenalty=0`). Добавлена строка `{102}` (RU `CP1251` / EN `Latin-1`) в `combat_ballistics.msg`. В `combat_ballistics.dat` сохранён `FIX-208` `gl_pbs_ai.int` (`697f3d517cb7`) и подтянут `RC2` `COMBAT-LAST-CHARGE` (`PID 399`/`407`). Бэкап: `Backups/pre_fix209_20261230/`.
- **Находки живого теста Храма 30.12.2026:**
  - `Heap Warning: Could not allocate block of 16740/11190 bytes` и `Out of memory in lips_load_file` воспроизводятся уже в `ARTEMPLE`/`ARCAVES` (не от `npc_variety.dat`).
  - В локальной `UWE_Analytics\` создан `local.ini` (`Enabled=1`, `Pages=0`, `Build=115`) — требуется перезапуск игры для старта записи `p1.ini`.
  - В `gl_zzuwestat.ssl:268`, `gl_combat_ballistics.ssl:2920`, `gl_uwe_range.ssl:175,178` обнаружен пропуск префикса `mods\` у `get_ini_setting` (сверить строку `L` первого `p1.ini`).

### 8. Обновление анализатора `LOCAL-STATS v5` (30.12.2026 17:30 UTC · вне релизов)
- **Артефакт (только локально, вне Git):** `tools/uwe_analytics/patch099.dat` -> `C:\AG Projekt\Fallout2_Ultimate\Fallout2_Gameplay\patch099.dat` (`27 007` Б, SHA-256 `a3d3656c6345e1ef8a4674f70c560bf24cc2fd3b66b6774adcf5272f2c94a078`). Бэкап v4: `Backups\pre_analytics_v5_20261230\patch099.dat` (`692ee8b22de81bca8f25319dff369482878296600e2efcc67b6c66b4b3cd24d9`). `patch098.dat` не тронут (`300a1bf73a04...`).
- **Исправлено в `gl_zzuwestat.ssl` (strict observer-only, без `set_sfall_return`/RNG/динамических массивов/записи в объекты):**
  - Префикс `mods\` в `L`: `mods\rpg_balance_2026.ini|BalanceMode|ClassicCombat` и `mods\combat_ballistics.ini|PlaytestMove|Enabled` + конфиг-снимок `C,8`.
  - Новые аддитивные события (старые схемы `v1..v4` сохранены без изменений): `Y` (`HOOK_COMBATTURN` `prior` и `dt_ms` для R1/пропусков), `O` (`HOOK_TOHIT` 1 раз на атаку в `watch_roll` без hover-спама + `attack_ms`), `N` (`HOOK_EXPLOSIVETIMER`), `C` (`1..4` исход медицины/навыков `HOOK_USESKILL`/`HOOK_USEOBJ` по `dude_obj` до->после, `5` перезарядка в бою, `6` потеря ОЗ вне атаки по яду/ранам, `7` `hp_after` основной + до 5 доп. целей, `8` конфиг), `J` (запасы `22` предметов ближнего боя/метания/гранат/взрывчатки/антирадина/антидота).
  - Буфер записи в память (`FLUSH_SOFT_LEN=200`, `FLUSH_HARD_LEN=220`, `FLUSH_MAX_CNT=4`, сброс на `L/I/H/E/F/M/X/N/T(0)`, `watch_mode`, `map_exit_p_proc` и при простое `>=1000` мс).
- **Исправлено в `report.py`:**
  - Выстрелы с `r['prior'] != 0` по исходной цели больше не выбрасываются (`intervened=1`); отклоняется только `actual != target`.
  - Агрегируются все `D` (очереди, дробовики, взрывы, мультицель) + реальная потеря ОЗ из `C/7`.
  - Расширенный словарь `WEAPONS` + автозагрузка `pro_item.msg` (`CP1251`, на живой сборке загружено `641` имя).
  - `health()` принимает `rev in (4, 5)` и выводит `Build > version.json` информационной строкой (`#87dbc2`) вместо ложного предупреждения.
  - Новые разделы отчёта: холодный бой/метание, перехват инициативы/пропуски хода, укрытия/`HOOK_TOHIT`, таймеры взрывчатки, результаты медицины/навыков, перезарядка, потеря ОЗ вне атаки, производительность (`get_uptime`, мс).
- **Проверки:** `compile.exe -O2` exit 0 (0 ошибок, 0 предупреждений), `unittest` `28/28 OK`, живой `report.py --folder ...\UWE_Analytics` OK (`0` событий до первого запуска игры с `local.ini`), `check_patch_board.py` exit 0.
- **Оставшиеся замечания вне области анализатора:** пропуск `mods\` подтверждён в `standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl:2956` (сдвинулось с `2920` после `FIX-209`) и `standalone_mods/combat_ballistics/scripts/gl_uwe_range.ssl:175,178`. Исход медицины (`C,1..4`) отслеживает только `dude_obj` (не указатели на спутников, чтобы исключить риск устаревших ссылок); в таблице `HOOK_TOHIT` `gl_combat_ballistics.ssl:2009` перезаписывает `arg0` до `watch_tohit`, поэтому общий сдвиг следует смотреть по `Raw` vs `Итог хуков`.
- **Следующий шаг:** 1 запуск игры + загрузка сейва для создания `p1.ini`, затем прогнать `UWE_Analytics\Refresh.cmd` и проверить все новые разделы по реальным данным; решить, коммитить/пушить ли `FIX-208` + `FIX-209` + исходники `LOCAL-STATS v5` в `origin/main` (без `patch099.dat`/`UWE_Analytics/`).

### 9. Синхронизация на дом с рабочего ПК (30.12.2026 17:38 UTC)
- **Ветка:** `main` (`origin/main`), всё запушено для продолжения дома.
- **Очередь правок с живого плейтеста (готовые спецификации без повторного анализа):** [Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md](PLAYTEST_FIX_QUEUE_20261230_RU.md) (`FIX-210` P0 вырубленный геккон/негуманоиды + мёртвый `ProneEyes` при `V3.2`, `FIX-211` P1 мягкая дальность `320/7/280`, `STATS-V5.1` P1 `C,7` без `prior` и `sfall_func1("get_sfall_return", 0)`, `INI-MODS-PREFIX` P2 `gl_combat_ballistics.ssl:2956` + `gl_uwe_range.ssl:175,178`, `BAL-THROW-CRIT` P2 баланс критов на метании).
- **Сейв владельца (ПЕРВЫЙ СЛОТ!):** [Agent_Bridge/Work_Sync_20261230/SAVEGAME/SLOT00/](../Agent_Bridge/Work_Sync_20261230/SAVEGAME/SLOT00/) (`slotdat.ini`: `ListNum=0`, `PageOffset=0`, герой `RSnich`, Арройо, время файла `30.12.2026 19:59:14`, `215 233` Б; см. `README_SLOT01_RU.md`).
- **Логи плейтеста `UWE_Analytics`:** `Agent_Bridge/Work_Sync_20261230/UWE_Analytics/{local.ini,p1.ini,p2.ini}` (`16` атак, `A#1..A#16`). При переносе домой не затереть свои старые страницы `p1/p2` без бэкапа.
- **Только локально (`.dat` вне Git, пересобрать дома):** `npc_variety.dat`, `qa_medicine_nagor_revive.dat`, `ecco_top_compat.dat`, `combat_ballistics.dat`, `patch099.dat` (`tools/uwe_analytics/build.py`), `patch098.dat`.
- **Важно про приватность:** репозиторий `laptev106-code/fallout2-ultimate-wasteland-2026` имеет видимость `PUBLIC`; в `SLOT00` и `p1/p2.ini` только игровое состояние без паролей/ключей/путей ОС.

### 10. Финальная синхронизация конца дня с рабочего ПК (30.12.2026 18:50 UTC / 21:50 МСК)
- **Свежие сейвы (`Agent_Bridge/Work_Sync_20261230/SAVEGAME/`):**
  - `SLOT00` (`21:45:18`, `38` файлов, `283 856` Б, `RSnich`, Арройо).
  - `SLOT01` (`21:49:24`, `39` файлов, `358 444` Б, `RSnich`, Арройо - самый свежий).
  - `slotdat.ini` (`ListNum=1`, `PageOffset=0`).
- **Все логи плейтеста (`Agent_Bridge/Work_Sync_20261230/UWE_Analytics/`):** `local.ini` + `p1.ini .. p8.ini` (`9` файлов, `76 976` Б).
- **Новые материалы, добавленные после коммита `4b2ec26`:**
  - `Agent_Bridge/THROWING_PROBLEM_REPORT_20261230_RU.md` (полный разбор метания `RPU/EcCo/UWE/MR` + `p1+p2.ini`).
  - `Agent_Bridge/PROMPT_GPT_DOT_THROWING_BALANCE_20261230_RU.md` (детальный промт на 8 блоков для GPT/AI Dot -> ответ в `THROWING_BALANCE_SOLUTION_DOT_RU.md`).
  - `IDEAS_BACKLOG.md`: добавлены `IDEA-003` (оружие `MR v1.0.2`, позже `Sonora`/`Nevada`), `IDEA-004` (дополнение к «Закону Пустоши» / `FIX-214`), `IDEA-005` (карма/репутация `Q-REP-KARMA`).
  - `Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md`: доведены до готовых техспек `FIX-210..215`, `STATS-V5.1`, `BAL-THROW-CRIT`, `WAKIZASHI-PRO-REVERT`, `INI-MODS-PREFIX`, `AREA-LOOT-CORPSES`, `Q-REP-KARMA`, `Q-OWNER-1-COMPAT`, `HEX-ZIGZAG`.
- **Корень бага маленькой глобальной карты (`FIX-215`):** `ddraw.ini` НЕ сброшен (`ExpandWorldMap=1`, `WideWorldMap=1`). В живом `f2_res.ini:28-29` стоит `SCR_WIDTH=960, SCR_HEIGHT=540`, а рамки `.frm` имеют размер `890x720` (`worldmap.frm`) и `1280x720` (`worldmap_wide/ws.frm`). Вернуть `1280x720` в `f2_res.ini` и убрать `960x540` из пресета лаунчера для `Fallout2_Gameplay`.
