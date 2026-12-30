# Синхронизация сейвов и логов с рабочего ПК (финал 30.12.2026, 21:50 МСК)

- **Активные слоты владельца (оба сохранены, `slotdat.ini`: `ListNum=1`, `PageOffset=0`):**
  - **`SLOT00` (1-я строка в списке сейвов):** `RSnich`, Арройо, время `30.12.2026 21:45:18` (`38` файлов, `283 856` Б).
  - **`SLOT01` (2-я строка в списке сейвов, самый свежий!):** `RSnich`, Арройо, время `30.12.2026 21:49:24` (`39` файлов, `358 444` Б).
- **Телеметрия `UWE_Analytics/` (`9` файлов, `76 976` Б):** `local.ini` (`Build=115`) + `p1.ini .. p8.ini` (`20:20` - `21:46`).
- **Как восстановить дома:**
  1. Скопировать `SAVEGAME\SLOT00\`, `SAVEGAME\SLOT01\` и `slotdat.ini` в `<домашняя игра>\Fallout2_Gameplay\DATA\SAVEGAME\`.
  2. Скопировать `UWE_Analytics\*.ini` в `<домашняя игра>\Fallout2_Gameplay\UWE_Analytics\` (предварительно сделав бэкап своих старых страниц, если номера пересекаются).
  3. Открыть [PLAYTEST_FIX_QUEUE_20261230_RU.md](../../Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md) - все `13` карточек готовы без повторного анализа (`FIX-210..215`, `STATS-V5.1`, `BAL-THROW-CRIT`, `WAKIZASHI-PRO-REVERT`, `INI-MODS-PREFIX`, `AREA-LOOT-CORPSES`, `Q-REP-KARMA`, `Q-OWNER-1-COMPAT`, `HEX-ZIGZAG`).
  4. Для GPT / AI Dot готовы: [THROWING_PROBLEM_REPORT_20261230_RU.md](../THROWING_PROBLEM_REPORT_20261230_RU.md) и [PROMPT_GPT_DOT_THROWING_BALANCE_20261230_RU.md](../PROMPT_GPT_DOT_THROWING_BALANCE_20261230_RU.md).
- **Не включено в Git (`.dat` пересобрать дома):** `npc_variety.dat`, `qa_medicine_nagor_revive.dat`, `ecco_top_compat.dat`, `combat_ballistics.dat`, `patch099.dat`.
