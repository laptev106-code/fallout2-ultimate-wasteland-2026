# Движок, скриптинг sFall 5.1.5.1, VFS и Лаунчер-Синхронизация

## 1. Иерархия слоёв VFS (`mods/mods_order.txt`)

Движок sFall монтирует архивы **СВЕРХУ ВНИЗ**: каждая следующая строка перекрывает все предыдущие при совпадении пути файла. Устаревший `mods_order.txt` в корне профилей игнорируется — движок использует только `mods\mods_order.txt`.

Актуальная последовательность слоев (сверху вниз — от базы к оверрайдам):
1. `rpu.dat` — базовое ядро Restoration Project Updated.
2. Анимационные и картографические аддоны (`rpu_alternative_explosions.dat`, `rpu_enhanced_worldmap.dat`, `rpu_extended_flamer.dat`, `rpu_improved_mysterious_stranger.dat`, `rpu_rifle_animations.dat`, `rpu_wakizashi_animations.dat`).
3. Интерфейс и таймеры (`fo2_interface_upscaled.dat`, `fo2_pip_timers.dat`).
4. 3D говорящие головы и озвучка (`cassidy_head.dat`, `cassidy_voice_joey_bracken_hq.dat`, `talking_heads.dat`, `armored_talking_heads_speech.dat`, `npc_armor.dat`, `DB_Enchanced_Miria.dat`).
5. Тактика и QoL (`party_orders.dat`, `fo2tweaks.dat`, `InventoryFilter.dat`).
6. Ребаланс (`rpu_y_ecco.dat` — только в `Fallout2_Gameplay`!).
7. Базовая русская локализация (`rpu_russian.dat`, `upu_russian_sound.dat`).
8. Патч липсинка (`talking_heads_that_rpu_map_update_patch.dat`) — строго ПОСЛЕ `rpu_russian.dat`, иначе русская локализация затрет маркеры анимации губ!
9. Финальный оверрайд-слой (`foxx_rebuild_tribute.dat` -> `rpu_russian_uncensored.dat` -> `KeysHelp.dat` -> `wasteland_voices.dat`).

Правило DAT2 vs Папки:
- В боевых профилях `mods/rpu_russian_uncensored.dat/` развернут как распакованный каталог (sFall и CE нативно монтируют папки с суффиксом `.dat`).
- Запрещено кидать `.int` файлы в `DATA/scripts/` — это ломает изоляцию слоев и заваливает тест `L6_LOOSE_SCRIPTS_DIRTY`.
- При упаковке автономного DAT2 архива (`tools/pack_dat.py`): пути внутри архива строятся с обратным слешем `\`, сжатие `zlib.compress` (deflate, флаг `1`), хвост архива `<tree_size><total_size>` в Little-Endian.

---

## 2. Реестры ID, переменные и защита сейвов

### Лимит `global.h` и `data/vault13.gam`
- В текущей базе RPU глобальные переменные `GVAR_*` занимают индексы `0..790` (последняя — `GVAR_WESTIN_HEART_TROUBLE (790)`).
- Таблица `vault13.gam` запекается в `SAVE.DAT` только при старте Новой игры.
- **Категорически запрещено** придумывать индексы `GVAR >= 791` (например `1100+`) без расширения `vault13.gam` + `global.h`, а также начинать новую логику с ломки старых сейвов.

### Правило sFall Globals (`set_sfall_global`)
Для любых новых глобальных флагов модов использовать исключительно сохраняемые в `sfallgv.sav` именованные глобалы:
```ssl
set_sfall_global("GL_MYMOD", 1);
variable val := get_sfall_global_int("GL_MYMOD");
```
**Железное ограничение движка sFall:** имя переменной строго **не длиннее 8 ASCII символов** (`len(name) <= 8`). Строки длиннее 8 символов (как `WORN_GLASSES_PID`) вызывают `OPCODE ERROR: get_sfall_global_int` и поломку скрипта (FIX-25, FIX-69).

### Прочие таблицы границ
- `data/scripts.lst`: индексы `1..1558+`. Каждый новый скрипт карты/объекта добавляется строго в конец списка.
- `art/critters/critters.lst`: в сборке ровно **157 строк** (включая броню Мирии 153..156 и мантию Кэт Джулса 152). Любой FID в `mods/npcarmor.ini` обязан иметь индекс `< 157`.
- `art/heads/heads.lst`: индексы `0..14` строго соответствуют ванили/RPU (`reser`..`haku3`), кастомные головы идут с 15 (всего 248+).

---

## 3. Стандарты написания и компиляции SSL (sFall 4.5.1 Compiler)

### Компиляция
Единственная рабочая команда сборки:
```powershell
py "E:\FALLOUT Ult pjt\tools\mod_pipeline.py" compile <path_to_file.ssl> [out.int]
```
Внутри запускает `tools/compile.exe -p -q -s -Iheaders -O2 <file.ssl> -o <out.int>`:
- `-p`: препроцессор `mcpp` (поддержка `#include`, `#define`, макросов)
- `-s`: short-circuit вычисление логики (`and` / `or` не вычисляют правую часть при раннем исходе — критично против NULL-разыменований вида `if (obj and obj_pid(obj) == ...)`!)
- `-Iheaders`: 175 заголовочных файлов (`define.h`, `command.h`, `sfall/sfall.h`, `sfall/define_extra.h`, `sfall/lib.inven.h`, `itempid.h`, `global.h`)
- `-O2`: оптимизация AST.

### Базовый шаблон чистого глобального скрипта (`gl_*.ssl`)
```ssl
#define SCRIPT_REALNAME "gl_custom_mod"
#include "define.h"
#include "command.h"
#include "sfall/sfall.h"
#include "sfall/define_extra.h"

procedure start;
procedure gamemode_handler;

procedure start begin
   if (game_loaded) then begin
      register_hook_proc(HOOK_GAMEMODECHANGE, gamemode_handler);
   end
end

procedure gamemode_handler begin
   variable event_exit := get_sfall_arg;       // 1 если выход из режима, 0 если вход
   variable old_mode   := get_sfall_arg_at(1); // предыдущая битовая маска режимов!
   variable cur_mode   := get_game_mode;
   // Пример: сработал только при реальном выходе из боя
   if (((old_mode bwand COMBAT) != 0) and ((cur_mode bwand COMBAT) == 0)) then begin
      // безопасная логика
   end
end
```

### Шесть критических ловушек хуков и памяти
1. **`self_obj` в глобальных хуках не определен:** контекст берется строго через `get_sfall_arg` / `get_sfall_arg_at(idx)`.
2. **Защита от `op_obj_pid: obj is NULL`:** `critter_inven_obj(dude_obj, INVEN_TYPE_RIGHT_HAND)` и `obj_carrying_pid_obj` часто возвращают `0`. Перед `obj_pid(obj)`, `obj_item_subtype(obj)`, `get_weapon_ammo_count(obj)` обязательна проверка `if (not obj) then return;`.
3. **Изоляция `get_game_mode` в интерфейсных хуках (`gl_qol_interface`):** клики вне окна и клавиши перехвата обязаны проверять битовую маску режимов и НИКОГДА не вмешиваться в `BARTER`, `DIALOG`, `COMBAT`, `OPTIONS` и диалоговые ползунки количества предметов (FIX-63/64).
4. **Управление памятью массивов:** каждый `create_array(n, flags)` обязан иметь пару `free_array(arr)` перед выходом из процедуры. Для долгоживущих глобальных таблиц — `fix_array` один раз при `game_loaded`. Для временных расчетов — `temp_array`.
5. **Утечка пути к секциям INI (`get_ini_setting`):** в sFall путь имеет вид `"mods\\my_mod.ini|section|key"`. Всегда проверять точное имя секции в `.ini` (`[main]` vs `[fo2tweaks]`), так как несуществующая секция возвращает `-1` без предупреждения (причина бага автоперезарядки FIX-65!).
6. **Конфликты сканкодов (DirectX Scancodes):**
   - `W` (17): вкладки `InventoryFilter`. В `fo2tweaks.ini` обязательно `worldmap_key=0` и `townmap_key=0`.
   - `Shift` (42/54) + `Caps Lock` (58): радар `gl_highlighting.int` (`fo2tweaks.ini` `highlighting=0`, `sfall-mods.ini` `Key=0`).
   - `Spacebar` (57): вне боя включает боевой режим (`tap_key(30)` / `'A'`), в бою завершает ход.
   - `Ctrl+T` (в `party_orders.ini` `PickUpKey=20` с модификатором Ctrl): не конфликтует с клавишей `T` карты города.
   - `F5/F8`: QuickSave/QuickLoad.

---

## 4. Dual-Engine и Защита от перезаписи лаунчером

### Совместимость `fallout2.exe` (sFall 5.1.5.1) vs `dustlight.exe` (0.9.4-beta SDL2 CE)
- **Запрещено:** писать низкоуровневые инъекции в память x86 (`write_byte`, `write_short`, `write_int` по адресам `0x400000+`). В `dustlight.exe` это приводит к немедленному падению Access Violation.
- **Профильные различия:** `Fallout2_Gameplay` несет EcCo (`rpu_y_ecco.dat`), `Fallout2_HD` идет на чистом RPU балансе без `rpu_y_ecco.dat`. Общие QoL-скрипты и диалоги ставятся в оба профиля; рецепты/прототипы EcCo — только с учетом различий.
- **Лаунчер-Сторож (`LauncherBridge` в `launcher_nextgen/main.py`):**
  Лаунчер при старте, сохранении и запуске игры запускает `save_config()` и `enforce_hardware_thermal_guards()`, принудительно записывая:
  - `ddraw.ini`: `Mode=6` (или `5` в окне), `LimitFPS`, `GPUSync=0`, `ProcessorIdle=1`, `OverrideArtCacheSize=1`, `AnimationsAtOnceLimit`, `TimeLimit=-3`, `AllowUnsafeScripting=2`, `ExpandInventory=1`, `EnableMusicInDialogue=1`, `SkipCompatModeCheck=1`, `ExtraCRC`, `BoostScriptDialogLimit=1`, `HiResMode=1`, `TempleTutorial`.
  - `f2_res.ini`: `GRAPHICS_MODE=0`, `SCR_WIDTH`, `SCR_HEIGHT`, `SCALE_2X`, `WINDOWED=1`, `WINDOWED_FULLSCREEN=1`, `REFRESH_RATE`, `EXTRA_WIN_MSG_CHECKS=1`, `CPU_USAGE_FIX=0`.
  - `mods/fo2tweaks.ini`: `highlighting=0`, `auto_reload`, `check_los`, `skip_empty`.
  - `mods/gl_highlighting.ini` и `mods/gl_qol_interface.ini`.
  Поэтому изменение любого из этих параметров вручную в INI бессмысленно, если не обновлен `launcher_nextgen/main.py` (во всех 3 корнях) и не пересобран `Fallout2_NextGen_Launcher.exe`.
