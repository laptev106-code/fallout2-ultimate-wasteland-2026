#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Integrity test for gl_npc_variety pools in Fallout2_Gameplay VFS.
Verifies that every FID referenced in gl_npc_variety.ssl exists in critters.lst,
has valid base aa.frm, and supports expected combat animations for its pool.
"""

import argparse
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from engine_full_audit import read_dat2_directory, build_profile_vfs, read_vfs_text

PROFILE = r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"
SSL_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "standalone_mods", "npc_variety", "scripts", "gl_npc_variety.ssl")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", default=PROFILE)
    args = parser.parse_args()
    profile_dir = args.profile

    vfs = {}
    for base_dat in ["master.dat", "critter.dat"]:
        p = os.path.join(profile_dir, base_dat)
        if os.path.isfile(p):
            vfs.update(read_dat2_directory(p))
    mod_vfs, _, _, _ = build_profile_vfs(profile_dir)
    vfs.update(mod_vfs)

    assert r"scripts\gl_npc_variety.int" in vfs, "gl_npc_variety.int missing from Gameplay VFS!"
    assert os.path.isfile(os.path.join(profile_dir, "mods", "npc_variety.ini")), "npc_variety.ini missing from Gameplay/mods!"

    txt, _ = read_vfs_text(vfs[r"art\critters\critters.lst"])
    cr_lines = [l.strip().split(",")[0].strip().lower() for l in txt.splitlines() if l.strip()]

    frm_anims = defaultdict(set)
    for k in vfs:
        if k.startswith("art\\critters\\") and k.endswith(".frm"):
            fn = os.path.basename(k)[:-4]
            if len(fn) >= 8:
                frm_anims[fn[:6]].add(fn[6:8])

    ssl_txt = open(SSL_PATH, "r", encoding="ascii", errors="ignore").read()
    import struct
    from pathlib import Path
    from engine_full_audit import extract_dat2_file
    def data(k):
        a = vfs[k]
        return Path(a['disk_path']).read_bytes() if a.get('is_disk') else extract_dat2_file(a)
    script = data(r'scripts\gl_npc_variety.int')
    expected = Path(SSL_PATH).with_suffix('.int')
    turn07 = vfs[r'scripts\gl_npc_variety.int']['source'] == 'turn07_gameplay_fixes.dat'
    if turn07:
        # The Turn07 overlay supersedes the standalone NV5 script.
        overlay = Path(__file__).resolve().parents[1] / 'Agent_Bridge' / 'Turn07' / 'Mods'
        expected = overlay / 'overlay' / 'scripts' / expected.name
        ssl_txt = (overlay / 'src' / 'gl_npc_variety.ssl').read_text(encoding='ascii', errors='ignore')
    assert script == expected.read_bytes(), expected
    assert b'NV_MAPS5' in script and b'\x82\x32' in script
    pool_only_txt = ssl_txt.split("procedure build_pool(variable m, variable cls, variable gender, variable is_leather) begin")[1].split("procedure apply_variety_on_map")[0]
    for banned in ("NVFID_NFVRED", "NVFID_NMGRCH", "NVFID_NFLYNN", "NVFID_NMVALT", "NVFID_NFVALT", "NVFID_NABLUE", "NVFID_NABRWN", "NVFID_NAWHIT"):
        assert banned not in pool_only_txt, f"Banned sprite {banned} leaked into build_pool!"
    assert ssl_txt.index('set_array(maps_done, m, 1)') > ssl_txt.index('art_change_fid_num(cr,')
    assert not re.search(r'set_array\(\w+,\s*len_array', ssl_txt)
    assert ssl_txt.count('call array_push(arr,') == 6
    assert all('call array_push('+a in ssl_txt for a in ('valid,','elig_list,'))
    # Replay list construction against real MAP object headers. No game VM here.
    whitelist = {int(n) for n in re.findall(r'#define SCR_\w+\s+\((\d+)\)', ssl_txt)}
    ids = dict(re.findall(r'#define\s+(NVFID_\w+)\s+\((\d+)\)', ssl_txt))
    protected = {int(ids[k]) for k in re.findall(r'fidx == (NVFID_\w+)',ssl_txt.split('procedure is_protected_fid(variable fidx) begin')[1].split('end')[0])}
    pool = [int(ids[k]) for k in re.findall(r'NVFID_\w+',ssl_txt.split('else if (m == MAP_VAULTCITY_COURTYARD) then begin')[1].split('end else')[0])]
    if turn07:
        expected_names = "NMPEAS NMBPEA NMBSNP NMOLDD NMBRLP NFPEAS NFTRMP NFBRLP NFMAXX"
        assert pool == [int(ids["NVFID_" + name]) for name in expected_names.split()]
        assert len(set(pool[:5])) == 5 and len(set(pool[5:])) == 4
    else:
        assert len(pool) == 12
    for name in ('kladwtwn','modmain','vctyctyd','gecksetl','denbus1'):
        b = data('maps\\'+name+'.map')
        eligible = []
        for hit in re.finditer(rb'\x01\x00[\x00-\x0f].', b, re.S):
            off = hit.start()-44
            if off<0 or off+72>len(b): continue
            v = struct.unpack_from('>18i',b,off)
            if (v[8]>>24)&15 != 1 or not 0<=v[1]<40000 or not 0<=v[10]<3 or not 0<=v[7]<6: continue
            if v[17] in whitelist and v[8]&4095 not in protected:
                eligible.append(v[8]&4095)
        print('[MAP] whitelist/FID candidates', name, len(eligible))
        assert eligible, name
        if name=='vctyctyd':
            assert len(eligible)==12 and all(any(y!=x for y in pool) for x in eligible)
    fid_defs = dict(re.findall(r"#define\s+(NVFID_[A-Z0-9_]+)\s+\((\d+)\)", ssl_txt))
    assert fid_defs, "No NVFID_* defines found in gl_npc_variety.ssl"

    # Extract all NVFID_* used inside build_pool & apply_variety_on_map implementation
    pool_section = ssl_txt.split("procedure build_pool(variable m, variable cls, variable gender, variable is_leather) begin")[1].split("procedure start begin")[0]
    used_fids = sorted(set(re.findall(r"\bNVFID_[A-Z0-9_]+\b", pool_section)))
    assert len(used_fids) >= 20, f"Expected >= 20 FIDs in build_pool, got {len(used_fids)}"

    errors = []
    for name in used_fids:
        idx = int(fid_defs[name])
        if idx < 0 or idx >= len(cr_lines):
            errors.append(f"{name} ({idx}) out of critters.lst bounds ({len(cr_lines)})")
            continue
        pref = cr_lines[idx]
        expected_pref = name[6:].lower()
        if pref != expected_pref:
            errors.append(f"{name} ({idx}) maps to '{pref}', expected '{expected_pref}'")
            continue
        anims = frm_anims.get(pref, set())
        if "aa" not in anims:
            errors.append(f"{name} ({pref}) missing base aa.frm")

    # Verify leather / guard / raider pools have at least pistol or melee animations
    for name in used_fids:
        pref = cr_lines[int(fid_defs[name])]
        if pref in ("nmlthr", "hmlthr", "nmmaxx", "hmmaxx", "nmcana", "nmkrom", "nmrgng", "nmgang", "nmcopp", "hflthr", "hfmaxx", "nfmaxx", "hfmidf"):
            anims = frm_anims[pref]
            has_combat = any(f"{c}a" in anims for c in ("d", "e", "f", "g", "h", "i", "j"))
            if not has_combat:
                errors.append(f"Combat/armor model {name} ({pref}) has no weapon animations!")

    if errors:
        for e in errors:
            print(f"[FAIL] {e}")
        sys.exit(1)

    print(f"[PASS] Verified {len(used_fids)} pool FIDs in critters.lst and VFS FRMs (0 errors).")

if __name__ == "__main__":
    main()
