# FALLOUT 2: ULTIMATE WASTELAND EDITION (2026) — PROJECT CONSTITUTION

> **Scope:** Project-only rules for `E:\FALLOUT Ult pjt\`. Global agent rules, anti-slop, Windows ops, and `rtk`/`ast-grep`/`repomix` live in `~/.gemini/config/GEMINI.md` — never duplicate them here.

## 1. Mandatory Skills & Lazy-Load Context Guard
- **Skills:** Load [`fallout2-modder`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout2-modder/SKILL.md) on every Fallout 2 task, plus [`fallout2-balance-lore-director`](file:///C:/Users/Геннадий/.gemini/config/skills/fallout2-balance-lore-director/SKILL.md) for any quest, perk, skill, SPECIAL, economy, or lore work. Load only the needed file inside `references/`.
- **STRICT ANTI-BLOAT RULE (NEVER Bulk-Read Large Logs):**
  - [Fallout.md](file:///E:/FALLOUT%20Ult%20pjt/Fallout.md) (~338 KB): Read **ONLY Section 0 (`Live Sync Log`, lines 1–60)** for inter-chat status.
  - [PATCHES_REGISTRY.md](file:///E:/FALLOUT%20Ult%20pjt/PATCHES_REGISTRY.md) (~283 KB) & [MASTER_CHANGELOG.md](file:///E:/FALLOUT%20Ult%20pjt/MASTER_CHANGELOG.md) (~263 KB): **NEVER read in full** — query existing `FIX-XX` via `git grep` or `Select-String` only.
  - [PRODUCT.md](file:///E:/FALLOUT%20Ult%20pjt/PRODUCT.md), [FALLOUT_LORE_CANON.md](file:///E:/FALLOUT%20Ult%20pjt/FALLOUT_LORE_CANON.md), [PROJECT_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/PROJECT_MAP.md), [Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](file:///E:/FALLOUT%20Ult%20pjt/Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md): Load only when directly relevant to the task.

## 2. Core Design Law: LLB + Non-Tedious Realism
Every change must pass the **LLB filter** (`PRODUCT.md §2` + `FALLOUT_LORE_CANON.md`):
1. **Lore (1998 Black Isle, 2241 N. California):** Match Tim Cain / Leonard Boyarsky / Chris Avellone style (`1C + Fargus` hybrid RU voice). Zero Bethesda retcons, zero fan-fiction, zero modern memes.
2. **Logic:** Fix engine/scene absurdities from real mechanics. Never invent artificial railroading.
3. **Balance (Non-Tedious Realism):** Deeper tactical/roleplay choices without free "win buttons" or save-scum grind.
4. **Quest & Scene Standard (1–3 Logical Paths):**
   - Step 1: Fix technical breaks/dead-ends first (broken flags, NPC clones, dialogue lockouts).
   - Step 2: Add **1–3 natural exits** via existing `SPECIAL` & skills (`First Aid`, `Doctor`, `Repair`, `Science`, `Outdoorsman`, `Traps`, `Speech`, low/high stats) only where vanilla pretends the player's tool does not apply.
   - Step 3 (**State-Chain & Mutual-Exclusion Gate**): When editing any quest or dialogue node, trace the **entire state chain and cross-script dependencies** (`GVAR`, `LVAR` bitflags, `else if` mutual exclusions, quest items in inventory, Pip-Boy states, `talk_p_proc`/`Node002`/`Node004` re-entry) against vanilla RPU so a new branch never leaves an obsolete/contradictory reply active.

## 3. Hard Technical & Profile Invariants
- **Dual-Profile Isolation:**
  - `E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\` — `Ultimate / Expanded` (RPU + EcCo `rpu_y_ecco.dat` + author modules).
  - `E:\Games\Fallout2_Ultimate\Fallout2_HD\` — `Canon / Clean` (RPU + `dustlight.exe` CE, strictly NO EcCo).
  - Canonical workspace: `E:\FALLOUT Ult pjt\`. The former D: workspace was retired; do not edit the archive.
- **VFS & Launcher Lock:** `mods\mods_order.txt` reads top-to-bottom (bottom = highest priority). Keep `DATA/scripts/` and `data/text/` empty of loose files. Mirror all INI changes in `launcher_nextgen/main.py` (`LimitFPS=0`, `ProcessorIdle=1`, NVIDIA DRS `120 FPS`) and rebuild `Fallout2_NextGen_Launcher.exe` (`excludes=['System']`).
- **sFall 5.1.5.1-First Engine Gate:** Anchor every fix, feature design, and technical idea strictly to the verified capabilities, hooks, and opcodes of `sFall 5.1.5.1` (cross-checked against `tools/hookscripts.md`, `tools/headers/sfall/`, `sfall` docs, `compile.exe`, and `fallout2-ce` source before designing or coding), unless a task explicitly targets `Fallout2_HD` (`Dustlight CE`) or a separate C++ CE build. Never design around imaginary hooks/opcodes; if `sFall` has a hard limit, propose the concrete `sFall` workaround or mark the idea impossible.
- **sFall 5.1.5.1 & Encoding:** Compile `.ssl` via `tools\compile.exe -p -q -s -Iheaders -O2`. `set_sfall_global` names `<= 8` ASCII chars; do not expand `VAULT13.GAM` (`GVAR 0..790`); null-check all hook objects; zero raw x86 writes (`0x400000+`). `.msg`: RU = `CP1251`, EN = `Latin-1/ANSI` (NO UTF-8), full RU/EN + `dialog_female/` parity, preserve `{LipTag}` (`{ID}{LipTag}{Text}`), add new IDs in `{5000}+`/`{40000}+`.
- **Public Release Repo Invariant:** `laptev106-code/fallout2-ultimate-wasteland-2026` MUST stay **Public** for anonymous launcher auto-updates (`manifest.json` / GitHub Releases). Audit `.gitignore` and staged files for secrets before any push; never push without explicit user command.

## 4. Multi-Agent Patch, `[ТЕСТИРУЕТСЯ]` & QA Protocol
1. Read NEXT_PATCH.md and Fallout.md §0 before edits. Follow NEXT_PATCH.md §§1-3 for ownership, Git sync, review and release. Update only your task and reviewed Docs/PATCH_INPUTS.json entries. Follow NEXT_PATCH.md §2.1 for verified remote coordination and inherited TESTING blockers. Never overwrite another chat's edits. Run py -B tools/check_patch_board.py after coordination changes. For staging add --stage, before release require --release success plus independent release tests. Building does not authorize signing or publishing. Do not start a game, launcher or verify_engine_launch.py without explicit permission. Do not push unrelated changes. Archive delivered channels before rotating a RELEASED board.
2. **Tag Major Author Gameplay Mods `[ТЕСТИРУЕТСЯ]`:** Required in module `README.md`, `.ini` header comment (`; [ТЕСТИРУЕТСЯ] ...`), `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, `Fallout.md`, and `Fallout2_NextGen_Launcher` (`mods_data.js`, `main.py`, `i18n.js`, `index.html` + 16:9 Black Isle poster in `launcher_nextgen/ui/assets/posters/`).
3. **Closed-Loop QA & Atomic Sync:**
   - Run `py "E:\FALLOUT Ult pjt\tools\engine_full_audit.py"` (check actual profile totals) + `deep_balance_audit.py` (for balance/loot/NPC edits) + (only with explicit launch approval) `verify_engine_launch.py` + check `sfall-log.txt`/`debug.log`.
   - Log every fix atomically to `PATCHES_REGISTRY.md` (`FIX-XX`), `MASTER_CHANGELOG.md`, and `Fallout.md` (§0 Live Sync Log). Never leave unlogged fixes.
   - **Player vs. Engineering Changelog Split:** Keep internal `FIX-XX`, launcher/updater/installer work, and fix-of-fix iterations strictly in `PATCHES_REGISTRY.md`, `MASTER_CHANGELOG.md`, and `Fallout.md`. Keep `CHANGELOG_2026.txt` and launcher UI (`mods_data.js`, `index.html`, `i18n.js`) strictly player-facing: only real in-game fixes/additions in their final current state, zero `FIX-XX` IDs, zero duplicates.
