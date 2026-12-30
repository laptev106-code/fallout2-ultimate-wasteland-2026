# IDEAS_BACKLOG.md — Consolidated Idea Bank & Anti-Loss Ledger (Fallout 2 UWE)

> **Purpose:** Single living ledger so **zero ideas, owner decisions, or deferred fixes are ever lost** across chats, branches, or agents (`Antigravity` / `Astra` / `Codex` / `Dot`).
> **Rule:** Whenever a new idea, rejection, or follow-up arises in chat or audit, append one line here immediately with `ID | Date | Status | Source/Doc | Summary`.
> **Status tags:** `PRIORITY-1` | `PRIORITY-2` | `BLOCKER-1.1.4` | `TESTING` | `PLANNED` | `EXTERNAL-IMPORT` | `DONE` | `CANCELLED (reason)`
> **Navigation:** [DOCS_INDEX.md](DOCS_INDEX.md) | [NEXT_PATCH.md](NEXT_PATCH.md) | [GEMINI.md](GEMINI.md) | [Fallout.md](Fallout.md)

---

## 1. Active Owner Priority Queue (2026-12-29 23:18 UTC — Overrides Older Order)

| ID | Status | Source / Spec | Summary |
| --- | --- | --- | --- |
| `Q-1.1.4-REPAIRS` | `BLOCKER-1.1.4` | [UWE_114_REPAIRS_RU.md](Docs/UWE_114_REPAIRS_RU.md) | `R01` Merk Barter check (`scmerk.int` stat 15 -> skill 15), `R02` Dr. Troy bit 512 split (`vcdrtroy.int`), `R03` bag nested barter pricing repro, `R04` zero-charge item pricing repro. Verify before `1.1.4` release. |
| `Q-OWNER-1-MAP` | `DONE` | [Карта «Закон Пустоши»](Docs/WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md) | 2026-12-30 02:03 UTC · Astra. Готова только карта. Реализация Q-OWNER-1 ожидает решения. |
| `Q-OWNER-1` | `PRIORITY-1` | [MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md](Docs/MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md), [IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md](Docs/IMPLEMENTATION_MAP_DYNAMIC_THEFT_V1_3.md), `S12`/`Q09` | Build implementation map FIRST for existing `dynamic_theft`: reliability & bug fixes, owners, witnesses, guard authority, civilian surrender without guards, fines, jail time & exit, Redding test, repeat offenses, old saves, city regressions. Keep future non-lethal brawls separate. |
| `Q-OWNER-2` | `PRIORITY-2` | [MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md](Docs/MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md), [UWE_115_SYSTEMS_RU.md](Docs/UWE_115_SYSTEMS_RU.md), [UWE_115_QUESTS_RU.md](Docs/UWE_115_QUESTS_RU.md) | Build implementation map SECOND for non-combat skills & perks in 2 categories: (a) global game mechanics (`14` items, `S22-24` proposals), (b) quest/scene uses (`16` scenes + `10` rules). Include dependencies, delivery scope, acceptance criteria; do not duplicate theft work. |

---

## 2. Active Backlog from `Fallout.md §7` (Reconciled Against `FIX-207 r3`, 2026-12-29)

| # | Status | Area / Source | Summary & Hard Engine Constraints |
| ---: | --- | --- | --- |
| 1 | `PLANNED` | Quick Stimpak Hotkey (`HOOK_KEYPRESS`) | Use regular Stimpak only (ban Super Stimpak `PID 144`); charge real EcCo combat AP (`use_item_on_dude` does not deduct AP). |
| 2 | `PARTIAL` | Auto-close Map Container Lid (`obj_close`) | Empty loot screen auto-close already works (`FIX-70`). Remaining: close open lid on map when stepping >4 hexes away (exclude quest objects). |
| 3 | `DONE / TESTING` | Explosive Ticks HUD (`HOOK_EXPLOSIVETIMER`) | Implemented in `FIX-207 r3` (`status_hud_bleeding.dat`, `БОМБА` plate with `elev` + `bomb_live_objs` + `HOOK_REMOVEINVENOBJ`). Needs live test. |
| 4 | `CANCELLED` | Booze Shader Blur | Impossible cleanly in `sFall 5.1.5.1`: lacks `set_shader_type(shader, 4)` so shaders blur UI/text (same reason `MapBlurFX` stays disabled). |
| 5 | `DONE` | Enemy HP Visibility via Perk | Already handled by vanilla `Awareness` + `ecco_config/misc.ini` `critter_info=2`. |
| 6 | `TESTING` | Multi-QuickSave Page Rotation (`F6`) | Wired in launcher (`AutoQuickSave=1`, pages `7/8/9`, default `0`); needs live `F6` rotation check. |
| 7 | `PLANNED` | Combat Log Flavor Overhaul (`combat.msg`) | Richer Black Isle 1998 hit/crit/cripple/kill lines preserving engine tokens & IDs. |
| 8 | `PARTIAL / PRIORITY-2` | Perks, Skills & SPECIAL Global Overhaul ([PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md](Docs/PERKS_SKILLS_SPECIAL_REVIVAL_MAP.md)) | Medicine V2/V3 (`FIX-169/170/194`), bleeding/HUD/`Low BP`/`Wolverine`/`Gifted`/`Bruiser`/`Snakeater`/`BONUS_MOVE`/`THROWING` (`FIX-207 r3`) are `[TESTING]`. Still open: `150/200/250/300%` non-combat skill tiers, `Traps` + `Light Step` field mines/traps, remaining weak perks (`Mental Block`, `Empathy`, `Presence`, `Mr. Fixit`, `Medic`, etc.) + `19` Nevada icons. |
| 9 | `PLANNED` | Companion Stats Viewer & Party Roles | Stats/skills viewer (`create_win`/dialogue) + dialogue/scripted roles (`Vic`=Repair, `Lenny`=FA/Doctor, `Myron`=chem craft, `Goris/Skynet`=Science, `Sulik`=Outdoorsman) under `CH/2`. (`PartyMemberSkillFix=0`.) |
| 10 | `PLANNED` | Manual Skill Deepening | `Outdoorsman` (`HOOK_ENCOUNTER arg0=1`), `Repair` (scrap disassembly on top of `gl_pbs_craft`), `Lockpick` (silent vs loud crowbar/explosive), `Science` (scripted terminals only). Throwing-stone distraction is **`CANCELLED`** (breaks RPU peaceful AI). |
| 11 | `PLANNED (DEFERRED)` | Non-Lethal Brawls (`1 HP KO`) | Deferred after `Q-OWNER-1` theft/law map; requires hostile-reset whitelist so `is_critter_dead` quests never deadlock. |
| 12 | `PRIORITY-1` | Town Law, Guard Fines, Bribes & Jail | Merged into `Q-OWNER-1` above (`MR_THEFT_STEALTH_LAW_AND_NONLETHAL_MASTER_AUDIT_RU.md`). No spammy new patrols; use existing guards + `gfade_out` -> dialogue -> bribe/fine/beatdown/jail. |
| 13 | `PLANNED` | Replayability Pack | Reputation hunter squads (`HOOK_ENCOUNTER arg0=0`), light-based night stealth (`tile_light` + `HOOK_WITHINPERCEPTION`), companion conflicts, first-entry chest loot variation, Arroyo archetypes, launcher toggle for `SaveInCombatFix=2` & Arroyo deadline. (Global NPC patrol schedule changes are impossible via `HOOK_STDPROCEDURE`.) |
| 14 | `PLANNED (P3)` | `VaultVox` Neural Voiceover (`248` heads) | Optional `.dat` pack (`22050 Hz Mono ACM` + `.lip` + cloned 1998 voices) for RU/EN unvoiced 3D heads. See [Docs/TALKING_HEAD_PIPELINE.md](Docs/TALKING_HEAD_PIPELINE.md). |
| 15 | `TESTING / PRIORITY-1` | `dynamic_theft` (`v1.2 -> v1.3`) | Merged into `Q-OWNER-1`. Remaining: empty-house burglary detection, witness/crowd/owner/jail hardening. |
| 16 | `PARTIAL / TESTING` | NPC Variety (`gl_npc_variety`) + Night Schedules | `NPC Variety v2.0` (`FIX-197`, 27 MR models) `[TESTING]`. Open: check 4 Sonora glowing ghouls + Nevada `nmchld`, plus targeted night schedules inside 2-4 town scripts (`dcpeasnt`/`dcaddict`/`kcvill`). |
| 17 | `TESTING` | Smooth Arrow Move (`gl_smooth_arrow`) | Installed in `Gameplay` (`FIX-136`); needs live combat/HUD edge verification. |
| 18 | `POLICY` | Pre-Release Deep Audit Gate | Before major releases, audit risky hooks against `sFall`/`fallout2-ce` source, saves, and real logs (not synthetic tests alone). |
| 19 | `DONE / ONGOING` | Public Repo & Updater Safeguards (`FIX-150`, `FIX-204`) | Public repo + Ed25519 + atomic rollback done; monitor `1.1.4` migration parity (`updater.py` vs `apply_patch.ps1`). |
| 20 | `TESTING` | Arroyo Nagor/Smoke, Rest, Food, Medicine V3 | Deployed (`FIX-169/170/190/191/194/207`); live verification pending. |
| 21 | `PLANNED (P1)` | Sound Hearing, Gunshot Alert & Quiet Kills | Hex-radius hearing by weapon loudness + `elevation` + wall occlusion + same-team nearest alert + true stealth kills (`Sneak` + `Silent Death`). Inspired by Metzger/Den scene (2026-12-16). |
| 22 | `DONE / TESTING` | Uncensored 18+ RU Polish (`1C -> Fargus`) | `FIX-202` + `FIX-203` updated 66 files / 517 lines (`Оральный массажист` kept). Optional follow-up: tighten `wasteland_voices` (`wv_dialog.msg`) slang. |

---

## 3. External Mod Candidates & `Mutants Rising` Pool (`Fallout.md §8` + `MR`)

| ID | Status | Source | Summary |
| --- | --- | --- | --- |
| `EXT-RPCE` | `EXTERNAL-IMPORT` | [CANDIDATE_MODS_REGISTER.md](Docs/CANDIDATE_MODS_REGISTER.md) | `RP Companion Expansion 0.81.1` (Angelina, Seri, Lara — source archive not yet downloaded). Must enforce `CH/2` + RU/EN 1C/Fargus pass. |
| `EXT-LOOT-ARMOR` | `CANCELLED` | `NEXT_PATCH.md` | Tactical Lootable Armor cancelled by owner (breaks EcCo economy). |
| `EXT-MADES` | `EXTERNAL-IMPORT` | [CANDIDATE_MODS_REGISTER.md](Docs/CANDIDATE_MODS_REGISTER.md) | `Mades Redo` — extract ~20 non-duplicate lore recipes into `gl_pbs_craft`/`pbs_craft.ini` (source not yet downloaded). |
| `EXT-BUNKER21` | `EXTERNAL-IMPORT` | [CANDIDATE_MODS_REGISTER.md](Docs/CANDIDATE_MODS_REGISTER.md) | `Bunker 21 & Truck` — cut loot by 75% and merge `scripts.lst` cleanly (source not yet downloaded). |
| `EXT-QUARANTINE` | `EXTERNAL-IMPORT` | [CANDIDATE_MODS_REGISTER.md](Docs/CANDIDATE_MODS_REGISTER.md) | `Scrapheap`, `Carson City`, `Vault 14`, `Cold Hearts` — strict quarantine pending dialogue & lore audit. |
| `MR-MSG-PILOT` | `PLANNED` | [MUTANTS_RISING_FINDINGS_AND_PLAN.md](Docs/MUTANTS_RISING_FINDINGS_AND_PLAN.md) | Two-layer "living log" (`SKILL.MSG`/`COMBAT.MSG`/`INVENTRY.MSG`/`pro_scen.msg` failure grades & hero thoughts). |
| `MR-ITEMS` | `PLANNED` | [MUTANTS_RISING_FINDINGS_AND_PLAN.md](Docs/MUTANTS_RISING_FINDINGS_AND_PLAN.md) | Lore-friendly craft/items (`Tesla Lance`, `Dynamite Spear`, `Machete`, `Axe`, `Pickaxe`, `Iron Pipe`) + extra `art/critters/` sprites. (48 MR guns & meme items rejected.) |
| `MR-ECON` | `PRIORITY-2` | [MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md](Docs/MR_NONCOMBAT_SKILLS_AND_ECONOMY_AUDIT_RU.md) | Caps/money scarcity & real Barter usefulness + ammo stack cuts (owner requested 2026-12-29; evaluate in `Q-OWNER-2`). |
| `MR-CE-FLAGS` | `PLANNED (HD)` | [MUTANTS_RISING_FINDINGS_AND_PLAN.md](Docs/MUTANTS_RISING_FINDINGS_AND_PLAN.md) | Check `fallout2-ce` `2560x1440` `scale=2` `windowed=2` settings for `Fallout2_HD`. |
| `OPS-TELEMETRY` | `PLANNED (OPT-IN)` | User chat 2026-12-29 | Optional user-consented (default OFF) telemetry export/upload from launcher to GitHub (keep `patch098`/`patch099`/`UWE_Analytics` excluded from release until designed cleanly). |
| `OPS-THREADS` | `PLANNED` | User chat 2026-12-29 | Threads automation: choose between `letenkov/threads-mcp-spring-ai v0.12.0` (needs Java 21 + Meta token, text-only on Windows) or `tools/threads_publish.py` via `bsk` Chrome. |
| `BUG-SULIK-VM` | `OPEN (WATCH)` | `NEXT_PATCH.md`, `FIX-204` | Rare `kcsulik.int map_update_p_proc` VM stack overflow seen in one old log; 0 hits in newer `23:30` log. Capture trace if it recurs. |
| `DOC-ROTATE` | `PLANNED` | [DOCS_INDEX.md](DOCS_INDEX.md) §3 | On next full baseline rotation, refresh stale `FIX-94`/`FIX-124` snapshots inside release-pinned `PRODUCT.md`, `PROJECT_MAP.md`, and `README.md`. |

---

## 4. Append-Only New Ideas Inbox (2026-12-29+)

*(Add new ideas below with `| IDEA-XXX | YYYY-MM-DD | Status | Owner/Agent | Summary & Doc Link |` — do NOT erase rejected ideas; mark `CANCELLED (reason)` so no agent re-proposes them.)*

| ID | Date | Status | Source | Summary |
| --- | --- | --- | --- | --- |
| `IDEA-001` | 2026-12-29 | `PLANNED` | Owner | Add optional `fallout2.cfg` / launcher guide for Mac players (free emulators/Whisky/Porting Kit/CrossOver) instead of rewriting sFall scripts to C++ CE. |
| `IDEA-002` | 2026-12-29 | `PLANNED` | Owner | Record short launcher/gameplay Reels clip and consider free RU voice cloning (`F5-TTS_RUSSIAN` / `Fish Audio`) for devlog voiceover. |
| `IDEA-003` | 2026-12-30 | `PLANNED` | Owner (playtest) | Full weapons extraction, analysis & UWE/EcCo balance adaptation from **`Mutants Rising v1.0.2`** FIRST (revisits blanket rejection in `MR-ITEMS`: inspect every MR weapon `.pro`, throwing/melee/guns/energy, art/animations, `proj_pid`, sounds, lore fit, AP/damage/range vs EcCo; already spotted standouts: `PID 319` throwable switchblade, `672` Boomerang `r=25`, `679` Dynamite Spear, `761` Trog Spear, `771` Throwing Hatchet `r=15`, `778` Throwing Spear `r=16`, `590/591` Tesla Lances). THEN later run the same selective weapon extraction & lore/balance audit for **`Fallout: Sonora`** and **`Fallout: Nevada`**. Keep meme/non-lore weapons out; integrate via clean `.pro` + `pro_item.msg` + `art` + `ecco_config/combat.ini`. |
| `IDEA-004` | 2026-12-30 | `PLANNED` | Owner (`Q-OWNER-1` addendum) | Addendum to `WASTELAND_LAW_IMPLEMENTATION_MAP_RU.md` (`FIX-214`): fix `gl_dynamic_theft.ssl:2199,2229-2230` (Arroyo Elder attacked over knife in `p7.ini` when no separate guard existed); add karma/town-rep loss + ambient citizen barks (*"Не думал, что Избранный будет воровать"*); optional `gfade_out` + temporary nameless patrol spawn (`1..4`, scaled by crime severity + hero level, strictly `destroy_object` on bribe/jail/exit, NO cloning named sheriffs and NO police squad in Arroyo); guard response delay scaled by real distance to nearest guard. |
| `IDEA-005` | 2026-12-30 | `PLANNED` | Owner (`Q-REP-KARMA`) | Make Karma (`GVAR_PLAYER_REPUTATION`) and Town Reputation (`GVAR_TOWN_REP_*`) noticeably felt without being punishing: add soft `+-10..15%` town-aware price modifiers inside `gl_pbs_barter.ssl` (strictly keeping `SELL < BUY` anti-arbitrage; Den/New Reno tolerate low karma), cooldown-limited ambient `float_msg` citizen reactions to hero/villain/thief status, and tie extreme low karma to rare bounty hunter encounters (`IDEAS_BACKLOG #13`). Confirmed `MR v1.0.2` uses vanilla `genrep.txt`/`karmavar.txt` only and current `barter.ini` has zero rep/karma price modifiers. |
