# AGENTS.md - Multi-Agent Sync & Handoff Protocol (`Antigravity` <-> `Codex / Astra / Dot`)

> **Single Source of Truth:** All game/engine laws, LLB rules, `sFall 5.1.5.1` invariants, encoding (`CP1251` / `Latin-1`), and hierarchy of truth live in [GEMINI.md](GEMINI.md). Master navigation lives in [DOCS_INDEX.md](DOCS_INDEX.md). Read both before editing game, launcher, installer, or coordination files.

## Core Law: Verify Original Source First
Before proposing or porting any mechanic:
1. Check original code/scripts, active configs, and data; never rely on summaries, descriptions, or guesses.
2. Trace conditions, formulas, exceptions, linked systems, and player impact; compare with live UWE.
3. Separate verified facts from assumptions, proposals, and unverified runtime behavior. Name missing sources explicitly.
4. Keep working solutions intact. For each change state: exact reason, minimal adaptation, expected in-game difference. One thorough analysis -> approved implementation -> targeted playtest (only with owner permission).

## 1. Unified Boot Sequence (Answer 4 Questions Before Work)
Before starting any task, read in this order:
1. [NEXT_PATCH.md](NEXT_PATCH.md) (top operational line + task table): **which build is being tested right now** and **who already holds write paths/locks**.
2. [Fallout.md](Fallout.md) (**§0 top ~80 lines** + the latest handoff entry for your task ID and touched systems, even if older than the last 15 entries).
3. [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md): **which decisions are active, revised, deferred, rejected, or open**.
4. [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md): **actual layer provider, mode isolation, shared files, neighboring systems, and minimal checks**.
5. [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md): **mandatory for design, balance, implementation, audit, and testing tasks** (cross-system balance lens, 6 questions, AI pre-verification vs whole-build owner playtest, `DEC-023`).
6. [DOCS_INDEX.md](DOCS_INDEX.md) (route to specialized specs/audits) and [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) (before proposing new features).

Also check before any edit:
- `git status --short --branch`, `git fetch origin main` (if online; else mark `LOCAL_ONLY`), and target file timestamps.
- Grep [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) and [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md) by `FIX-XX` only (never bulk-read).
- Check [Docs/_archive_unused/ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md) before assuming a file is missing.
- Never start the game, launcher, installer, or `verify_engine_launch.py` without explicit owner permission. Building never authorizes signing, publishing, or `git push`.

## 2. File Ownership Matrix (1 Type of Info = 1 Owner File)

| Where | What to store |
| --- | --- |
| [Docs/MASTER_ROADMAP_IMPLEMENTATION_MAP_RU.md](Docs/MASTER_ROADMAP_IMPLEMENTATION_MAP_RU.md) | Stages, execution order, dependencies, transition criteria |
| [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) | Raw ideas and variants (`A/B/C`) before promotion to work, links to resulting decisions/tasks |
| [Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md](Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md) | One observation per item: conditions, expected vs actual behavior, repro steps, build tag |
| [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md) | Rationale for choices/rejections, active/revised/deferred decisions, open questions |
| [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) | Owner's single source of truth on balance philosophy, AI pre-verification, and playtest approach (`DEC-023`) |
| [NEXT_PATCH.md](NEXT_PATCH.md) | Window scope, assignee (`owner`), status, shared write paths/locks, blocking dependencies |
| [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md) | Actual layer provider per mode, shared files, cross-system links, minimal verification |
| [Fallout.md](Fallout.md) §0 | Short chronological handoff passports (ID, evidence, next step), strictly prepended at top |
| [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) & [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md) | Engineering history and detailed fix log (append-only, grep-only) |
| [Docs/PATCH_INPUTS.json](Docs/PATCH_INPUTS.json) & release manifests | Exact file inventory, versions, SHA-256s, and deletions for a concrete release |

Rules for transitions:
- When an idea enters work, link it to the board task; live status lives on [NEXT_PATCH.md](NEXT_PATCH.md), not duplicated in `IDEAS_BACKLOG.md`.
- When a new observation arrives for an existing defect, append it to that card with the build ID and SHA.
- Discussion never turns a `PROPOSAL` into `ACCEPTED`. An INI value proves current disk state, not owner approval.

## 3. Write Locks, Shared DATs & Multi-PC Sync (No Second Task Table)
- **Use existing `owner` and `note` columns in [NEXT_PATCH.md](NEXT_PATCH.md):** do **not** add a second 4-column Markdown table (`tools/check_patch_board.py:37-40` parses every 4-column table as task rows!).
- In `note` of an active `IMPLEMENTING` (or actively edited) task, include a short lock tag: `lock[PC=<Home|Work>, base=<sha>, paths=<file1;shared.dat;file.ini>, utc=<YYYY-MM-DD HH:MM>]`.
- **Shared archives & INI rule:** lock shared `.dat` and `.ini` files alongside `.ssl` sources. If Agent A edits `gl_highlighting` and Agent B edits `gl_quick_pickup`, designate **one** builder for shared `qa_phase4_input.dat`. Read-only audits do not require a write lock.
- Re-check file state and `owner` right before writing. On handoff, name the successor and get explicit acceptance. Handoff does **not** close `TESTING`. Never clear another agent's lock based on age alone.
- **Multi-PC honesty (`Home PC` vs `Work PC`):** Two local clones do not see each other's uncommitted edits; never promise automatic cross-chat sync via local Markdown. If work is not pushed or synced to a shared visible target, mark it `LOCAL_ONLY` and agree on one integrator before merging.

### Environment Map (`Home PC` vs `Work PC`)

| Aspect | Home PC | Work PC |
| --- | --- | --- |
| Git repository | `E:\FALLOUT Ult pjt\` | `C:\AG Projekt\Fallout2_Ultimate_Installer\` |
| Live game install | `E:\Games\Fallout2_Ultimate\` (`Gameplay` + `HD`) | `C:\AG Projekt\Fallout2_Ultimate\` (`Gameplay` only; `HD` absent) |
| Release candidates / Inno | `E:\Projects\Fallout2_Dist\` + `D:\Fallout2_Release_Keys\` | Not used for signing/public releases; receives binary sync via GitHub Draft Release (`WorkSync`) |
| Python runtime | `py` (Python 3.13) | `py` registry entry may point to missing Python 3.12; use `uv python find` (CPython 3.14) with `-B` |
| Project skills | Local user profile (`fallout2-modder`, `fallout2-balance-lore-director`, `plain-russian-antislop`) | `anti-slop-ru` present; Fallout skills absent until verified and committed to repo |

## 4. Mandatory 5-Line Handoff Passport (`Fallout.md §0`)
After finishing any task, fix, audit, build, or stopping mid-way, **prepend** a 5-line passport at the top of `Fallout.md §0` (`### Журнал обмена статусами (Live Sync Log):`):

```text
1. YYYY-MM-DD HH:MM UTC | <ID> | <agent, PC, role> | <STATUS> | <next owner / unassigned>
2. Основа | <Git SHA + clean/dirty> | <profile, mode, build name, package SHA-256>
3. Изменено или обнаружено | <paths> | <neighboring systems> | <links to DEC-XX / IDEA-XX / tasks>
4. Проверено | расчёт / проверка сборки / автотесты / живой плейтест (различать явно) | что не проверено и ближайшая сцена | ограничения
5. Дальше | <concrete next step and success criterion> | <held or handed-off write paths / locks>
```

## 5. Mandatory Completion Gate (Hard Rule Before Reporting Done)
No task, fix, audit handoff, or work-stop is complete until ALL steps below are done (the owner does not need to remind the agent):
1. **5-Line Handoff Passport (mandatory):** Prepend the 5-line passport (Section 4) to the very top of `Fallout.md §0` (never append at the bottom of `Fallout.md`). *(Skip only for pure quick Q&A that changes no files and creates no handoff state.)*
2. **Automated Health Gate (mandatory):** Run `tools/check_docs_health.py --strict` (and `tools/check_patch_board.py`; `--stage` for staging; `--release` + independent release tests before release) and confirm `0 ERRORS` before writing your final reply.
3. If game/mod code changed: update [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md), [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md), your row in [NEXT_PATCH.md](NEXT_PATCH.md), and (when applicable) [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md) and reviewed [Docs/PATCH_INPUTS.json](Docs/PATCH_INPUTS.json).
4. Record new ideas/variants in [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) and decisions/revisions/open questions in [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md).
5. **Archive, never delete:** check incoming links, scripts, open `TESTING` tasks, and packaging first; move via `git mv` into `Docs/_archive_unused/YYYY-MM/<category>/` and log in [ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md).
6. Never include `patch098.dat`, `patch099.dat`, `UWE_Analytics/`, keys, saves, or backups in Git, patches, or installers. Push only explicit scoped paths when authorized, then verify remote SHA.

## 6. Live Playtest Intake Protocol (Alt-Tab Queue)
When the owner is actively playtesting with local analytics (`UWE_Analytics\p*.ini`):
1. **Do NOT edit game files or live scripts mid-session.** Let the analyzer collect telemetry cleanly.
2. When the owner alt-tabs and reports a bug, annoyance, or idea: verify against `UWE_Analytics\p*.ini`, `sfall-log.txt`, and source code/protos; analyze root cause and append/update one structured entry (including build ID and SHA) in [Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md](Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md).
3. **Mandatory counter:** At the end of **every** reply where a new playtest item is logged, explicitly state the current total number of queued items collected so far.

## 7. Russian Writing Style
- For all Russian replies, posts, articles, and player-facing text, use plain natural Russian without AI filler, hype, or long/en dashes (`—`/`–`). Reference skill: `anti-slop-ru` (Work PC) / `plain-russian-antislop` (Home PC).
