# MASTER DIRECTIVE: DEEP REASONING 2026 BALANCE OVERHAUL
## Fallout 2: Ultimate Wasteland Edition (2026)

> **Execution Profile:** Maximum Reasoning / Heavy Thinking Mode (`Extended Thinking / CoT`).
> **Target Environment:** `E:\FALLOUT Ult pjt` (Source) & `E:\Games\Fallout2_Ultimate` (Live Deployment).
> **Role:** Lead Gameplay Systems Designer, Combat Mathematician & Canon Director (Black Isle 1998 Standard).

---

### MISSION STATEMENT
You are tasked with executing a comprehensive, surgical, 2026-grade balance calibration for *Fallout 2: Ultimate Wasteland Edition*. 
The game must be modernized to modern CRPG depth standards: eliminating dump stats, making every single SPECIAL attribute, skill, and perk impactful, tightening combat lethality, calibrating the wasteland economy to prevent hyperinflation, and removing exploits/tedium, all while strictly preserving the authentic 1998 Black Isle atmosphere and lore.

---

### PART 1: CORE ARCHITECTURE & SYSTEM CONSTRAINTS

1. **Dual-Profile Strict Isolation:**
   - **`Fallout2_Gameplay` (EcCo Overhaul):** Active EcCo engine (`rpu_y_ecco.dat`, `ecco_config/misc.ini`), sfall 5.1.5.1 calibration (`Stats.ini`, `Skills.ini`, `Perks.ini`, `Drugs.ini`, `Books.ini`), YAAM/Glovz armor penetration, tactical AP economy, scarce crafting. `DamageFormula=0` in `ddraw.ini` to let EcCo script hooks control combat math.
   - **`Fallout2_HD` (Canon Clean / RPU Pure):** Pure vanilla formulas. STRICTLY NO EcCo scripts, NO `rpu_y_ecco.dat`, NO experimental balance INIs. Pure classic 1998 engine behavior with high-res and QoL only.

2. **Binary Prototype (.pro) Architecture:**
   - Fallout 2 `.pro` files are strictly **Big-Endian**.
   - Weapon/Armor record data starts at byte `0x39`. Weapon structure: `AnimCode` @ `0x3c`, `min_dmg` @ `0x3d` (word), `max_dmg` @ `0x41` (word), `rng1` @ `0x49` (dword), `ap1` @ `0x59` (dword).
   - Any manual or scripted binary modifications must use big-endian unpacking (`>H`, `>I`).

3. **Script Engine & Global Variables:**
   - Global variable names in sfall (`sfall.h`) must be `<= 8` ASCII characters.
   - Closed-loop compiler syntax: always compile SSL with proper `-I` include headers (`-Iheaders`, `-I../headers`).

4. **Safety & Zero-Regression Verification:**
   - Full baseline backup is already secured at: `E:\FALLOUT Ult pjt\Backups\balance_backup_full_verified_*.zip`.
   - Every modified system must be verified via:
     * `py tools/engine_full_audit.py` (must pass 100% green).
     * `py tools/deep_balance_audit.py` (must pass 100% green).
     * `py tools/verify_engine_launch.py` (0 crash dumps, clean exit).

---

### PART 2: THE FIVE BALANCE PILLARS (2026 MODERNIZATION)

#### PILLAR 1: ELIMINATING DUMP STATS (SPECIAL RECALIBRATION)
In classic Fallout 2, Charisma and Endurance were often treated as dump stats (set to 1 or 2), while Agility (10) and Intelligence (8-10) were universally dominant. In 2026, every point in SPECIAL must matter:
- **Charisma (CH):**
  - Companions: Maximum companions = `CH / 2` (rounded down, minimum 1).
  - Combat Tactics: In `gl_party_orders.ini` / sfall, higher CH boosts companion combat morale, reaction times, and accuracy in combat.
  - Dialog & Quests: Low CH (<4) triggers brusque/hostile NPC initial greetings and locks out non-violent diplomatic quest resolutions. High CH (7+) grants unique charismatic perk options and unlocks merchant discounts.
- **Endurance (EN):**
  - HP Progression: Base HP = `15 + (ST + 2*EN)`. HP per level = `2 + (EN / 2)`.
  - Survivability: Natural damage threshold/resistance to poison, radiation, and knockdown. An EN 2 character is fragile and easily knocked down/stunned by shotguns or explosions; an EN 8+ character withstands physical shocks without immediate collapse.
- **Strength (ST):**
  - Weapon Handling: Strict weapon minimum ST. Firing a weapon below required ST incurs a severe hit chance penalty (-20% per missing ST point) and massive weapon kick/sway.
  - Carry Weight: `25 + (25 * ST)` lbs. Heavy armor and ammo weight matter in the wasteland.
- **Perception (PE):**
  - Sequence: Direct determinant of combat turn order (`2 * PE`).
  - Critical Chance Modifier & Ranged Accuracy: Affects long-distance weapon range modifiers and hidden trap/mine detection distance.
- **Agility (AG):**
  - Action Points (AP): Base AP = `5 + (AG / 2)`. Rebalance AP costs of basic actions: moving 1 hex = 1 AP; inventory access = 4 AP (reduced by Quick Pockets perk); snap shot vs aimed shot trade-offs must feel tactical, not arbitrary.
- **Intelligence (IN):**
  - Skill Points per Level: `5 + (2 * IN)`. Low IN (<4) retains authentic classic "dumb" dialogue trees; high IN unlocks deep technical, scientific, and medical solutions across all settlements.
- **Luck (LK):**
  - Critical Chance base: `LK %`. Influences gambling probabilities, critical failure severity for enemies, and unique random encounter outcomes.

---

#### PILLAR 2: REVIVING UNDERUSED & ORPHAN SKILLS
Transform neglected skills into core gameplay pillars:
- **Throwing:**
  - Calibrate grenade, molotov, throwing knife, and spear mechanics.
  - Throwing weapons must scale with `Throwing` skill and `ST/PE`. Grenades must cause area-of-effect suppression, stagger, or cripple limbs. High throwing skill guarantees direct hit on target hex without wild scatter.
- **Traps:**
  - Enable tactical trap disarming and field deployment.
  - Disarming wasteland minefields and door traps grants proportional XP and salvages raw components (explosives, wires, primers).
- **Outdoorsman:**
  - Encounter Control: High Outdoorsman allows player to choose whether to engage or bypass hostile encounters entirely, and guarantees favorable spawn positioning/distance.
  - Wasteland Foraging: Enables gathering venom sacs, geckos skins, wild broc flowers, and xander roots for crafting.
- **First Aid & Doctor:**
  - Field Surgery: Doctor skill cures crippled limbs, eye damage, and concussions without requiring expensive clinic visits.
  - Diagnostic Insight: High Doctor skill reveals detailed enemy HP and status conditions in combat.
  - Living Anatomy synergy: Grants bonus armor-piercing damage against biological targets.
- **Science & Repair:**
  - Maintenance & Upgrades: Science + Repair allow field maintenance, energy cell recharging, weapon modding, and robot hacking/deactivation.
  - Terminal Exploitation: Accessing hidden Vault security logs, disabling turrets, reprogramming force fields.
- **Barter & Gambling:**
  - True Economic Margin: Barter formula recalibration prevents instant millionaires while rewarding merchant specialization.
  - No Save-Scum Exploit: Gambling payouts calibrated with progressive odds; high gambling skill allows winning reasonable caps/dollars in New Reno and Redding without breaking the game economy.
- **Steal & Sneak:**
  - Governed by `dynamic_theft.ini`: Steal success depends on item size, weight, NPC awareness, line of sight, and lighting. Eliminates 100% save-scum pickpocketing of heavy weapons from guards.

---

#### PILLAR 3: COMBAT LETHALITY, AP ECONOMY & BALLISTICS
- **Ballistics & Armor Penetration (EcCo YAAM / Glovz Calibration):**
  - JHP (Jacketed Hollow Point): Devastating against unarmored targets (geckos, raiders, tribals), but completely stopped by high Damage Threshold (DT) metal armor and Power Armor.
  - AP (Armor Piercing): Lower raw base damage, but bypasses high DT/DR, making AP ammo mandatory against Enclave soldiers, armored mutants, and combat armor.
  - Energy Weapons: Laser causes clean burns and flesh vaporization; Plasma melts armor with high thermal damage; Pulse shreds robotic and synthetic targets.
- **Burst Fire Danger & Tactics:**
  - Burst fire at point-blank range is fatal; at long range, spray dispersion causes collateral hits on friends and foes.
  - Enemies with automatic weapons (10mm SMG, Miniguns, Bozar) must be approached using cover, smoke, or EMP disablement.
- **Companion AI & Survival:**
  - Companions (Vic, Sulik, Cassidy, Myron, Marcus, Miria) must respect tactical range settings (`gl_party_orders.ini`).
  - Companions must avoid running into point-blank burst fire or crossfire lines of sight.

---

#### PILLAR 4: ECONOMY, PROGRESSION PACING & LOOT SCARCITY
- **Early Game (Arroyo, Klamath, Den, Modoc):**
  - Scarcity of 10mm ammo, stimpaks, and firearms. Pipe rifles, spears, brass knuckles, and 10mm zip guns dominate early battles.
  - Every stimpak feels like a prized relic; healing powder and first aid have genuine utility.
- **Mid Game (Vault City, Gecko, Broken Hills, New Reno, Redding):**
  - Transition to standard military small arms (hunting rifles, assault rifles, combat shotguns).
  - Currency divergence: NCR paper dollars and gold coins in civilized hubs; raw barter and trade in frontier towns.
  - Merchants do not have infinite gold; restock timers calibrated to 24-48 hours.
- **Late Game (NCR, Military Base, San Francisco, Navarro, Enclave Oil Rig):**
  - High-tier weaponry (Gauss rifles, Turbo Plasma, Bozar, Power Armor) is locked behind high-risk military installations or major faction story rewards.
  - No cheap looting of end-game gear without facing lethal opposition.

---

#### PILLAR 5: CANON & LORE GUARDRAILS (1998 BLACK ISLE BIBLE)
- **Currency:** Authentic 2241 currency only. Northern towns use barter/gold coins; southern/central towns use NCR paper currency and Hub gold dollars. STRICTLY ZERO BOTTLE CAPS (bottle caps were obsolete in 2241 before Bethesda retconned them).
- **Power Armor Lore:** Powered by onboard TX-28 MicroFusion reactors designed to last 100+ years. STRICTLY NO "fusion cores" drain mechanics. Power Armor is a walking battle tank, not a disposable mech.
- **Super Mutants:** 100% sterile (the biological truth discovered in Fallout 1). No mutant breeding.
- **Jet:** Invented and synthesized by Myron in New Reno using contaminated brahmin manure.

---

### PART 3: STEP-BY-STEP REASONING PROTOCOL FOR THE AGENT

When this prompt is triggered:
1. **System Inspection:**
   - Read active balance parameters in `Fallout2_Gameplay/sfall/*.ini` (`Stats.ini`, `Skills.ini`, `Perks.ini`, `Drugs.ini`, `Books.ini`).
   - Read `Fallout2_Gameplay/ecco_config/misc.ini` and `Fallout2_Gameplay/mods/*.ini`.
2. **Mathematical Modeling:**
   - Calculate damage formulas, skill point progressions, and stat checks across Level 1 to 24.
   - Verify that all 18 skills have at least 3 unique, high-value gameplay applications across the world map.
3. **Surgical Calibration:**
   - Apply edits directly to `.ini` configs and recompile any targeted `.ssl` scripts using the official compiler.
   - Maintain strict dual-profile isolation: NEVER leak EcCo scripts or modified balance parameters into `Fallout2_HD`.
4. **Verification & Audit Gate:**
   - Execute `py tools/engine_full_audit.py` (Verify 100% PASS).
   - Execute `py tools/deep_balance_audit.py` (Verify 100% PASS).
   - Execute `py tools/verify_engine_launch.py` (Verify exit code 0).
5. **Atomic Logging:**
   - Register the completed balance fix in `PATCHES_REGISTRY.md` (e.g., `FIX-81`).
   - Add detailed entry in `MASTER_CHANGELOG.md`.
   - Update Section 0 Live Sync in `Fallout.md`.

---
*End of Master Directive. Proceed with full cognitive power, zero hallucinations, and closed-loop verification.*
