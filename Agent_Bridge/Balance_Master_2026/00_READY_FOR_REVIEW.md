# Этап 0 завершён — готово к независимой проверке координатором (GPT)

- **Статус:** `READY_FOR_REVIEW` (Этап 1 не начат; игровые файлы, конфиги и поставка не изменялись; игра не запускалась).
- **Исполнитель Этапа 0:** Antigravity
- **Версия слепка:** `stage0-rc195-v1.0` (2026-12-25)
- **Эталон поставки (Цель A):** `installer/release_stage/manifest.json` + `files.iss` (`E:\Projects\Fallout2_Dist\UWE_1.1.1_RC195`, 2026-12-24 21:17; нового полного инсталлятора от Dot не обнаружено).
- **Основной объект анализа поведения игрока (Цель B):** `D:\Games\Fallout2_Ultimate\Fallout2_Gameplay` (RC195 + 2 локализационных архива `loc_voice_1c.dat`, `loc_text_1c.dat`).
- **Сравнительный объект:** `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay` (рабочая игра владельца).

## 1. Подготовленные артефакты (только внутри `Agent_Bridge/Balance_Master_2026/`)

1. `00_RELEASE_DIFF.md` — сверка `RC195 / D: / E:` по `combat_ballistics.dat`, `mods_order.txt`, всем `mods/*.dat`, всем активным ключам INI (отдельно от комментариев), loose `data/` и пересечениям локализации (`loc_text_1c.dat`, `loc_voice_1c.dat`, `uwe_voice_1c_override.dat`).
2. `00_LIVE_BALANCE_SNAPSHOT.json` (`1 793 166` Б) — полный машиночитаемый слепок Цели A и Цели B: все `653` Item PRO (`129` weapon, `33` ammo, `23` armor, `34` drug, `124` container, `299` misc, `11` key), классификация оружия, сводка по `553` Critter PRO + выборка ключевых криттеров, независимое сырое бинарное чтение `10` PID, все INI, пресеты (`baseline_verified` / `rework_2026`), `worldmap.txt [Data]`, `ai.txt`, `party.txt`, `VAULT13.GAM` (`791` GVAR), конфиги крафта/ловушек/спрея и карта `105` активных `gl_*.int` + всех `HOOK_*`.
3. `00_LIVE_BALANCE_SNAPSHOT.md` — краткая читаемая сводка слепка без рекомендаций по балансу.
4. `00_SCENARIOS.json` — общая сетка для двух независимых аудитов: 3 этапа, 6 легальных сборок персонажей, реальные карты/группы врагов/торговцы, 5 обязательных кросс-механических сценариев (`M1..M5`), фиксированные семена `19501..19505`.
5. `00_SNAPSHOT_CHECKSUMS.json` — SHA-256 манифеста, `files.iss`, EXE, DLL, `mods_order.txt`, `combat_ballistics.dat` (A/D/E), всех слоёв RC195 и всех выходных файлов Этапа 0 (`inputs_verified_unchanged: true`).
6. `ANTIGRAVITY/build_stage0_snapshot.py` — воспроизводимый read-only скрипт генерации слепка.

## 2. Ключевые факты сверки (без балансных выводов)

- **`mods/combat_ballistics.dat`:** RC195 и `D:` идентичны (`5b3062fd8d46...`), а `E:` отличается (`b71c17aabf0b...`) ровно по **1 файлу** внутри архива: `scripts\gl_combat_ballistics.int` (`86 980` Б, `74d8c53dc6e3` в RC195/D против `86 682` Б, `70d76a762706` в E). Остальные 16 записей идентичны.
- **Локализация на D: и E::** `loc_text_1c.dat` (`509` файлов, только `text/`), `loc_voice_1c.dat` (`2160` файлов, только `sound/`) и `uwe_voice_1c_override.dat` (`2160` файлов, только `sound/`, SHA совпадает с `loc_voice_1c.dat`) имеют **0 пересечений** со скриптами, прототипами, INI и `data/*`.
- **INI-файлы:** на `D:` все балансные INI (`mods/`, `ecco_config/`, `sfall/`) побайтно совпадают с RC195; отличия только в пользовательских `ddraw.ini` (разрешение/режим/мышь), `f2_res.ini` (windowed) и `fallout2.cfg` (`splash`). На `E:` дополнительно отличаются `mods/gl_highlighting.ini` (`critters=0`, `emptycorpses=0`) и байты/комментарии `mods/companion_revive.ini`.

## 3. Явные ограничения и неизвестные

- Порядок вызовов нескольких обработчиков на одном хуке (`HOOK_COMBATDAMAGE`, `HOOK_COMBATTURN`, `HOOK_TOHIT`, `HOOK_STEAL`, `HOOK_USEOBJON` и др.) в рантайме sFall не доказывается `mods_order.txt` и требует живой трассы при спорных расхождениях.
- Часть активных `gl_*.int` (в основном `rpu_y_ecco.dat`, `fo2tweaks.dat`, `party_orders.dat`, `rpu.dat`) не имеет локальных `.ssl` в мастер-репозитории; для них зафиксированы SHA-256 и INI-ссылки из бинарников.
- Неизменность всех входных файлов проверена повторным хешированием по завершении скрипта.

Ожидаю независимую проверку и подтверждение координатора (GPT) перед стартом Этапа 1.
