# Antigravity — независимая приемка FIX-198-NIGHT (UWE 1.1.3)

**Режим: только чтение.** Не запускай игру или лаунчер, не меняй установленную сборку, сейвы, HD, исходники, релизный stage и журналы; не подписывай, не публикуй, не отправляй GitHub push. Вердикт независимого ревью — в ответе, не в рабочем дереве. До подтверждения инженером/владельцем релиза `RELEASE_HOLD=YES`. Папка ниже — кандидат, не доказательство установки. Статус установки определяй только по receipt и фактическим SHA-256.

## 1. Контекст и источники истины

Корень `E:\FALLOUT Ult pjt`; установленный Gameplay `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay`. Сначала прочитай `NEXT_PATCH.md`, §0 `Fallout.md`, `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `Docs/PATCH_INPUTS.json`. Затем папку `Agent_Bridge\Balance_Master_2026\GPT\V32_Night_Dot`: `ARCHITECTURE_DOT.md`, `candidate_pins.json`, `independent_model.py`, `build_candidate.cjs`, `compile.log`, доступные отчеты model/audit, `deploy_verified.py` (читать, не применять), исходник и бинарники `candidate\`. Исторические эталоны R2: соседняя `V32_Rev2` (`installed.json`, `RESULTS_RU.md`, `comparison.csv`, `rev2.py`, `verify.cjs`, `ANTIGRAVITY.md`); не переписывать.

Кандидат базируется на **фактически установленном** R2 DAT 9a226f3fbd790f9d1dd920598ad1fc8372da92fe9940bc279564636b507ef416, не на устаревшем repo R1. Проверь актуальный `Backups\pre_FIX198_NIGHT_20261228\transaction_result.json` при наличии, `transaction_plan.json`, отчеты статических проверок и соответствие всех хешей на диске. `APPLIED_TESTING` и все совпадающие хеши означают установку в тестовый статус; отсутствие или иное содержание receipt не позволяет считать кандидат установленным. Даже `APPLIED_TESTING` не означает игровой тест/READY/релиз. Не применяй transaction с `--apply`.

## 2. Независимые контрольные точки

1. Проверь SHA фактических `fallout2.exe` и `ddraw.dll` (5.1.5.1) по `candidate_pins.json`. Сверь исходники движка и бинарный код: `0x4246cf..0x424720` — игрок получает 40/25/10 при <=26214/39321/52428; NPC не получают. `0x47A9C4` — необрезанный свет из `0x59E994+4*(elev*40000+tile)` с проверкой 0..2/0..39999; `0x48AD04` вычитает собственный свет героя с offset 0x70 только для героя-цели, затем max ambient/clamp. Проверь байтовые guard-контракты и read-only доступ, нулевой эффект на неизвестном движке. `tile_light` уже обрезан 65536 — не вычитать из него свет героя! Global ambient включает Night Vision игрока по 13107/ранг, штатный максимум 1; инверсия порогов при насыщении 65536 точна. Сверь текущий `sfall\perks.ini`. Не ослаблять blind/strength/дистанцию/укрытие.
2. Подтверди Slags через скрипты текущего VFS: индексы 106/108/584/586/817/818 и настоящие варианты `scripts.lst`; Jonny 102 и обычные шахтеры/гости/люди TEAM_SLAG не исключаются. Роботы killer=10 или robotic body=2; животные killtypes 7,11,6,13 — узкие проектные исключения. Не переносить на всех мутантов, гулей, гекконов или любых NPC с измененным FID. Night sight weapon perk 66, scope 64 не исключение; проверь реальный attackmode. Для party Night Vision — только доказанный party rank, никакой подстановки ранга игрока случайным NPC. Проверь `DAM_BLIND` сохраняется независимо.
3. Протрассируй единственный HOOK_TOHIT: arg0 capped, arg7 raw; проверка неизмененного EcCo upstream до нового штрафа, корректная ветвь при неизвестном результате; raw-penalty до cap, quote и cover, не `95-penalty`. Проверь обычный torso без arm/aim/cover, ветки прямой очереди, `use_dist=0` и планируемая позиция, R2 player-only, fallback старой математики, F196 prone floor, CQB, `cv2_algo==2` и старую cover-ветвь; не допускать пересчета легальности, двойного штрафа или нового 1–2% floor. Проверь отдельно invalid targets, дальние/недоступные зоны, чужие ret0/ret7, grenade/area/spray/reaction и явно перечисли намеренно исключенные пути. AI quote должен инвалидироваться при изменении света. No-range влияет на решения подойти/отступить, не пытайся исправить AI без отдельного согласования.
4. Побайтовый diff R2 и кандидата: исторические 16 074 строк, хеши математических процедур R2, прежние кривые/оптика/strength/AP/KO/KD, GUI, повреждения, crit tables неизменны. `candidate_pins.json` — исходник/INT/DAT/INI и 17 DAT members, 16 unchanged compressed + unpacked, ровно один замененный `scripts\gl_combat_ballistics.int`; одна новая INI-секция `[NightFairness] Enabled=1`; `Enabled=0` и полное освещение должны воспроизвести старое поведение. Не считай математический скрипт подтверждением исполнения INT внутри игры.

## 3. Воспроизводимая статическая проверка (PowerShell)

```powershell
Set-Location -LiteralPath 'E:\FALLOUT Ult pjt'
$b = 'Agent_Bridge\Balance_Master_2026\GPT\V32_Night_Dot'
$g = 'E:\Games\Fallout2_Ultimate\Fallout2_Gameplay'
$py = "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe"
Get-FileHash -Algorithm SHA256 -LiteralPath "$b\candidate_pins.json","$b\candidate\gl_combat_ballistics.ssl","$b\candidate\gl_combat_ballistics.int","$b\candidate\combat_ballistics.dat","$b\candidate\combat_ballistics.ini","$g\fallout2.exe","$g\ddraw.dll","$g\mods\combat_ballistics.dat","$g\mods\combat_ballistics.ini"
& $py -B "$b\independent_model.py" --candidate "$b\candidate\gl_combat_ballistics.ssl"
& $py -B tools\engine_full_audit.py --profile $g --overlay "$b\overlay"
& $py -B tools\deep_balance_audit.py --profile $g --overlay "$b\overlay"
& $py -B tools\check_patch_board.py
```

Сверь вывод и exit codes (реальный Python может находиться в другом пути; не устанавливать ничего). Пересборка/запись кандидата не входит в независимую проверку. `compile.log` показывает факт компиляции; оценить соответствие INT и SHA, при необходимости описать новый отдельный кандидат, а не изменять существующий. Если receipt есть, дополнительно те же engine/deep audits **без** `--overlay` для установленного профиля. Патч 1.1.3 остается OPEN/HOLD; прежний stage/ZIP не считаются актуальными.

## 4. Матрица будущего игрового теста (выполнит пользователь, не агент)

- Одинаковые актер/weapon/дистанция/AC: дневные, сумеречные и ночные пороги; игрок, обычный NPC, напарник. Сравнить **относительное** изменение, а не равенство итогового процента при разной силе/навыках/сложности. Raw 140-40=100 caps95; raw110-40=70; raw30-40 не может повысить шанс.
- Герой ночью без внешнего света, затем рядом с внешним фонарем или **брошенной** ракетой; цель освещается независимо от позиции стрелка. Контрольный true tile 110000, self65536, ambient16384 дает эффективный44464/штраф10, а не40. Удерживаемая ракета/собственное освещение и подсветка ближних целей следуют старому движку; не выдавать за новую физическую модель.
- Герой с/без Night Vision; напарник, робот, выбранные животные и настоящий Slag; обычный шахтер/Jonny/гость контроль. Слепота, стандартная оптика vs ночной прицел, melee/throw/одиночный/очередь, torso/eyes/head, cover, KD/KO, близкая и дальняя дистанции, нулевая вероятность. Смена света между preview и roll; no-range AI подход/отступление.
- Сохранение пользователя не использовать для чистых тестов без его решения. Проверять игровое поведение по сравнению с R2 на отдельном тестовом сохранении только пользователем; проверить Enabled=0 rollback. Вывод статического аудита ≠ тест игры.

## 5. Формат заключения

Вердикт PASS/FAIL/BLOCKED с конкретными доказательствами, SHA файлов, числом кейсов, статусом receipt, отдельно известные ограничения и новые дефекты по приоритету. Не преувеличивать факт установки или runtime-проверки. Если выявлена ошибка — точное условие, исходник:строка, вход/ожидание/наблюдение и предлагаемое минимальное изменение. Не чинить и не публиковать в этом независимом проходе.
