# DOCS_INDEX.md - Master Navigation Hub (Fallout 2 UWE 2026)

- [Закон Пустоши, полиция и тюрьмы](Docs/UWE_LAW_AND_PRISON_DESIGN_RU.md) — проектирование.
- [Боевой ИИ и исследование MR](Docs/UWE_115_AI_ADAPTATION_AND_MR_STUDY_RU.md) — технический разбор.

> **Purpose:** Single concise routing entry point so every agent (`Antigravity`, `Codex / Astra`, `Dot`) finds the right file fast, avoids stale snapshots, tracks decisions and cross-system dependencies, and preserves context across chats and PCs.
> **Last audited:** 2026-12-31 | **Repo:** portable root (`Home PC: E:\FALLOUT Ult pjt\`, `Work PC: C:\AG Projekt\Fallout2_Ultimate_Installer\`)

---

## 1. Unified Boot Sequence (Matches `GEMINI.md` and `AGENTS.md`)

Read in this order to answer the 4 mandatory startup questions (active build, active locks/owners, active decisions, neighboring systems & remaining checks):

| Order | File | Purpose | Read Rule |
| ---: | --- | --- | --- |
| 0 | [GEMINI.md](GEMINI.md) + [AGENTS.md](AGENTS.md) | Project constitution, LLB/sFall invariants, multi-agent locks, 5-line handoff passport, 2-PC map | Read once at session start |
| 1 | [NEXT_PATCH.md](NEXT_PATCH.md) | Top operational status (`1.1.5 WorkSync` vs accounting board `1.1.3`), task table, write locks | Read top banner + table |
| 2 | [Fallout.md](Fallout.md) | Live Sync Log (`§0`: chronological 5-line handoff passports) | **Top ~80 lines** + latest handoff by task ID & touched systems (even if older than 15 entries) |
| 3 | [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md) | Active `ACCEPTED`, `SUPERSEDED`, `DEFERRED`, `REJECTED`, `OPEN_QUESTION`, `PROPOSAL` ledger | Read in full (~8 KB) |
| 4 | [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md) | Actual layer provider per mode, shared files, cross-system impact matrix, minimal checks | Read relevant rows (~9 KB) |
| 5 | [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) | Owner's balance & playtest policy (mandatory for design, balance, implementation, audit, testing; `DEC-023`) | Read in full (~8 KB) |
| 6 | [DOCS_INDEX.md](DOCS_INDEX.md) + [IDEAS_BACKLOG.md](IDEAS_BACKLOG.md) | Route to active specs/audits; check idea bank before proposing new features | Targeted lookup |

---

## 2. Large Append-Only Ledgers (NEVER Read in Full - Query Only)

| File | Role | How to Query |
| --- | --- | --- |
| [PATCHES_REGISTRY.md](PATCHES_REGISTRY.md) | Full `FIX-XX` engineering registry (~425 KB) | `git grep "FIX-219" PATCHES_REGISTRY.md` |
| [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md) | Detailed engineering changelog (~355 KB) | `git grep "FIX-219" MASTER_CHANGELOG.md` |
| [CHANGELOG_2026.txt](CHANGELOG_2026.txt) | Player-facing RU changelog (no `FIX-XX`, shipped) | Read targeted sections when preparing release |

---

## 3. Release-Protected Files (Manifest-Driven Rule)

Do **not** rely on static file counts. Determine protected release paths from the concrete manifest ([installer/release_allowlist.json](installer/release_allowlist.json) + [release_baseline.json](release_baseline.json)), profile, and destination path. Keep existing release protection intact until active channels are reconciled; never edit shipped docs/INI/presets during organizational passes.

| Path | Manifest Status (`2026-12-31`) | Staleness / Scope Note |
| --- | --- | --- |
| [README.md](README.md) | In `release_allowlist.json` & `release_baseline.json` (root) | Shipped player overview (**Stale:** still shows `Beta 1.0 / FIX-124 / ProcessorIdle=0 / 49 cards`). Refresh only during planned release rotation. |
| [CREDITS.md](CREDITS.md) | In `release_allowlist.json` & `release_baseline.json` (root) | Shipped third-party mod credits |
| [CHANGELOG_2026.txt](CHANGELOG_2026.txt) | In `release_allowlist.json` & `release_baseline.json` (root + profiles) | Shipped player-facing RU changelog (active) |
| [Docs/Fallout2_Manual.pdf](Docs/Fallout2_Manual.pdf) | In `release_allowlist.json` (`Docs/`) | Shipped official manual |
| [Docs/Fallout_Bible.pdf](Docs/Fallout_Bible.pdf) | In `release_allowlist.json` (`Docs/`) | Shipped Fallout Bible PDF |
| [Docs/RP_Walkthrough_(RU).pdf](Docs/RP_Walkthrough_%28RU%29.pdf) | In `release_allowlist.json` (`Docs/`) | Shipped RPU RU walkthrough |
| [Docs/Nearly_Ultimate_Fallout2_Guide.html](Docs/Nearly_Ultimate_Fallout2_Guide.html) | In `release_allowlist.json` (`Docs/`) | Shipped classic HTML guide |
| [Docs/Restoration_Project_Walkthrough.html](Docs/Restoration_Project_Walkthrough.html) | In `release_allowlist.json` (`Docs/`) | Shipped RPU HTML walkthrough |
| [PRODUCT.md](PRODUCT.md), [PROJECT_MAP.md](PROJECT_MAP.md), [FALLOUT_LORE_CANON.md](FALLOUT_LORE_CANON.md), [MASTER_CHANGELOG.md](MASTER_CHANGELOG.md), [Docs/ENGINE_AUDIT_PROTOCOL.md](Docs/ENGINE_AUDIT_PROTOCOL.md) | Removed from `release_allowlist.json` in `FIX-208`; still present in `1.1.0` `release_baseline.json` (and `MASTER_CHANGELOG.md` pinned in `1.1.3` `PATCH_INPUTS.json`) | Internal engineering docs. Keep `MASTER_CHANGELOG.md` append-only; check active channel manifests before moving or renaming any of these 5 files. |

---

## 4. Active Feature, Audit & Release-Planning Docs (`Docs/`)

| File | Status | Scope / Notes |
| --- | --- | --- |
| [Docs/DECISIONS_AND_QUESTIONS.md](Docs/DECISIONS_AND_QUESTIONS.md) | **Active core** | Decisions, revisions, deferrals, rejections, open questions (`DEC-001..029`) |
| [Docs/SYSTEM_MAP_AND_STATE.md](Docs/SYSTEM_MAP_AND_STATE.md) | **Active core** | Live subsystem providers, mode isolation, shared files, cross-system impact matrix |
| [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) | **Active policy** | Owner's balance & playtest philosophy (`DEC-023`: 6 questions, cross-system balance, AI self-check vs whole-build playtest) |
| [Docs/MASTER_ROADMAP_IMPLEMENTATION_MAP_RU.md](Docs/MASTER_ROADMAP_IMPLEMENTATION_MAP_RU.md) | **Active roadmap** | Single stage/priority map (Stages 1-5; replaces competing queues) |
| [Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md](Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md) | **Active queue** | Live playtest intake queue (`FIX-210..215` done in `1.1.5`; `FIX-220`, `FIX-221` open; `FIX-214`/`Q-REP-KARMA` mapped to Stage 3) |
| [Docs/PATCH_ARCHIVE.md](Docs/PATCH_ARCHIVE.md) | Active | Closed patch summaries (currently `v1.1.2`; archive `v1.1.3` on planned board rotation `DEC-020`) |
| [Docs/PATCH_INPUTS.json](Docs/PATCH_INPUTS.json) | Active (`1.1.3` board) | Pinned inputs for `tools/check_patch_board.py` (69 paths, `1.1.3` accounting window) |
| [Docs/PATCH_INPUTS_1_1_5.json](Docs/PATCH_INPUTS_1_1_5.json) | Active (`1.1.5 RC2` manifest) | `v1.1.5 RC2` inventory (`29` replaced / `4` migrated vs `1.1.4`); differs from later `WorkSync` (`qa_phase4_input.dat 4a27fcda03df`, see `DEC-019`, `DEC-020`) |
| [Docs/UWE_VS_RPU_GUIDE_RU.md](Docs/UWE_VS_RPU_GUIDE_RU.md) | Active player guide | Single source for PDF [Fallout2_UWE_vs_RPU_Guide_RU.pdf](Docs/Fallout2_UWE_vs_RPU_Guide_RU.pdf) via `tools/build_uwe_vs_rpu_pdf.py` (`DEC-022` synced) |
| [Docs/GEMINI_TWO_DOCS_FULL_AUDIT_RU.md](Docs/GEMINI_TWO_DOCS_FULL_AUDIT_RU.md) | **Active donor catalog** | Complete zero-omission audit of both Google Gemini docs vs live `EcCo 1.0.0` / UWE files, owner rules (`DEC-026..029`), `UWE Balance Lab`, 4 symbiosis contours |
| [Docs/UWE_LAW_AND_PRISON_DESIGN_RU.md](Docs/UWE_LAW_AND_PRISON_DESIGN_RU.md) | Active design (`Priority #1`) | Wasteland Law & Prison design + Redding pilot math models (synced from Work PC) |
| [Docs/UWE_115_AI_ADAPTATION_AND_MR_STUDY_RU.md](Docs/UWE_115_AI_ADAPTATION_AND_MR_STUDY_RU.md) | Active study | UWE RC2 combat AI adaptation & Mutants Rising AI study (synced from Work PC) |
| [Docs/ANTIGRAVITY_115_FINAL_PICKUP_RELEASE_RU.md](Docs/ANTIGRAVITY_115_FINAL_PICKUP_RELEASE_RU.md) | Implemented (`FIX-219` / `RC2`) | Final `1.1.5 RC2` spec: `QuickPickup` (`20/5/Hotkey=0`), Day-1 throwing crits, launcher `mods_order_prev.txt`, 4 channels |
| [Docs/UWE_AI_ENEMIES_AND_COMPANIONS_MASTER_AUDIT_RU.md](Docs/UWE_AI_ENEMIES_AND_COMPANIONS_MASTER_AUDIT_RU.md) | Reference audit (`280 KB`) | 6-agent Astra audit of enemy & companion AI (`1.1.4 RC1` snapshot; do not apply old ballistics binary findings to `1.1.5` blindly) |
| [Docs/UWE_115_REPAIRS_AND_THROWING_RU.md](Docs/UWE_115_REPAIRS_AND_THROWING_RU.md) | Implemented (`1.1.5`) | `1.1.5` repairs & spear curve spec (§А + §Б implemented) |
| [Docs/UWE_115_BUGFIX_PACKAGE_MAP_RU.md](Docs/UWE_115_BUGFIX_PACKAGE_MAP_RU.md) | Implemented (`1.1.5`) | `UWE-1.1.5-BUGFIX-PACK` (`zimtldor.int`, `ncprosti.int`, audit of items 3-7, `IDEA-014`) |
| [Docs/UWE_115_GAMEPLAY_AND_LOCAL_STATS_51_IMPLEMENTATION_RU.md](Docs/UWE_115_GAMEPLAY_AND_LOCAL_STATS_51_IMPLEMENTATION_RU.md) | Implemented (`1.1.5`) | `UWE-1.1.5-WAVE2` + `LOCAL-STATS 5.1` blueprint |
| [Docs/ANTIGRAVITY_115_WAVE3_FINAL_FOUR_RU.md](Docs/ANTIGRAVITY_115_WAVE3_FINAL_FOUR_RU.md) | Implemented (`1.1.5`) | `UWE-1.1.5-WAVE3` final 4 items |
| [Docs/AUDIT_3DAYS_20261228_31_RU.md](Docs/AUDIT_3DAYS_20261228_31_RU.md) | Completed static audit | Independent 6-agent Astra audit (`5 P0 + 29 P1 + 4 P2`) |
| [Docs/AUDIT_3DAYS_FIX_MAP_RU.md](Docs/AUDIT_3DAYS_FIX_MAP_RU.md) | Implemented (`FIX-217`) | 8-batch fix map covering 3-day audit findings |
| [Docs/REPORT_1_1_4_RC2_RU.md](Docs/REPORT_1_1_4_RC2_RU.md) | Historical ref (`1.1.4 RC2`) | Full `RC2` report (25/25 Dot IDs, 4 channels, `SHA-256`) |
| [Docs/WORK_HANDOFF_20261230_RU.md](Docs/WORK_HANDOFF_20261230_RU.md) | Historical handoff (`2026-12-30`) | Earlier Work PC handoff (`FIX-208/209`, `SLOT00/01`, `p1..p8`); superseded for current status by `NEXT_PATCH.md` + `Fallout.md §0` |
| [Docs/STATUS_HUD_BLEEDING_AND_MR_FEATURES_RU.md](Docs/STATUS_HUD_BLEEDING_AND_MR_FEATURES_RU.md) | Active (`FIX-207 r3`) | Bleeding, HUD (`КРОВЬ`/`ЯД`/`БОМБА`), reload `2/3/4`, weapon glow, MR perks/traits |
| [Docs/UWE_114_REPAIRS_RU.md](Docs/UWE_114_REPAIRS_RU.md) | `TESTING` (`DEC-018`) | `R01` Merk, `R02` Dr. Troy, `R03/R04` bag/charge pricing: patched in `RC2`/`1.1.5`, live dialogue/barter checks pending |
| [Docs/UWE_115_SYSTEMS_RU.md](Docs/UWE_115_SYSTEMS_RU.md) | Planning (`1.1.5+`) | 14 shared mechanics & skill interactions (includes `S12` Town Law) |
| [Docs/UWE_115_QUESTS_RU.md](Docs/UWE_115_QUESTS_RU.md) | Planning (`1.1.5+`) | 16 quest/dialogue scenes + 10 rules (includes `Q09`) |
| [Docs/WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md](Docs/WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md) | Priority #1, design review | `S12`/`Q09`, Redding pilot, L0-L6, 24 checks (no code changed yet) |
| [Docs/MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md](Docs/MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md) | Priority #1 source | Master audit: theft, stealth, Town Law, jail, non-lethal combat |
| [Docs/MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md](Docs/MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md) | Priority #2 source | Master audit: 12 non-combat skills, perks, quest hooks, economy |
| [Docs/MODS_CATALOG_VERIFICATION_REPORT_RU.md](Docs/MODS_CATALOG_VERIFICATION_REPORT_RU.md) | Active ref | Full 56-card verification audit (`FIX-206` basis) |
| [Docs/UWE_TECHNICAL_AUDIT_20261229.md](Docs/UWE_TECHNICAL_AUDIT_20261229.md) | Active ref | 10-wave technical audit (`FIX-203`/`FIX-204`) |
| [Docs/UWE_MR_FINAL_IMPLEMENTATION_MAP_20261229.md](Docs/UWE_MR_FINAL_IMPLEMENTATION_MAP_20261229.md) | Implemented (`FIX-207`) | Blueprint that produced `FIX-207` bleeding/HUD/MR features |
| [Docs/MR_UWE_ASTRA_DECISIONS_20261229.md](Docs/MR_UWE_ASTRA_DECISIONS_20261229.md) | Reference | Astra decisions on bleeding, reload, character progression |
| [Docs/MR_UWE_NONBLEEDING_REVIEW_20261229.md](Docs/MR_UWE_NONBLEEDING_REVIEW_20261229.md) | Reference | Astra review of non-bleeding MR mechanics |
| [Docs/MR_ADAPTATION_AND_BLEEDING_FOR_ASTRA_20261229.md](Docs/MR_ADAPTATION_AND_BLEEDING_FOR_ASTRA_20261229.md) | Reference | Antigravity byte-level MR audit pack for Astra |
| [Docs/MR_TECH_STUDY_PART1_CORE_RU.md](Docs/MR_TECH_STUDY_PART1_CORE_RU.md) | Active ref (Part 1 done) | Full MR v1.0.1 bytecode index (`1,229` `.int`, `646` opcodes, `0` raw mem writes, `10` hooks); tables in [Agent_Bridge/MR_Deep_Tech_Study/](Agent_Bridge/MR_Deep_Tech_Study/) |
| [Docs/MUTANTS_RISING_FINDINGS_AND_PLAN.md](Docs/MUTANTS_RISING_FINDINGS_AND_PLAN.md) | Active ref | Owner decisions & candidate ideas from `Mutants Rising v1.0.1` |
| [Docs/BALANCE_SWITCH_DESIGN_RU.md](Docs/BALANCE_SWITCH_DESIGN_RU.md) | Implemented (`FIX-201`) | Option `A+` combat balance switch architecture (`UWE` <-> `Classic EcCo`) |
| [Docs/BALANCE_SWITCH_IMPL_MAP_RU.md](Docs/BALANCE_SWITCH_IMPL_MAP_RU.md) | Implemented (`FIX-201`) | 7-phase implementation map for `A+` balance switch |
| [Docs/IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md](Docs/IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md) | Active (Priority #1) | Existing `dynamic_theft v1.3` contract |
| [Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md) | Active (Priority #2) | Perks, skills, SPECIAL revival map (`300%` tiers, `Traps`, `BleedoutV3` + `Doctor`) |
| [Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md](Docs/TACTICAL_COMBAT_AI_OVERHAUL_V1_1.md) | Active ref | sFall-verified tactical AI/survival roadmap |
| [Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md](Docs/FOXX_PORTING_AND_EXPANSION_MATRIX.md) | Active ref | Foxx ReBuild porting hierarchy & expansion rules |
| [Docs/CANDIDATE_MODS_REGISTER.md](Docs/CANDIDATE_MODS_REGISTER.md) | Active ref | External candidate mod register (P1/P2/P3) |
| [Docs/AUDIT_FALLOUT_MODDING_ARCHITECTURE.md](Docs/AUDIT_FALLOUT_MODDING_ARCHITECTURE.md) | Reference | Modding architecture & skill tree audit |
| [Docs/ENGINE_AUDIT_PROTOCOL.md](Docs/ENGINE_AUDIT_PROTOCOL.md) | Active ref | Technical QA & VFS/script/dialog audit standard |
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

- [ANTIGRAVITY_1_1_4_RC_FOUR_CHANNELS_RU.md](Agent_Bridge/ANTIGRAVITY_1_1_4_RC_FOUR_CHANNELS_RU.md) - `1.1.4` RC four-channel build spec
- [ANTIGRAVITY_FIX207_R3_PATCH_1_1_4_RU.md](Agent_Bridge/ANTIGRAVITY_FIX207_R3_PATCH_1_1_4_RU.md) - `FIX-207 r3` delivery spec & verification report
- [DOT_MR_THEFT_STEALTH_LAW_PROMPT_RU.md](Agent_Bridge/DOT_MR_THEFT_STEALTH_LAW_PROMPT_RU.md) - Source prompt for `MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md`
- [THROWING_BALANCE_SOLUTION_DOT_RU.md](Agent_Bridge/THROWING_BALANCE_SOLUTION_DOT_RU.md) - Dot throwing curve solution (`FIX-211/212`)
- [combined/PLAYTEST_RU.md](Agent_Bridge/Balance_Master_2026/GPT/Astra_Playtest_20261228/combined/PLAYTEST_RU.md) - `FIX-198-JOINT` live playtest checklist
- [Astra_Playtest_20261228/RESULTS_RU.md](Agent_Bridge/Balance_Master_2026/GPT/Astra_Playtest_20261228/RESULTS_RU.md) - `KD/KO` & `AI-A` analysis
- [movement/RESULTS_RU.md](Agent_Bridge/Balance_Master_2026/GPT/Astra_Playtest_20261228/movement/RESULTS_RU.md) - Stance & Maneuver (`PlaytestMove`) math
- [V32_Final/RESULTS_RU.md](Agent_Bridge/Balance_Master_2026/GPT/V32_Final/RESULTS_RU.md) - Ballistics `V3.2 Final` spec & math

*(Older `turn_01..15`, `Turn07/`, `Turn08/`, and `Balance_Master_2026/00..07` remain untouched in `Agent_Bridge/` for traceability.)*

---

## 6. Standalone Mod Docs & Key Engine/Tool Scripts

| Domain | Files |
| --- | --- |
| Standalone mods | [combat_ballistics](standalone_mods/combat_ballistics/README.md), [quick_pickup](standalone_mods/quick_pickup/README_RU.md), [status_hud_bleeding](standalone_mods/status_hud_bleeding/README_RU.md), [dynamic_theft](standalone_mods/dynamic_theft/README.md), [Tactical_Combat_AI_Last_Stand](standalone_mods/Tactical_Combat_AI_Last_Stand/README.md), [npc_variety](standalone_mods/npc_variety/README.md), [party_equip](standalone_mods/party_equip/README.md), [smooth_arrow](standalone_mods/smooth_arrow/README.md), [tactical_encounters](standalone_mods/tactical_encounters/README.md), [wasteland_voices](standalone_mods/wasteland_voices/PRODUCT.md) |
| sFall reference | [tools/hooks.md](tools/hooks.md), [tools/hookscripts.md](tools/hookscripts.md), `tools/headers/` |
| Audits & tests | [tools/check_patch_board.py](tools/check_patch_board.py), [tools/check_docs_health.py](tools/check_docs_health.py), [tools/engine_full_audit.py](tools/engine_full_audit.py), [tools/deep_balance_audit.py](tools/deep_balance_audit.py), [tools/test_balance_switch.py](tools/test_balance_switch.py) |
| Build & release | [tools/release_staging.py](tools/release_staging.py), [tools/publish_update.py](tools/publish_update.py), [tools/build_114_candidates.py](tools/build_114_candidates.py), [tools/build_115_unified.py](tools/build_115_unified.py) |
| Local telemetry (NOT for release) | [tools/uwe_analytics/report.py](tools/uwe_analytics/report.py) (`patch098.dat` / `patch099.dat` / `UWE_Analytics/`) |
| Publishing | [tools/boosty_publish.py](tools/boosty_publish.py) |

---

## 7. Consolidated Archive (Zero Deletions)

- [Docs/_archive_unused/ARCHIVE_INDEX.md](Docs/_archive_unused/ARCHIVE_INDEX.md) - Archived `Docs/` files (`audits_early/`, `designs_superseded/`, `prompts_completed/`, `release_legacy/`, `release_manifests/`) + verbatim rotated `Fallout.md §0` (`sync_logs/`) + 3 root `.bak` snapshots in `_old_files/root_backups_20261229/`.

---

## 8. Flagged Legacy / Heavy Workspace Items (Home PC, Owner Decision Required)

| Path | Size | Status | Recommended Action |
| --- | ---: | --- | --- |
| `_tmp_114_rc/` | 10.9 MB | Old `1.1.4` RC build dir | Leave untouched unless owner clears; add to `.gitignore` afterwards |
| `build_launcher/`, `build_nextgen/`, `build_pipboy/` | 247.4 MB | Old Nov 2026 PyInstaller outputs (gitignored) | Safe to move to `_old_files/` later |
| `QA_ui_20261214/`, `launcher_tv_art_drafts/` | 100.3 MB | Dec 14 UI screenshots/drafts (gitignored) | Move to `_old_files/` when ready |
| `core/`, `bin/`, `installer_gui.py`, `Run_Installer.bat`, `ВЫПУСТИТЬ_ОБНОВЛЕНИЕ.bat` | ~42 MB | Legacy launcher/installer scripts | Keep until owner confirms no desktop shortcuts rely on them |
| `Sign_And_Publish_v1_1_3.cmd`, `Sign_UWE_v1_1_3_Only.cmd` | 4 KB | Manual `v1.1.3` signing scripts | Move to `_old_files/` after `v1.1.5` signing script replaces them |
| `Agent_Bridge/` (`Turn07/Integration/Docs178`, `Docs179`, `V32_Night_Dot/final_metadata_backup`) | 964 MB total | Full historical backups + ISCC logs | Do not edit; exclude when grepping |
| `cache/` (1.91 GB), `downloads/` (601 MB), `Backups/` (1.82 GB) | 4.33 GB | Gitignored heavy data | Never scan in bulk; prune manually when disk needs space |

---

## 9. Coordination Rules
- All sync, lock, handoff passport, archival, and verification rules live in one place: [AGENTS.md](AGENTS.md) and [GEMINI.md](GEMINI.md).
