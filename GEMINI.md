# FALLOUT 2: ULTIMATE WASTELAND EDITION (2026) — PROJECT CONSTITUTION

> **Scope:** Project rules for `E:\FALLOUT Ult pjt\`. Global agent rules, plain-Russian anti-slop, Windows ops, and `rtk`/`ast-grep`/`repomix` live in `~/.gemini/config/GEMINI.md` — never duplicate them here.

## 1. Mandatory Boot, Navigation & Anti-Bloat Guard
- **Skills:** Load [`fallout2-modder`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout2-modder/SKILL.md) on every Fallout 2 task, plus [`fallout2-balance-lore-director`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout2-balance-lore-director/SKILL.md) for quests, perks, skills, SPECIAL, economy, or lore. Read only needed `references/` files.
- **Boot order (read first):** [DOCS_INDEX.md](DOCS_INDEX.md) -> [AGENTS.md](AGENTS.md) -> [NEXT_PATCH.md](NEXT_PATCH.md) -> [Fallout.md](Fallout.md) (**§0 top ~80 lines only**) -> [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md).
- **Never bulk-read large logs:**
  - [Fallout.md](Fallout.md) (older §0 entries rotated to [FALLOUT_SYNC_LOG_2026_12_13_TO_26.md](Docs/_archive_unused/2026-12/sync_logs/FALLOUT_SYNC_LOG_2026_12_13_TO_26.md)) — read **§0 top ~80 lines only**.
  - [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) (~378 KB) & [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md) (~328 KB) — **grep by `FIX-XX` only**, never read in full.
  - Exclude `Agent_Bridge/**/final_metadata_backup/`, `Agent_Bridge/Turn07/Integration/Docs178|179/`, and `Docs/_archive_unused/` during routine searches unless checking history.
- **Archive & Idea Retention Law:**
  - **Never delete obsolete docs** — move via `git mv` into `Docs/_archive_unused/YYYY-MM/<category>/` and log in [ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md).
  - **Never lose an idea** — immediately append every new feature idea, follow-up, or cancelled-with-reason hypothesis to [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md).
- **Release-Pinned Docs Lock:** Do **not** move, rename, or rewrite mid-RC the 11 SHA-locked docs listed in [DOCS_INDEX.md](DOCS_INDEX.md) §3 (`PRODUCT.md`, `PROJECT_MAP.md`, `README.md`, `CREDITS.md`, `FALLOUT_LORE_CANON.md`, `MASTER_CHANGELOG.md`, `CHANGELOG_2026.txt`, `Docs/ENGINE_AUDIT_PROTOCOL.md`, and 3 PDFs + 2 HTML guides) without updating baseline/allowlist via the release builder. Also do not disturb active `_tmp_114_rc/` or root stale `Fallout2_NextGen_Launcher.exe` until RC completes.

## 2. Core Design Law: LLB + Non-Tedious Realism
Every change must pass the **LLB filter** (`PRODUCT.md §2` + `FALLOUT_LORE_CANON.md`):
1. **Lore (1998 Black Isle, 2241 N. California):** Tim Cain / Leonard Boyarsky / Chris Avellone tone (`1C + Fargus` hybrid RU voice). Zero Bethesda retcons, fan-fiction, or modern memes.
2. **Logic:** Fix engine/scene absurdities from real mechanics. No artificial railroading. Always **study the original code/scripts/data before proposing changes** (separate verified facts from assumptions).
3. **Balance (Non-Tedious Realism):** Deeper tactical/roleplay choices without free "win buttons" or save-scum grind.
   - **Difficulty-Baseline Lock (Hard Ban):** Never edit or recommend lowering `fallout2.cfg` (`combat_difficulty`, `game_difficulty`) as a balance fix or shortcut. Owner playtests on Hard (`combat_difficulty=2`). Tune strictly via game mechanics/data (AI packets, EcCo configs, `.pro` stats, formulas); never bundle personal `fallout2.cfg` toggles into `FIX-XX`.
4. **Quest & Scene Standard (1–3 Logical Paths):**
   - Step 1: Fix technical breaks/dead-ends first (flags, NPC clones, dialogue lockouts).
   - Step 2: Add **1–3 natural exits** via `SPECIAL` & skills (`First Aid`, `Doctor`, `Repair`, `Science`, `Outdoorsman`, `Traps`, `Speech`, low/high stats) only where vanilla ignores the player's tool.
   - Step 3 (**State-Chain & Mutual-Exclusion Gate**): Trace the full state chain & cross-script dependencies (`GVAR`, `LVAR` bitflags, `else if` exclusions, inventory items, Pip-Boy states, `talk_p_proc`/`Node002`/`Node004` re-entry) against vanilla RPU so new branches never leave contradictory replies active.

## 3. Hard Technical & Profile Invariants
- **Dual-Profile Isolation:**
  - `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` — `Ultimate / Expanded` (RPU + EcCo `rpu_y_ecco.dat` + author modules).
  - `E:\Games\Fallout2_Ultimate\Fallout2_HD\` — `Canon / Clean` (RPU + optional `dustlight.exe` CE; **strictly NO EcCo**).
  - Canonical workspace: `E:\FALLOUT Ult pjt\`. Retired `D:` mirror is read-only/obsolete — never edit.
- **Excluded Local Telemetry:** Never add `patch098.dat`, `patch099.dat`, `UWE_Analytics/`, keys, saves, or backups to installer, delta patches, manifests, or Git.
- **VFS & Launcher Lock:** `mods\mods_order.txt` loads top-to-bottom (bottom = highest priority). Keep `DATA/scripts/` and `data/text/` empty of loose files. Mirror INI changes in `launcher_nextgen/main.py` (`LimitFPS=0`, `ProcessorIdle=1`, NVIDIA DRS `120 FPS`) and `GAMEPLAY_DEFAULTS`/`GAMEPLAY_CONFIG_DEFAULTS`; rebuild `Fallout2_NextGen_Launcher.exe` (`excludes=['System']`).
- **sFall 5.1.5.1-First Engine Gate:** Anchor every design strictly to verified `sFall 5.1.5.1` hooks/opcodes (`tools/hookscripts.md`, `tools/headers/sfall/`, `compile.exe`, `fallout2-ce` source) unless explicitly targeting `Dustlight CE` / C++ CE fork. No imaginary hooks/opcodes.
- **Compiler & Encoding:** Compile `.ssl` via `tools\compile.exe -p -q -s -Iheaders -O2`. `set_sfall_global` names `<= 8` ASCII chars; do not expand `VAULT13.GAM` (`GVAR 0..790`); null-check all hook objects; zero raw x86 writes (`0x400000+`). `.msg`: RU = `CP1251`, EN = `Latin-1/ANSI` (NO UTF-8), RU/EN + `dialog_female/` parity, preserve `{LipTag}`, add new IDs in `{5000}+`/`{40000}+`.
- **Public Release Repo:** `laptev106-code/fallout2-ultimate-wasteland-2026` must stay **Public** for anonymous launcher auto-updates. Audit `.gitignore`/staged files for secrets before any push; never push without explicit user command.

## 4. Multi-Agent Patch, `[ТЕСТИРУЕТСЯ]` & QA Protocol
1. Follow `NEXT_PATCH.md §§1–3` for ownership, Git sync, review, and release. Check `git status --short --branch` and target `mtime` before editing. Update only your own row and reviewed `Docs/PATCH_INPUTS.json` entries; never overwrite another chat's work. Run `py -B tools/check_patch_board.py` after coordination edits (`--stage` for staging; `--release` + independent release tests before release). Building does NOT authorize signing, publishing, launching the game/launcher, or running `verify_engine_launch.py`. Archive delivered channels in `Docs/PATCH_ARCHIVE.md` before rotating a `RELEASED` board.
   - **No Unprompted Release/Rebuild Nudges:** Never propose or remind the owner to rebuild patches, installers, modpacks, or distributions after individual fixes. Only raise packaging/release steps when the owner explicitly asks to build or ship.
2. **Tag Major Author Gameplay Mods `[ТЕСТИРУЕТСЯ]`:** Required in module `README.md`, `.ini` header (`; [ТЕСТИРУЕТСЯ] ...`), `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `Fallout.md`, and launcher (`mods_data.js`, `main.py`, `i18n.js`, `index.html` + 16:9 Black Isle poster in `launcher_nextgen/ui/assets/posters/`).
3. **Closed-Loop QA & Atomic Sync:**
   - Run `py "E:\FALLOUT Ult pjt\tools\engine_full_audit.py"` + `deep_balance_audit.py` (for balance/loot/NPC edits) + (only with explicit launch permission) `verify_engine_launch.py` + check `sfall-log.txt`/`debug.log`.
   - Log every fix atomically to `PATCHES_REGISTRY.md` (`FIX-XX`), `MASTER_CHANGELOG.md`, and `Fallout.md` (§0 Live Sync Log). Rotate old §0 entries verbatim into `Docs/_archive_unused/YYYY-MM/sync_logs/` when §0 grows past ~100 KB.
   - **Player vs. Engineering Changelog Split:** Keep `FIX-XX`, launcher/updater/installer internals, and fix-of-fix iterations in `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, and `Fallout.md`. Keep `CHANGELOG_2026.txt` and launcher UI strictly player-facing (final current state only, zero `FIX-XX` IDs, zero duplicates).
