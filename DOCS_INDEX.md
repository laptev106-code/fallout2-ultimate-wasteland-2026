# DOCS_INDEX.md — Master Navigation Hub (Fallout 2 UWE 2026)

> **Purpose:** Single concise English entry point so every agent (Antigravity, Astra/Codex, Dot) finds the right file fast, avoids stale snapshots, never loses an idea, and preserves context across chats and branches.
> **Last audited:** 2026-12-31 | **Workspace:** `E:\FALLOUT Ult pjt\` | **Live game:** `E:\Games\Fallout2_Ultimate\`

---

## 1. Boot Sequence (Read First — Low Token Cost)

| Order | File | Purpose | Read Rule |
| ---: | --- | --- | --- |
| 1 | [GEMINI.md](GEMINI.md) | Project constitution, LLB rules, sFall 5.1.5.1 invariants, QA protocol | Read in full (~7 KB) |
| 2 | [AGENTS.md](AGENTS.md) | Cross-agent sync & handoff rules (`Antigravity` <-> `Astra/Codex/Dot`) | Read in full (~4 KB) |
| 3 | [NEXT_PATCH.md](NEXT_PATCH.md) | Active patch board, ownership, `RELEASE_HOLD`, owner priority queue | Read in full (check `check_patch_board.py`) |
| 4 | [Fallout.md](Fallout.md) | Live Sync Log (§0, `2026-12-27..29`) + backlog pointers | **Read §0 top ~80 lines only** |
| 5 | [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) | Consolidated zero-loss idea bank & capture ledger | Check before proposing features; **append every new idea immediately** |
| 6 | [DOCS_INDEX.md](DOCS_INDEX.md) | This file — route to every active spec, audit, archive, and tool | Consult before searching blindly |
| 7 | [Docs/WORK_HANDOFF_20261230_RU.md](Docs/WORK_HANDOFF_20261230_RU.md) | Latest GitHub handoff (2026-12-30): releases, `RC2` checksums, P0 playtest blockers, next steps | Read when resuming from another PC or new chat |

---

## 2. Large Append-Only Ledgers (NEVER Read in Full — Query Only)

| File | Role | How to Query |
| --- | --- | --- |
| [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) | Full `FIX-XX` engineering registry (~378 KB) | `git grep "FIX-207" PATCHES_REGISTRY.md` |
| [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md) | Detailed engineering changelog (~328 KB, **release-pinned**) | `git grep "FIX-207" MASTER_CHANGELOG.md` |
| [CHANGELOG_2026.txt](CHANGELOG_2026.txt) | Player-facing changelog (no `FIX-XX`, **release-pinned**) | Read targeted sections when preparing release |

---

## 3. Release-Pinned Files (DO NOT MOVE, RENAME, OR REWRITE MID-RC)

All 11 files below are SHA-locked in [release_baseline.json](release_baseline.json) (v1.1.0 baseline) and [installer/release_allowlist.json](installer/release_allowlist.json). Moving or rewriting them mid-release triggers `allowlist drift` in `check_patch_board.py --stage` and `tools/release_staging.py`.

| Path | Mapped Source | Status / Staleness Note |
| --- | --- | --- |
| [PRODUCT.md](PRODUCT.md) | root | Product vision, LLB law, autonomous slices. **Stale header:** still shows `FIX-94` / `46/46` / old `Cover cut` note. Refresh on next baseline rotation. |
| [PROJECT_MAP.md](PROJECT_MAP.md) | root | Technical layer/module map. **Stale header:** still shows `FIX-94`, dead `d:/AG games mods/...` links, `LAUNCHER_ARCHITECTURE_MAP.md` root link. Refresh on next baseline rotation. |
| [README.md](README.md) | root | Player-facing RU overview. **Stale:** still shows `Beta 1.0 (FIX-124)`, `49` cards, `33/33` checksums. Refresh on next full release. |
| [CREDITS.md](CREDITS.md) | root | Third-party mod credits |
| [FALLOUT_LORE_CANON.md](FALLOUT_LORE_CANON.md) | root | 2241 Black Isle lore canon reference (1998 standard) |
| [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md) | root | Full engineering changelog (active) |
| [CHANGELOG_2026.txt](CHANGELOG_2026.txt) | root | Player-facing RU changelog (active, updated in `FIX-207 r3` / `DOCS-SYNC`) |
| [Docs/ENGINE_AUDIT_PROTOCOL.md](Docs/ENGINE_AUDIT_PROTOCOL.md) | mapped from `ENGINE_AUDIT_PROTOCOL.md` by `release_staging.py:110` | Active audit standard |
| [Docs/Fallout2_Manual.pdf](Docs/Fallout2_Manual.pdf) | `Docs/` | Official manual (shipped guide) |
| [Docs/Fallout_Bible.pdf](Docs/Fallout_Bible.pdf) | `Docs/` | Fallout Bible PDF (shipped guide) |
| [Docs/RP_Walkthrough_(RU).pdf](Docs/RP_Walkthrough_%28RU%29.pdf) | `Docs/` | Restoration Project RU walkthrough (shipped guide) |
| [Docs/Nearly_Ultimate_Fallout2_Guide.html](Docs/Nearly_Ultimate_Fallout2_Guide.html) | `Docs/` | Classic guide (in `release_staging.py GUIDES`) |
| [Docs/Restoration_Project_Walkthrough.html](Docs/Restoration_Project_Walkthrough.html) | `Docs/` | RPU walkthrough (in `release_staging.py GUIDES`) |

---

## 4. Active Feature, Audit & Release-Planning Docs (`Docs/`)

| File | Status | Scope / Notes |
| --- | --- | --- |
| [Docs/PATCH_ARCHIVE.md](Docs/PATCH_ARCHIVE.md) | Active | Closed patch summaries (currently `v1.1.2`; archive `v1.1.3` when rotating board) |
| [Docs/PATCH_INPUTS.json](Docs/PATCH_INPUTS.json) | Active (1.1.3 board) | Pinned inputs for `check_patch_board.py` (current `1.1.3` window) |
| [Docs/PATCH_INPUTS_1_1_5.json](Docs/PATCH_INPUTS_1_1_5.json) | Stale (`v1.1.5` pre-Wave2) | Unified `1.1.5` manifest from `UWE-1.1.5-UNIFIED` (refresh when rotating board to `1.1.5`; old `1.1.4*` and `1.1.5_AI` archived in `Docs/_archive_unused/2026-12/release_manifests/`) |
| [Docs/UWE_VS_RPU_GUIDE_RU.md](Docs/UWE_VS_RPU_GUIDE_RU.md) | Active player guide | Single source for auto-generated PDF [Fallout2_UWE_vs_RPU_Guide_RU.pdf](Docs/Fallout2_UWE_vs_RPU_Guide_RU.pdf) via `tools/build_uwe_vs_rpu_pdf.py` |
| [Docs/UWE_115_REPAIRS_AND_THROWING_RU.md](Docs/UWE_115_REPAIRS_AND_THROWING_RU.md) | Implemented (`E:`) | `1.1.5` repairs & spear curve spec (§А + §Б implemented on `E:`, `Candidates/v1.1.5/` pending) |
| [Docs/UWE_115_BUGFIX_PACKAGE_MAP_RU.md](Docs/UWE_115_BUGFIX_PACKAGE_MAP_RU.md) | Implemented (`E:`) | `UWE-1.1.5-BUGFIX-PACK` (`zimtldor.int`, `ncprosti.int`, audit of items 3–7, `IDEA-014`) |
| [Docs/UWE_115_GAMEPLAY_AND_LOCAL_STATS_51_IMPLEMENTATION_RU.md](Docs/UWE_115_GAMEPLAY_AND_LOCAL_STATS_51_IMPLEMENTATION_RU.md) | Implemented (`E:`) | `UWE-1.1.5-WAVE2` + `LOCAL-STATS 5.1` blueprint (implemented on `E:`) |
| [Docs/ANTIGRAVITY_115_WAVE3_FINAL_FOUR_RU.md](Docs/ANTIGRAVITY_115_WAVE3_FINAL_FOUR_RU.md) | Implemented (`E:`) | `UWE-1.1.5-WAVE3` final 4 items (implemented on `E:`) |
| [Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md](Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md) | Active queue | Live playtest intake queue (`FIX-210..215` synced 2026-12-31; `WAKIZASHI` disproved) |
| [Docs/AUDIT_3DAYS_20261228_31_RU.md](Docs/AUDIT_3DAYS_20261228_31_RU.md) | Completed static audit | Independent 6-agent Astra audit (`5 P0 + 29 P1 + 4 P2`, SHA `776a3d87b681`) |
| [Docs/AUDIT_3DAYS_FIX_MAP_RU.md](Docs/AUDIT_3DAYS_FIX_MAP_RU.md) | Planned (ready to run) | Senior single-pass 8-batch fix map covering every finding post-`FIX-216` (`df51d9bdbf8b`) |
| [Docs/MASTER_ROADMAP_IMPLEMENTATION_MAP_RU.md](Docs/MASTER_ROADMAP_IMPLEMENTATION_MAP_RU.md) | Active master map | Consolidated 5-stage implementation map (cleanup, archive + PDF guide, Wasteland Law + karma, skills/economy/MR/5 timers, deferred) |
| [Docs/REPORT_1_1_4_RC2_RU.md](Docs/REPORT_1_1_4_RC2_RU.md) | Active (`1.1.4 RC2`) | Full `RC2` report (25/25 Dot IDs, 4 channels, `SHA-256`) |
| [Docs/WORK_HANDOFF_20261230_RU.md](Docs/WORK_HANDOFF_20261230_RU.md) | Active handoff | Work-PC/chat handoff: GitHub vs local inventory, 2026-12-30 P0 playtest bugs, next queue |
| [Docs/STATUS_HUD_BLEEDING_AND_MR_FEATURES_RU.md](Docs/STATUS_HUD_BLEEDING_AND_MR_FEATURES_RU.md) | Active (`FIX-207 r3`) | Bleeding, HUD (`КРОВЬ`/`ЯД`/`БОМБА`), reload `2/3/4`, weapon glow, MR perks/traits |
| [Docs/UWE_114_REPAIRS_RU.md](Docs/UWE_114_REPAIRS_RU.md) | Open (`1.1.4` blockers) | `R01` Merk Barter stat bug, `R02` Dr. Troy bitflag, `R03/R04` bag/charge pricing checks |
| [Docs/UWE_115_SYSTEMS_RU.md](Docs/UWE_115_SYSTEMS_RU.md) | Planning (`1.1.5+`) | 14 shared mechanics & skill interactions (includes `S12` Town Law) |
| [Docs/UWE_115_QUESTS_RU.md](Docs/UWE_115_QUESTS_RU.md) | Planning (`1.1.5+`) | 16 quest/dialogue scenes + 10 rules (includes `Q09`) |
| [Карта «Закон Пустоши»](Docs/WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md) | Priority #1, design review | S12/Q09, Реддинг, L0–L6, 24 проверки. Код не менялся. |
| [Docs/MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md](Docs/MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md) | Priority #1 source | Master audit: theft, stealth, Town Law, jail, non-lethal combat (Owner Queue #1) |
| [Docs/MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md](Docs/MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md) | Priority #2 source | Master audit: 12 non-combat skills, perks, quest hooks, caps scarcity / Barter |
| [Docs/MODS_CATALOG_VERIFICATION_REPORT_RU.md](Docs/MODS_CATALOG_VERIFICATION_REPORT_RU.md) | Active ref | Full 56-card verification audit (`FIX-206` cleaned catalog from this) |
| [Docs/UWE_TECHNICAL_AUDIT_20261229.md](Docs/UWE_TECHNICAL_AUDIT_20261229.md) | Active ref | 10-wave technical audit (`FIX-203`/`FIX-204` resolved P1-LANG/P1-SW; `kcsulik.int` tracked) |
| [Docs/UWE_MR_FINAL_IMPLEMENTATION_MAP_20261229.md](Docs/UWE_MR_FINAL_IMPLEMENTATION_MAP_20261229.md) | Implemented (`FIX-207`) | Blueprint that produced `FIX-207` bleeding/HUD/MR features |
| [Docs/MR_UWE_ASTRA_DECISIONS_20261229.md](Docs/MR_UWE_ASTRA_DECISIONS_20261229.md) | Reference | Astra decisions on bleeding, reload, character progression |
| [Docs/MR_UWE_NONBLEEDING_REVIEW_20261229.md](Docs/MR_UWE_NONBLEEDING_REVIEW_20261229.md) | Reference | Astra review of non-bleeding MR mechanics |
| [Docs/MR_ADAPTATION_AND_BLEEDING_FOR_ASTRA_20261229.md](Docs/MR_ADAPTATION_AND_BLEEDING_FOR_ASTRA_20261229.md) | Reference | Antigravity byte-level MR audit pack for Astra |
| [Docs/MR_TECH_STUDY_PART1_CORE_RU.md](Docs/MR_TECH_STUDY_PART1_CORE_RU.md) | Active ref (Part 1 done) | Full MR v1.0.1 bytecode index (`1,229` `.int`, `646` numeric opcodes, `0` raw mem writes, `10` hooks, `18` `gl*.int`, `23` `OBJ_DUDE` procs, `VAULT13.GAM` + INI diffs). Tables/indexer: [Agent_Bridge/MR_Deep_Tech_Study/](Agent_Bridge/MR_Deep_Tech_Study/). Part 2 targets logged in `IDEA-013`. |
| [Docs/MUTANTS_RISING_FINDINGS_AND_PLAN.md](Docs/MUTANTS_RISING_FINDINGS_AND_PLAN.md) | Active ref | Owner decisions & candidate ideas extracted from `Mutants Rising v1.0.1` |
| [Docs/BALANCE_SWITCH_DESIGN_RU.md](Docs/BALANCE_SWITCH_DESIGN_RU.md) | Implemented (`FIX-201`) | Option `A+` combat balance switch architecture (`UWE` <-> `Classic EcCo`) |
| [Docs/BALANCE_SWITCH_IMPL_MAP_RU.md](Docs/BALANCE_SWITCH_IMPL_MAP_RU.md) | Implemented (`FIX-201`) | 7-phase implementation map for `A+` balance switch |
| [Docs/IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md](Docs/IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md) | Active (Priority #1) | Existing `dynamic_theft v1.3` contract (input for owner's theft/jail roadmap) |
| [Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md) | Active (Priority #2) | Perks, skills, SPECIAL revival map (`300%` tiers, `Traps`, `BleedoutV3` + `Doctor`) |
| [Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md](Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md) | Active ref | sFall-verified tactical AI/survival roadmap |
| [Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md](Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md) | Active ref | Foxx ReBuild porting hierarchy & expansion rules |
| [Docs/CANDIDATE_MODS_REGISTER.md](Docs/CANDIDATE_MODS_REGISTER.md) | Active ref | External candidate mod register (P1/P2/P3) |
| [Docs/AUDIT_FALLOUT_MODDING_ARCHITECTURE.md](Docs/AUDIT_FALLOUT_MODDING_ARCHITECTURE.md) | Reference | Modding architecture & skill tree audit |
| [Docs/LAUNCHER_ARCHITECTURE_MAP.md](Docs/LAUNCHER_ARCHITECTURE_MAP.md) | Active ref | Launcher Pip-Boy 2000 Plus UI & backend rules |
| [Docs/LAUNCHER_SETTINGS_MATRIX.md](Docs/LAUNCHER_SETTINGS_MATRIX.md) | Active ref | Launcher settings -> INI/CFG mapping |
| [Docs/LAUNCHER_UPDATE_PROTOCOL.md](Docs/LAUNCHER_UPDATE_PROTOCOL.md) | Active ref | Auto-update manifest/delta protocol |
| [Docs/LAUNCHER_SIGNED_UPDATES.md](Docs/LAUNCHER_SIGNED_UPDATES.md) | Active ref | Ed25519 signing specification |
| [Docs/LAUNCHER_RELEASE_GUIDE.md](Docs/LAUNCHER_RELEASE_GUIDE.md) | Active ref | Launcher release checklist |
| [Docs/UPDATE_DELIVERY_20261228.md](Docs/UPDATE_DELIVERY_20261228.md) | Referenced by `NEXT_PATCH.md` | Dot updater QA handoff for `v1.1.3` |
| [Docs/PLAYTEST_20261228_HANDOFF.md](Docs/PLAYTEST_20261228_HANDOFF.md) | Referenced by `NEXT_PATCH.md` + scripts | Pre-JOINT `1.1.3` handoff (keep path; referenced by `audit.py`/`deploy.py`) |
| [Docs/BOOSTY_PUBLISH_GUIDE.md](Docs/BOOSTY_PUBLISH_GUIDE.md) | Active ops | How to publish posts via `tools/boosty_publish.py` (`bsk`) |
| [Docs/TALKING_HEAD_PIPELINE.md](Docs/TALKING_HEAD_PIPELINE.md) | Active ref | 32-bit Talking Heads & Lip-Sync production pipeline (for VaultVox) |

---

## 5. Key `Agent_Bridge/` Handoffs (Active Only)

- [ANTIGRAVITY_1_1_4_RC_FOUR_CHANNELS_RU.md](Agent_Bridge/ANTIGRAVITY_1_1_4_RC_FOUR_CHANNELS_RU.md) — Active `1.1.4` RC four-channel build spec (do not interfere with `_tmp_114_rc/`)
- [ANTIGRAVITY_FIX207_R3_PATCH_1_1_4_RU.md](Agent_Bridge/ANTIGRAVITY_FIX207_R3_PATCH_1_1_4_RU.md) — `FIX-207 r3` delivery spec & verification report
- [DOT_MR_THEFT_STEALTH_LAW_PROMPT_RU.md](Agent_Bridge/DOT_MR_THEFT_STEALTH_LAW_PROMPT_RU.md) — Source prompt for `MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md`
- [combined/PLAYTEST_RU.md](Agent_Bridge/Balance_Master_2026/GPT/Astra_Playtest_20261228/combined/PLAYTEST_RU.md) — `FIX-198-JOINT` live playtest checklist
- [Astra_Playtest_20261228/RESULTS_RU.md](Agent_Bridge/Balance_Master_2026/GPT/Astra_Playtest_20261228/RESULTS_RU.md) — `KD/KO` & `AI-A` analysis
- [movement/RESULTS_RU.md](Agent_Bridge/Balance_Master_2026/GPT/Astra_Playtest_20261228/movement/RESULTS_RU.md) — Stance & Maneuver (`PlaytestMove`) math
- [V32_Final/RESULTS_RU.md](Agent_Bridge/Balance_Master_2026/GPT/V32_Final/RESULTS_RU.md) — Ballistics `V3.2 Final` spec & math

*(Older `turn_01..15`, `Turn07/`, `Turn08/`, and `Balance_Master_2026/00..07` remain untouched in `Agent_Bridge/` for traceability.)*

---

## 6. Standalone Mod Docs & Key Engine/Tool Scripts

| Domain | Files |
| --- | --- |
| Standalone mods | [status_hud_bleeding](standalone_mods/status_hud_bleeding/README_RU.md), [dynamic_theft](standalone_mods/dynamic_theft/README.md), [Tactical_Combat_AI_Last_Stand](standalone_mods/Tactical_Combat_AI_Last_Stand/README.md), [npc_variety](standalone_mods/npc_variety/README.md), [party_equip](standalone_mods/party_equip/README.md), [smooth_arrow](standalone_mods/smooth_arrow/README.md), [tactical_encounters](standalone_mods/tactical_encounters/README.md), [wasteland_voices](standalone_mods/wasteland_voices/PRODUCT.md), [foxx_rebuild_tribute](standalone_mods/foxx_rebuild_tribute/README.md) |
| sFall reference | [tools/hooks.md](tools/hooks.md), [tools/hookscripts.md](tools/hookscripts.md), `tools/headers/` |
| Audits & tests | [tools/check_patch_board.py](tools/check_patch_board.py), [tools/engine_full_audit.py](tools/engine_full_audit.py), [tools/deep_balance_audit.py](tools/deep_balance_audit.py), [tools/test_balance_switch.py](tools/test_balance_switch.py) |
| Build & release | [tools/release_staging.py](tools/release_staging.py), [tools/publish_update.py](tools/publish_update.py), [tools/build_114_candidates.py](tools/build_114_candidates.py) |
| Local telemetry (NOT for release) | [tools/uwe_analytics/report.py](tools/uwe_analytics/report.py) (`patch098.dat` / `patch099.dat` / `UWE_Analytics/`) |
| Publishing | [tools/boosty_publish.py](tools/boosty_publish.py) |

---

## 7. Consolidated Archive (Zero Deletions)

- [Docs/_archive_unused/ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md) — 39 archived `Docs/` files (`audits_early/`, `designs_superseded/`, `prompts_completed/`, `release_legacy/`) + verbatim rotated `Fallout.md §0` (`2026-12-13..2026-12-26`, `sync_logs/`) + 3 root `.bak` snapshots in `_old_files/root_backups_20261229/`.

---

## 8. Flagged Legacy / Heavy Workspace Items (Untouched — Owner Decision Required)

| Path | Size | Status | Recommended Action |
| --- | ---: | --- | --- |
| `Fallout2_NextGen_Launcher.exe` (root) | 126.3 MB | Stale pre-`FIX-205` EXE (`dist/` has `23.7 MB` WebP EXE) | Leave untouched while `1.1.4 RC` spec says not to move; archive to `_old_files/launchers/` after RC |
| `_tmp_114_rc/` | 10.9 MB | Active `1.1.4` RC build dir (2026-12-29 18:05) | Leave untouched until RC completes; consider adding `_tmp_114_rc/` to `.gitignore` afterwards |
| `build_launcher/`, `build_nextgen/`, `build_pipboy/` | 247.4 MB | Old Nov 2026 PyInstaller build outputs (gitignored) | Safe to move to `_old_files/` or delete later |
| `QA_ui_20261214/`, `launcher_tv_art_drafts/` | 100.3 MB | Dec 14 UI screenshots/drafts (gitignored) | Move to `_old_files/` when ready |
| `core/`, `bin/`, `installer_gui.py`, `Run_Installer.bat`, `ВЫПУСТИТЬ_ОБНОВЛЕНИЕ.bat` | ~42 MB | Nov/early-Dec legacy launcher/installer scripts | Keep until owner confirms no desktop shortcuts rely on them |
| `Sign_And_Publish_v1_1_3.cmd`, `Sign_UWE_v1_1_3_Only.cmd` | 4 KB | Manual `v1.1.3` signing scripts | Move to `_old_files/` after `v1.1.4` signing script replaces them |
| `Agent_Bridge/` (`Turn07/Integration/Docs178`, `Docs179`, `V32_Night_Dot/final_metadata_backup`) | 964 MB total | Full historical backups of `Fallout.md`/`PATCHES_REGISTRY.md`/`MASTER_CHANGELOG.md` + ISCC logs | Do not edit; note large size when grepping (exclude `final_metadata_backup`/`Docs178`/`Docs179`) |
| `tools/chatgpt_*.txt`, `tools/chatgpt_share.md`, `tools/last_*.txt` | small | Raw extracted ChatGPT logs (`parse_share.py` / `dump_last3.py` reference 2 of them) | Leave in place or move unreferenced dumps to `_old_files/` later |
| `cache/` (1.91 GB), `downloads/` (601 MB), `Backups/` (1.82 GB) | 4.33 GB | Gitignored heavy data | Never scan in bulk; prune manually when `E:` needs space |

---

## 9. Anti-Drift & Idea-Retention Rules

1. **Before editing:** Check `git status --short --branch`, file `mtime`, `NEXT_PATCH.md`, `Fallout.md §0` (top 80 lines), and `DOCS_INDEX.md`. Never edit files owned by an active parallel task (e.g., `_tmp_114_rc/`).
2. **Idea capture (zero loss):** Whenever the owner or any agent mentions a new idea, deferred fix, or rejected hypothesis, append one row to [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) immediately (never leave ideas only inside chat scrollback).
3. **Archiving instead of deleting:** Move superseded `.md`/`.log` files into `Docs/_archive_unused/YYYY-MM/<category>/` (`git mv` for tracked files) and add one row to [ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md). Keep `Fallout.md §0` under ~100 KB by rotating older entries verbatim into `sync_logs/`.
4. **Cross-agent verification:** Update `Fallout.md §0`, `NEXT_PATCH.md` (own row only), `PATCHES_REGISTRY.md`, and `MASTER_CHANGELOG.md` atomically. Verify links and run `py -B tools/check_patch_board.py`.
