# [ТЕСТИРУЕТСЯ] Dynamic Theft & Witness System v1.2 — Полная карта реализации (`FIX-141`)

> **Статус:** Утверждаемая спецификация (до финальной правки кода и сборки)  
> **Движок:** `sFall 5.1.5.1` (`Fallout2_Gameplay` EcCo + RPU v28.0; `Fallout2_HD` изолирован)  
> **Ограничения:** Без правок `VAULT13.GAM` (`GVAR 0..790`), `set_sfall_global <= 8` символов (`DYN_BLK`), без записи в память `0x400000+`, `CP1251` без BOM + полный EN паритет.

---

## 1. Критические движковые правила (проверены по VFS, `scripts_src` и `define_extra.h`)

1. **Перенос предметов без `destroy_object` (`scmerk.ssl:1658-1660`, `scskeete.ssl:131-133`):**
   - Для возврата вещей в контейнер (`INTFACELOOT`) и конфискации **запрещено** вызывать `destroy_object` на стаках и квестовых предметах.
   - Используется штатный паттерн RPU: `removed := rm_mult_objs_from_inven(dude_obj, obj, del_cnt);` -> `if (removed > 0) then add_mult_objs_to_inven(target, obj, removed);` (где `target` — исходный контейнер `loot_return_cont` либо охранник `witness` как вещдок).
   - Перебор инвентаря через `inven_ptr(dude_obj, i)` с `obj_is_carrying_obj(dude_obj, obj)` и жёсткой защитой экипировки (`INVEN_TYPE_WORN`, `INVEN_TYPE_LEFT_HAND`, `INVEN_TYPE_RIGHT_HAND`).
   - Временный флаг `is_confiscating := 1` блокирует рекурсивный вызов `HOOK_REMOVEINVENOBJ`.
2. **Безопасность `HOOK_REMOVEINVENOBJ` + `INTFACELOOT` + `gl_qol_interface`:**
   - На Фазах 1–2 при обнаружении свидетелем все взятые в этом заходе вещи сохраняются в `loot_return_*` и при закрытии окна (`HOOK_GAMEMODECHANGE`) возвращаются в `loot_return_cont` (`[Вы отдёрнули руку, оставив чужие вещи в ящике]`).
   - При чистой краже в Стелсе (`loot_was_spotted == 0`) буферы очищаются на выходе из `INTFACELOOT` (исключает «телепатию» охраны).
   - Совместимо с автозакрытием пустого лута по `Take All` (`A`) в `gl_qol_interface.ssl`.
3. **Уникальные NPC (`PROTO_CR_HEAD_FID > 0`) и будущие спутники (`scripts.h`):**
   - По `OBJ_DATA_SCRIPT_INDEX` будущие спутники (`SCRIPT_DCVIC`, `MCDAVIN`, `MCMIRIA`, `GCLENNY`, `SCLENNY`, `KCSULIK`, `NHMYRON`, `OCGORIS`, `VCCASIDY`, `HCMARCUS`, `CCK9`) не арестовывают игрока за чужие шкафы и столы (только при прямой карманной краже `HOOK_STEAL`).
   - В `find_nearest_guard` приоритет отдаётся безымянному вооружённому охраннику (`PROTO_CR_HEAD_FID <= 0` и `not critter_can_barter(cr)` и `STAT_iq >= 4`).
   - Нейтральные реплики для Арройо (`7630`) и Брокен Хиллс (`7635`) без привязки к Старейшине и Маркусу в 3-м лице.
4. **Квестовые и ключевые предметы (`is_quest_or_unique_pid` + `item_type_key`):**
   - По `.pro` из `master.dat` / `rpu.dat` сюжетные предметы (`GECK 366`, `NAVCOMP 479`, `TANKER_FOB 492`, `CAR_FUEL_* 253/254`, `DAY_PASS 255`, `FAKE_CITIZENSHIP 256`, `PRESIDENTIAL_PASS 341`, `VERTIBIRD_PLANS 446`, `ACCOUNT_BOOK 448`, `BECKY_BOOK 471`, `V15_KEYCARD 373`, `V13_SHACK_KEY 414`, `MEM_CHIP_* 503..506`, `CELL_DOOR_KEY 456`, голодиски `302/303/337..339/447` и т.д.) имеют `cost = 0..50`.
   - Любой предмет из `is_quest_or_unique_pid` или с типом `item_type_key` автоматически переводит поимку в `major = 1` (запрет откупа) и никогда не уничтожается.
5. **Остановка анимаций и `Esc`-защита диалога:**
   - До `start_gdialog(-1, aw, 4, -1, -1)`: `arrest_outcome := 1` (по умолчанию бой/бегство при попытке закрыть диалог через `Esc`), `reg_anim_clear(dude_obj)`, `reg_anim_clear(aw)`.
   - Свободный гекс для вызванного охранника через `obj_blocking_tile(tile, elev, BLOCKING_TYPE_BLOCK) == 0`; возврат охранника на исходный пост при мирном исходе.
   - При выборе `[Бой]` подключение ближайших охранников той же `OBJECT_TEAM_NUM` в прямой видимости (`R <= 8`).
6. **Производительность и память:**
   - `set_global_script_repeat(0)` в простое; `1` включается только на ожидание выхода из окна для диалога ареста.
   - Персистентные скалярные карты `dyn_dt_ph`, `dyn_dt_tm`, `dyn_dt_tl`, `dyn_dt_rc` (рецидивы по `cur_town`), `dyn_dt_rt` (время последнего ареста по `cur_town`, сброс через 7 дней). Никаких `ObjectPtr` в `save_array`.
   - Read-only функция `is_protected_property_obj(obj)` для будущей связки с `gl_highlighting.ssl`.

---

## 2. Баланс навыков, перков и черт (согласовано с `sfall/perks.ini` и `ecco_config/misc.ini`)

### Базовые навыки
- **`Sneak`:** в Стелсе (`dude_is_sneaking == 1` или Stealth Boy) вес `70%`, тыл при нулевом шуме брони игнорируется. Без Стелса вес `20%`, штраф `NoSneakPenalty=45`, ночной бонус режется вдвое, на `<= 5` гексов сзади слышны шаги (`sector_mod = -15`).
- **`Steal`:** без свидетелей в `HOOK_STEAL` (`DYN_BLK=0`) не мешает ванили и `gl_pbs_steal.ssl` (в т.ч. оглушённые цели). При наличии свидетелей: до `-15` в кармане (`Steal / 6`), до `-20` на столах и шкафах (`Steal / 5`).
- **`Lockpick`:** при взломе в Стелсе даёт до `-15` к шуму (`min(15, Lockpick / 8)`) + бонус отмычек (`15`/`20`).

### Перки и черты (без двойного дисбаланса сверх `perks.ini`)
- `Thief` (`-5`), `Master Thief` (`-10` + `-15%` к откупу), `Harmless` (`-10` + `-10%` к порогу `Speech`).
- `Pickpocket` (`+10` ловкости рук в кармане и на столах).
- `Silent Running` (штраф Металлической брони `15 -> 7`).
- `Night Vision` (`+10` ночью `19:00–06:00`), `Ghost` (`+5` ночью в Стелсе сверх `+40` из `perks.ini`).
- `Presence` (`+1` сек окна отступления, `-10%` к порогу `Speech`, порог `[Запугать]` `ST >= 6`).
- `Empathy` (`+2` сек окна отступления, риск в бинокле `7640/7641`, точный `%` порога `Speech` в диалоге `7612`).
- `Smooth Talker` (`-10%` к порогу `Speech`).
- `Cult of Personality` (снимает штрафы `Childkiller`/`Slaver`/`Town Rep < -10`, `-10%` к порогу `Speech`).
- `Karma Beacon` (при карме `>= 100`: `-10%` к порогу `Speech`; при `<= -100`: открывает `[Запугать]` без `ST`).
- `Sex Appeal` (`-20` к обнаружению и `-10%` к порогу / `-15%` к откупу с противоположным полом), `Kama Sutra Master` (в Нью-Рино доп. `-10%` к порогу / `-15%` к откупу с противоположным полом).

---

## 3. Матрица городов, союзных зон и тюрем

- **Исключения мирных карт:** `MAP_RANGER_SAFE_HOUSE1..3` исключены (союзные базы рейнджеров).
- **Города без тюрьмы (избиение в подворотне `4–10 HP`, `ANIM_fall_back`, `2` часа, до `150` кр. + возврат/конфискация):** Дыра, Кламат, Модок, Гекко, Нью-Рино, Базар НКР, Сан-Франциско, Аббатство, Племя, Деревня Убежища.
- **Арройо:** без крышек и подворотни — выговор, возврат/конфискация, `-3` `GVAR_TOWN_REP_ARROYO`, `-5` кармы.
- **Город Убежища:** `CITIZEN_REAL_CITIZEN (4)` или `CITIZEN_CAPTAIN_GUARD (5)` при мелкой краже в Даунтауне/Совете отделываются штрафом `<= 200` кр.; не-граждане, крупная кража или Убежище -> выдворение в `MAP_VAULTCITY_COURTYARD`.
- **НКР:** `MAP_NCR_DOWNTOWN` -> камера `17889` (`6` ч, `<= 100` кр.) -> вывод на `16291`; `MAP_NCR_COUNCIL` -> выдворение в Даунтаун.
- **Брокен Хиллс (`18287`) и Реддинг (`23286`):** отсидка `6` ч, `<= 100` кр., перед `gfade_in` проверка `obj_is_locked` на дверях в радиусе 4 гексов — вывод на порог участка (`18284` / `22281`) для защиты квестов `hcmarcus.ssl` и `rcbette.ssl`.
- **Рецидивы (`dyn_dt_rc` / `dyn_dt_rt`):** `+10%` к порогу `Speech` и `x1.5` к откупу за каждый рецидив в городе; при `>= 3` поимках опция «перепутал вещи» отключается (сброс через 7 игровых дней).
- **Запрет откупа (`major = 1`):** сумма попытки `>= 400` кр., сейфы `501/502`, режимные зоны (`MAP_VAULT_CITY_VAULT`, `MAP_NCR_COUNCIL`, `MAP_SHI_TEMPLE`, `MAP_GECKO_POWER_PLANT`), квестовые/ключевые предметы, Арройо.

---

## 4. Чек-лист сборки и QA (Closed-Loop)

1. Дополнить `dynamic_theft.msg` (RU `CP1251` без BOM + EN `ANSI`) строкой `7624` и обновлёнными нейтральными `7630`, `7635`.
2. Реализовать весь дизайн в `gl_dynamic_theft.ssl` + синхронизировать `dynamic_theft.ini` и `README.md` (`[ТЕСТИРУЕТСЯ]`).
3. Собрать `build.py` (`compile.exe` exit `0`) -> развернуть в `E:\Fallout2_Ultimate\Fallout2_Gameplay\mods\` (`Fallout2_HD` изолирован).
4. Прогнать `py tools/engine_full_audit.py` (`45/45 GREEN`), `py tools/verify_engine_launch.py` и проверить `sfall-log.txt` / `debug.log`.
5. Зафиксировать `FIX-141` в `Fallout.md`, `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md` и синхронизировать `AG_MIRROR`.
