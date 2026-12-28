# AGENTS.md — Multi-Agent Sync Protocol (ChatGPT / Codex / Dots)

> **Single Source of Truth:** All project rules, LLB design laws, sFall 5.1.5.1 invariants, encoding rules (`CP1251` / `Latin-1`), and dual-profile isolation (`Gameplay` vs `HD`) live in [`GEMINI.md`](GEMINI.md). Read it before modifying any game/launcher/installer file. Do not duplicate rules here.

## Mandatory Cross-Agent Sync Rule (`Antigravity` <-> `ChatGPT / Dots`)

The Product Owner works in parallel across **Antigravity** and **ChatGPT / Codex / Dots**. To prevent drift, duplicate work, or overwritten files:

### 1. Before Starting Any Task
1. Read NEXT_PATCH.md and Fallout.md §0 before edits. Follow NEXT_PATCH.md §§1-3 for ownership, Git sync, review and release. Update only your task and reviewed Docs/PATCH_INPUTS.json entries. Never overwrite another chat's edits. Run py -B tools/check_patch_board.py after coordination changes. For staging add --stage, before release require --release success plus independent release tests. Building does not authorize signing or publishing. Do not start a game, launcher or verify_engine_launch.py without explicit permission. Do not push unrelated changes. Archive delivered channels before rotating a RELEASED board.
2. Read [`Fallout.md`](Fallout.md) **Section 0 (`Live Sync Log`, lines 1–65 only — never bulk-read the whole file)**.
3. Grep [`PATCHES_REGISTRY.md`](PATCHES_REGISTRY.md) for relevant `FIX-XX` IDs (never read in full).
4. Check `git status` and timestamps of target files before editing.

#Read NEXT_PATCH.md §2.1 for the mandatory cross-agent handoff: verify remote status, scope and ownership before edits; record exact evidence, then verify the remote coordination commit. Prior TESTING tasks remain blockers after file ownership transfers.

## 2. After Finishing Any Meaningful Change, Fix, Build, or Packaging Step
1. **Prepend one concise dated entry** at the top of `Fallout.md` **Section 0 (`### Журнал обмена статусами (Live Sync Log):`)**:
   `- **YYYY-MM-DD · [GPT-Dots | Antigravity] · <FIX-XX / Task> · [СТАТУС]** — <what changed, exact paths/artifacts, verified vs unverified in runtime, next step>.`
2. If you implemented a real game fix or mod change, also append it atomically to `PATCHES_REGISTRY.md` (`FIX-XX`) and `MASTER_CHANGELOG.md`.
3. Never leave a build, packaging candidate, or cross-chat decision unlogged in `Fallout.md` §0.

## Mandatory Russian Writing Style
- For all Russian replies, posts, articles, and player-facing text, strictly follow `local configured plain-russian-antislop/SKILL.md` (no AI filler connectors like «в итоге», «чтобы было понятно», «на самом деле», «просто», no hype, no long/en dashes `—`/`–` in outgoing texts).
