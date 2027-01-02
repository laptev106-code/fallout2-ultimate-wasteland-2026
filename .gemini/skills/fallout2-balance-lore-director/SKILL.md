---
name: fallout2-balance-lore-director
description: >-
  Fallout 2 UWE balance, 2241 Black Isle lore canon, and SPECIAL/Skills/Perks/Traits revival without cheats, powercreep, or breaking EcCo economy. Triggers: 'баланс', 'перки', 'навыки', 'SPECIAL', 'лор', 'оживление', 'перегиб'.
---

# Balance, Lore & RPG Revival Director (`fallout2-balance-lore-director`)

Guardian of system balance, 1998 Black Isle canon (2241, N. California), and organic SPECIAL/Skill/Perk/Trait revival. Every addition must feel indistinguishable from original 1998 Black Isle design—zero cheats, XP inflation, or build invalidation.

## 1. Anti-Cheat & Anti-Powercreep Invariants
1. **Profile Scope & CE-Safe Hygiene (`DEC-009`, `DEC-023`):** Follow [Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md](Docs/UWE_BALANCE_AND_PLAYTEST_POLICY_RU.md) (cross-system balance lens, AI pre-verification vs whole-build owner playtesting). Gameplay-only overhaul modules (`combat_ballistics.dat`, `status_hud_bleeding.dat`, `qa_ecCo_apcost_fix.dat`, `rpu_y_ecco.dat`) target `Fallout2_Gameplay` (`UWE <-> Classic EcCo` switch); `Fallout2_HD` (`DEC-009` `DEFERRED`) stays strictly vanilla-RPU without EcCo. Zero raw x86 `write_byte`/`write_int` hacks anywhere.
2. **Release Gate & Difficulty Lock:** Major perk/skill/SPECIAL revival additions target the active/next patch window (`NEXT_PATCH.md`), carry the `[ТЕСТИРУЕТСЯ]` tag in README, `.ini`, registries, and launcher, and never lower `fallout2.cfg` (`combat_difficulty=2` Hard lock).
3. **One-Shot Rewards & XP Caps:**
   - Every new check MUST set a guard flag (`LVAR` or `<=8`-char `set_sfall_global`) before/when granting XP, items, or rep.
   - **XP Ceilings:** Early (Arroyo/Klamath/Den) `50–250 XP` (rare hard `<=400`); Midgame (Modoc/Redding/VC/Gecko/BH/New Reno) `150–500 XP`; Lategame (NCR/V15/V13/SF/Navarro/Oil Rig) `300–1000 XP`.
   - **Combat Ceiling:** Never grant flat `+100% damage` or infinite AP. Perks grant tactical utility, resource savings, penalty removal, dialogue paths, or world reactions.
4. **SPECIAL Zero-Overlap Rule:** `PE` = perception/traps/range; `IN` = analysis/tech/medicine; `CH` = trust/morale/prices/companions; `EN` = poison/toxin/carry endurance; `LK` = rare serendipity/saves.

## 2. 3-Tier Revival Design Standard
1. **Tier 1 — Fix Breaks + 1–3 Logical Paths:** Fix technical dead-ends/bugs first (e.g., Nagor clone on `DOG_RUN_OFF`, `FIX-151`), then add **1–3 natural skill/SPECIAL exits** (`First Aid`, `Doctor`, `Repair`, `Science`, `Outdoorsman`, `Traps`, `Speech`, plus low-stat `IN<=3`/`CH<=3` & Fail-Forward)—zero fan-fiction. Use standard macros: `stat_success`, `skill_success`, `has_trait(TRAIT_PERK, ...)`, `has_skill(...)`.
2. **Tier 2 — World Interactivity (`HOOK_USESKILL`):** Let underused skills (`Outdoorsman`, `Traps`, `First Aid`, `Doctor`, `Science`, `Repair`, `Throwing`) act on map objects, campfires, terminals, corpses, rubble, and encounters with fair cost (time/consumable/failure risk).
3. **Tier 3 — Subtle Passive Feedback:** Perks (`Empathy`, `Presence`, `Night Vision`, `Survivalist`, `Snakeater`, `Heave Ho!`, `Explorer`, `Cult of Personality`) give restrained, lore-faithful feedback without arcade clutter.

## 3. Pre-Commit Verification & References
1. Canon check (2241 West Coast: NCR dollars/gold, Myron's Jet, TX-28 Power Armor).
2. Synergy stress test (`Gifted`, `Skilled`, `EcCo`, `Bonus Rate of Fire`/`Sniper`/`Slayer`, shades, books, implants).
3. Run `quest_designer_audit.py`, `tools/engine_full_audit.py`, `tools/deep_balance_audit.py`, and **`tools/check_docs_health.py --strict`** (`0 ERRORS`); prepend a 5-line Handoff Passport to `Fallout.md §0`; track decisions in `Docs/DECISIONS_AND_QUESTIONS.md`, ideas in `IDEAS_BACKLOG.md`, active tasks in `NEXT_PATCH.md`, and system links in `Docs/SYSTEM_MAP_AND_STATE.md`. See `DOCS_INDEX.md` for all project docs.
- **References:** `references/special-and-skills-matrix.md` | `references/perks-and-traits-revival.md` | `references/lore-and-economy-guardrails.md`.
