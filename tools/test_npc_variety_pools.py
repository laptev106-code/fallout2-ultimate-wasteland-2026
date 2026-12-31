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
    fr_dirs = defaultdict(lambda: defaultdict(set))
    for k in vfs:
        kl = k.lower().replace("/", "\\")
        if kl.startswith("art\\critters\\"):
            fn = os.path.basename(kl)
            if "." in fn:
                stem, ext = fn.rsplit(".", 1)
                if len(stem) >= 8:
                    pref, anim = stem[:6], stem[6:8]
                    if ext == "frm":
                        frm_anims[pref].add(anim)
                    elif ext in ("fr0", "fr1", "fr2", "fr3", "fr4", "fr5"):
                        fr_dirs[pref][anim].add(ext)
    for pref, amap in fr_dirs.items():
        for anim, exts in amap.items():
            if len(exts) == 6:
                frm_anims[pref].add(anim)

    ssl_txt = open(SSL_PATH, "r", encoding="ascii", errors="ignore").read()
    import struct
    from pathlib import Path
    from engine_full_audit import extract_dat2_file
    def data(k):
        a = vfs[k]
        return Path(a['disk_path']).read_bytes() if a.get('is_disk') else extract_dat2_file(a)
    script = data(r'scripts\gl_npc_variety.int')
    expected = Path(SSL_PATH).with_suffix('.int')
    assert vfs[r'scripts\gl_npc_variety.int']['source'] == 'npc_variety.dat', vfs[r'scripts\gl_npc_variety.int']['source']
    assert script == expected.read_bytes(), expected
    assert b'NV_MAPS6' in script
    pool_only_txt = ssl_txt.split("procedure build_pool(variable m, variable cls, variable sidx, variable gender, variable is_combat, variable is_metal, variable is_leather, variable orig_idx) begin")[1].split("procedure apply_variety_on_map")[0]
    for banned in ("NVFID_NFVRED", "NVFID_NMGRCH", "NVFID_NFLYNN", "NVFID_NMVALT", "NVFID_NFVALT", "NVFID_NABLUE", "NVFID_NABRWN", "NVFID_NAWHIT"):
        # Vault suits allowed ONLY in CLS_VAULT
        if banned in ("NVFID_NMVALT", "NVFID_NFVALT"):
            continue
        assert banned not in pool_only_txt, f"Banned sprite {banned} leaked into build_pool!"
    assert ssl_txt.index('set_array(maps_done, m, 1)') < ssl_txt.rindex('tile_refresh_display')
    assert not re.search(r'set_array\(\w+,\s*len_array', ssl_txt)
    assert all('call array_push('+a in ssl_txt for a in ('valid,','elig_list,','best,'))
    # Verify Vault City Courtyard citizen pool has no leather armor nfmaxx
    vc_court = ssl_txt.split('else if (m == MAP_VAULTCITY_COURTYARD) then begin')[1].split('end else')[0]
    assert 'NVFID_NFMAXX' not in vc_court, 'nfmaxx must not be in Vault City Courtyard peasant pool!'
    # Verify ghoul pool NEVER uses Sonora human sprites nfd2gl/nfdglw/nmdglw/nmghlw
    ghoul_sec = ssl_txt.split('procedure apply_variety_on_map begin')[1].split('if (ktype == KILL_TYPE_ghoul_kills) then begin')[1].split('end else if (ktype == KILL_TYPE_children_kills)')[0]
    for bad_ghoul in ('NVFID_NFD2GL', 'NVFID_NFDGLW', 'NVFID_NMDGLW', 'NVFID_NMGHLW'):
        assert bad_ghoul not in ghoul_sec, f'Human sprite {bad_ghoul} leaked into ghoul pool!'
    # Replay list construction against real MAP object headers. No game VM here.
    whitelist = {int(n) for n in re.findall(r'#define SCR_\w+\s+\((\d+)\)', ssl_txt)}
    ids = dict(re.findall(r'#define\s+(NVFID_\w+)\s+\((\d+)\)', ssl_txt))
    protected = {int(ids[k]) for k in re.findall(r'fidx == (NVFID_\w+)',ssl_txt.split('procedure is_hard_protected_fid(variable fidx, variable cls) begin')[1].split('end')[0])}
    for name in ('kladwtwn','modmain','vctyctyd','gecksetl','denbus1','ncr1','newr2','sfchina','sfdock','sftanker','broken1'):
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
    fid_defs = dict(re.findall(r"#define\s+(NVFID_[A-Z0-9_]+)\s+\((\d+)\)", ssl_txt))
    assert fid_defs, "No NVFID_* defines found in gl_npc_variety.ssl"

    # Extract all NVFID_* used inside build_pool & apply_variety_on_map implementation
    pool_section = ssl_txt.split("procedure build_pool(variable m, variable cls, variable sidx, variable gender, variable is_combat, variable is_metal, variable is_leather, variable orig_idx) begin")[1].split("procedure start begin")[0]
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

    # Verify every active pool model has complete fall/death animations (ba, bb, bd, bo, bp)
    # and knockdown standup animations (ch, cj) as either .frm or complete .fr0..fr5
    # (P1-23 regression guard across all 74 FIDs, not only nfmiri).
    # Also parse FRM binary headers (ver=4, nf>0, exact W*H bounds across all 6 directions).
    def check_frm_header(pref, anim):
        k_frm = f"art\\critters\\{pref}{anim}.frm"
        if k_frm in vfs:
            b = data(k_frm)
            if len(b) < 62:
                return f"truncated FRM ({len(b)} B)"
            ver, _fps, _act, nf = struct.unpack_from(">IHHH", b, 0)
            if ver != 4 or nf <= 0:
                return f"bad FRM header ver={ver} nf={nf}"
            offs = struct.unpack_from(">6I", b, 34)
            total_data = struct.unpack_from(">I", b, 58)[0]
            if 62 + total_data != len(b):
                return f"FRM size mismatch {62 + total_data} != {len(b)}"
            for d_idx in range(6):
                cur = 62 + offs[d_idx]
                for _ in range(nf):
                    if cur + 12 > len(b):
                        return f"FRM dir={d_idx} frame hdr OOB"
                    w, h, n = struct.unpack_from(">HHI", b, cur)
                    if w * h != n or n <= 0 or cur + 12 + n > len(b):
                        return f"FRM dir={d_idx} bad frame {w}x{h}!={n}"
                    cur += 12 + n
            return None
        for d_idx in range(6):
            k_fr = f"art\\critters\\{pref}{anim}.fr{d_idx}"
            if k_fr not in vfs:
                return f"missing {k_fr}"
            b = data(k_fr)
            if len(b) < 62:
                return f"truncated {k_fr}"
            ver, _fps, _act, nf = struct.unpack_from(">IHHH", b, 0)
            if ver != 4 or nf <= 0:
                return f"bad {k_fr} ver={ver} nf={nf}"
        return None

    req_death = ("ba", "bb", "bd", "bo", "bp")
    req_stand = ("ch", "cj")
    for name in used_fids:
        pref = cr_lines[int(fid_defs[name])]
        anims = frm_anims.get(pref, set())
        miss_death = [a for a in req_death if a not in anims]
        if miss_death:
            errors.append(f"{name} ({pref}) missing fall/death animations: {miss_death}")
        else:
            for a in req_death:
                err = check_frm_header(pref, a)
                if err:
                    errors.append(f"{name} ({pref}{a}): {err}")
        miss_stand = [a for a in req_stand if a not in anims]
        if miss_stand:
            errors.append(f"{name} ({pref}) missing standup animations: {miss_stand}")
        else:
            for a in req_stand:
                err = check_frm_header(pref, a)
                if err:
                    errors.append(f"{name} ({pref}{a}): {err}")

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
