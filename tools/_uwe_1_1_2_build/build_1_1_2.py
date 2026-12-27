#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UWE 1.1.2 Candidate Single-Transaction Atomic Builder & Artifact Sync (Pass 3).
- ONE transaction covers ALL outputs together:
    * active E: DATs (combat_ballistics.dat, ecco_top_compat.dat, party_equip.dat)
    * synced workspace INTs & party_equip dist DAT
    * candidate_1_1_2 DAT copies
    * candidate_1_1_2/artifact_map.json
    * saved compiler outputs inside WORK/
- Pre-flight check rejects unexpected foreign modifications on E: before overwriting from D:.
- If ANY swap or post-verification fails, EVERY replaced original is restored and
  newly created outputs are deleted. If restoration itself fails, backups are preserved
  (NOT deleted in finally) and paths are printed clearly.
- --self-test-rollback exercises the EXACT same deploy_transaction() on synthetic files
  across 7 scenarios (mirror fail, candidate fail, manifest fail, post-verify fail,
  previously absent file, full success, rollback-failure backup preservation).
- Never launches the game; never touches D:, RC195, HD, saves, E: qa_medicine, or frozen CB dist A.
"""
import argparse
import hashlib
import json
import os
import pathlib
import shutil
import struct
import subprocess
import tempfile
import zlib

PROJ = pathlib.Path(r"E:\FALLOUT Ult pjt")
TOOLS = PROJ / "tools"
COMPILER = str(TOOLS / "compile.exe")
D_MODS = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay\mods")
E_GAME = pathlib.Path(r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay")
E_MODS = E_GAME / "mods"
WORK = TOOLS / "_uwe_1_1_2_build"
CAND_DIR = WORK / "candidate_1_1_2"

FROZEN_CB_DIST_A = "5b3062fd8d4656203bc31824890aad0e2bfb25b335ec1e0d06bc87232fe78429"
EXPECTED_QA_MED_E = "9ed82557a2592a8003c606ad39aa5506c1ca9cb225f23e2f196d9b9bcdc973a7"
EXPECTED_QA_MED_D = "2d45959e70267da0efcd9d75010b9ad352f127c957f5477f0333f86a186c7644"

# Approved input states for E: DATs, including verified rebuilds.
APPROVED_E_STATES = {
    "combat_ballistics.dat": {
        "5b3062fd8d4656203bc31824890aad0e2bfb25b335ec1e0d06bc87232fe78429",  # D:/RC195
        "2a00eb27abc7abc24208dbb163bd0dcc17d4d51e8692f0c24186de9a683fd8e4",  # pass 1
        "239980cc42e8873ddf9babcbd7d32af6a1e911f8ebde3fedc20319b7c8b2887a",  # pass 2
    },
    "ecco_top_compat.dat": {
        "3d1f37b88171983cf1b3ab0052619e0979588ddf0f191f493d0d633946384ab4",  # D:/RC195
        "4f2671aabb23792e48cfd3ef4d422125522184bf78a8d36bc7ecd1962f0b5cdc",  # pass 1
        "2dca12d368927642d74048807aa7c15eb2a8de0128ac46b824c9e68f6d88539c",  # pass 2
        "2f0440523b2eae8c1f3252ee0430981e92163db82c31712e3f046679fa3c2f98",  # pass 3
    },
    "party_equip.dat": {
        "daba93fbb0c32a29d46e7e6fb1355649eec10c527987d718a3b4ec94851d5492",  # D:/RC195
        "96b5fb5f991f4eb14f7a0015325ac1a513e87ef728f447c09de892aaffcaf31e",  # pass 1 & 2
    },
}


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def sha256_file(p):
    return sha256_bytes(pathlib.Path(p).read_bytes())


def read_dat2_entries(dat_path):
    out = []
    seen = set()
    with open(dat_path, "rb") as f:
        f.seek(0, 2)
        fsize = f.tell()
        f.seek(-8, 2)
        dir_size, total_size = struct.unpack("<II", f.read(8))
        assert total_size == fsize, f"DAT2 total_size mismatch: {total_size} != {fsize}"
        f.seek(total_size - 8 - dir_size)
        count = struct.unpack("<I", f.read(4))[0]
        entries = []
        for _ in range(count):
            name_len = struct.unpack("<I", f.read(4))[0]
            name = f.read(name_len).decode("ascii")
            comp_flag, uncomp_sz, comp_sz, offset = struct.unpack("<BIII", f.read(13))
            kl = name.lower()
            assert kl not in seen, f"Duplicate DAT2 entry: {name}"
            seen.add(kl)
            entries.append((name, comp_flag, uncomp_sz, comp_sz, offset))
        for name, comp_flag, uncomp_sz, comp_sz, offset in entries:
            f.seek(offset)
            raw = f.read(comp_sz if comp_flag else uncomp_sz)
            data = zlib.decompress(raw) if comp_flag else raw
            assert len(data) == uncomp_sz, f"Uncompressed size mismatch: {name}"
            out.append((name, data))
    return out


def pack_dat2_verified(entries_dict, out_tmp_path, base_dat_path, allowed_changed):
    items = sorted(entries_dict.items(), key=lambda kv: (kv[0].lower(), kv[0]))
    seen = set()
    for name, _ in items:
        kl = name.lower()
        assert kl not in seen, f"Duplicate key before pack: {name}"
        seen.add(kl)

    out_tmp_path = pathlib.Path(out_tmp_path)
    out_tmp_path.parent.mkdir(parents=True, exist_ok=True)
    recs = []
    with open(out_tmp_path, "wb") as f:
        for name, raw in items:
            comp = zlib.compress(raw)
            off = f.tell()
            f.write(comp)
            recs.append((name, len(raw), len(comp), off))
        dstart = f.tell()
        f.write(struct.pack("<I", len(recs)))
        for name, usz, csz, off in recs:
            nb = name.encode("ascii")
            f.write(struct.pack("<I", len(nb)))
            f.write(nb)
            f.write(struct.pack("<BIII", 1, usz, csz, off))
        dend = f.tell()
        f.write(struct.pack("<II", dend - dstart, dend + 8))
        f.flush()
        os.fsync(f.fileno())

    rt = read_dat2_entries(out_tmp_path)
    assert [n for n, _ in rt] == [n for n, _ in items], "DAT2 sort order round-trip failed"
    rt_map = {n.lower(): d for n, d in rt}
    for n, d in items:
        assert rt_map[n.lower()] == d, f"DAT2 byte mismatch on {n}"

    base_map = {n.lower(): d for n, d in read_dat2_entries(base_dat_path)}
    assert set(base_map.keys()) == set(rt_map.keys()), f"Entry set changed vs base: {set(base_map) ^ set(rt_map)}"
    changed = sorted(k for k in base_map if base_map[k] != rt_map[k])
    allowed_low = sorted(x.lower() for x in allowed_changed)
    assert changed == allowed_low, f"Changed entries mismatch! got={changed}, expected={allowed_low}"
    return len(rt), changed, sha256_file(out_tmp_path)


def deploy_transaction(swaps, post_verify=None, fail_at_index=None, fail_post_verify=False, _restore_fn=None):
    """Single atomic transaction covering ALL files in swaps: list of (staged_tmp, final_dst).
    - Creates in-volume backup for every existing dst before the FIRST swap.
    - Tracks newly created dsts (existed=False) so rollback deletes them cleanly.
    - Runs post_verify() while backups are still alive; failure rolls back the ENTIRE set.
    - If rollback itself fails, preserves ALL surviving backups (never deletes in finally) and raises.
    """
    pid = os.getpid()
    restore_fn = _restore_fn or os.replace
    records = []   # (idx, bak_or_None, dst, existed)
    replaced = []  # subset of records already replaced
    rollback_failed = False
    surviving_backups = []
    try:
        # Prepare & back up ALL targets BEFORE first swap
        for idx, (tmp_src, dst) in enumerate(swaps):
            tmp_src = pathlib.Path(tmp_src)
            dst = pathlib.Path(dst)
            assert tmp_src.exists(), f"Missing staged source: {tmp_src}"
            dst.parent.mkdir(parents=True, exist_ok=True)
            if dst.exists():
                bak = dst.parent / f".uwe112_bak_{pid}_{idx}_{dst.name}"
                shutil.copy2(dst, bak)
                records.append((idx, bak, dst, True))
            else:
                records.append((idx, None, dst, False))

        # Apply ALL swaps
        for idx, (tmp_src, dst) in enumerate(swaps):
            if fail_at_index is not None and idx == fail_at_index:
                raise RuntimeError(f"Injected failure at swap index {idx} ({dst})")
            os.replace(str(tmp_src), str(dst))
            replaced.append(records[idx])

        # Verify ENTIRE installed set while backups are still held
        if fail_post_verify:
            raise RuntimeError("Injected post_verify failure")
        if post_verify is not None:
            post_verify()
    except Exception as exc:
        rb_errors = []
        for idx, bak, dst, existed in reversed(replaced):
            try:
                if existed and bak is not None:
                    restore_fn(str(bak), str(dst))
                elif not existed and dst.exists():
                    dst.unlink()
            except Exception as rexc:
                rollback_failed = True
                rb_errors.append((str(dst), str(bak), repr(rexc)))
                if bak is not None and bak.exists():
                    surviving_backups.append(str(bak))
        if rollback_failed:
            for _, bak, _, _ in records:
                if bak is not None and bak.exists() and str(bak) not in surviving_backups:
                    surviving_backups.append(str(bak))
            raise RuntimeError(
                f"TRANSACTION FAILED ({exc}) AND ROLLBACK INCOMPLETE! "
                f"Errors={rb_errors}; PRESERVED BACKUPS={surviving_backups}"
            ) from exc
        raise
    finally:
        if not rollback_failed:
            for _, bak, _, _ in records:
                if bak is not None and bak.exists():
                    bak.unlink()
            for tmp_src, _ in swaps:
                p = pathlib.Path(tmp_src)
                if p.exists():
                    p.unlink()


def self_test_rollback():
    """Tests 7 synthetic scenarios using the EXACT same deploy_transaction() function."""
    def make_case(td, include_new=False):
        names = [
            ("e_dat.dat", b"OLD_E_DAT"),
            ("ws_mirror.int", b"OLD_WS_INT"),
            ("cand_copy.dat", b"OLD_CAND"),
            ("artifact_map.json", b"OLD_MANIFEST"),
        ]
        if include_new:
            names.append(("newly_added.dat", None))
        swaps = []
        old_state = {}
        new_state = {}
        for i, (nm, orig) in enumerate(names):
            dst = td / nm
            tmp = td / f".tmp_{i}_{nm}"
            nb = f"NEW_{nm}".encode("ascii")
            if orig is not None:
                dst.write_bytes(orig)
            tmp.write_bytes(nb)
            swaps.append((tmp, dst))
            old_state[dst] = orig
            new_state[dst] = nb
        return swaps, old_state, new_state

    def assert_state(state, label):
        for dst, exp in state.items():
            if exp is None:
                assert not dst.exists(), f"{label}: newly added {dst.name} should not exist"
            else:
                assert dst.exists() and dst.read_bytes() == exp, f"{label}: {dst.name} mismatch"

    def assert_clean(td, label):
        leftovers = [p.name for p in td.iterdir() if p.name.startswith((".tmp_", ".uwe112_bak_"))]
        assert not leftovers, f"{label}: leftover temps/baks {leftovers}"

    # Cases 1-4: fail at mirror (1), candidate (2), manifest (3), post_verify
    for label, f_idx, f_post in [
        ("fail_mirror_after_E", 1, False),
        ("fail_candidate_copy", 2, False),
        ("fail_manifest", 3, False),
        ("fail_post_verify", None, True),
    ]:
        td = pathlib.Path(tempfile.mkdtemp(prefix=f"uwe112_{label}_"))
        try:
            swaps, old_s, _ = make_case(td, include_new=False)
            raised = False
            try:
                deploy_transaction(swaps, fail_at_index=f_idx, fail_post_verify=f_post)
            except RuntimeError:
                raised = True
            assert raised, f"{label}: expected failure"
            assert_state(old_s, label)
            assert_clean(td, label)
            print(f"  [PASS] {label}: entire set reverted to old, 0 leftovers")
        finally:
            shutil.rmtree(td, ignore_errors=True)

    # Case 5: previously absent file created then rolled back at post_verify
    td = pathlib.Path(tempfile.mkdtemp(prefix="uwe112_newfile_rb_"))
    try:
        swaps, old_s, _ = make_case(td, include_new=True)
        raised = False
        try:
            deploy_transaction(swaps, fail_post_verify=True)
        except RuntimeError:
            raised = True
        assert raised
        assert_state(old_s, "newfile_rb")
        assert_clean(td, "newfile_rb")
        print("  [PASS] fail_with_new_file: existing reverted, newly created deleted, 0 leftovers")
    finally:
        shutil.rmtree(td, ignore_errors=True)

    # Case 6: full success (all new including previously absent file)
    td = pathlib.Path(tempfile.mkdtemp(prefix="uwe112_success_"))
    try:
        swaps, _, new_s = make_case(td, include_new=True)
        verified = []
        deploy_transaction(swaps, post_verify=lambda: verified.append(True))
        assert verified == [True]
        assert_state(new_s, "full_success")
        assert_clean(td, "full_success")
        print("  [PASS] full_success: entire set updated (incl. new file), 0 leftovers")
    finally:
        shutil.rmtree(td, ignore_errors=True)

    # Case 7: rollback failure MUST preserve backups (not delete in finally!)
    td = pathlib.Path(tempfile.mkdtemp(prefix="uwe112_rb_fail_"))
    try:
        swaps, _, _ = make_case(td, include_new=False)
        def broken_restore(src, dst):
            raise OSError("Simulated disk failure during restore")
        raised = False
        try:
            deploy_transaction(swaps, fail_at_index=2, _restore_fn=broken_restore)
        except RuntimeError as e:
            raised = "PRESERVED BACKUPS=" in str(e)
        assert raised, "Expected preserved-backups error on broken restore"
        baks = [p.name for p in td.iterdir() if p.name.startswith(".uwe112_bak_")]
        assert len(baks) == 4, f"Expected 4 surviving backups, got {baks}"
        print(f"  [PASS] rollback_failure_preserves_backups: {len(baks)} backups preserved")
    finally:
        shutil.rmtree(td, ignore_errors=True)

    print("SELF_TEST_ROLLBACK: 7/7 PASS")


def compile_ssl(ssl_path, out_int_path, inc_flag):
    ssl_path = pathlib.Path(ssl_path)
    out_int_path = pathlib.Path(out_int_path)
    if out_int_path.exists():
        out_int_path.unlink()
    r = subprocess.run(
        [COMPILER, "-p", "-q", "-s", "-O2", inc_flag, ssl_path.name, "-o", str(out_int_path)],
        cwd=str(ssl_path.parent),
        capture_output=True,
        text=True,
    )
    print(f"--- compile {ssl_path.name} rc={r.returncode} ---")
    if r.stdout.strip():
        print(r.stdout.strip())
    if r.stderr.strip():
        print("STDERR:", r.stderr.strip())
    if r.returncode != 0 or not out_int_path.exists():
        raise RuntimeError(f"Compile failed for {ssl_path.name}")
    return sha256_file(out_int_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--self-test-rollback", action="store_true")
    args = ap.parse_args()
    if args.self_test_rollback:
        self_test_rollback()
        return

    WORK.mkdir(parents=True, exist_ok=True)
    CAND_DIR.mkdir(parents=True, exist_ok=True)
    pid = os.getpid()
    compile_temps = []

    try:
        # 0. Pre-flight guards: read-only D:, frozen CB dist A, E: qa_medicine, NO foreign E: changes!
        d_before = {
            fn: sha256_file(D_MODS / fn)
            for fn in ("combat_ballistics.dat", "ecco_top_compat.dat", "party_equip.dat", "qa_medicine_nagor_revive.dat")
        }
        assert d_before["combat_ballistics.dat"] == FROZEN_CB_DIST_A, "D: combat_ballistics.dat drifted!"
        assert d_before["qa_medicine_nagor_revive.dat"] == EXPECTED_QA_MED_D, "D: qa_medicine drifted!"
        cb_dist_a = PROJ / "standalone_mods" / "combat_ballistics" / "dist" / "combat_ballistics.dat"
        assert sha256_file(cb_dist_a) == FROZEN_CB_DIST_A, "standalone_mods CB dist A is not clean RC195!"
        assert sha256_file(E_MODS / "qa_medicine_nagor_revive.dat") == EXPECTED_QA_MED_E, "E: qa_medicine drifted!"
        for fn, allowed_shas in APPROVED_E_STATES.items():
            cur_sha = sha256_file(E_MODS / fn)
            assert cur_sha in allowed_shas, f"Foreign modification detected on E:{fn} ({cur_sha}); aborting!"

        # 1. Compile all 4 SSLs into temporary compile paths (NOT overwriting saved WORK INTs yet!)
        src_rpg = PROJ / "tools" / "gl_rpg26.ssl"
        src_peq = PROJ / "standalone_mods" / "party_equip" / "scripts" / "gl_party_equip.ssl"
        src_cb = PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_combat_ballistics.ssl"
        src_ct = PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_pbs_critical_table.ssl"

        c_rpg = WORK / f".uwe112_ctmp_{pid}_gl_rpg26.int"
        c_peq = WORK / f".uwe112_ctmp_{pid}_gl_party_equip.int"
        c_cb = WORK / f".uwe112_ctmp_{pid}_gl_combat_ballistics.int"
        c_ct = WORK / f".uwe112_ctmp_{pid}_gl_pbs_critical_table.int"
        compile_temps.extend([c_rpg, c_peq, c_cb, c_ct])

        h_rpg = compile_ssl(src_rpg, c_rpg, r"-I..")
        h_peq = compile_ssl(src_peq, c_peq, r"-I..\..\..\tools\headers")
        h_cb = compile_ssl(src_cb, c_cb, r"-I..\..\..\tools\headers")
        h_ct = compile_ssl(src_ct, c_ct, r"-I..\..\..\tools\headers")

        # 2. Stage DATs on SAME volume as E_MODS and verify round-trip + exact changed-entry lists
        def stage_dat_to(base_dat, replacements, dst_tmp):
            entries = dict(read_dat2_entries(base_dat))
            low_to_orig = {k.lower(): k for k in entries}
            allowed = []
            for rel, fp in replacements.items():
                key = low_to_orig[rel.lower()]
                entries[key] = pathlib.Path(fp).read_bytes()
                allowed.append(rel)
            n_ent, changed, sha = pack_dat2_verified(entries, dst_tmp, base_dat, allowed)
            print(f"STAGED {dst_tmp.name}: {n_ent} entries, changed={changed}, sha={sha[:12]}")
            return n_ent, changed, sha

        def make_tmp_for(dst, src):
            t = dst.parent / f".uwe112_tmp_{pid}_{dst.name}"
            shutil.copy2(src, t)
            compile_temps.append(t)
            return t

        e_tmp_cb = E_MODS / f".uwe112_tmp_{pid}_combat_ballistics.dat"
        e_tmp_ec = E_MODS / f".uwe112_tmp_{pid}_ecco_top_compat.dat"
        e_tmp_peq = E_MODS / f".uwe112_tmp_{pid}_party_equip.dat"
        compile_temps.extend([e_tmp_cb, e_tmp_ec, e_tmp_peq])

        _, ch_cb, sha_cb = stage_dat_to(
            D_MODS / "combat_ballistics.dat",
            {r"scripts\gl_combat_ballistics.int": c_cb, r"scripts\gl_pbs_critical_table.int": c_ct},
            e_tmp_cb,
        )
        _, ch_ec, sha_ec = stage_dat_to(
            D_MODS / "ecco_top_compat.dat",
            {r"scripts\gl_rpg26.int": c_rpg},
            e_tmp_ec,
        )
        _, ch_peq, sha_peq = stage_dat_to(
            D_MODS / "party_equip.dat",
            {r"scripts\gl_party_equip.int": c_peq},
            e_tmp_peq,
        )

        # 3. Pre-stage artifact_map.json with exact precomputed hashes BEFORE the first swap
        amap = {
            "candidate_version": "UWE 1.1.2 (FIX-195 pass 3)",
            "target_profile": str(E_GAME),
            "release_status": "CANDIDATE_NOT_FOR_RELEASE (B4 unverified live; D:/RC195 unchanged)",
            "frozen_release_baseline_A": {
                "path": str(cb_dist_a),
                "sha256": FROZEN_CB_DIST_A,
                "note": "Clean RC195 Model A kept untouched so B4 cannot leak into releases.",
            },
            "isolated_qa_medicine_note": {
                "E_active_with_AG09_AG15_exp": {"path": str(E_MODS / "qa_medicine_nagor_revive.dat"), "sha256": EXPECTED_QA_MED_E},
                "D_RC195_clean_base": {"path": str(D_MODS / "qa_medicine_nagor_revive.dat"), "sha256": EXPECTED_QA_MED_D},
                "note": "Not modified or auto-captured into 1.1.2 clean candidate.",
            },
            "artifacts": [
                {
                    "id": "AG-01",
                    "source_ssl": str(src_rpg),
                    "source_sha256": sha256_file(src_rpg),
                    "compiled_int": str(PROJ / "tools" / "gl_rpg26.int"),
                    "work_int": str(WORK / "gl_rpg26.int"),
                    "int_sha256": h_rpg,
                    "candidate_dat": str(CAND_DIR / "ecco_top_compat.dat"),
                    "active_dat_E": str(E_MODS / "ecco_top_compat.dat"),
                    "dat_sha256": sha_ec,
                    "changed_entries": ch_ec,
                    "vfs_winner": r"scripts\gl_rpg26.int <- ecco_top_compat.dat",
                },
                {
                    "id": "G03",
                    "source_ssl": str(src_peq),
                    "source_sha256": sha256_file(src_peq),
                    "compiled_int": str(PROJ / "standalone_mods" / "party_equip" / "scripts" / "gl_party_equip.int"),
                    "work_int": str(WORK / "gl_party_equip.int"),
                    "int_sha256": h_peq,
                    "dist_dat_mirror": str(PROJ / "standalone_mods" / "party_equip" / "dist" / "party_equip.dat"),
                    "candidate_dat": str(CAND_DIR / "party_equip.dat"),
                    "active_dat_E": str(E_MODS / "party_equip.dat"),
                    "dat_sha256": sha_peq,
                    "changed_entries": ch_peq,
                    "vfs_winner": r"scripts\gl_party_equip.int <- party_equip.dat",
                },
                {
                    "id": "AG-16 + AG-02_revert + B4_candidate",
                    "sources": [
                        {"ssl": str(src_cb), "sha256": sha256_file(src_cb), "int": str(PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_combat_ballistics.int"), "work_int": str(WORK / "gl_combat_ballistics.int"), "int_sha256": h_cb},
                        {"ssl": str(src_ct), "sha256": sha256_file(src_ct), "int": str(PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_pbs_critical_table.int"), "work_int": str(WORK / "gl_pbs_critical_table.int"), "int_sha256": h_ct},
                    ],
                    "candidate_dat": str(CAND_DIR / "combat_ballistics.dat"),
                    "active_dat_E": str(E_MODS / "combat_ballistics.dat"),
                    "dat_sha256": sha_cb,
                    "changed_entries": ch_cb,
                    "vfs_winners": [
                        r"scripts\gl_combat_ballistics.int <- combat_ballistics.dat",
                        r"scripts\gl_pbs_critical_table.int <- combat_ballistics.dat",
                    ],
                    "release_guard": "B4 is candidate-only; standalone_mods/combat_ballistics/dist/combat_ballistics.dat remains clean RC195 Model A.",
                },
            ],
        }
        map_dst = CAND_DIR / "artifact_map.json"
        map_tmp = CAND_DIR / f".uwe112_tmp_{pid}_artifact_map.json"
        map_bytes = json.dumps(amap, ensure_ascii=False, indent=2).encode("utf-8")
        map_tmp.write_bytes(map_bytes)
        compile_temps.append(map_tmp)
        map_sha = sha256_bytes(map_bytes)

        # 4. Assemble ONE unified atomic swap list covering EVERY output!
        swaps = [
            # Active E: DATs
            (e_tmp_cb, E_MODS / "combat_ballistics.dat"),
            (e_tmp_ec, E_MODS / "ecco_top_compat.dat"),
            (e_tmp_peq, E_MODS / "party_equip.dat"),
            # Synced workspace INTs & party_equip dist DAT
            (make_tmp_for(PROJ / "tools" / "gl_rpg26.int", c_rpg), PROJ / "tools" / "gl_rpg26.int"),
            (make_tmp_for(PROJ / "standalone_mods" / "party_equip" / "scripts" / "gl_party_equip.int", c_peq), PROJ / "standalone_mods" / "party_equip" / "scripts" / "gl_party_equip.int"),
            (make_tmp_for(PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_combat_ballistics.int", c_cb), PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_combat_ballistics.int"),
            (make_tmp_for(PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_pbs_critical_table.int", c_ct), PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_pbs_critical_table.int"),
            (make_tmp_for(PROJ / "standalone_mods" / "party_equip" / "dist" / "party_equip.dat", e_tmp_peq), PROJ / "standalone_mods" / "party_equip" / "dist" / "party_equip.dat"),
            # Saved compiler outputs inside WORK/
            (c_rpg, WORK / "gl_rpg26.int"),
            (c_peq, WORK / "gl_party_equip.int"),
            (c_cb, WORK / "gl_combat_ballistics.int"),
            (c_ct, WORK / "gl_pbs_critical_table.int"),
            # Candidate copies inside candidate_1_1_2/
            (make_tmp_for(CAND_DIR / "combat_ballistics.dat", e_tmp_cb), CAND_DIR / "combat_ballistics.dat"),
            (make_tmp_for(CAND_DIR / "ecco_top_compat.dat", e_tmp_ec), CAND_DIR / "ecco_top_compat.dat"),
            (make_tmp_for(CAND_DIR / "party_equip.dat", e_tmp_peq), CAND_DIR / "party_equip.dat"),
            # Manifest
            (map_tmp, map_dst),
        ]
        expected_shas = {
            E_MODS / "combat_ballistics.dat": sha_cb,
            E_MODS / "ecco_top_compat.dat": sha_ec,
            E_MODS / "party_equip.dat": sha_peq,
            PROJ / "tools" / "gl_rpg26.int": h_rpg,
            PROJ / "standalone_mods" / "party_equip" / "scripts" / "gl_party_equip.int": h_peq,
            PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_combat_ballistics.int": h_cb,
            PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_pbs_critical_table.int": h_ct,
            PROJ / "standalone_mods" / "party_equip" / "dist" / "party_equip.dat": sha_peq,
            WORK / "gl_rpg26.int": h_rpg,
            WORK / "gl_party_equip.int": h_peq,
            WORK / "gl_combat_ballistics.int": h_cb,
            WORK / "gl_pbs_critical_table.int": h_ct,
            CAND_DIR / "combat_ballistics.dat": sha_cb,
            CAND_DIR / "ecco_top_compat.dat": sha_ec,
            CAND_DIR / "party_equip.dat": sha_peq,
            map_dst: map_sha,
        }

        def verify_all():
            import sys
            sys.path.insert(0, str(PROJ))
            from tools.engine_full_audit import build_profile_vfs, extract_dat2_file
            for p, exp in expected_shas.items():
                assert sha256_file(p) == exp, f"Post-verify SHA mismatch on {p}"
            d_after = {fn: sha256_file(D_MODS / fn) for fn in d_before}
            assert d_before == d_after, "D: baseline mutated!"
            assert sha256_file(cb_dist_a) == FROZEN_CB_DIST_A, "Frozen release baseline A changed!"
            assert sha256_file(E_MODS / "qa_medicine_nagor_revive.dat") == EXPECTED_QA_MED_E, "E: qa_medicine changed!"
            e_vfs = build_profile_vfs(str(E_GAME))[0]
            for entry, exp_src, exp_h in [
                (r"scripts\gl_rpg26.int", "ecco_top_compat.dat", h_rpg),
                (r"scripts\gl_party_equip.int", "party_equip.dat", h_peq),
                (r"scripts\gl_combat_ballistics.int", "combat_ballistics.dat", h_cb),
                (r"scripts\gl_pbs_critical_table.int", "combat_ballistics.dat", h_ct),
            ]:
                info = e_vfs[entry]
                assert info.get("source") == exp_src, f"VFS winner mismatch {entry}: {info.get('source')}"
                assert sha256_bytes(extract_dat2_file(info)) == exp_h, f"VFS payload mismatch {entry}"

        deploy_transaction(swaps, post_verify=verify_all)

        print(f"\n=== BUILD 1.1.2 PASS 3 COMPLETE (1 atomic tx, {len(swaps)} files) ===")
        print(f"gl_rpg26.int              : {h_rpg}")
        print(f"gl_party_equip.int        : {h_peq}")
        print(f"gl_combat_ballistics.int  : {h_cb}")
        print(f"gl_pbs_critical_table.int : {h_ct}")
        print(f"E: combat_ballistics.dat  : {sha_cb}")
        print(f"E: ecco_top_compat.dat    : {sha_ec}")
        print(f"E: party_equip.dat        : {sha_peq}")
        print(f"artifact_map.json         : {map_sha}")
        print(f"E: qa_medicine (untouched): {EXPECTED_QA_MED_E}")
        print(f"dist CB baseline A frozen : {FROZEN_CB_DIST_A}")
    finally:
        for t in compile_temps:
            p = pathlib.Path(t)
            if p.exists():
                p.unlink()


if __name__ == "__main__":
    main()
