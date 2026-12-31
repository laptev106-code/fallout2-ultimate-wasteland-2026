# [ТЕСТИРУЕТСЯ] Status HUD, Bleeding, Weapon Glow & Gifted Cadence (Standalone)

Состав папки (автономный мод для Fallout 2 RPU/UWE Gameplay на `sFall 5.1.5.1`, без EXE лаунчера и без чужих игровых данных):

- `status_hud_bleeding.dat` — скрипты `gl_status_bleeding.int`, `gl_weapon_glow.int` и локализация RU/EN (`status_hud_bleeding.msg`, `trait.msg`).
- `status_hud_bleeding.ini` — настройки по умолчанию (`General`, `Bleeding`, `Perks`, `HUD`, `WeaponGlow`).
- `text/` — исходные копии `.msg` для сверки (в игре читаются из `status_hud_bleeding.dat`).

## Установка в отдельный модпак без лаунчера

Путь к папке модов может отличаться от `Fallout2_Gameplay\mods\` (определяется по `mods_order.txt` и `ddraw.ini` в профиле игры).

1. Закройте игру.
2. Скопируйте `status_hud_bleeding.dat` в `<профиль>\mods\`.
3. Скопируйте `status_hud_bleeding.ini` в `<профиль>\mods\` (если файл уже есть, добавьте только недостающие секции и ключи, не затирая свои значения).
4. Добавьте строку `status_hud_bleeding.dat` один раз в `<профиль>\mods\mods_order.txt` после `combat_ballistics.dat` (или в конец списка Gameplay-модов, но не в профиль HD/Canon).
5. При необходимости перенесите вручную:
   - в `<профиль>\sfall\perks.ini`: `[30] Level=3`, `[Traits] Enable=1`, `[t1] NoHardcode=0`, `StatMod=8|1|12|20` (не затирая собственные черты);
   - в `<профиль>\ecco_config\combat.ini`: секцию `[RELOAD_COST]` (`2/3/4`, `Fast Reload 1/1/2` с округлением вниз) и убедитесь, что `melee_gore_dmg_normal=15` / `melee_gore_dmg_maximum=40` находятся в `[DEATHANIM]`.
6. Не добавляйте в модпак локальные `patch098.dat`, `patch099.dat` и папку `UWE_Analytics\`.
