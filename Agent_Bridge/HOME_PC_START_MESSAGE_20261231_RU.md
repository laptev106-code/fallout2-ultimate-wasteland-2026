# Послание для нового чата на домашнем ПК (31.12.2026)

Скопируй текст ниже и отправь в новый чат на домашнем ПК:

```text
Мы продолжаем работу над Fallout 2 UWE на домашнем ПК (E:\FALLOUT Ult pjt\).
1. Выполни `git status --short --branch` и `git fetch origin main`. Если рабочее дерево чистое, обнови ветку командой `git merge --ff-only origin/main` и проверь, что HEAD дошёл до последнего коммита на `origin/main`. Если есть локальные правки, сначала покажи diff и не затирай их.
2. Войди в контекст по новому единому порядку из `AGENTS.md`: прочитай `NEXT_PATCH.md`, верх `Fallout.md §0` (паспорт `WORK-TO-HOME-SYNC-20261231`), `Docs/DECISIONS_AND_QUESTIONS.md`, `Docs/SYSTEM_MAP_AND_STATE.md` и `Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md`.
3. Прогони `py -B tools/check_docs_health.py --strict` и `py -B tools/check_patch_board.py`, кратко доложи актуальный статус (включая `FIX-219b`, `LAUNCHER-QHD` и открытые `DEC-018..DEC-024`) и жди задачу.
4. Обязательное условие завершения любой задачи (`AGENTS.md §5`): перед финальным ответом без напоминания добавляй 5-строчный паспорт передачи в верх `Fallout.md §0` и прогоняй `check_docs_health.py --strict` + `check_patch_board.py`. Игру, лаунчер, пересборку и push без моей команды не запускай.
```
