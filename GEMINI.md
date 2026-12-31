# FALLOUT 2: ULTIMATE WASTELAND EDITION (2026) - PROJECT CONSTITUTION

> **Scope:** Project engineering & design laws for Fallout 2 UWE (repository root, portable across Home PC `E:` and Work PC `C:`). Multi-agent sync, locks, handoff passport, and PC environment mapping live in [AGENTS.md](AGENTS.md). Master navigation lives in [DOCS_INDEX.md](DOCS_INDEX.md).

## 1. Mandatory Boot, Hierarchy of Truth & Anti-Bloat Guard
- **Skills note (current environment limit):** Project-specific skills `fallout2-modder` and `fallout2-balance-lore-director` exist only on the Home PC user profile and are not committed to this repository or present on the Work PC. Until they are verified for transfer and added to the repo, treat this file, [FALLOUT_LORE_CANON.md](FALLOUT_LORE_CANON.md), and [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md) as the mandatory baseline on all machines.
- **Unified boot order (must answer 4 questions before work):**
  1. [NEXT_PATCH.md](NEXT_PATCH.md) (top banner + task table: which build is under test right now, who holds write locks on target files/DATs).
  2. [Fallout.md](Fallout.md) (**§0 top ~80 lines** + latest handoff by task ID and touched systems, even if older than the last 15 entries).
  3. [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md) (active `ACCEPTED`, `SUPERSEDED`, `DEFERRED`, `REJECTED`, and `OPEN_QUESTION` rules).
  4. [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md) (actual layer owner, mode isolation, shared files, neighboring systems, and minimal checks).
  5. [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) (mandatory for design, balance, implementation, audit, and testing tasks: system-wide balance evaluation, 6 questions, AI self-verification vs whole-build playtesting).
  6. [DOCS_INDEX.md](DOCS_INDEX.md) (route to exact specs, audits, and tools).
  *(Read [GEMINI.md](GEMINI.md) and [AGENTS.md](AGENTS.md) once at session start; check [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) before proposing new features.)*
- **Hierarchy of truth (on any doc conflict):**
  `Verified code / active DAT / active INI` > `GEMINI.md & AGENTS.md` > `NEXT_PATCH.md & Docs/DECISIONS_AND_QUESTIONS.md` > `Docs/SYSTEM_MAP_AND_STATE.md & active Docs/ specs` > `Historical overviews (PRODUCT.md, PROJECT_MAP.md, README.md)`.
- **Never bulk-read large ledgers:**
  - [Fallout.md](Fallout.md) §0: bounded read (older entries rotated verbatim to `Docs/_archive_unused/2026-12/sync_logs/`).
  - [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) (~425 KB) & [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md) (~355 KB): **grep by `FIX-XX` only**, never read in full.
  - Exclude `Agent_Bridge/**/final_metadata_backup/`, `Agent_Bridge/Turn07/Integration/Docs178|179/`, and `Docs/_archive_unused/` during routine searches unless checking history.
- **Archive & Idea Retention Law:**
  - **Never delete obsolete docs:** move via `git mv` into `Docs/_archive_unused/YYYY-MM/<category>/` only after checking incoming links, scripts, open `TESTING` tasks, and packaging, and log in [ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md). Never move docs purely because of version numbers.
  - **Never lose an idea:** record every new idea/variant in [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md), and every decision/rejection/deferral/revision in [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md).
- **Release-Protected Files Lock:** Determine protected release paths by the concrete manifest ([installer/release_allowlist.json](installer/release_allowlist.json), [release_baseline.json](release_baseline.json)), profile, and destination path (not by static counts). Do not modify shipped texts, INI templates, presets, game sources, `.dat`, stage, allowlist, or release manifests during organizational/docs passes, and do not lift existing protection locks until active release channels are reconciled. Also do not disturb active build sandboxes (`_tmp_114_rc/`, etc.) unless you own them.

## 2. Core Design Law: LLB + Non-Tedious Realism
Every change must pass the **LLB filter** ([PRODUCT.md](PRODUCT.md) §2 + [FALLOUT_LORE_CANON.md](FALLOUT_LORE_CANON.md)):
1. **Lore (1998 Black Isle, 2241 N. California):** Tim Cain / Leonard Boyarsky / Chris Avellone tone (`1C + Fargus` hybrid RU voice). Zero Bethesda retcons, fan-fiction, or modern memes.
2. **Logic:** Fix engine/scene absurdities from real mechanics. No artificial railroading. Always **study the original code/scripts/data before proposing changes** (separate verified facts from assumptions).
3. **Balance (Non-Tedious Realism, `DEC-023`):** Deeper tactical/roleplay choices without free "win buttons" or save-scum grind. Follow the owner's balance and testing policy in [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) (do not duplicate it here; do not turn its 6 questions into a bureaucratic form).
   - **Difficulty-Baseline Lock (Hard Ban, `DEC-001`):** Never edit or recommend lowering `fallout2.cfg` (`combat_difficulty`, `game_difficulty`) as a balance fix or shortcut. Owner playtests on Hard (`combat_difficulty=2`). Tune strictly via game mechanics/data (AI packets, EcCo configs, `.pro` stats, formulas); never bundle personal `fallout2.cfg` toggles into `FIX-XX`.
4. **Quest & Scene Standard (1-3 Logical Paths):**
   - Step 1: Fix technical breaks/dead-ends first (flags, NPC clones, dialogue lockouts).
   - Step 2: Add **1-3 natural exits** via `SPECIAL` & skills (`First Aid`, `Doctor`, `Repair`, `Science`, `Outdoorsman`, `Traps`, `Speech`, low/high stats) only where vanilla ignores the player's tool.
   - Step 3 (**State-Chain & Mutual-Exclusion Gate**): Trace the full state chain & cross-script dependencies (`GVAR`, `LVAR` bitflags, `else if` exclusions, inventory items, Pip-Boy states, `talk_p_proc`/`Node002`/`Node004` re-entry) against vanilla RPU so new branches never leave contradictory replies active.

## 3. Hard Technical & Profile Invariants
- **Dual-Profile Isolation:**
  - `Fallout2_Gameplay/` (`Ultimate / Expanded`): RPU + EcCo (`rpu_y_ecco.dat`) + author modules + `UWE <-> Classic EcCo` switch.
  - `Fallout2_HD/` (`Canon / Clean`, `DEC-009` deferred): RPU + optional `dustlight.exe` CE; **strictly NO EcCo**.
  - Retired `D:` mirror is read-only/obsolete: never edit.
- **Excluded Local Telemetry:** Never add `patch098.dat`, `patch099.dat`, `UWE_Analytics/`, keys, saves, or backups to installer, delta patches, manifests, or Git.
- **VFS & Launcher Lock:** `mods/mods_order.txt` loads top-to-bottom (bottom = highest priority). Keep `DATA/scripts/` and `data/text/` empty of loose files. Mirror agreed INI invariants in `launcher_nextgen/main.py` (`LimitFPS=0`, `ProcessorIdle=1`, `SCALE_2X=0`, `SCR >= 1280x720`, `DEC-003`/`DEC-004`) and `GAMEPLAY_DEFAULTS`/`GAMEPLAY_CONFIG_DEFAULTS`; rebuild `Fallout2_NextGen_Launcher.exe` (`excludes=['System']`) when bundled assets change.
- **sFall 5.1.5.1-First Engine Gate:** Anchor every design strictly to verified `sFall 5.1.5.1` hooks/opcodes ([tools/hookscripts.md](tools/hookscripts.md), `tools/headers/sfall/`, `compile.exe`, `fallout2-ce` source) unless explicitly targeting `Dustlight CE` / C++ CE fork. No imaginary hooks/opcodes.
- **Compiler & Encoding:** Compile `.ssl` via `tools\compile.exe -p -q -s -Iheaders -O2`. `set_sfall_global` names `<= 8` ASCII chars; do not expand `VAULT13.GAM` (`GVAR 0..790`); null-check all hook objects; zero raw x86 writes (`0x400000+`). `.msg`: RU = `CP1251`, EN = `Latin-1/ANSI` (NO UTF-8), RU/EN + `dialog_female/` parity, preserve `{LipTag}`, add new IDs in `{5000}+`/`{40000}+`.
- **Public Release Repo:** `laptev106-code/fallout2-ultimate-wasteland-2026` must stay **Public** for anonymous launcher auto-updates. Audit `.gitignore`/staged files for secrets before any push; never push without explicit user command.

## 4. Multi-Agent Patch, `[ТЕСТИРУЕТСЯ]` & QA Protocol
1. **Mandatory Completion Gate (`AGENTS.md §5`, Hard Rule):** Never report a task, fix, audit handoff, or work-stop as done without first (a) prepending the 5-line Handoff Passport to the top of `Fallout.md §0` and (b) running `tools/check_docs_health.py --strict` + `tools/check_patch_board.py` (`--stage` for staging; `--release` + independent release tests before release) and confirming `0 ERRORS`. The owner must never have to remind an agent to do this. Follow [AGENTS.md](AGENTS.md) and [NEXT_PATCH.md](NEXT_PATCH.md) §§1-3 for ownership, write locks, Git sync, review, and release. Building does NOT authorize signing, publishing, launching the game/launcher, or running `verify_engine_launch.py`. Archive delivered channels in [Docs/PATCH_ARCHIVE.md](Docs/PATCH_ARCHIVE.md) before rotating a `RELEASED` board.
   - **No Unprompted Release/Rebuild Nudges:** Never propose or remind the owner to rebuild patches, installers, modpacks, or distributions after individual fixes. Only raise packaging/release steps when the owner explicitly asks to build or ship.
2. **Tag Major Author Gameplay Mods `[ТЕСТИРУЕТСЯ]`:** Required in module `README.md`, `.ini` header (`; [ТЕСТИРУЕТСЯ] ...`), `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `Fallout.md`, and launcher (`mods_data.js`, `main.py`, `i18n.js`, `index.html` + 16:9 Black Isle poster in `launcher_nextgen/ui/assets/posters/`).
3. **Closed-Loop QA & Atomic Sync:**
   - Run `tools/engine_full_audit.py` + `tools/deep_balance_audit.py` (for balance/loot/NPC edits) + relevant `tools/test_*.py` + (only with explicit launch permission) `verify_engine_launch.py` + check `sfall-log.txt`/`debug.log`.
   - Log every task atomically to `Fallout.md §0` (5-line handoff passport at top), and for game/mod code also `PATCHES_REGISTRY.md` (`FIX-XX`) and `MASTER_CHANGELOG.md`. Rotate older `§0` entries verbatim into `Docs/_archive_unused/YYYY-MM/sync_logs/` when `§0` approaches `~100 KB` (`102 400` UTF-8 bytes; threshold review tracked in `DEC-021`).
   - **Player vs. Engineering Changelog Split:** Keep `FIX-XX`, launcher/updater/installer internals, and fix-of-fix iterations in `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, and `Fallout.md`. Keep `CHANGELOG_2026.txt`, `Docs/UWE_VS_RPU_GUIDE_RU.md`, and launcher UI strictly player-facing (final current state only, zero `FIX-XX` IDs, zero duplicates).
