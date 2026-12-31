# AGENTS.md — Multi-Agent Sync Protocol (`Antigravity` <-> `ChatGPT / Codex / Astra / Dots`)

> **Single Source of Truth:** All project laws, LLB design rules, `sFall 5.1.5.1` invariants, encoding (`CP1251` / `Latin-1`), and dual-profile isolation live in [GEMINI.md](GEMINI.md). Navigation & file ownership live in [DOCS_INDEX.md](DOCS_INDEX.md). Read both before touching game, launcher, installer, or doc files.

## Core Law: Verify Original Source First
Before proposing or porting any mechanic:
1. Check original code/scripts, active configs, and data — never rely on summaries, descriptions, or guesses.
2. Trace conditions, formulas, exceptions, linked systems, and player impact; compare with live UWE.
3. Separate verified facts from assumptions, proposals, and unverified runtime behavior. Name missing sources explicitly.
4. Keep working solutions intact. For each change state: exact reason, minimal adaptation, expected in-game difference. One thorough analysis -> approved implementation -> targeted playtest (only with owner permission).

## 1. Before Starting Any Task
1. Read [DOCS_INDEX.md](DOCS_INDEX.md), [NEXT_PATCH.md](NEXT_PATCH.md) (§§1–3), [Fallout.md](Fallout.md) (**§0 top ~80 lines only**), and [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md).
2. Check `git status --short --branch`, `git fetch origin main` (if online; else note `LOCAL_ONLY`), and target file timestamps before edits. Never overwrite parallel edits or touch active build sandboxes (`_tmp_114_rc/`, etc.) unless you own them.
3. Grep [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) by `FIX-XX` (never bulk-read). Check [Docs/_archive_unused/ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md) before assuming a file is missing.
4. Follow `NEXT_PATCH.md §2.1` for handoffs: prior `TESTING` tasks remain release blockers even after file ownership transfers. Never move or rewrite the 11 SHA-locked docs in `DOCS_INDEX.md §3` mid-RC.
5. Do **not** start the game, launcher, or `verify_engine_launch.py` without explicit owner permission. Building does **not** authorize signing, publishing, or `git push`.

## 2. After Finishing Any Task, Fix, Audit, Build, or Decision
1. **Prepend one concise dated entry** at the top of `Fallout.md §0` (`### Журнал обмена статусами (Live Sync Log):`):
   `- **YYYY-MM-DD HH:MM UTC · [Agent] · <FIX-XX / Task> · [STATUS]** — <changes, exact paths, SHA-256s, verified vs unverified live, next step>.`
2. If you changed game/mod code: also append atomically to [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) and [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md), and update your own row in [NEXT_PATCH.md](NEXT_PATCH.md) + reviewed [Docs/PATCH_INPUTS.json](Docs/PATCH_INPUTS.json) entries.
3. **Zero-loss ideas:** If any new idea, follow-up, or rejected hypothesis emerged, append one row to [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md). Never leave ideas buried in chat scrollback.
4. **Archive, never delete:** Move superseded docs via `git mv` into `Docs/_archive_unused/YYYY-MM/<category>/` and log in [ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md).
5. Run `py -B tools/check_patch_board.py` after coordination edits (`--stage` for staging; `--release` + independent release tests before release). Verify no broken links in edited `.md` files. Archive delivered channels in [Docs/PATCH_ARCHIVE.md](Docs/PATCH_ARCHIVE.md) before rotating a `RELEASED` board.
6. Never include `patch098.dat`, `patch099.dat`, `UWE_Analytics/`, keys, saves, or backups in Git, patches, or installers. Push only explicit scoped paths when authorized, then verify remote SHA.

## 2.5. Live Playtest Intake Protocol (Alt-Tab Queue)
When the owner is actively playtesting the game with local analytics (`UWE_Analytics\p*.ini`):
1. **Do NOT edit game files or live scripts mid-session.** Let the analyzer collect telemetry cleanly.
2. When the owner alt-tabs and reports a bug, annoyance, or idea: verify against `UWE_Analytics\p*.ini`, `sfall-log.txt`, and source code/protos, analyze the root cause and fix design, and append/update one structured entry in the single active queue file (`Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md`, or current dated queue).
3. **Mandatory counter:** At the end of **every** reply where a new playtest item is logged, explicitly state the current total number of queued fixes/items collected so far.

## 3. Russian Writing Style
- For all Russian replies, posts, articles, and player-facing text, strictly follow `plain-russian-antislop/SKILL.md`: plain natural Russian, zero AI filler connectors («в итоге», «таким образом», «чтобы было понятно», «на самом деле», «просто»), zero hype, zero long/en dashes (`—`/`–`) in outgoing texts.
