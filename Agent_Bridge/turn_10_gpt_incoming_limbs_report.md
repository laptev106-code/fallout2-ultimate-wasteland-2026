# FIX-189 [ТЕСТИРУЕТСЯ] — Guarded Critical Scatter, ступень 1

17 декабря 2026 года. Установлено только в Fallout2_Gameplay. Оригинальный дизайн AI_INCOMING_LIMB_BALANCE_2026.md не менялся. Work/Codex не открывались; все шесть запусков Astra 6.3 persistent отклонены, проверки выполнены в Dot без замены модели. Это реализация плюс стартовая приёмка, не отчёт о прохождении реального боя.

## Что меняется

- Только подтверждённая основная одиночная атака нормальным боеприпасом от враждебного гуманоида по ГГ или живому напарнику K0/K1. #55 фаза 0, #56 окончательный 3 и зона 8, единственный первичный #5, затем #55 фаза 1. Враги-животные, роботы, Маркус, К-9, залпы, очередь, взрывы, огонь, третьи жертвы, down/KO/смерть, 0 HP и чужие решения контроля не добавляют перелом.
- Живой TeamX: #55 фаза 0 RVA 43556 до расчёта 43568; #56 RVA 43218 после проверки боеприпаса; фаза 1 RVA 42482 после применения результативного урона, до очистки CTD 42487+. Существующий specialized #5 использует prior EcCo/Medicine flags в защитных условиях и сам не выдаёт новых ret. У Медицины V2 остаётся собственный registered spec и полный приоритет: даже если её spec позже, финальные CTD, живой HP, маска и карта down повторно сверяются. В расчёте нет зависимости от того, успела ли Медицина оформить transient patient; её итоговый KO/DEAD виден в CTD/флагах. Порядок проверен статически; совместный живой боевой сценарий ещё не пройден.
- Нет перерегистрации #5 при атаке. #1/стоимость боеприпаса/зона/таблицы/ОД/ложные последствия не записываются. Наблюдатель #5 не меняет позицию существующего обработчика, ret или аргументы. Порог `max(3, ceil(8% maxHP))` требует точного совпадения финального урона CTD и реально потерянных HP; например 70 HP требует 6, 76 HP — 7. Если цель сдвинулась, вылечилась, упала или состояние двусмысленно — отказ.
- После фильтров шанс 8%, ветви 55% рука / 45% нога. Спасбросок EN, свободная несломанная рука, несломанная нога; если выбранный тип недоступен, не перекидываем на другой. Штатный opcode critter_injure (EXE 45AF0E–45AF5A) применяет один DAM_CRIP-бит и обновляет интерфейс руки ГГ, не снимая инвентарь. Сообщение только после наблюдения нового бита, IDs 116/117: RU CP1251 и EN Latin-1. Групповой предел — один новый перелом за бой; transient только скалярные идентификаторы, без указателей и сейв-записей. После загрузки внутри боя ограничитель закрыт до подтверждённого нового контекста, а не мгновенно освежает попытку. `IncomingRoleAim=0`; `IncomingCalledMult=0.70` зарезервирован, текущий AI и его прицельность не меняются.

## Проверки и точные артефакты

- Компилятор: `E:\FALLOUT Ult pjt\tools\compile.exe -p -q -s -Iheaders -O2`, RC 0. INT 58 152 Б: `7aab96c5a9641cf2899202fa3e33ef4f10f19693d47abb11fd4b50c52764f9ff`.
- DAT 82 505 Б: `d55d9424ecd06a38c3f0b659741723fe82558f4b2f14cea85ef0f4a082d8ff2a`. Все 16 записей сохранены: 13 распакованных записей побайтно прежние, обновились только INT и два MSG. Никаких loose-скриптов/MSG, порядок DAT не менялся. INI: `cf2f51a0e253929bacd1d643d7509f39bf968d070d553f5ebb7f3337f558b575`. Оба checksum-манифеста: `ed315370921833311f0c3d8a21240d381dcfa7f794b97796707bde707cc204ab`, 133/133 SHA и размеры подтверждены.
- Офлайн VM фактически скомпилированного INT: 43 960/43 960 FIX-186, 5 578/5 578 V2 и 157/157 новых. Проверены: 8/100 граница, ветви руки/ноги, EN, cap, mismatch/третья цель/лишний #5, финальный falloff, временные токены, reload gate, целостность чужих ret. VM не заменяет движок.
- engine_full_audit.py: Gameplay и HD, по 44 PASS, 7 исходных WARN, 0 FAIL. deep_balance_audit.py: оба профиля, RC 0. verify_engine_launch.py RC 0, загрузилось 43/43 архивов в точном порядке, 0 новых Script Error/Bad opcode/INTERRUPTED. Существующее сообщение Mouse set shape: 1. Это только старт, не утверждение о визуальной проверке меню или влиянии на конкретные сейвы.
- HD 1 415 файлов, пользовательские сейвы 2 536, 20 контрольных файлов Gameplay (включая EXE/DLL/ddraw.ini/perks.ini, FIX-183/188 и Medicine V2) сохранены побайтно. VAULT13.GAM не менялся; VFS-ключи не добавлялись. Документация дополнена без перезаписи прежних записей.

## Три непроведённые проверки в живом бою

1. **ГГ: положительная/отрицательная трасса.** В тестовом слоте в бою против вооружённого гуманоидного стрелка собрать несколько подтверждённых UNCALLED critical с разным net damage. 70 HP: 5 не допускает, 6 допускает. Сравнить с выключенным флагом: те же ОД, патроны, урон и основное критическое сообщение; новое сообщение только при новом бите, не при EN-save. Проверить shotgun falloff, огонь/очередь/ранение третьего — запрещённые случаи.
2. **Партия, предел.** Кэссиди/Вик/Сулик с PEQ_WPN, затем Маркус/К‑9 и уже down. У первых один новый перелом на всю защищённую сторону, ни одного нового DROP/KD/KO/LOSE_TURN; последним — отказ. Если боевой порядок/лечебный rescue расходится с baseline, остановить тест и откатить, не подкручивать Медицину.
3. **Сохранение/лечение.** F5 в допустимом окне, F8 (быстрая загрузка), F9 (меню), ещё один бой после окончания и смены карты. Старой попытки нет, дополнительный бюджет не освежается внутри загруженного боя. Проверить обычный Doctor после боя по уже существующим условиям, 2 ОД за валидный First Aid, отсутствие изменения KO-таймера и усталости.

## Откат

Полностью закрыть игру. В PowerShell:

    & "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -B "E:\FALLOUT Ult pjt\Backups\FIX-189_incoming_limbs\rollback.py" rollback all

Бэкап содержит только исходные версии изменённых файлов, manifest-payload.json и manifest-docs.json со старыми/новыми SHA, команду отката. При несовпадении текущего SHA с версией FIX-189/предшественником скрипт останавливается, не перезаписывает чужое или более позднее изменение. Ни игру, ни сейвы целиком не копировали.

## Поправка к предыдущему численному расчёту брони

Перепроверили физический формат PRO по protoItemDataRead и живому VFS: поля на диске AC/Normal DT/DR по байтам 57/89/61, а **не** по полям структуры в памяти и не со смещением на один DWORD. Поэтому предыдущие таблицы брони, вероятностей и TTK в AI_INCOMING_LIMB_BALANCE_2026.md не использовать как точные. Это не меняет анализ #1 и порог FIX-189: он измеряет штатный реально применённый урон по HP. Ниже исправленный сопоставимый пример A/B для **установленной первой ступени**, не результаты игры. A=10 попыток по одной цели, UNCALLED raw95/C5, Hunting Rifle 12–20; B=20, raw115/C8, FN FAL 18–26. BC0, Normal, .223/7.62 FMJ, HP70, EN5, оба типа конечности доступны; native запрещающие контролирующие исходы и threshold 6 исключены. TTK — число входящих попыток до 0 HP без лечения, не раунды. Для этих условий верхняя строка ожидает 8% подходящих критов, затем EN-save, реальный gate брони и cap; не включает прежний перенос зоны или гибрид.

| Броня | AC/DT/DR normal | H A/B | HP на попытку A/B | TTK A/B | Перелом A/B (PC) |
|---|---|---|---|---|---|
| Кожа | 15/2/20 | 80% / 95% | 11.66 / 19.73 | 6.6 / 4.0 | 1.89% / 6.33% |
| Металл | 5/5/30 | 90% / 95% | 9.73 / 15.60 | 7.8 / 5.0 | 2.24% / 6.33% |
| Боевая | 20/5/40 | 75% / 95% | 7.15 / 13.93 | 10.5 / 5.6 | 1.72% / 6.33% |
| PA | 10/12/40 | 85% / 95% | 4.06 / 9.39 | 18.3 / 8.2 | 1.42% / 6.33% |
| APA Mk I | 15/15/55 | 80% / 95% | 1.94 / 6.21 | 38.8 / 12.3 | 0.70% / 5.09% |

В B при боевой броне K0/K1: **4,11%** при EN5 и **1,66%** при EN8, при свободных конечностях; у PC **6,33%** и **2,58%**. Если обе руки заняты, остаётся только ветка ноги, для PC в B/EN5 ориентир **2,90%**. И здесь реальная частота может быть ниже: часть пуль не удовлетворит проверкам роли, исходу боя и стадиям. Предыдущий файл не перезаписывался.

### Verifier log tails (unmodified)

```text
   ⚠ [L3_REPEAT_IDS] Identical duplicates: [('text\\english\\dialog_female\\vcrandal.msg', 113), ('text\\english\\dialog_female\\vcskeeve.msg', 108)]; legacy ID 000 repeats with no direct script references, dynamic use unproven: {'text\\english\\dialog\\ncheli.msg': 27, 'text\\english\\dialog\\ncpitbox.msg': 103, 'text\\english\\dialog_female\\ncheli.msg': 27, 'text\\russian\\dialog_female\\ncheli.msg': 27}
   ⚠ [L3_VARIANT_DELTA] enM/enF: 359 paired files, only left/right=679/0; ID-set deltas: 11 files; differing common tag fields: 195 across 6 files [('dcmom.msg', 55, 200), ('fclaocho.msg', 52, 103), ('gcbrain.msg', 61, 140), ('newr1.msg', 1, 465), ('schenry.msg', 25, 103)]
   ⚠ [L3_VARIANT_DELTA] ruM/ruF: 373 paired files, only left/right=663/1; ID-set deltas: 9 files; differing common tag fields: 2 across 2 files [('newr1.msg', 1, 465), ('vcrandal.msg', 1, 146)]
   ⚠ [L3_VARIANT_DELTA] ruM/enM: 1036 paired files, only left/right=0/2; ID-set deltas: 40 files; differing common tag fields: 746 across 26 files [('acmynoc.msg', 51, 152), ('ccdoctor.msg', 23, 103), ('cck9.msg', 21, 166), ('dcmom.msg', 55, 200), ('dctyler.msg', 51, 250)]
   ⚠ [L3_VARIANT_DELTA] ruF/enF: 359 paired files, only left/right=15/0; ID-set deltas: 30 files; differing common tag fields: 331 across 15 files [('acmynoc.msg', 51, 152), ('cck9.msg', 21, 166), ('dctyler.msg', 51, 250), ('fcoz9.msg', 36, 106), ('hcsteve.msg', 3, 7700)]
   ⚠ [L4_UNRESOLVED_HEADS] No matching art, use unresolved: [(149, 'casun'), (195, 'ceri'), (196, 'rhea'), (198, 'hangm'), (209, 'cindy'), (210, 'rodny'), (211, 'guzz'), (212, 'slvf1'), (213, 'slvf2'), (214, 'slvf3'), (215, 'slvm1'), (216, 'slvm2'), (217, 'slvm3')]
   ⚠ [L4_PHONEMES] No corresponding phoneme frames for: [(47, 'franc', 'bp'), (63, 'cat', 'gp')]

 [STATIC] Fallout2_HD: 44 checks passed; 7 warnings. Live play not tested.

===========================================================================
 FINAL STATIC VERDICT: no blocking assertions failed; profiles=2, warnings=14. Not a release or gameplay certification.
  [PASS] Leather Armor      (PID 001): AC=15 (exp 15) | Source: master.dat
  [PASS] Metal Armor        (PID 002): AC=10 (exp 10) | Source: master.dat
  [PASS] Power Armor        (PID 003): AC=25 (exp 25) | Source: master.dat
  [PASS] Car Trunk          (PID 455): MaxSize=250 (exp 250) | Source: master.dat

--- 3. SYSTEM BALANCE, SFALL INIs & ISOLATION ---
  [INFO] ddraw.ini [Misc] DamageFormula=0
  [INFO] Active sFall options: {'DerivedStats': None, 'SkillsFile': None, 'PerksFile': None, 'BooksFile': None, 'DrugsFile': None}
  [PASS] upu.ini repeatable_brahmin_drive=0
  [INFO] No gl_pbs_* / gl_expforkill_mod.int or installed rework config detected in HD
  [PASS] HD: checked static invariants only
FINAL STATIC BALANCE VERDICT: checked invariants passed on 2 profile(s). No gameplay test.
[PASS] Startup only Fallout2_Gameplay fallout2.exe
```

### Changed deliverables / SHA-256

- project/standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl (66924 B): `ffe4ba8817e8a5250b0dd5686251ad5713a690d85c438f26cabb47ed4cae291a`
- project/standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.int (58152 B): `7aab96c5a9641cf2899202fa3e33ef4f10f19693d47abb11fd4b50c52764f9ff`
- project/standalone_mods/combat_ballistics/text/english/game/combat_ballistics.msg (493 B): `57524adf39a91278be54d55d76da011c223c14ae1031e7310eb34e44a26a7fd5`
- project/standalone_mods/combat_ballistics/text/russian/game/combat_ballistics.msg (488 B): `2205ca0a2a8814f946746d5156a8c61d42c85c869a8208c27410a2ea2d2edd48`
- gameplay/mods/combat_ballistics.dat (82505 B): `d55d9424ecd06a38c3f0b659741723fe82558f4b2f14cea85ef0f4a082d8ff2a`
- project/mods/combat_ballistics.dat (82505 B): `d55d9424ecd06a38c3f0b659741723fe82558f4b2f14cea85ef0f4a082d8ff2a`
- project/standalone_mods/combat_ballistics/dist/combat_ballistics.dat (82505 B): `d55d9424ecd06a38c3f0b659741723fe82558f4b2f14cea85ef0f4a082d8ff2a`
- gameplay/mods/combat_ballistics.ini (3100 B): `cf2f51a0e253929bacd1d643d7509f39bf968d070d553f5ebb7f3337f558b575`
- project/mods/combat_ballistics.ini (3100 B): `cf2f51a0e253929bacd1d643d7509f39bf968d070d553f5ebb7f3337f558b575`
- project/standalone_mods/combat_ballistics/combat_ballistics.ini (3100 B): `cf2f51a0e253929bacd1d643d7509f39bf968d070d553f5ebb7f3337f558b575`
- install/checksums.json (22028 B): `ed315370921833311f0c3d8a21240d381dcfa7f794b97796707bde707cc204ab`
- project/launcher_nextgen/checksums.json (22028 B): `ed315370921833311f0c3d8a21240d381dcfa7f794b97796707bde707cc204ab`

Startup QA: first candidate run mounted all archives but exited with code 1 after the opening movies. Automatic rollback restored all 12 payload files. The baseline then passed; the candidate retry used the same direct verifier. Only the exact smoke-run splash counter change in fallout2.cfg was restored to its pre-test SHA-256. No other setting was changed.
