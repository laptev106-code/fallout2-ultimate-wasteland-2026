# [ТЕСТИРУЕТСЯ] Combat Ballistics, Tactical AI & Throwing (UWE)

Основной боевой модуль расширенного режима Fallout 2: Ultimate Wasteland Edition (`Fallout2_Gameplay`, `sFall 5.1.5.1`). Полностью отключается при переключении в «Классический EcCo» (`ClassicCombat=1` в `mods/rpg_balance_2026.ini` и закомментированная строка `combat_ballistics.dat` в `mods/mods_order.txt`).

## Состав модуля (`mods/combat_ballistics.dat`)

- **Скрипты (`scripts/`):**
  - `gl_combat_ballistics.ssl` -> `.int`: прицельная баллистика `AimedV32`, укрытия `Cover V2`, ночная точность `NightFairness`, стойка и манёвр `PlaytestMove`, перенос до 2 ОД, спад урона дробовиков `ShotgunFalloff` (`SmoothBuckshot=1`), инициатива первого раунда `Initiative` (кривая `5..95%`, штраф `-2 ОД`, `FIX-209/216`), мягкая кривая метания `ThrowingV1` (`FIX-211`), бонус по лежачим/вырубленным негуманоидам (`FIX-210`), отход спутника с линии огня `LineOfFire`.
  - `gl_pbs_ai.ssl` -> `.int`: ролевой ИИ от оружия (`HOOK_COMBATTURN`, `HOOK_BESTWEAPON`, `HOOK_FINDTARGET`), запрет бросать последний нож или последнее оружие (`HOOK_CANUSEWEAPON`, `FIX-212`).
  - `gl_uwe_range.ssl` -> `.int`: безопасный платный шаг стрелков (`RangeAI`), двурежимная проверка `SINGLE`/`BURST` и защита конуса очереди (общий заголовок `cb_ap_step.h`).
  - `gl_pbs_critical_table.ssl` -> `.int`: крит-таблица и переломы конечностей (`IncomingLimbs`).
- **Прототипы (`proto/items/`, 16 файлов `.pro`):**
  - `00000012.pro` (`PID 4`, Нож), `00000013.pro` (`PID 7`, Копьё), `00000045.pro` (`PID 45`, Метательный нож), `00000236.pro` (`PID 236`, Боевой нож), `00000280.pro` (`PID 280`, Заточенное копьё), `00000319.pro` (`PID 319`, Выкидной нож), `00000320.pro` (`PID 320`, Кол), `00000383.pro` (`PID 383`, Шило) и обновлённые прототипы дробовиков/оружия (`94, 95, 242, 268, 350, 354, 385, 639`).
  - Важная особенность `items.lst`: `PID 4` соответствует файлу `00000012.pro`, а `PID 7` соответствует `00000013.pro`.
- **Локализация (`text/{russian,english}/game/`):** `combat_ballistics.msg` (включая строку `{102}` для штрафа ОД при перехвате инициативы), `pro_item.msg`, `combat.msg`.
- **Конфигурация:** `mods/combat_ballistics.ini` (секции `[ShotgunFalloff]`, `[Cover]`, `[Initiative]`, `[LineOfFire]`, `[AimedShots]`, `[IncomingLimbs]`, `[LineOfFireV3]`, `[AimedNormalBonus]`, `[CqbPenalty]`, `[ProneEyes]`, `[AimedV32]`, `[NightFairness]`, `[PlaytestMove]`, `[RangeAI]`, `[ThrowingV1]`).

## Связанные системы и обязательные проверки

Полная матрица связей: [Docs/SYSTEM_MAP_AND_STATE.md](../../Docs/SYSTEM_MAP_AND_STATE.md).

- При правке модуля проверять изоляцию `ClassicCombat=1`, взаимодействие с `ecco_top_compat.dat` (`ai.txt`, `gl_throwing_bonus.int`), `qa_phase4_input.dat` (`gl_quick_pickup.int`), `status_hud_bleeding.dat`, `qa_medicine_nagor_revive.dat` и `party_equip`.
- Компиляция: `tools\compile.exe -p -q -s -Itools\headers -O2`.
- Автотесты: `tools/test_throwing_ballistics.py`, `tools/test_throwing_pro_pack.py`, `tools/test_throwing_crit_day1.py`, `tools/test_initiative_curve.py`, `tools/test_balance_switch.py`, `tools/deep_balance_audit.py`, `tools/engine_full_audit.py`.
