#!/usr/bin/env python3
"""Gameplay only: switch the reviewed *INI projection*, never versioned content.
Default operation is read-only. Add --apply after reviewing the diff.
"""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

BASE = 'baseline_verified'
REWORK = 'rework_2026'
LIVE = Path(r'E:\Games\Fallout2_Ultimate\Fallout2_Gameplay')
QOL = 'mods/gl_qol_interface.ini'  # snapshot only; never applied over user UI
PROTECTED = ('mods/ecco_top_compat.dat', 'mods/mods_order.txt', 'sfall/drugs.ini')
# ? = an absent override in the original baseline. Keep its file, comments and other keys.
# Missing overrides are deactivated individually. No fallback to a recursive file copy.
# FIX-170 medicine, QA effect caps, keys, mouse, speed, F5, display, UI and scripts stay put.
_POLICY = """
ddraw.ini Misc:WorldMapEncounterRate
ecco_config/barter.ini GENERAL:?Enabled,?PartyMoneyMult SELL:?Bias,?DudeSkillCoef,?MerchantSkillCoef,?PerkCoef,?BarterModCoef,?MaxPriceCoef PRICE_PER_TYPE:?0,?1,?2,?3,?4,?5,?6 BUY:?Formula,?Bias,?DifficultyCoef,?DudeSkillOffset,?MerchantSkillOffset,?DudeSkillCoef,?MerchantSkillCoef,?PerkCoef,?BarterModCoef,?ArctanCoef,?PartySkillDiffCoef,?MinPriceCoef TOWNDEMAND:?1,?2,?3,?4,?5,?6,?7,?10,?13,?14 MISC_ITEM_CHARGES_COST_FRACTION:?47,?91,?408,?409,?52,?54,?59,?618,?645
ecco_config/combat.ini AI:?called_tweaks,?called_int_req,?called_freq_mult,?bestweapon_tweaks,?bestweapon_ref_armor_pid DAMAGE:?enabled,?burst_critical_fraction,?dt_mode_positive,?dt_mode_negative,?dt_mult_positive,?dt_mult_negative,?unarmed_weapon_punch_bonus,?knockback_limit,?knockback_div,?knockback_perk_div ATTACK_MODES:?dr_adjust_4,?dr_adjust_5 DAMAGE_TYPE:?159,?632,?641 CRITICALS:?enable_tweaks,?drop_flag_fix EXPLOSIVES:?51,?85 THROWING:?bonus_crit_chance,?bonus_crit_chance_luck_mult,?no_bonus_weapon_pids,?apply_melee_dmg_mult,?return_weapon_pids,?return_catch_skill_mod EXP_FOR_KILL:?min_exp_mult,?falloff_start,?falloff_end BONUS_MOVE:?melee_npc_bonus_ag,?move_points_per_level,?stat_dude,?stat_npc,?stat_shift,?mult_dude,?mult_npc STEALTH:?knockout,?knockout_min_skill,?knockout_max_skill,?sneak_attack,?sneak_attack_min_skill,?sneak_attack_max_skill APCOST:?inventory_cost_per_action,?unarmed_special_attacks,?reload_cost,?carry_unspent_ap AMMOCOST:?118,?401,?24,?406,?15,?233,?396,?397,?399,?407,?648 EFFECTS:?emp_effect_armor_pids DEATHANIM:?duplet_fix_pids,?melee_gore_dmg_normal,?melee_gore_dmg_maximum TOHIT:?melee_range_mod,?melee_range_mod_npc,?melee_range_anim_codes,?melee_range_exclude_pids
ecco_config/loot.ini CRITTER_LOOT:?weapon_drop_chance,?weapon_drop_dist,?weapon_drop_dir,?destroy_weapon_percent,?destroy_weapon_spawn_junk_pid,?destroy_weapon_spawn_junk_chance_mult,?destroy_weapon_list,?reduce_ammo_percent,?reduce_ammo_to_zero_chance,?reduce_drugs_percent,?reduce_drugs_pids MONSTER_PARTS:?enable MAP_LOOT:?enable_tweaks,?unload_weapons MAP_LOOT_AMMO_QTY:?29,?30,?31,?111,?32,?382,?34,?615,?35,?36,?38,?39,?121,?360,?357,?359
ecco_config/misc.ini STEAL:chance_steal_count_mod_mult,chance_size_mod_mult,target_agility_mult,catch_perception_mult,town_rep_caught,?allow_equipped_steal,?allow_loaded_ammo_steal,?equip_max_size_awake,?equip_min_skill_base,?equip_min_skill_per_size,?equip_steal_penalty_front,?equip_steal_penalty_behind,?loaded_ammo_penalty
mods/dynamic_theft.ini General:?GuardCallRadius,?BribeValueMultiplier,?MajorTheftCostThreshold Detection:?NoSneakPenalty,?NoSneakSkillPct
mods/rpg_balance_2026.ini General:Enabled EnduranceResilience:MinEnduranceForResist,StunResistPerPoint
sfall/perks.ini PerksTweak:?MasterThiefBonus,?NegotiatorBonus
sfall/skills.ini skills:SkillBase5,Skill5,?SkillBase6,?Skill6,?SkillBase7,?Skill7,?SkillBase11,?SkillBase14,?Skill14,?SkillBase15,Skill15,?SkillBase17,?Skill17
sfall/stats.ini Main:?HPDependOnBonusStats 7:?base,?multi0,?multi2 8:?base,?multi5 9:?base,?multi5 11:?base,?min 12:?base,?multi0 13:?base,?multi1 14:?base,shift2 15:?base,?multi6 31:?base,?min,?multi2 32:?base,?min,?shift2,?multi2
"""
ALLOW = {}
for row in _POLICY.strip().splitlines():
    rel, *sections = row.split()
    ALLOW[rel] = {}
    for pair in sections:
        section, keys = pair.split(':')
        for key in keys.split(','):
            ALLOW[rel][section, key.lstrip('?')] = key.startswith('?')

# Independent guard against a rework tree accidentally being supplied as a baseline.
BASE_VECTOR = ('14','-3','-4','5','4','-3','0','7','10','10','a5','c4|i1','-2')
OFF = b';H4-off:'
SECTION = re.compile(rb'^[ \t]*\[([^]\r\n]+)\][ \t]*(?:[;#].*)?$')
OPTION = re.compile(rb'^([ \t]*([^=;#\s][^=;#]*?)[ \t]*=[ \t]*)([^;#]*?)([ \t]*(?:[;#].*)?)$')


def _path(root, rel):
    path = Path(root).absolute()/rel
    if any(v.lower() in ('savegame', '..') for v in path.parts):
        raise ValueError(f'Unsafe target {path}')
    for current in (path, *path.parents):
        if current.is_symlink() or getattr(current, 'is_junction', lambda: False)():
            raise ValueError(f'Redirected target {current}')
    return path


def _bytes(path):
    if not path.exists():
        return None
    if not path.is_file() or path.stat().st_size > 1024*1024:
        raise ValueError(f'Unexpected INI path/size: {path}')
    return path.read_bytes()


def _parse(data, rel):
    """No decoding of comments. Preserve ANSI/UTF-8, BOM, CRCRLF and unknown fields."""
    if b'\x00' in data:
        raise ValueError(f'Invalid NUL in {rel}')
    bom = b'\xef\xbb\xbf' if data.startswith(b'\xef\xbb\xbf') else b''
    lines = re.findall(rb'[^\n]*\n|[^\n]+$', data[len(bom):])
    valid = {(s.lower(),k.lower()):(s,k) for s,k in ALLOW[rel]}
    relevant = {s for s,k in valid}
    seen, index, sections = set(), {}, {}
    current = None
    for i, line in enumerate(lines):
        body = line.rstrip(b'\r\n')
        inactive = body.startswith(OFF)
        if inactive:
            body = body[len(OFF):]
        sm = SECTION.match(body)
        if sm and not inactive:
            current = sm[1].decode('latin1').strip().lower()
            if current in relevant and current in seen:
                raise ValueError(f'Duplicate section in {rel}: {current}')
            seen.add(current)
            sections[current] = i
            continue
        if body.lstrip().startswith(b'['):
            raise ValueError(f'Malformed section in {rel}:{i+1}')
        row = OPTION.match(body)
        if row and current in relevant:
            key = row[2].decode('latin1').strip().lower()
            entry = valid.get((current,key))
            if entry is None:
                continue
            if entry in index:
                raise ValueError(f'Duplicate/ambiguous key in {rel}: {entry}')
            index[entry] = (i,row[1],row[3],row[4]+line[len(line.rstrip(b'\r\n')):],inactive)
    return bom,lines,sections,index


def project(data, rel):
    index = _parse(data or b'', rel)[3]
    return {entry: (None if entry not in index or index[entry][4] else index[entry][2])
            for entry in ALLOW[rel]}


def render(data, rel, desired):
    bom, lines, sections, index = _parse(data or b'',rel)
    sep = next(iter(re.findall(rb'\r*\n', (data or b'')[:4096])), b'\r\n')
    missing = {}
    for field in ALLOW[rel]:
        value = desired[field]
        if field in index:
            i, prefix, old, trailer, inactive = index[field]
            if value is None:
                if not inactive:
                    lines[i] = OFF + lines[i]
            else:
                lines[i] = prefix + value + trailer
        elif value is not None:
            sec, key = field
            missing.setdefault(sec, []).append(key.encode()+b'='+value+sep)
    for sec, new_rows in missing.items():
        i = sections.get(sec.lower())
        if i is None:
            lines.append(b'[' + sec.encode() + b']' + sep)
            i = len(lines)-1
            if i and not lines[i-1].endswith(b'\n'):
                lines[i-1] += sep
        if not lines[i].endswith(b'\n'):
            lines[i] += sep
        lines[i] += b''.join(new_rows)
    rendered = bom + b''.join(lines)
    if project(rendered,rel) != desired:
        raise ValueError(f'Post-render verification failed: {rel}')
    return rendered if data is not None or rendered else None


def default_presets(profile):
    local = Path(profile).parent/'balance_presets'
    return local if local.is_dir() else Path(__file__).resolve().parent.parent/'balance_presets'


def read_projection(directory):
    return {rel: project(_bytes(_path(directory,rel)),rel) for rel in ALLOW}


def validate(expected, name):
    if name not in (BASE, REWORK):
        raise ValueError(f'Unsupported preset {name}')
    vector = []
    for rel,keys in ALLOW.items():
        for key,opt in keys.items():
            value = expected[rel][key]
            if opt and name == BASE:
                if value is not None:
                    raise ValueError(f'Unexpected baseline override {rel} {key}')
                continue
            if key[0]=='TOWNDEMAND':
                grammar = rb'\d+\*\d+(?:\.\d+)?(?:\|\d+\*\d+(?:\.\d+)?)*'
            elif key[0]=='skills' and not key[1].startswith('SkillBase'):
                grammar = rb'[special]\d+(?:\|[special]\d+)*'
            elif key[1]=='melee_range_anim_codes':
                grammar = rb'0x[0-9a-fA-F]+(?:,0x[0-9a-fA-F]+)*'
            elif key[1] in ('called_int_req','no_bonus_weapon_pids','emp_effect_armor_pids',
                             'duplet_fix_pids','melee_range_exclude_pids','destroy_weapon_list',
                             'reduce_ammo_percent','reduce_drugs_pids') or key[0]=='EXPLOSIVES':
                grammar = rb'\d+(?:,\d+)*'
            else:
                grammar = rb'-?\d+(?:\.\d+)?'
            if not value or len(value)>1024 or not re.fullmatch(grammar,value):
                raise ValueError(f'Missing/invalid {name} field {rel} {key}')
            vector.append(value.decode())
    if name == BASE and tuple(vector) != BASE_VECTOR:
        raise ValueError('Baseline values do not match the reviewed baseline')
    if name == REWORK and expected['mods/rpg_balance_2026.ini']['General','Enabled'] != b'1':
        raise ValueError('Incomplete or disabled rework preset')
    return expected


def reference(presets, name):
    if name not in (BASE,REWORK):
        raise ValueError('Explicit baseline_verified or rework_2026 required')
    source = _path(presets,name)
    if not source.is_dir():
        raise FileNotFoundError(source)
    return validate(read_projection(source), name)


def detect(profile, presets):
    # Old marker files and DAT hashes say nothing about the active INI projection.
    actual = read_projection(profile)
    matches = [name for name in (BASE,REWORK) if actual == reference(presets,name)]
    return matches[0] if len(matches) == 1 else 'custom'


def verify(profile, presets, name):
    expected = reference(presets,name)
    actual = read_projection(profile)
    bad = [f'{rel}:{s}.{k}' for rel in ALLOW for s,k in ALLOW[rel]
           if expected[rel][s,k] != actual[rel][s,k]]
    if bad:
        raise ValueError(f'{name} mismatch: {len(bad)} fields; {bad[:8]}')


def _require_stopped():
    if os.name != 'nt':
        raise RuntimeError('Writes require the Windows process guard')
    exe = Path(os.environ['SystemRoot'])/'System32/tasklist.exe'
    proc = subprocess.run([str(exe), '/fo','csv','/nh'], capture_output=True,
                          timeout=15, check=True, creationflags=subprocess.CREATE_NO_WINDOW)
    names = {line.split(b',',1)[0].strip(b'"').lower()
             for line in proc.stdout.splitlines() if line.startswith(b'"')}
    if not names or names & {b'fallout2.exe',b'fallout2-ce.exe',b'dustlight.exe',
                              b'fallout2_nextgen_launcher.exe'}:
        raise RuntimeError('Cannot ensure exclusive access. Close the game and launcher.')


def _replace(path, data):
    fd, filename = tempfile.mkstemp(prefix='.h4-', suffix='.tmp', dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(filename,path)
    finally:
        Path(filename).unlink(missing_ok=True)


def transaction(root, changes, check):
    """Single writer, replace each file on volume, read it back, roll back on any failure."""
    if not changes:
        check()
        return
    _require_stopped()
    lock = _path(root,'.h4-switch.lock')
    with lock.open('xb') as locked:
        locked.write(str(os.getpid()).encode('ascii'))
    changed = []
    try:
        parent = _path(root.parent,'_balance_backups')
        parent.mkdir(exist_ok=True)
        backup = Path(tempfile.mkdtemp(prefix=time.strftime('%Y%m%d-%H%M%S-'), dir=parent))
        print('Backup (only changed files):',backup)
        for rel,(before,after) in changes.items():
            path = _path(root,rel)
            if _bytes(path) != before:
                raise RuntimeError(f'Concurrent modification before backup: {rel}')
            if before is not None:
                dest = _path(backup,rel)
                dest.parent.mkdir(parents=True,exist_ok=True)
                _replace(dest,before)
                if dest.read_bytes() != before:
                    raise RuntimeError(f'Invalid backup: {rel}')
        _require_stopped()
        for rel,(before,after) in changes.items():
            path = _path(root,rel)
            if _bytes(path) != before or not path.parent.is_dir():
                raise RuntimeError(f'Unexpected state before replace: {rel}')
            changed.append(rel)
            _replace(path,after)
            if _bytes(path) != after:
                raise RuntimeError(f'Post-write mismatch: {rel}')
        check()
        if any(_bytes(_path(root,r)) != new for r,(_,new) in changes.items()):
            raise RuntimeError('Files changed during verification')
    except BaseException as exc:
        incomplete = []
        for rel in reversed(changed):
            before, after = changes[rel]
            try:
                path = _path(root,rel)
                now = _bytes(path)
                if now == before:
                    continue
                if now != after:
                    raise RuntimeError('third-party edit, will not overwrite')
                if before is None:
                    path.unlink()
                else:
                    _replace(path,before)
                if _bytes(path) != before:
                    raise RuntimeError('could not restore original bytes')
            except Exception as error:
                incomplete.append(f'{rel}: {error}')
        if incomplete:
            raise RuntimeError(f'INCOMPLETE rollback: {incomplete}; recover from {backup}') from exc
        print('No partial update; rollback verified for attempted changes:',len(changed))
        raise
    finally:
        lock.unlink(missing_ok=True)


def _digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(profile, presets, command, apply=False):
    profile, presets = Path(profile).absolute(),Path(presets).absolute()
    if profile.name.lower() != 'fallout2_gameplay' or not profile.is_dir():
        raise ValueError('Expected an existing Fallout2_Gameplay, never HD')
    order = _path(profile,'mods/mods_order.txt').read_text('utf-8-sig')
    entries = {line.partition(';')[0].strip().lower() for line in order.split('\n')}
    if not {'rpu_y_ecco.dat','ecco_top_compat.dat'} <= entries:
        raise ValueError('Gameplay EcCo layers missing')
    if command == 'status':
        active = detect(profile,presets)
        print('INI preset:',active)
        return active != 'custom'
    snapshot = command == 'save_rework'
    name = REWORK if snapshot else command
    root = _path(presets,name) if snapshot else profile
    if profile == _path(presets,name) or not root.is_dir():
        raise ValueError('Expected distinct profile and existing preset roots')
    expected = validate(read_projection(profile),REWORK) if snapshot else reference(presets,name)
    changes, changed_keys = {}, 0
    print('Snapshot' if snapshot else 'Switch',name,'->',root)
    for rel,keys in ALLOW.items():
        data = _bytes(_path(root,rel))
        old = project(data,rel)
        for field in keys:
            a,b = old[field],expected[rel][field]
            if a != b:
                print(f' {rel} [{field[0]}] {field[1]}: {a!r} -> {b!r}')
                changed_keys += 1
        new = render(data,rel,expected[rel])
        if new != data:
            changes[rel] = (data,new)
    if snapshot:
        data = _bytes(_path(profile,QOL))
        old = _bytes(_path(root,QOL))
        if data is not None and data != old:
            if not data or b'\x00' in data or b'[settings]' not in data.lower():
                raise ValueError('Invalid QoL snapshot')
            changes[QOL] = (old,data)
            print(' Snapshot only:',QOL)
    print(f'{changed_keys} balance keys, {len(changes)} files; None = deactivate override')
    if not apply:
        print('DRY-RUN: no writes; use --apply only after review.')
        return True
    protected = {rel:_digest(_path(profile,rel)) for rel in PROTECTED}

    def check():
        if reference(presets,name) != expected:
            raise RuntimeError('Reference changed while switching')
        verify(profile,presets,name)
        if __package__:
            from .deep_balance_audit import audit_profile_balance
        else:
            from deep_balance_audit import audit_profile_balance
        errors = audit_profile_balance('Gameplay',str(profile),preset=name,presets_dir=presets)
        if errors:
            raise ValueError(f'Balance audit failed: {errors}')
        if any(_digest(_path(profile,r)) != h for r,h in protected.items()):
            raise RuntimeError('Protected DAT, order or drug configuration changed externally')

    transaction(root,changes,check)
    print('Verified:',name,'(INI projection only, no archived scripts or interface settings restored)')
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=['baseline','rework',BASE,REWORK,'save_rework','status'],
                        nargs='?',default='status')
    parser.add_argument('--profile',type=Path,default=LIVE)
    parser.add_argument('--presets',type=Path,help='Directory containing both reviewed templates')
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--dry-run',action='store_true',help='Show key diff without writes (default)')
    modes.add_argument('--apply',action='store_true',help='Commit reviewed INI changes transactionally')
    args=parser.parse_args()
    action={'baseline':BASE,'rework':REWORK}.get(args.action,args.action)
    try:
        return 0 if run(args.profile,args.presets or default_presets(args.profile),action,args.apply) else 1
    except Exception as exc:
        print(f'[FAIL] {exc}',file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
