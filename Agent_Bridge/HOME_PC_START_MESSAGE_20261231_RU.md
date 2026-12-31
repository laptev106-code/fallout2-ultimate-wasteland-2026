# Послание для нового чата на домашнем ПК (31.12.2026)

Скопируй текст ниже и отправь в новый чат на домашнем ПК:

```text
Мы продолжаем работу над Fallout 2 UWE на домашнем ПК (E:\FALLOUT Ult pjt\).
1. Выполни `git status --short --branch` и `git fetch origin main`. Если рабочее дерево чистое, обнови ветку командой `git merge --ff-only origin/main` и проверь, что HEAD дошёл до последнего коммита на `origin/main`. Если есть локальные правки, сначала покажи diff и не затирай их.
2. Войди в контекст по новому единому порядку из `AGENTS.md`: прочитай `NEXT_PATCH.md`, верх `Fallout.md §0` (паспорт `WORK-TO-HOME-SYNC-20261231`), `Docs/DECISIONS_AND_QUESTIONS.md`, `Docs/SYSTEM_MAP_AND_STATE.md` и `Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md`.
3. Прогони `py -B tools/check_docs_health.py --strict` и `py -B tools/check_patch_board.py`, кратко доложи актуальный статус (включая `FIX-219b`, `LAUNCHER-QHD` и открытые `DEC-018..DEC-024`) и жди задачу.
4. Обязательное условие завершения любой задачи (`AGENTS.md §5`): перед финальным ответом без напоминания добавляй 5-строчный паспорт передачи в верх `Fallout.md §0` и прогоняй `check_docs_health.py --strict` + `check_patch_board.py`. Игру, лаунчер, пересборку и push без моей команды не запускай.
```

## Послание для выполнения публичного выпуска на домашнем ПК

Если цель сессии на домашнем ПК сразу выполнить публичный выпуск по ТЗ Codex, отправь это:

```text
Мы на домашнем ПК (E:\FALLOUT Ult pjt\, E:\Games\Fallout2_Ultimate\, D:\Fallout2_Release_Keys\).
1. Выполни `git fetch origin main` и `git merge --ff-only origin/main` (если дерево чистое).
2. Прочитай полное ТЗ публичного выпуска: `Agent_Bridge/UWE_PUBLIC_RELEASE_BRIEF_20261231_RU.md`, а также `NEXT_PATCH.md`, верх `Fallout.md §0`, `Docs/DECISIONS_AND_QUESTIONS.md` (`DEC-018..DEC-024`) и `Docs/SYSTEM_MAP_AND_STATE.md`.
3. Подтверди доступность обоих профилей (`Gameplay` + `HD`), `ISCC.exe`, `PyInstaller`, `cryptography`, ключа подписи `D:\Fallout2_Release_Keys\release_signer_ed25519.pem`, `gh` и `gdrive`.
4. С рабочего ПК уже выполнены и залиты в `main`: обновлённый PDF `Docs/Fallout2_UWE_vs_RPU_Guide_RU.pdf` (`9` стр.), `launcher_nextgen/Fallout2_NextGen_Launcher.spec`, выровненные шаблоны INI (`DEC-022`), обновлённый `CHANGELOG_2026.txt` и все 7 текстов выпуска в `installer/release_kit/`. Перепроверь перед сборкой: номер релиза (`1.1.5` vs `1.1.6` по правилу `updater.py`), формат полного установщика (§2 п. 6 ТЗ), единый срез `1.1.5` (`DEC-019`) и пересобери `Fallout2_NextGen_Launcher.exe` из актуальных исходников (`fb77a38` + `launcher_nextgen/Fallout2_NextGen_Launcher.spec`).
5. Собери все 4 канала (с `Fallout2_HD` и `ISCC.exe`), подпиши `manifest.json` приватным ключом и выполни публикацию на GitHub Releases и Google Диск строго по `Agent_Bridge/UWE_PUBLIC_RELEASE_BRIEF_20261231_RU.md` без публикации непроверенных кандидатов.
```
