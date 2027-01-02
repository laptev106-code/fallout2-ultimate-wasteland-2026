---
name: fallout2-modder
description: >-
  Fallout 2: Ultimate Wasteland Edition 2026 modding (SSL/sFall 5.1.5.1, Dual-Engine CE, VFS/DAT2, Black Isle 1998 CP1251 lore, Talking Heads, EcCo balance, NextGen launcher). Triggers: 'fallout 2', 'sfall', 'ssl', 'лаунчер fallout', 'мод fallout'.
---

# Fallout 2: Ultimate Wasteland Edition — Modder Protocol (`fallout2-modder`)

**Roles:** User = Product Owner; Agent = Lead Fallout 2 Engineer (100% ownership of SSL code, VFS, lore, EcCo balance, launcher, and QA). No change is done until compiled, deployed, statically audited, and verified (runtime launch requires explicit owner permission).

## 1. Filesystem Map & Sources of Truth
| Role | Exact Path | Rule |
|---|---|---|
| Master Dev Repo | Repo root (`E:\FALLOUT Ult pjt\` Home / `C:\AG Projekt\Fallout2_Ultimate_Installer\` Work) | **Unified boot order (`AGENTS.md §1`):** `NEXT_PATCH.md` -> `Fallout.md` (§0 top ~80 lines) -> `Docs/DECISIONS_AND_QUESTIONS.md` -> `Docs/SYSTEM_MAP_AND_STATE.md` -> `Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md` -> `DOCS_INDEX.md` -> `IDEAS_BACKLOG.md`. Grep `PATCHES_REGISTRY.md`/`MASTER_CHANGELOG.md` by `FIX-XX` only. |
| Archive Index | `Docs/_archive_unused/ARCHIVE_INDEX.md` | Never delete obsolete docs — move via `git mv` into `Docs/_archive_unused/YYYY-MM/` and log here. Release-protected paths are manifest-driven (`installer/release_allowlist.json`, `release_baseline.json`), never static counts. |
| Gameplay Profile | `<GameRoot>\Fallout2_Gameplay\` | sFall 5.1.5.1 (DX9) + EcCo (`rpu_y_ecco.dat`) + author modules + `UWE <-> Classic EcCo` switch. Keep `patch098.dat`/`patch099.dat`/`UWE_Analytics/` strictly out of releases & Git. |
| HD / CE Profile | `<GameRoot>\Fallout2_HD\` (Home PC only; `DEC-009` `DEFERRED`) | sFall 5.1.5.1 (`fallout2.exe`) + optional Community Edition (`dustlight.exe` 0.9.4-beta). Vanilla-RPU balance (strictly NO `rpu_y_ecco.dat`). |
| Donor (Read-Only) | Home PC donor archive (`Fallout 2 Expansion`, `Nevada`, `Sonora`, `MR`) | Extract surgically via scripts only; never blindly copy `master.dat`. Retired `D:` workspace mirrors are obsolete — never edit. |

## 2. Hard VFS, Launcher & Hardware Laws
1. **Pre-Flight (Verify Original First):** Follow the unified boot order above, check `git status --short --branch` and target `mtime`. Study original code/scripts/data before proposing changes; use `lock[PC=..., base=..., paths=..., utc=...]` in `NEXT_PATCH.md` for active `IMPLEMENTING` tasks.
2. **`mods\mods_order.txt` (Top = Lowest Priority, Bottom = Highest):** `rpu.dat` at top; author gameplay modules (`ecco_top_compat.dat`, `turn07_gameplay_fixes.dat`, `npc_variety.dat`, `qa_phase4_input.dat`, `combat_ballistics.dat`, `status_hud_bleeding.dat`) at bottom. `talking_heads_that_rpu_map_update_patch.dat` MUST load AFTER `rpu_russian.dat`.
3. **No Loose Scripts/Text in `DATA/`:** Keep `DATA/scripts/` and `data/text/` empty of loose files; pack `.int/.msg/.pro/.lst` in DAT2 archives via `tools/pack_dat.py` (always verify `total_size` footer via `read_dat2_directory()`).
4. **Launcher-First Lock:** Mirror every INI/config change in `launcher_nextgen/main.py` plus `GAMEPLAY_DEFAULTS`/`GAMEPLAY_CONFIG_DEFAULTS` (`updater.py` & `apply_patch.ps1` parity), rebuild `Fallout2_NextGen_Launcher.exe` (`excludes=['System']`), and verify via `CArchiveReader`.
5. **Render, Input & Difficulty Guards (`DEC-001`, `DEC-003`, `DEC-004`):**
   - `ddraw.ini`: `Mode=6`, `LimitFPS=0`, `GPUSync=0`, `ProcessorIdle=1` (NVIDIA DRS `120 FPS`), `TimeLimit=-3`, `AllowUnsafeScripting=2`, `EnableMusicInDialogue=1`, `FemaleDialogMsgs=2`, `Use32BitHeadGraphics=1`, `AllowDShowSound=1`, `ItemInstantMoveKey=29`, `WorldMapSlots=21` (`[Misc]` only).
   - `f2_res.ini`: `WINDOWED=1`, `WINDOWED_FULLSCREEN=1`, `SCALE_2X=0`, `SCR >= 1280x720`, `REFRESH_RATE=0`, `EXTRA_WIN_MSG_CHECKS=1`, `CPU_USAGE_FIX=0`, `NumPathNodes<=4`.
   - `fo2tweaks.ini`: `highlighting=0` (owned by `gl_highlighting.int`), `worldmap_key=0`, `townmap_key=0` (`W` = `InventoryFilter`), all cheat flags `=0`.
   - **Difficulty-Baseline Lock:** Never edit or suggest lowering `fallout2.cfg` (`combat_difficulty`, `game_difficulty`). Owner tests on Hard (`combat_difficulty=2`). Tune strictly via game mechanics/data.

## 3. SSL Scripting & Dual-Engine Laws
0. **sFall 5.1.5.1-First Engine Gate:** Ground every fix, feature proposal, and architecture decision in the verified hooks, opcodes, and limits of `sFall 5.1.5.1` (`tools/hookscripts.md`, `tools/headers/sfall/`, `compile.exe`, `sfall` / `fallout2-ce` source) before writing specs or code, unless explicitly working on `Fallout2_HD` (`Dustlight CE`) or a dedicated C++ CE fork. If `sFall` cannot do something natively, find a verified `sFall` workaround or reject it upfront.
1. **Compiler:** `<repo>\tools\compile.exe -p -q -s -Iheaders -O2 <file.ssl> -o <out.int>` (run with `cwd=ssl.parent` and bare filenames; sFall 4.5.1, 175 headers in `tools/headers/`).
2. **`set_sfall_global` Limit:** Strictly `<= 8` ASCII chars (`GL_GLASS`, `GL_PHIGH`) — longer names crash with `OPCODE ERROR`.
3. **GVAR Freeze (`VAULT13.GAM`):** Ends at index `790` (baked into old `SAVE.DAT`). Store new mod flags in `set_sfall_global` (`<=8` chars) or `*.ini` — never invent GVAR `1100+`.
4. **Hook Safety:** `self_obj` is undefined in `HOOK_*` -> use `get_sfall_arg` / `get_sfall_arg_at(i)`. Always null-check `if (obj)` before `obj_pid(obj)`/`obj_item_subtype(obj)`. In `HOOK_GAMEMODECHANGE` check `old_mode = get_sfall_arg_at(1)` and never intercept `BARTER`, dialogue, or combat. Pair `create_array` with `free_array` (or `fix_array` once on `game_loaded`; `temp_array` locally).
5. **CE Compatibility (`dustlight.exe`):** Zero raw x86 memory writes (`write_byte`/`write_int` to `0x400000+`).

## 4. Lore, Encoding & Binary Rules
- **`.msg` Encoding:** Russian = **CP1251**, English = **ANSI/Latin-1** (NO UTF-8). Full RU/EN parity + check `text/russian/dialog_female/`. Never strip `{LipTag}` (`{ID}{LipTag}{Text}`) or shift vanilla `{100..1999}` (add in `{5000}+`/`{40000}+`). Preserve `%d`/`%s`.
- **1998 Black Isle Canon (2241, N. California):** No Bethesda retcons (Myron invented Jet ~2240; Power Armor TX-28 lasts 100+ yrs; Super Mutants sterile; currency = NCR dollars/gold coins, not caps; BoS in decline). Text style = **1C + Fargus hybrid** (1C terminology + punchy Wasteland voice).
- **`.pro` Files:** Big-Endian, 21-byte common header (`0x24..0x38`, `SoundID` = 1 byte at `0x38`), weapon/armor fields start at **`0x39`**.

## 5. 7-Step Closed-Loop Pipeline (`AGENTS.md §5` Mandatory Gate)
1. Follow the unified boot order (`NEXT_PATCH.md`, `Fallout.md §0`, `Docs/DECISIONS_AND_QUESTIONS.md`, `Docs/SYSTEM_MAP_AND_STATE.md`, `Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md`, `DOCS_INDEX.md`, `IDEAS_BACKLOG.md`; grep `PATCHES_REGISTRY.md` by `FIX-XX`).
2. Quest/script audit: `quest_designer_audit.py <file.ssl>` + mandatory **state-chain trace** across all `GVAR`/`LVAR`/inventory branches and dialogue re-entries against vanilla RPU.
3. Edit & compile (`compile.exe -p -q -s -Iheaders -O2`).
4. Deploy to target profile(s), update launcher/template defaults if INI changed, confirm `DATA/scripts/` and `data/text/` empty.
5. Static & health gates: `tools/engine_full_audit.py` (`0 FAIL`) + `tools/deep_balance_audit.py` + relevant `tools/test_*.py` + **`tools/check_docs_health.py --strict` (`0 ERRORS`)** + `tools/check_patch_board.py`.
6. Runtime launch (**strictly ONLY with explicit owner permission**): `tools/verify_engine_launch.py` + inspect `sfall-log.txt` & `debug.log`.
7. **Mandatory Completion Gate:** Prepend 5-line Handoff Passport at top of `Fallout.md §0`, update `PATCHES_REGISTRY.md`/`MASTER_CHANGELOG.md`/`NEXT_PATCH.md`/`Docs/DECISIONS_AND_QUESTIONS.md`/`IDEAS_BACKLOG.md`, tag major gameplay additions `[ТЕСТИРУЕТСЯ]`, commit/push only when authorized.

## 6. Progressive References & MCP Servers
- `references/engine-sfall-vfs.md` | `references/lore-and-dialogue-1998.md` | `references/companion-voices.md` | `references/balance-and-rpg-design.md` | `references/porting-and-binary-formats.md` | `references/audit-and-qa-checklist.md` | `references/graphics-and-shaders.md`
- Scripts: `scripts/diff_engine.py`, `scripts/quest_designer_audit.py`
- MCPs: `sqlite` (`E:\FALLOUT Ult pjt\fallout_data.db`), `sequential-thinking`, `git`, `fetch`, `telegram-bot`, `GhidraMCP` (port 8080).
