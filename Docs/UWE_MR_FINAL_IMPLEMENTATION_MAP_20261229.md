# Полная карта реализации (Senior Blueprint): Mutants Rising → Fallout 2 UWE (`v1.1.4+`)

> **Дата:** 2026-12-29
> **Статус:** `[READY FOR GO/NO-GO]` — **в игру ничего не внедрено**. Файлы `E:\Games\Fallout2_Ultimate\`, `NEXT_PATCH.md`, `Docs/PATCH_INPUTS.json`, `Fallout.md`, `checksums.json`, лаунчер и сейвы не изменялись.
> **Предшествующие документы:** [MR_ADAPTATION_AND_BLEEDING_FOR_ASTRA_20261229.md](MR_ADAPTATION_AND_BLEEDING_FOR_ASTRA_20261229.md), [MR_UWE_ASTRA_DECISIONS_20261229.md](MR_UWE_ASTRA_DECISIONS_20261229.md), [MR_UWE_NONBLEEDING_REVIEW_20261229.md](MR_UWE_NONBLEEDING_REVIEW_20261229.md).
> **Правило первоисточника соблюдено:** все факты ниже проверены непосредственно по `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\`, `E:\FALLOUT Ult pjt\`, `E:\Projects\Fallout2_DevKit\repos\sfall\` и `fallout2-ce\`.

---

## 0. Жёсткие инварианты и границы пакета

1. **Профиль:** строго `Fallout2_Gameplay`. Профиль `Fallout2_HD` (`Dustlight CE`), релиз `v1.1.3` и локальные `patch098.dat` / `patch099.dat` (`UWE_Analytics`) не затрагиваются.
2. **Очередь:** установка в живой `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` допускается **только** после команды владельца и закрытия/разрешения по активным замерам Astra (`RELEASE_HOLD: YES` в `NEXT_PATCH.md`).
3. **Запреты:**
   - не править `rpu_y_ecco.dat`, `rpu.dat`, `master.dat`, `rpu_russian.dat` напрямую (правим строго фактических VFS-победителей из §2);
   - не расширять `VAULT13.GAM` (`GVAR <= 790`, чужие `GVAR 884..1072` запрещены);
   - не писать в память `0x400000+` (`write_byte`/`write_int`);
   - не создавать второй конкурирующий `HOOK_CALCAPCOST` или перехватывать чужие `HOOK_USESKILL`/`HOOK_USEOBJON` без `earlier_ownership`;
   - не менять патроны (`ecco_config\loot.ini`, `barter.ini`), `Silent Running` (остаётся на 6 ур., `DontTurnOffSneakIfYouRun=0`), копья (`4/5`), `Bonus Rate of Fire` (выключен), 48 новых/52 изменённых ствола MR, `Books.ini`, `party.txt`, `town_law_nonlethal`, `ClassicCombat=1` (должен выключать кровотечение, кровяные перки и новую таблицу перезарядки).
4. **Что входит в один проход реализации:**
   1) кровотечение ГГ (база MR + фильтр источников + единый пол `25% max HP`);
   2) HUD состояний: кровь, яд, бомба (только достоверные значения);
   3) индивидуальная цена перезарядки `2 / 3 / 4 ОД` (`Fast Reload` → `1 / 1 / 2`) через одну таблицу `[RELOAD_COST]`;
   4) умеренная подсветка 4 энерго-/огнемётных стволов (`233`, `397`, `11`, `400`);
   5) `Gifted` → `set_perk_freq(4)` для новых персонажей (`Skilled` и слоты `14`/`15` не трогаем);
   6) выбираемые перки «Низкое давление» и урезанная «Росомаха» (без `+10% DR`);
   7) «Змееед» (`perk 30`) → `Level=3`;
   8) *опция по команде владельца:* «Громила» (`t1`: `-1 ОД`, `+20` фунтов, без второго `+2 ST`).

---

## 1. Подтверждённые движковые ловушки (уже закрыты в проекте)

| # | Ловушка (подтверждена в исходниках) | Как закрываем |
|---|---|---|
| **T1** | `SetPerkFreq(i)` в `sfall/Modules/Perks.cpp:143-160` — **глобальная переменная процесса (`PerkFreqOverride`)**, НЕ сохраняется в сейве. Если загрузить героя с `Gifted`, а затем другого без `Gifted`, частота `4` залипнет! | На **каждом** `game_loaded` явно вызывать `set_perk_freq(4)` только при `GF_MODE == 1 && has_trait(TRAIT_TRAIT, dude_obj, TRAIT_gifted)`, иначе **всегда** `set_perk_freq(0)` (откат к штатным `3`, или `4` для `Skilled`). `GF_MODE` ставится единожды: `1` если `level == 1 && xp == 0`, иначе `2` (старый сейв не трогаем). |
| **T2** | `fallout2-ce/src/object.cc:1753-1755` и `gl_combat_ballistics.ssl:1626-1629` вычитают собственный `OBJ_DATA_LIGHT_INTENSITY` у `dude_obj`. На NPC свет работает на шанс попадания, на герое — освещает только окружение. | `night_penalty` не переписываем. В описании оружия и логах честно указываем: *«Освещает пространство вокруг; в темноте подсвечивает NPC-владельца. Влияние на скрытность проверяется в игре».* |
| **T3** | `mf_add_iface_tag()` (`sfall/.../Interface.cpp:237-241`) поддерживает **до `126` тегов**; индексы `0..4` заняты ванилью (`0` SNEAK, `1` POISONED, `2` RADIATED, `3`/`4` и др.). В `intrface.msg` UWE `{105}`/`{106}` заняты переломами, `{107..109}` пустые. | Не хардкодить номер `5` как в MR. Вызывать `add_iface_tag()` на `game_loaded` и сохранять вернувшийся `tag_id` в переменной скрипта (не в сейве); для подписи использовать `set_iface_tag_text(tag_id, text, color)` с коротким RU/EN словом (`КРОВЬ` / `BLEED`). |
| **T4** | `AdjustPoison_Script` (`sfall/.../ObjectHs.cpp:332-349`): `args[2]` ненулевой (отрицательный HP-урон) **только** при вызове из `critter_check_poison_` (`0x42D32C + 5`). При укусе скорпиона или антидоте `args[2] == 0`. | Фильтруем реальный тик яда строго как `arg0 == dude_obj && arg2 < 0`. Только тогда обновляем `PS_TICK`, `PS_PER` и `PS_DMG`. |
| **T5** | `HOOK_EXPLOSIVETIMER` (`#33`) при провале `Traps` (`arg2 == 1`) позволяет движку подорвать заряд случайно вне `arg0`. Плюс старые сейвы с уже взведённой бомбой не имеют записи в нашем `saved_map`. | Если `arg2 != 2`, сохраняем статус «сбой детонатора» без секунд. При смене карты, загрузке с чужим `map_idx`, исчезновении активного `PID 206/209` или `HOOK_ONEXPLOSION` (`#36`) очищаем запись. |
| **T6** | `gl_weapon_reload` MR был `3/4 ОД`, а не `2/4`; `glaimwep` (`0x23E`) — это `force_aimed_shots`, а не запрет; `Silent Running` (`№15`) уже на `6` ур. (`perk.cc:72`), а на `18`-м — `Silent Death` (`№25`). | Всё учтено: `[RELOAD_COST]` использует `2/3/4`, `glaimwep` не переносим, `Silent Running` не трогаем. |
| **T7** | `gl_pbs_apcost.int` побеждает из **`qa_ecCo_apcost_fix.dat`**, `gl_pbs_healing_skills.int` — из **`qa_medicine_nagor_revive.dat`**, `perk.msg` — из **`ecco_top_compat.dat`**. | Правки вносим строго в победившие архивы (не в `rpu_y_ecco.dat`!). |
| **T8** | Коллизия `gl_status_bleeding` с `Medicine V3` (`gl_companion_revive.ssl`) и `gl_survival_rest.ssl` на `HOOK_COMBATDAMAGE`, `HOOK_USESKILL`, `HOOK_USEOBJON`, `HOOK_RESTTIMER`. | `status_hud_bleeding.dat` **не** обрабатывает лежачих напарников (`target != dude_obj` сразу выход в ветках лечения), в `HOOK_COMBATDAMAGE` только читает без перезаписи `ret`, уважает `earlier_ownership`, а перевязку на полном HP / потолке лечения делаем прямо в `gl_pbs_healing_skills.ssl`. |

---

## 2. Матрица VFS-победителей, файлов и владельцев

| Ресурс / файл | Текущий VFS-победитель (`Gameplay`) | Кто и что меняет | Новые файлы / примечания |
|---|---|---|---|
| **Новый модуль** `mods/status_hud_bleeding.dat` | нет | `gl_status_bleeding.ssl`, `gl_weapon_glow.ssl` (добавляется в конец `mods_order.txt`, до/после `combat_ballistics.dat` — сверить порядок `HOOK_COMBATDAMAGE` `spec`!) | + `mods/status_hud_bleeding.ini` (независимые тумблеры на каждую фичу). |
| `scripts/gl_pbs_apcost.int` | `qa_ecCo_apcost_fix.dat` | `tools/_pbs_fork/gl_pbs_apcost.ssl` (`:433`, `:486`) | Читает `[RELOAD_COST]` из `ecco_config\combat.ini`. |
| `scripts/gl_combat_ballistics.int` | `combat_ballistics.dat` | `standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl` (`:2659`) | Читает тот же `[RELOAD_COST]` в `cb_ag16_can_step_ap`. Больше ничего в баллистике не трогаем! |
| `ecco_config\combat.ini` | прямой файл в `Fallout2_Gameplay\ecco_config\` | Добавить секцию `[RELOAD_COST]` | Единственный источник правды для `PID -> AP`. |
| `scripts/gl_pbs_healing_skills.int` | `qa_medicine_nagor_revive.dat` | `tools/_pbs_fork/gl_pbs_healing_skills.ssl` | Снятие крови при успешном `First Aid` (включая полный HP / потолок лечения, если `BL_WND > 0`). |
| Городские врачи | `ecco_top_compat.dat`: `vcdrtroy.int`, `rcdrjohn.int`, `fcdrfung.int`<br>`rpu_y_ecco.dat`: `scdocjub.int`<br>`rpu.dat`: `hcdoc.int`, `viautdoc.int`, `ccdoctor.int`<br>`master.dat`: `docwu.int` | Проверить наличие `.ssl`-исходников на шаге 1 реализации (`ecco_top_vcdrtroy.ssl` уже в `tools\`). Где `.ssl` нет — не патчить байткод вслепую; вместо этого проверить общий безопасный хук/сброс или декомпилировать целевую процедуру лечения отдельно и явно отметить непокрытых врачей! | **Критический пункт:** `vcdrtroy` (ГУ), `rcdrjohn` (Реддинг), `fcdrfung` (СФ), `scdocjub` (НКР), `hcdoc` (БХ), `viautdoc` (Автодок ГУ), `ccdoctor` (Наварро), `docwu` (проверить кто это; плюс `nceldrid` / `nimedica` / `ntlydrom` / `ncrenesc` если лечат!). |
| `sfall\perks.ini` | прямой файл в `Fallout2_Gameplay\sfall\` | `[30] Level=3` («Змееед»); опционально `[Traits] Enable=1` + `[t1]` («Громила») | **Не** трогать `[3]`, `[5]`, `[15]`, `[23]`, `[101]`. |
| `text/{russian,english}/game/perk.msg` | `ecco_top_compat.dat` | Описания `Snakeater` (при желании уточнить ур. 3); строки перков крови храним в **своём** `status_hud_bleeding.msg` (подключается через `add_extra_msg_file`), чтобы не раздувать `perk.msg`! | `CP1251` (RU) / `Latin-1` (EN), паритет 1:1. |
| `text/{russian,english}/game/trait.msg` | `rpu_russian.dat` / `rpu.dat` | **Оверлей** в `status_hud_bleeding.dat` (или `ecco_top_compat.dat`): обновить текст `Gifted` (RU/EN: «перк раз в 4 уровня») и опционально `Bruiser` (`-1 ОД`, `+20 фунтов`). | Проверить, чтобы `rpu_russian.dat` и `rpu.dat` не трогались напрямую. |
| `text/{russian,english}/game/intrface.msg` | `rpu_russian_uncensored.dat` | Оставляем `{100..106}` нетронутыми; для крови используем динамический `add_iface_tag()` + `set_iface_tag_text()`. | Проверить на живом UI, не обрезает ли шрифт подпись. |
| `launcher_nextgen/` + `release_defaults/` | `main.py`, `mods_data.js`, `i18n.js`, `index.html`, `updater.py` | 1 карточка `[ТЕСТИРУЕТСЯ]`, WebP-постер 16:9, чтение/запись `status_hud_bleeding.ini` (и `mods_order.txt` в `update_scope.py`!), `CHANGELOG_2026.txt`, `checksums.json` (оба зеркала). | Помним `Launcher-First Lock`: все ключи INI зеркалить в `main.py` и `release_defaults/`. |

---

## 3. Реестр глобальных переменных (`set_sfall_global <= 8` ASCII) и `saved_map`

Проверено против всех существующих скриптов (`: 410169`, `M4_DSLP1`, `DYN_BLK1`, `DYN_CAUG`, `DYN_WCNT`, `DYN_WPEN`, `M4_RESTM`, `NAG_ALLY`, `NAG_CHAS`). Пересечений **0**:

| Ключ | Тип | Диапазон / смысл |
|---|---|---|
| `BL_VER` | int | Версия схемы сохранения (`1`). `0` = старый сейв (старт с нуля). |
| `BL_WND` | int | Число активных ран на `dude_obj` (`>= 0`). |
| `BL_BCT` | int | Счётчик вызовов хода в бою (`0..6`; удар на `4`-м без перка, на `7`-м с «Низким давлением»). |
| `BL_MTR` | int | `game_time` следующего тика потери HP на карте (`0` = неактивно / в бою). |
| `BL_TRV` | int | Накопленный остаток тиков пути/долгого отдыха (`0..35999`). |
| `BL_PRV` | int | Последний обработанный `game_time` (защита от двойного списания при смене режимов `бой ↔ карта ↔ отдых ↔ путь`). |
| `BL_LBP` | int | `0/1` — куплен перк «Низкое давление». |
| `BL_WLV` | int | `0/1` — куплен перк «Росомаха» (гарантирует **однократную** выдачу `+5 HR`!). |
| `GF_MODE` | int | `0` = не определено, `1` = новый герой (правило `Gifted -> perk_freq=4`), `2` = старый сейв (правило выключено). |
| `PS_TICK` | int | `game_time` последнего реального тика яда (`arg2 < 0`). |
| `PS_PER` | int | Измеренный период между последними двумя тиками яда (`0` = пока неизвестен). |
| `PS_DMG` | int | Последний урон от яда (`< 0`, сохраняем модуль; `0` = пока неизвестен). |

**Массив бомб в сейве (`saved_map`):** ключ `"bl.bmb.1"` → map `slot_key -> [end_tick, map_idx, elev, ok_flag, pid, obj_ptr_or_tile]`.
- При `HOOK_EXPLOSIVETIMER` (`#33`): `ok_flag = 1` если `arg2 == 2` (успех `Traps`), иначе `0` («сбой детонатора», точные секунды не рисуем).
- Очистка записи: `HOOK_ONEXPLOSION` (`#36`, с проверкой совпадения `map_idx` + близости/типа, не удалять чужую бомбу при взрыве гранаты!), смена `cur_map_index`, обезвреживание/отсутствие активного `PID 206`/`209`, либо просрочка на `> 5` с после `end_tick` с подтверждённым исчезновением предмета.
- **Важно:** при 2+ активных бомбах на текущей карте HUD показывает ближайший подтверждённый `end_tick` и общее число `(N)`. Неизвестные мины/ловушки не раскрываются.

---

## 4. Точные таблицы данных (на базе всех 129 стволов UWE)

### 4.1. `ecco_config\combat.ini` — `[RELOAD_COST]`
*(По умолчанию `Default=3`, для `PERK_weapon_fast_reload (65)` формула `max(1, cost / 2)` → `2→1`, `3→1`, `4→2`.)*

```ini
[RELOAD_COST]
Enabled=1
Default=3
; 2 AP (Fast Reload -> 1): пистолеты и ПП со сменным магазином
; 8=10mm Pistol, 9=10mm SMG, 16=Laser Pistol, 18=Desert Eagle .44, 22=14mm Pistol,
; 24=Plasma Pistol, 120=Alien Blaster, 122=9mm Mauser, 296=H&K P90c, 332=Grease Gun,
; 388=Needler Pistol, 393=Phazer, 394=PPK12 Gauss Pistol, 396=YK32 Pulse Pistol,
; 402=Magneto-Laser Pistol, 404=Desert Eagle Exp, 406=Plasma Pistol Exp, 575=Blaster,
; 617=Taser, 629=9mm SMG, 644=14mm SMG, 647=Makeshift Laser Pistol
8=2
9=2
16=2
18=2
22=2
24=2
120=2
122=2
296=2
332=2
388=2
393=2
394=2
396=2
402=2
404=2
406=2
575=2
617=2
629=2
644=2
647=2
; 4 AP (Fast Reload -> 2): ленты, большие короба, баллоны огнемётов, многозарядный гранатомёт
; 11=Flamer, 12=Minigun, 28=Gatling Laser, 387=M60, 389=Avenger Minigun,
; 395=Vindicator Minigun, 400=Improved Flamer, 634=MGL (6-зарядный барабан 40mm),
; 646=Incinerator (10-зарядный баллон), 518=Dual Minigun, 520=Heavy Dual Minigun
11=4
12=4
28=4
387=4
389=4
395=4
400=4
518=4
520=4
634=4
646=4
```
*Всё остальное (`10, 13, 15, 23, 94, 143, 233, 241, 242, 268, 283, 287, 299, 300, 313, 350, 351, 352, 353, 354, 355, 385, 391, 392, 397, 398, 401, 403, 405, 500, 630, 643, 648`) автоматически получает **`3 ОД`** (`1 ОД` с `Fast Reload`). Спорные кандидаты на 1-м тесте: `283` Tommy Gun (диск 50), `355` LSW (40), `634` MGL (6 гранат) — проверить ощущением на 8/9/10/12 ОД!*

### 4.2. Фильтр источников кровотечения (`gl_status_bleeding.ssl`)
Условие: `target == dude_obj`, `net_dmg >= 5`, **подтверждённый крит**, `weapon_dmg_type` (`dt`) **и** проверка `PID` + `hitMode` (приклад огнестрела и безоружные кулаки отклоняются!):
- **`dt == 0` (`DMG_normal_dam`) — РАЗРЕШЕНЫ:**
  - огнестрел с режимом `single`/`burst` (`m in {6, 7}`), **кроме** BB-ружей (`161`, `162`, `261`);
  - колющее/режущее/пила/когти: `4` (Knife), `7` (Spear), `45` (Throwing Knife), `116` (Ripper), `234` (Spiked Knuckles), `236` (Combat Knife), `280` (Sharpened Spear), `319` (Switchblade), `320` (Sharpened Pole), `365`/`583` (Plant Spike), `371`/`372` (Claw), `383` (Shiv), `517` ("Little Jesus"), `522` (Wakizashi), `530` (End Boss Knife), `611` (Hatchet), `639` (Piston Spear), `640` (Deathclaw Gauntlet).
  - *Исключены:* `weapon == 0` (кулаки), `5, 6, 19, 20, 21, 115, 235, 292, 293, 384, 386, 407, 423, 426, 486, 489, 496, 497, 637, 638` (тупое/ударное/кастеты/камни/бумеранг).
- **`dt == 6` (`DMG_explosion`) — РАЗРЕШЕНЫ только осколочные:** `25` (Frag Grenade), `613` (Home-made grenade), `630`/`634` (Grenade Launcher / MGL — только с патроном `631`, НЕ зажигательным `632`!). *Исключены:* `13`/`270` (ракеты), `159` (Molotov), `421` (Holy Hand Grenade), `51`/`85` (Dynamite/Plastic — фугас).
- **`dt in {1, 2, 3, 4, 5}` (лазер, огонь, плазма, электро, EMP):** **всегда исключены.**
- Неизвестный `PID` / `hitMode`: **пропуск** (безопасный fail-closed).

### 4.3. Свет оружия (`gl_weapon_glow.ssl`, `HOOK_INVENWIELD` #25)
| Оружие | PID | Яркость / радиус | Условие |
|---|---:|---:|---|
| Turbo Plasma Rifle | `233` | `35 / 2` | В активной руке + `ammo > 0` |
| YK42B Pulse Rifle | `397` | `35 / 2` | В активной руке + `ammo > 0` |
| Flamer | `11` | `45 / 3` | В активной руке + `ammo > 0` |
| Improved Flamer | `400` | `45 / 3` | В активной руке + `ammo > 0` |

**Защита от конфликтов света:** запоминаем собственный вклад на каждом владельце (небольшая `temp`/`saved`-карта `[obj -> [prev_int, prev_rad, our_int, our_rad]]`, **без** обхода всех существ каждый кадр!). Обновляем строго на событиях: `HOOK_INVENWIELD` (`#25`), смена активной руки (`HOOK_GAMEMODECHANGE` / `HOOK_KEYPRESS`? лучше `HOOK_AFTERHITROLL` / `HOOK_COMBATTURN` после расхода последнего заряда + `map_enter_p_proc` + `HOOK_ONDEATH`). Если на объекте уже висит свет сильнее нашего (напр. факел `79`/`205`) — **не трогаем и не гасим**. При снятии восстанавливаем `prev`, а не `(0, 0)`.

---

## 5. `mods/status_hud_bleeding.ini` (контракт всех независимых тумблеров)

```ini
; [ТЕСТИРУЕТСЯ] Status HUD, Bleeding (MR-adapted), Weapon Glow & Gifted Perk Freq
[General]
Enabled=1
DebugLog=0

[Bleeding]
Enabled=1
MinCritDamage=5
CombatCallsBase=4
CombatCallsLowBP=7
MapSecBase=30
MapSecLowBP=60
TravelMinBase=30
TravelMinLowBP=60
MinHpFloorPct=25

[Perks]
BleedingPerksEnabled=1
LowBPLevel=12
LowBPMinEN=6
WolverineLevel=18
WolverineMinST=6
WolverineMinEN=8
WolverineHealRateBonus=5
GiftedPerkFreq=4

[HUD]
TagsEnabled=1
TimersEnabled=1
ShowBomb=1
ShowPoison=1
ShowBleeding=1

[WeaponGlow]
Enabled=1
; format: pid=intensity,radius
233=35,2
397=35,2
11=45,3
400=45,3
```
*Примечание:* при `ClassicCombat=1` (из `mods\rpg_balance_2026.ini`) автоматически отключаются `[Bleeding]`, `[Perks]` (кроме проверки безопасного `set_perk_freq(0)` на загрузке!) и `[RELOAD_COST]` (возвращается единый `reload_cost=3` EcCo). При `[HUD] TagsEnabled=0` / `TimersEnabled=0` механика работает без индикаторов.

---

## 6. Схема работы хуков, подтверждения раны и HUD

### 6.1. Безопасное подтверждение крит-раны (1 атака = максимум +1)
1. В `HOOK_COMBATDAMAGE` (`spec`, приоритет только чтение, `ret` **не** меняем):
   - Отсекаем: `not cfg_bleed`, `classic_combat == 1`, `target != dude_obj`, `is_critter_dead(dude_obj)`, `BL_WLV == 1`, `flags_attacker` (`DA_MISS` / ноль), `weapon` / `hitMode` / `dt` не проходят §4.2, `dmg_to_target < 5`, не крит (`flags_target bwand DAM_CRITICAL == 0`).
   - Записываем **одного кандидата** в transient-поля (`cand_valid = 1`, `cand_hp_before = get_critter_stat(dude_obj, STAT_current_hp)`, `cand_tick = game_time`, `cand_atk = attacker`). **Не начисляем рану внутри `HOOK_COMBATDAMAGE`!**
2. Подтверждаем кандидата **после** реального списания HP (на выходе из атаки: проверка `HOOK_COMBATTURN` / глобальный `repeat` + сброс при `is_loading_game`, отмене, новой атаке):
   - Если `cand_valid == 1` и фактический урон `cand_hp_before - cur_hp >= 5` (или смерть → не вешаем), делаем `BL_WND += 1`, пишем 1 короткую строку в лог (`«Вы истекаете кровью (ран: %d).»`), `cand_valid = 0`.
   - *Критично:* сверить на 1-м тесте **две атаки одного врага за один ход** — вторая атака перед перезаписью `cand_*` должна подтвердить первую, если HP уже упало (процедура `flush_candidate()` вызывается в начале каждого нового `HOOK_COMBATDAMAGE` по `dude_obj`, если `attacker` уже наносил прошлый удар!).

### 6.2. Счётчик времени без двойного списания
- **`combat_p_proc` / `HOOK_COMBATTURN`:** на `event == 1` (начало хода `dude_obj`, `reload == 0`) увеличиваем `BL_BCT += 1`. Если `BL_BCT >= (7 if BL_LBP else 4)`: сбрасываем `BL_BCT = 0`, применяем урон с полом `max(1, max_hp / 4)`. В бою `BL_MTR = 0` и `BL_PRV = game_time`.
- **Карта вне боя (`LOCALMAP`, `repeat=10` тиков ≈ 1 с реального времени при необходимости точности HUD):** если `BL_WND > 0`, проверяем `game_time >= BL_MTR` (шаг `300` / `600` тиков = `30` / `60` с), применяем урон с полом.
- **Переход / долгий отдых (`game_time - BL_PRV >= 18000` или `WORLDMAP` / `HOOK_RESTTIMER` `evt==1`):** считаем `step = 36000 if BL_LBP else 18000`, `total = (game_time - BL_PRV) + BL_TRV`, `ticks = total / step`, `BL_TRV = total % step`, `BL_MTR = game_time + step_map`, применяем урон `min(BL_WND * ticks, max(0, hp - floor))`. **Никакого двойного счёта!**
- При `hp <= floor`: **не** сбрасываем `BL_WND`, **не** начисляем урон, в HUD выводим «Рана открыта».

### 6.3. Лечение (интеграция с `gl_pbs_healing_skills.ssl` и врачами)
- В `gl_pbs_healing_skills.ssl`: если `target == dude_obj && get_sfall_global_int("BL_WND") > 0`:
  - **разрешаем запуск** проверки `First Aid`, даже если `hp == max_hp` (либо у потолка полевого лечения), не добавляя второй бросок / XP / AP / время;
  - при успехе (`roll >= ROLL_SUCCESS`): обнуляем `BL_WND`, `BL_BCT`, `BL_MTR`, `BL_TRV`, обновляем `BL_PRV = game_time`, выводим короткую строку «Кровотечение остановлено».
- В врачах (`vcdrtroy` и остальные из §2, у кого есть `.ssl`): в ветках полного лечения (`critter_heal(dude_obj, max_hp)` / снятия всех травм) вызываем тот же сброс `BL_*` (если `BL_WND > 0`).
- **Не** трогаем стимпак (`PID 40`), еду (`gl_survival_rest.ssl`), сон и лежачих напарников (`gl_companion_revive.ssl`).

### 6.4. HUD (безопасная деградация)
- **Слой 1 (всегда, при `TagsEnabled=1`):** `add_iface_tag()` + `show_iface_tag(tag)` + `set_iface_tag_text(tag, "КРОВЬ" / "BLEED", color)` — ноль перекрытий карты, работает на любом разрешении и `SCALE_2X=0/1`.
- **Слой 2 (опция `TimersEnabled=1`):** компактная плашка рядом с `WINTYPE_IFACEBAR` через `create_win_flag(..., WIN_FLAG_DONTMOVE | WIN_FLAG_TRANSPARENT)` + `interface_print`, **только в `LOCALMAP` / `COMBAT`** (прячется в диалоге, бартере, инвентаре, Pip-Boy, `ESCMENU`, `WORLDMAP`, `CHARACTER`, `AUTOMAP`), перерисовка только при изменении видимой строки.
  - Кровь: `КРОВЬ: 2 · 3х` / `КРОВЬ: 2 · 00:21` / `КРОВЬ: 2 · рана открыта`.
  - Яд: `ЯД: 18` → после первого `arg2 < 0`: `ЯД: 18 · -4 · ~00:08` (при `poison > 100` — без минуса!).
  - Бомба: `ВЗРЫВ: 00:42` (в бою `+ 8х`, при 2+ активных `(2)`) / при `arg2 != 2`: `СБОЙ ДЕТОНАТОРА!`.
  - **Fail-safe:** если в живом тесте `create_win_flag` перехватывает клики по карте или мигает на `2560×1440` (`SCALE_2X=0` / `1`), ставим `TimersEnabled=0` в дефолт INI и оставляем чистый Слой 1 (штатные метки).

### 6.5. Перки (`gl_status_bleeding.ssl` + `sfall\perks.ini`)
- **`Gifted` (`TRAIT_gifted = 15`):** логика **T1** выше (`GF_MODE == 1` → `set_perk_freq(4)`, иначе `0`).
- **«Низкое давление»:** `perk_add_mode(ADD_PERK_MODE_PERK)` + `set_selectable_perk(name, 1, img, desc)` при `level >= 12 && EN >= 6 && BL_LBP == 0 && BL_WLV == 0 && get_perk_owed > 0`. При выборе (`has_fake_perk == 1 && BL_LBP == 0`): `BL_LBP = 1`, убрать из selectable.
- **«Росомаха»:** аналогично при `level >= 18 && ST >= 6 && EN >= 8 && BL_WLV == 0 && get_perk_owed > 0`. При выборе (`BL_WLV == 0`): `BL_WLV = 1`, **единожды** `set_pc_base_stat(STAT_heal_rate, get_pc_base_stat(STAT_heal_rate) + 5)` (проверить потолок/отрисовку без `+10% DR`), очистить текущие `BL_WND/BL_BCT/BL_MTR/BL_TRV`, убрать обе из selectable.
- **Смена языка / отключение:** обновлять имя/описание из `status_hud_bleeding.msg`; если `BleedingPerksEnabled == 0` или `ClassicCombat == 1`, не вызывать `set_selectable_perk(..., 1, ...)`, а уже выданные `BL_LBP`/`BL_WLV` не отбирать.
- **`Snakeater` (`perk 30`):** `sfall\perks.ini` → `[30]\nLevel=3`.
- **Опция `Bruiser` (`t1`):** `sfall\perks.ini` → `[Traits]\nEnable=1\n[t1]\nNoHardcode=0\nStatMod=8|1|12|20` (проверить по `sfall/Modules/Perks.cpp`, что `NoHardcode=0` оставляет штатные `+2 ST` и добавляет `+1 AP` к `-2 AP` + `+20 lbs`, без двойного `+2 ST`!).

---

## 7. Пошаговый порядок реализации (1 проход) и откат

1. **Бэкап до правок:** `Backups\pre_MR_UWE_v114_YYYYMMDD\` — копии `mods_order.txt`, `qa_ecCo_apcost_fix.dat`, `qa_medicine_nagor_revive.dat`, `combat_ballistics.dat`, `ecco_top_compat.dat`, `ecco_config\combat.ini`, `sfall\perks.ini`, `launcher_nextgen\checksums.json` (обе копии) и затрагиваемых `.ssl`.
2. **Проверка исходников врачей (5 мин):** список `.ssl` для `vcdrtroy`, `rcdrjohn`, `fcdrfung`, `scdocjub`, `hcdoc`, `viautdoc`, `ccdoctor`, `docwu`.
3. **Кодирование (всё за 1 проход):**
   - `tools/gl_status_bleeding.ssl` + `tools/gl_weapon_glow.ssl` + `status_hud_bleeding.msg` (RU `CP1251` / EN `Latin-1`) → сборка `mods/status_hud_bleeding.dat` + `mods/status_hud_bleeding.ini`;
   - `[RELOAD_COST]` в `ecco_config\combat.ini` + правки `tools/_pbs_fork/gl_pbs_apcost.ssl` (`→ qa_ecCo_apcost_fix.dat`) и `gl_combat_ballistics.ssl:2659` (`→ combat_ballistics.dat`);
   - правка `tools/_pbs_fork/gl_pbs_healing_skills.ssl` (`→ qa_medicine_nagor_revive.dat`) + доступные врачи (`→ ecco_top_compat.dat`);
   - `sfall\perks.ini` (`[30] Level=3`, опционально `[t1]` `Bruiser`) + RU/EN `trait.msg` оверлей;
   - `launcher_nextgen/` (`main.py`, `update_scope.py`, `mods_data.js`, `i18n.js`, `index.html`, постер WebP, `CHANGELOG_2026.txt`), `release_defaults/`, `checksums.json`.
   - Записи: `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `Fallout.md` §0, `NEXT_PATCH.md`.
4. **Откат (20 секунд):** вернуть файлы из `Backups\pre_MR_UWE_v114_YYYYMMDD\`, удалить `mods/status_hud_bleeding.dat` и `.ini`. Старые сейвы не ломаются (ключи `BL_*`/`GF_MODE` игнорируются без скрипта).

---

## 8. Один техпрогон + один живой прогон (критерий готовности)

### Техпрогон (без игры)
- `compile.exe -p -q -s -Iheaders -O2`: 0 ошибок, 0 предупреждений в новых/изменённых `.ssl`.
- `audit_gvar_strict.py`: `0 OOB` (`GVAR <= 790`).
- `engine_full_audit.py`: `44/44 PASS` (оба профиля, `Fallout2_HD` неизменен).
- Проверка `ClassicCombat=0/1` и выключения каждого INI-тумблера (`[Bleeding]`, `[RELOAD_COST]`, `[WeaponGlow]`, `[Perks]`).
- Проверка `set_sfall_global` (все имена `<= 8` ASCII) и `CP1251`/`Latin-1` паритета.
- Проверка `check_patch_board.py`.

### Живой прогон владельца (7 сцен)
1. **Кровотечение (источники):** крит пулей на `4` HP (нет раны), на `5` HP (есть `+1`), обычный удар на `30` (нет), крит плазмой/огнём/кулаком (нет), очередь (максимум `+1`), 2 разные атаки за ход (до `+2`), просмотр прицела (0).
2. **Тайминги и пол `25%`:** 2 раны → переход бой→карта→мир (нет двойной потери, нет сброса), на `11/40 HP` падает не ниже `10`; F5/F9; «Низкое давление» → `7`-й ход, `60` с, `60` мин.
3. **Лечение и совместимость:** `First Aid` на полном HP и у потолка лечения (одна оплата, снимает кровь); лежачий напарник (`Medicine V3` не сломан); врач в ГУ; стимпак/сон/еда кровь не снимают; `ClassicCombat=1` замораживает без долга.
4. **Перезарядка:** `10mm` (`2`), револьвер/винтовка (`3`), миниган/огнемёт/MGL (`4`), обе руки, инвентарь, прогноз напарника на `8/9/10/12 ОД` и `Fast Reload` (`1/1/2`).
5. **Перки и черты:** новый герой с `Gifted` (перки на `4, 8, 12`), обычный герой (`3, 6, 9`), **загрузка обычного после `Gifted` (возврат на `3`!)**, «Змееед» на `3` ур., «Росомаха» (`+5 HR` ровно 1 раз после F5/F9, без `+10% DR`), при вкл. «Громила» (`AG 8 → 8 ОД`, `+20` фунтов).
6. **Ночной свет:** турбоплазма (`233`), импульсная (`397`), огнемёты (`11`, `400`) — пустое гаснет, факел не гасится сменой, оба участника, проверка `Sneak` ночью.
7. **HUD и таймеры:** яд + антидот + `> 100`, 2 бомбы (`206`/`209`) + провал `Traps` + выброс + смена карты + F5/F9, прохождение кликов на карту, скрытие в меню/диалогах, `SCALE_2X=0` и `SCALE_2X=1` на `2560×1440`.

---

## 9. Последние 3 ответа владельца перед командой «поехали»

1. **«Громила» (`t1`: `-1 ОД`, `+20` фунтов):** включаем сразу в этот пакет или откладываем?
2. **Числовой HUD (Слой 2 для таймеров яда/бомбы):** включаем сразу с тестом кликов (и автооткатом на Слой 1 при конфликте) или ставим пока только штатные теги?
3. **Куда ставим после сборки:** сразу в `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay` (после закрытия замеров Astra `patch098`/`patch099`) или сначала в изолированную папку-кандидат?
