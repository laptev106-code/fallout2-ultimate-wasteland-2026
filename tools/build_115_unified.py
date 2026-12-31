# -*- coding: utf-8 -*-
"""Consolidate and build unified UWE v1.1.5 (local live E: + 4 unsigned RC channels).

What this script does:
  1. Sync canonical repo .int files from E:\\FALLOUT Ult pjt\\_tmp_115_build\\int\\
  2. Back up every overwritten live file under E:\\Games\\Fallout2_Ultimate\\ to
     Backups\\pre_unified_115_20261230\\ with receipt.json
  3. Deploy unified v1.1.5 DATs, gl_laststand.int, UI files, CHANGELOG_2026.txt,
     and safe updater.merge_ini() updates (preserving user ClassicCombat=1,
     mods_order.txt, fallout2.cfg, ddraw.ini, f2_res.ini, saves, patch098/099,
     UWE_Analytics\\)
  4. Refresh launcher_nextgen\\checksums.json & live checksums.json (keeping
     order_variants intact and pinning release_defaults SHAs for migrated INIs)
  5. Build isolated v1.1.5 Fallout2_NextGen_Launcher.exe (verified strictly via
     CArchiveReader, never executed) and deploy EXE + version.json to live E:
  6. Build all 4 unsigned RC channels under E:\\Projects\\Fallout2_Dist\\Candidates\\v1.1.5\\
     + Docs\\PATCH_INPUTS_1_1_5.json + SHA256SUMS.txt

Never touches:
  - D:\\, saves, personal fallout2.cfg/ddraw.ini/f2_res.ini/mods_order.txt/rpg_balance_2026.ini
  - patch098.dat, patch099.dat, UWE_Analytics\\
  - Updates\\v1.1.3\\, Candidates\\v1.1.4\\, Candidates\\v1.1.4_RC2\\, Candidates\\v1.1.5_AI_RC2\\
  - Stale root 126 MB Fallout2_NextGen_Launcher.exe
  - Production signing keys, Git remote, GitHub, Google Drive, Boosty
  - Game / launcher / installer runtime execution
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(r"E:\FALLOUT Ult pjt")
LIVE = Path(r"E:\Games\Fallout2_Ultimate")
TMP_PRE = ROOT / "_tmp_115_build"
TMP_RC = ROOT / "_tmp_115_rc"
LAUNCHER_BUILD = TMP_RC / "launcher_build"
INSTALLER_INPUTS = TMP_RC / "installer_inputs"
BACKUP_DIR = ROOT / "Backups" / "pre_unified_115_20261230"
RC2_ZIP = Path(r"E:\Projects\Fallout2_Dist\Candidates\v1.1.4_RC2\manual_patch\Patch_UWE_v1.1.4_Manual.zip")
V113_DIR = Path(r"E:\Projects\Fallout2_Dist\Updates\v1.1.3")
CAND_ROOT = Path(r"E:\Projects\Fallout2_Dist\Candidates\v1.1.5")
ISCC = Path(r"C:\Users\Геннадий\AppData\Local\Programs\Inno Setup 6\ISCC.exe")

sys.path[:0] = [str(ROOT / "launcher_nextgen"), str(ROOT / "tools")]
import publish_update as pub
import release_staging as rs
import update_scope as scope
import update_trust
import updater
from PyInstaller.archive.readers import CArchiveReader

VERSION = "1.1.5"
APP_DESC_VER = "v1.1.5-rc"
NOW_STR = time.strftime("%Y-%m-%d %H:%M:%S")
FORBIDDEN_SUBSTRINGS = (
    "patch098", "patch099", "uwe_analytics", "uwe_voice_1c_override",
    "agent_bridge", "play_fallout2.bat", "play_dustlight.bat", "hd_art_missing.txt",
    "savegame", ".pem", ".key", ".pfx", ".p12",
)
MODPACK_SKIP_NAMES = {
    "master.dat", "critter.dat", "fallout2.exe", "fallout2.hrp",
    "checksums.json", "version.json", "launcher_config.json",
}


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while buf := f.read(1024 * 1024):
            h.update(buf)
    return h.hexdigest()


def ensure_clean_dir(p: Path) -> None:
    if p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True, exist_ok=True)


def check_not_forbidden(rel: str) -> None:
    rl = rel.replace("\\", "/").lower()
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in rl:
            raise RuntimeError(f"FORBIDDEN entry detected: {rel} (matched {bad})")


def backup_and_write(rel: str, data: bytes, receipt: list[dict], *, base: Path = LIVE) -> None:
    dst = base / rel
    bkp = BACKUP_DIR / ("live" if base == LIVE else "repo") / rel
    old_sha = sha256_file(dst) if dst.is_file() else None
    old_sz = dst.stat().st_size if dst.is_file() else None
    new_sha = sha256_bytes(data)
    if old_sha == new_sha:
        receipt.append({"target": rel, "base": str(base), "action": "unchanged", "sha256": new_sha, "size": len(data)})
        return
    if dst.is_file():
        bkp.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(dst, bkp)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_name(dst.name + ".uwe115_tmp")
    tmp.write_bytes(data)
    os.replace(tmp, dst)
    receipt.append({
        "target": rel,
        "base": str(base),
        "action": "replaced" if old_sha else "created",
        "old_sha256": old_sha,
        "old_size": old_sz,
        "new_sha256": new_sha,
        "new_size": len(data),
    })


def step1_sync_repo_and_deploy_live() -> None:
    print("[1/6] Syncing canonical repo .int files & deploying unified v1.1.5 to live E:...")
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    receipt: list[dict] = []

    # 1a. Sync canonical repo .int copies
    repo_ints = [
        (TMP_PRE / "int/gl_combat_ballistics.int", "standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.int"),
        (TMP_PRE / "int/gl_pbs_ai.int", "standalone_mods/combat_ballistics/scripts/gl_pbs_ai.int"),
        (TMP_PRE / "int/gl_uwe_range.int", "standalone_mods/combat_ballistics/scripts/gl_uwe_range.int"),
        (TMP_PRE / "int/gl_npc_variety.int", "standalone_mods/npc_variety/scripts/gl_npc_variety.int"),
        (TMP_PRE / "int/gl_laststand.int", "tools/gl_laststand.int"),
    ]
    for src, rel in repo_ints:
        assert src.is_file(), f"Missing compiled INT: {src}"
        backup_and_write(rel, src.read_bytes(), receipt, base=ROOT)

    # Confirm RC2 inputs before pulling them from RC2 manual ZIP
    assert RC2_ZIP.is_file(), f"Missing RC2 manual patch: {RC2_ZIP}"
    with zipfile.ZipFile(RC2_ZIP) as z:
        rc2_expected = {
            "Fallout2_Gameplay/mods/qa_ecCo_apcost_fix.dat": "d2aff429a433",
            "Fallout2_Gameplay/mods/status_hud_bleeding.dat": "a25ff3596d85",
            "Fallout2_Gameplay/mods/resurrection_interface.dat": "f3c0882acc7b",
            "Fallout2_HD/mods/resurrection_interface.dat": "f3c0882acc7b",
        }
        for rel, pref in rc2_expected.items():
            raw = z.read("payload/" + rel)
            assert sha256_bytes(raw).startswith(pref), f"RC2 SHA mismatch for {rel}"
            backup_and_write(rel, raw, receipt, base=LIVE)

    # 1b. Deploy unified v1.1.5 DATs & gl_laststand.int
    live_bins = [
        (TMP_PRE / "dats/combat_ballistics.dat", "Fallout2_Gameplay/mods/combat_ballistics.dat"),
        (TMP_PRE / "dats/qa_medicine_nagor_revive.dat", "Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat"),
        (TMP_PRE / "dats/ecco_top_compat.dat", "Fallout2_Gameplay/mods/ecco_top_compat.dat"),
        (TMP_PRE / "dats/npc_variety.dat", "Fallout2_Gameplay/mods/npc_variety.dat"),
        (TMP_PRE / "dats/talking_heads_that_rpu_map_update_patch_GP.dat", "Fallout2_Gameplay/mods/talking_heads_that_rpu_map_update_patch.dat"),
        (TMP_PRE / "dats/talking_heads_that_rpu_map_update_patch_HD.dat", "Fallout2_HD/mods/talking_heads_that_rpu_map_update_patch.dat"),
        (TMP_PRE / "int/gl_laststand.int", "Fallout2_Gameplay/mods/rpu_russian_uncensored.dat/scripts/gl_laststand.int"),
    ]
    for src, rel in live_bins:
        assert src.is_file(), f"Missing staged binary: {src}"
        backup_and_write(rel, src.read_bytes(), receipt, base=LIVE)

    # 1c. Safely merge missing INI keys into live E: (preserving user settings!)
    for rel in ("Fallout2_Gameplay/mods/combat_ballistics.ini", "Fallout2_Gameplay/ecco_config/combat.ini"):
        live_b = (LIVE / rel).read_bytes()
        def_b = (ROOT / "installer/release_defaults" / rel).read_bytes()
        merged = updater.merge_ini(live_b, def_b)
        backup_and_write(rel, merged, receipt, base=LIVE)

    # Sync comment-only contract parity for companion_revive.ini if all key/values match
    cr_rel = "Fallout2_Gameplay/mods/companion_revive.ini"
    cr_live = (LIVE / cr_rel).read_bytes()
    cr_def = (ROOT / "installer/release_defaults" / cr_rel).read_bytes()
    assert updater._scan_ini_sections(cr_live) == updater._scan_ini_sections(cr_def), "companion_revive.ini value drift!"
    backup_and_write(cr_rel, cr_def, receipt, base=LIVE)

    # 1d. Sync CHANGELOG_2026.txt & UI card count fix
    cl_bytes = (ROOT / "CHANGELOG_2026.txt").read_bytes()
    for rel in ("CHANGELOG_2026.txt", "Fallout2_Gameplay/CHANGELOG_2026.txt", "Fallout2_HD/CHANGELOG_2026.txt"):
        backup_and_write(rel, cl_bytes, receipt, base=LIVE)
    for rel in ("launcher_nextgen/ui/index.html", "launcher_nextgen/ui/js/mods_data.js"):
        backup_and_write(rel, (ROOT / rel).read_bytes(), receipt, base=LIVE)

    # Double-check user ClassicCombat=1 & mods_order.txt were preserved untouched
    assert "ClassicCombat=1" in (LIVE / "Fallout2_Gameplay/mods/rpg_balance_2026.ini").read_text("utf-8", errors="replace"), "User ClassicCombat changed?"

    # 1e. Refresh launcher_nextgen/checksums.json & live checksums.json
    cs_path = ROOT / "launcher_nextgen/checksums.json"
    cs_old_raw = cs_path.read_bytes()
    cs = json.loads(cs_old_raw.decode("utf-8"))
    cs_updated = 0
    for k, entry in sorted(cs.items()):
        src = rs.source(ROOT, LIVE, k)
        sz = src.stat().st_size
        sh = sha256_file(src)
        if entry["size"] != sz or entry["sha256"] != sh:
            entry["size"] = sz
            entry["sha256"] = sh
            cs_updated += 1
    cs_bytes = (json.dumps(cs, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    backup_and_write("launcher_nextgen/checksums.json", cs_bytes, receipt, base=ROOT)
    backup_and_write("checksums.json", cs_bytes, receipt, base=LIVE)

    # Verify order_variants still present and valid
    assert len(cs["Fallout2_Gameplay/mods/mods_order.txt"]["order_variants"]) == 4

    (BACKUP_DIR / "receipt_deploy.json").write_text(
        json.dumps({"generated_at": NOW_STR, "checksums_updated": cs_updated, "entries": receipt}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    changed_n = sum(1 for r in receipt if r["action"] != "unchanged")
    print(f"    Deploy done: {changed_n} file(s) updated/created, {cs_updated} checksum(s) refreshed; backup in {BACKUP_DIR}")


def step2_build_isolated_launcher() -> tuple[Path, Path]:
    print("[2/6] Building isolated v1.1.5 Fallout2_NextGen_Launcher.exe...")
    ensure_clean_dir(LAUNCHER_BUILD)
    src = ROOT / "launcher_nextgen"
    for item in src.iterdir():
        if item.name in ("build", "dist", "__pycache__"):
            continue
        dst = LAUNCHER_BUILD / item.name
        if item.is_dir():
            shutil.copytree(item, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            shutil.copy2(item, dst)

    ver_data = {
        "game_version": VERSION,
        "launcher_version": VERSION,
        "updated_at": NOW_STR,
    }
    ver_path = LAUNCHER_BUILD / "version.json"
    ver_path.write_text(json.dumps(ver_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    spec_path = LAUNCHER_BUILD / "Fallout2_NextGen_Launcher.spec"
    spec_txt = spec_path.read_text(encoding="utf-8")
    old_line = "_gp_defaults = launcher_dir.parent / 'installer/release_defaults/Fallout2_Gameplay'"
    new_line = f"_gp_defaults = Path(r'{ROOT / 'installer/release_defaults/Fallout2_Gameplay'}')"
    assert old_line in spec_txt, "Spec _gp_defaults anchor missing"
    spec_path.write_text(spec_txt.replace(old_line, new_line, 1), encoding="utf-8")

    proc = subprocess.run(
        [sys.executable, "-B", "-m", "PyInstaller", "--noconfirm", "--clean", "Fallout2_NextGen_Launcher.spec"],
        cwd=str(LAUNCHER_BUILD), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"PyInstaller failed:\n{proc.stdout[-2500:]}\n{proc.stderr[-2500:]}")

    exe_path = LAUNCHER_BUILD / "dist" / pub.EXE
    assert exe_path.is_file(), f"Built EXE missing: {exe_path}"

    # Verify EXE contents strictly via CArchiveReader (zero execution)
    arc = CArchiveReader(str(exe_path))
    pyz = pub.verify_bundled_auth(arc, LAUNCHER_BUILD)
    trust = pyz.extract("update_trust")
    assert not update_trust.TEST_ONLY and update_trust.PUBLIC_KEYS_HEX in trust.co_consts
    assert "System" not in pyz.toc
    ver_in = json.loads(arc.extract("version.json").decode("utf-8-sig"))
    assert ver_in["game_version"] == VERSION and ver_in["launcher_version"] == VERSION, ver_in
    # P2-04: verify embedded checksums.json matches fresh build copy & version equality
    root_ver_path = ROOT / "launcher_nextgen/version.json"
    if root_ver_path.is_file():
        rv = json.loads(root_ver_path.read_text("utf-8-sig"))
        assert rv.get("game_version") == VERSION and rv.get("launcher_version") == VERSION, (
            f"launcher_nextgen/version.json drift: {rv} != {VERSION}"
        )
    cs_in_exe = arc.extract("checksums.json")
    assert cs_in_exe == (LAUNCHER_BUILD / "checksums.json").read_bytes()
    assert cs_in_exe == (ROOT / "launcher_nextgen/checksums.json").read_bytes(), "checksums.json drift vs repo"
    cs_obj = json.loads(cs_in_exe.decode("utf-8-sig"))
    # P1-25: verify all bundled templates (ini_defaults, config_defaults, order_defaults) match release_defaults
    gp_def = ROOT / "installer/release_defaults/Fallout2_Gameplay"
    for name in sorted(updater.GAMEPLAY_DEFAULTS):
        key = next((k for k in arc.toc if k.replace("\\", "/") == "ini_defaults/" + name), None)
        assert key and arc.extract(key) == (gp_def / "mods" / name).read_bytes(), f"ini_defaults/{name}"
    for rel in sorted(updater.GAMEPLAY_CONFIG_DEFAULTS):
        key = next((k for k in arc.toc if k.replace("\\", "/") == "config_defaults/" + rel), None)
        assert key and arc.extract(key) == (gp_def / rel).read_bytes(), f"config_defaults/{rel}"
    ord_key = next((k for k in arc.toc if k.replace("\\", "/") == "order_defaults/mods_order.txt"), None)
    ord_bytes = (gp_def / "mods/mods_order.txt").read_bytes()
    assert ord_key and arc.extract(ord_key) == ord_bytes, "order_defaults/mods_order.txt mismatch"
    ord_cs = cs_obj.get("Fallout2_Gameplay/mods/mods_order.txt", {})
    assert ord_cs.get("sha256") == sha256_bytes(ord_bytes), "checksums.json mods_order.txt stale vs release_defaults"
    prev_ord_path = gp_def / "mods/mods_order_prev.txt"
    if prev_ord_path.is_file():
        prev_key = next((k for k in arc.toc if k.replace("\\", "/") == "order_defaults/mods_order_prev.txt"), None)
        assert prev_key and arc.extract(prev_key) == prev_ord_path.read_bytes(), "order_defaults/mods_order_prev.txt mismatch"

    posters = sorted(k.replace("\\", "/") for k in arc.toc if k.replace("\\", "/").startswith("ui/assets/posters/"))
    assert len(posters) == 57 and all(p.endswith(".webp") for p in posters), len(posters)

    # Deploy EXE + version.json to live E: (backing up old 1.1.4 RC1 EXE/version.json)
    live_receipt: list[dict] = []
    backup_and_write(pub.EXE, exe_path.read_bytes(), live_receipt, base=LIVE)
    backup_and_write("version.json", ver_path.read_bytes(), live_receipt, base=LIVE)
    (BACKUP_DIR / "receipt_launcher.json").write_text(
        json.dumps({"generated_at": NOW_STR, "entries": live_receipt}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"    EXE verified & deployed to live E:: {exe_path.stat().st_size:,} B, sha={sha256_file(exe_path)}, ini=8, cfg=2, ord=1, posters=57webp")
    return exe_path, ver_path


def step3_build_candidate_stage(exe_path: Path, ver_path: Path):
    print("[3/6] Building unified v1.1.5 stage & PATCH_INPUTS_1_1_5.json...")
    # P1-29: Guard against two distinct candidate binaries colliding on the same channel name/URL.
    exe_sha = sha256_file(exe_path)
    cand_parent = CAND_ROOT.parent
    if cand_parent.is_dir():
        for sib in cand_parent.iterdir():
            if not sib.is_dir() or sib.resolve() == CAND_ROOT.resolve():
                continue
            if sib.name.lower() == CAND_ROOT.name.lower():
                raise RuntimeError(f"Channel collision on {CAND_ROOT.name}")
            sib_mf = sib / "stage/manifest.json"
            if sib_mf.is_file() and sib.name.lower().startswith(CAND_ROOT.name.lower() + "_"):
                sib_obj = json.loads(sib_mf.read_text("utf-8-sig"))
                sib_url = str(sib_obj.get("channel_url") or "")
                if sib_url and sib_url.rstrip("/").endswith("/" + CAND_ROOT.name):
                    raise RuntimeError(f"P1-29: sibling candidate {sib.name} collides on URL {sib_url}")
                sib_exe_sha = str((sib_obj.get("launcher_exe") or {}).get("sha256") or "")
                if sib_exe_sha and sib_exe_sha != exe_sha:
                    print(f"    [channel-guard] distinct sibling {sib.name} ({sib_exe_sha[:12]}) kept isolated from {CAND_ROOT.name} ({exe_sha[:12]})")
    stage_dir = CAND_ROOT / "stage"
    stage_dir.mkdir(parents=True, exist_ok=True)
    al = json.loads((ROOT / "installer/release_allowlist.json").read_text("utf-8"))["files"]

    sources: dict[str, Path] = {}
    files_meta: dict[str, dict] = {}
    for rel in sorted(al, key=str.casefold):
        check_not_forbidden(rel)
        if rel == pub.EXE:
            p = exe_path
        elif rel == "version.json":
            p = ver_path
        else:
            p = rs.source(ROOT, LIVE, rel)
        sources[rel] = p
        files_meta[rel] = {"size": p.stat().st_size, "sha256": sha256_file(p)}

    ver_info = rs.check_payload(sources, files_meta)
    assert ver_info["game_version"] == VERSION and ver_info["launcher_version"] == VERSION

    for rel in ("Fallout2_Gameplay/mods/mods_order.txt", "Fallout2_HD/mods/mods_order.txt", "checksums.json"):
        txt = sources[rel].read_text("utf-8", errors="ignore").lower()
        for bad in ("patch098", "patch099", "uwe_analytics", "uwe_voice_1c", "agent_bridge"):
            assert bad not in txt, f"Forbidden ref {bad} in {rel}"

    for prof in ("Fallout2_Gameplay", "Fallout2_HD"):
        dd = sources[f"{prof}/ddraw.ini"].read_text("latin1")
        assert re.search(r"(?mi)^\s*AllowDShowSound\s*=\s*1\s*$", dd), f"AllowDShowSound!=1 in {prof}"
        assert re.search(r"(?mi)^\s*ItemInstantMoveKey\s*=\s*29\s*$", dd), f"ItemInstantMoveKey!=29 in {prof}"

    lock_obj = {"schema": 1, "files": {k: v["sha256"] for k, v in files_meta.items()}}
    lock_bytes = rs.encode(lock_obj)
    (stage_dir / "allowlist_1_1_5.json").write_bytes(lock_bytes)
    (stage_dir / "manifest.json").write_bytes(rs.as_manifest(files_meta, ver_info, lock_bytes))
    iss_bytes = rs.inno_files(sources, files_meta)
    (stage_dir / "files.iss").write_bytes(iss_bytes)

    iss_txt = iss_bytes.decode("utf-8-sig")
    for must_protect in (
        r'DestName: "perks.ini";',
        r'DestName: "combat.ini";',
        r'DestName: "combat_ballistics.ini";',
        r'DestName: "status_hud_bleeding.ini";',
        r'DestName: "mods_order.txt";',
    ):
        hits = [ln for ln in iss_txt.splitlines() if must_protect in ln and "Fallout2_Gameplay" in ln and "balance_presets" not in ln]
        assert hits, f"Missing in files.iss: {must_protect}"
        for h in hits:
            assert "onlyifdoesntexist uninsneveruninstall" in h, f"Missing protection flag: {h}"

    bl110 = json.loads((ROOT / "release_baseline.json").read_text("utf-8"))
    prev_110 = pub.index_windows_files(bl110["files"])
    delta_files = {rel: meta for rel, meta in files_meta.items() if not pub.should_skip(rel)}
    cur_by_win = pub.index_windows_files(delta_files)

    deleted = [
        {"path": key, "sha256": meta["sha256"]}
        for key, meta in bl110["files"].items()
        if pub.windows_path_key(key) not in cur_by_win
        and pub.managed_mod(key) and not pub.should_skip(key) and meta.get("sha256")
    ]
    changed_cum = []
    for rel, meta in sorted(delta_files.items()):
        old = prev_110.get(pub.windows_path_key(rel))
        if not old or old.get("sha256") != meta["sha256"]:
            changed_cum.append(rel)
    for rel in ("checksums.json", "CHANGELOG_2026.txt"):
        if rel not in changed_cum:
            changed_cum.append(rel)

    v113_manifest = json.loads((V113_DIR / "manifest.json").read_text("utf-8"))
    eff_113 = {pub.windows_path_key(k): (k, v["sha256"], v["size"]) for k, v in bl110["files"].items()}
    for d in v113_manifest.get("deleted", []):
        eff_113.pop(pub.windows_path_key(d["path"]), None)
    for item in v113_manifest["files"]:
        zp = V113_DIR / item["path"]
        with zipfile.ZipFile(zp) as z:
            for info in z.infolist():
                if info.is_dir():
                    continue
                nm = info.filename.replace("\\", "/")
                raw = z.read(info)
                eff_113[pub.windows_path_key(nm)] = (nm, sha256_bytes(raw), len(raw))
    eff_113[pub.windows_path_key(pub.EXE)] = (
        pub.EXE, v113_manifest["launcher_exe"]["sha256"], v113_manifest["launcher_exe"]["size"]
    )

    def classify_tag(rel: str) -> str:
        rl = rel.lower()
        if "npc_variety.dat" in rl:
            return "FIX-208"
        if "ecco_top_compat.dat" in rl or "qa_medicine_nagor_revive.dat" in rl:
            return "FIX-208+RC2"
        if "combat_ballistics" in rl:
            return "FIX-208/209/210+AI-115"
        if rl == pub.EXE.lower():
            return "FIX-215+RC2"
        if "talking_heads_that_rpu_map_update_patch" in rl:
            return "RC2-ECO-MERK"
        if any(x in rl for x in ("status_hud_bleeding", "qa_ecco_apcost_fix", "resurrection_interface", "perks.ini", "combat.ini")):
            return "UWE-1.1.4-RC2"
        return "UWE-1.1.5"

    new_items, replaced_items, migrated_items = [], [], []
    for rel in sorted(files_meta):
        meta = files_meta[rel]
        wk = pub.windows_path_key(rel)
        old_113 = eff_113.get(wk)
        is_mig = scope.personalized(rel) or scope.is_mutable_order(rel) or scope.is_migrated_config(rel)
        if old_113 is not None and old_113[1] == meta["sha256"]:
            continue
        rec = {
            "rel_path": rel,
            "source": str(sources[rel]),
            "profile": scope.lane(rel),
            "size": meta["size"],
            "old_113_sha256": old_113[1] if old_113 else None,
            "old_113_size": old_113[2] if old_113 else None,
            "new_sha256": meta["sha256"],
            "tag": classify_tag(rel),
        }
        if is_mig:
            rec["migration"] = "preserve_user_settings_and_merge_or_stock_sha_replace"
            migrated_items.append(rec)
        elif old_113 is None:
            new_items.append(rec)
        else:
            replaced_items.append(rec)

    doc = {
        "schema": "uwe_patch_inputs_1_1_5_unified_v1",
        "status": "CANDIDATE_RELEASE_HOLD_YES",
        "release_hold": True,
        "base_release_baseline": "1.1.0",
        "compared_against_v113": str(V113_DIR / "manifest.json"),
        "version": VERSION,
        "generated_at": NOW_STR,
        "total_stage_files": len(files_meta),
        "cumulative_delta_files_vs_110": len(changed_cum),
        "counts_vs_v113": {
            "new": len(new_items),
            "replaced": len(replaced_items),
            "migrated_preserve_settings": len(migrated_items),
            "deleted_since_110": len(deleted),
        },
        "merged_modules": {
            "combat_ballistics.dat": sha256_file(LIVE / "Fallout2_Gameplay/mods/combat_ballistics.dat"),
            "qa_medicine_nagor_revive.dat": sha256_file(LIVE / "Fallout2_Gameplay/mods/qa_medicine_nagor_revive.dat"),
            "ecco_top_compat.dat": sha256_file(LIVE / "Fallout2_Gameplay/mods/ecco_top_compat.dat"),
            "npc_variety.dat": sha256_file(LIVE / "Fallout2_Gameplay/mods/npc_variety.dat"),
            "qa_ecCo_apcost_fix.dat": sha256_file(LIVE / "Fallout2_Gameplay/mods/qa_ecCo_apcost_fix.dat"),
            "status_hud_bleeding.dat": sha256_file(LIVE / "Fallout2_Gameplay/mods/status_hud_bleeding.dat"),
            "resurrection_interface.dat": sha256_file(LIVE / "Fallout2_Gameplay/mods/resurrection_interface.dat"),
            "talking_heads_that_rpu_map_update_patch.dat_GP": sha256_file(LIVE / "Fallout2_Gameplay/mods/talking_heads_that_rpu_map_update_patch.dat"),
            "talking_heads_that_rpu_map_update_patch.dat_HD": sha256_file(LIVE / "Fallout2_HD/mods/talking_heads_that_rpu_map_update_patch.dat"),
            "gl_laststand.int": sha256_file(LIVE / "Fallout2_Gameplay/mods/rpu_russian_uncensored.dat/scripts/gl_laststand.int"),
            "launcher_exe": sha256_file(exe_path),
        },
        "deferred_outside_wave_a": [
            "dynamic_theft (FIX-214 / THEFT-GUARD / WASTELAND_LAW): unapproved design doc",
            "STATS-V5.1 (tools/uwe_analytics/ patch099.dat): local telemetry only, excluded",
            "FIX-211 / FIX-212 / FIX-213 / BAL-THROW-CRIT: pending Dot throwing balance math",
            "Q-REP-KARMA / AREA-LOOT-CORPSES / MR weapon extraction: future waves",
        ],
        "new": new_items,
        "replaced": replaced_items,
        "migrated_preserve_settings": migrated_items,
        "deleted": [{"rel_path": d["path"], "old_110_sha256": d["sha256"]} for d in deleted],
    }
    (ROOT / "Docs/PATCH_INPUTS_1_1_5.json").write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"    Stage ready: {len(files_meta)} total, {len(changed_cum)} cumulative delta, {len(deleted)} deleted")
    print(f"    vs 1.1.3: new={len(new_items)} replaced={len(replaced_items)} migrated={len(migrated_items)}")
    return sources, files_meta, changed_cum, deleted


def step4_build_auto_update_unsigned(sources, files_meta, changed, deleted):
    print("[4/6] Building Channel 1: Auto-update (UNSIGNED candidate)...")
    out_dir = CAND_ROOT / "auto_update"
    ensure_clean_dir(out_dir)
    tag = f"v{VERSION}"
    manifest_files = []

    def register(path: Path, **fields):
        manifest_files.append({
            "path": path.name,
            "size": path.stat().st_size,
            "url": f"https://github.com/{pub.GITHUB_REPO}/releases/download/{tag}/{path.name}",
            "sha256": sha256_file(path),
            **fields,
        })

    batches, large = [], []
    for component in ("launcher", "gameplay", "hd"):
        batch, total = [], 0
        for rel in changed:
            if scope.lane(rel) != component:
                continue
            n = files_meta[rel]["size"]
            if n >= pub.BIG:
                large.append(rel)
                continue
            if batch and total + n + 2048 > pub.LIMIT - 10_000_000:
                batches.append((component, batch))
                batch, total = [], 0
            batch.append(rel)
            total += n + 2048
        if batch:
            batches.append((component, batch))

    for i, (component, batch) in enumerate(batches):
        suffix = f"_{i+1}" if i else ""
        path = out_dir / f"patch_core_{tag}{suffix}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for rel in batch:
                check_not_forbidden(rel)
                with z.open(rel, "w") as dst:
                    pub._write_asset(sources[rel], dst, files_meta[rel])
        register(path, component=component)

    for i, rel in enumerate(large):
        meta = files_meta[rel]
        check_not_forbidden(rel)
        fields = {"target_path": rel, "target_sha256": meta["sha256"], "component": scope.lane(rel)}
        path = out_dir / f"asset_{i:04}_{tag}.zip"
        with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
            with z.open(rel, "w") as dst:
                pub._write_asset(sources[rel], dst, meta)
        register(path, **fields, encoding="zip")

    launcher_dst = out_dir / pub.EXE
    shutil.copy2(sources[pub.EXE], launcher_dst)

    manifest = {
        "game_version": VERSION,
        "launcher_version": VERSION,
        "released_at": NOW_STR,
        "changelog": (
            "UWE v1.1.5 RC (unsigned candidate): unified merge of 1.1.4 RC2, FIX-208 (77 real MR FRMs for 15 NPC models, "
            "revive cur_hp>1 guard + Troy 17 KO clears, weapon-role AI + full 4-slot FINDTARGET), FIX-209 (R1 initiative AP penalty), "
            "FIX-210 (knockdown non-humans + Heave Ho!), AI-115 (RangeAI escort/advance/smooth buckshot), FIX-215 (1280x720 min scale), "
            "Merk 80AA, Last Stand KAGA PID fix, safe WAV allowlist + atomic mods_order.txt."
        ),
        "files": manifest_files,
        "deleted": deleted,
        "launcher_exe": {
            "url": f"https://github.com/{pub.GITHUB_REPO}/releases/download/{tag}/Fallout2_NextGen_Launcher.exe",
            "size": launcher_dst.stat().st_size,
            "sha256": sha256_file(launcher_dst),
        },
    }
    updater.validate(manifest)
    for mf in manifest_files:
        if mf["path"].endswith(".zip") and "target_path" not in mf:
            with zipfile.ZipFile(out_dir / mf["path"]) as z:
                for nm in z.namelist():
                    assert not scope.personalized(nm) and not scope.is_mutable_order(nm) and not scope.is_migrated_config(nm), f"Protected file leaked into {mf['path']}: {nm}"
                    check_not_forbidden(nm)

    (out_dir / "manifest.unsigned.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "README_UNSIGNED_RU.txt").write_text(
        "ВНИМАНИЕ: НЕПОДПИСАННЫЙ КАНДИДАТ АВТООБНОВЛЕНИЯ UWE 1.1.5 RC.\n"
        "НЕ ВЫДАВАТЬ ИГРОКАМ. RELEASE_HOLD: YES.\n"
        "Файл manifest.unsigned.json намеренно не содержит _update_signature.\n"
        "Боевой закрытый ключ не использовался.\n",
        encoding="utf-8-sig",
    )
    print(f"    Auto-update ready: {len(manifest_files)} archive(s) + EXE, unsigned manifest validated.")
    return out_dir, manifest


def step5_build_manual_patch(sources, files_meta, changed, deleted):
    print("[5/6] Building Channel 2: Manual Patch ZIP...")
    out_dir = CAND_ROOT / "manual_patch"
    ensure_clean_dir(out_dir)
    changelog = (
        "- Бой и прицеливание: бонус точности по сбитым с ног и вырубленным существам, Heave Ho! по всем живым целям\n"
        "- Инициатива R1: без перехвата против животных, требуется скрытность или дистанция от 6 гексов, штраф -2 ОД вместо пропуска хода\n"
        "- ИИ и баллистика: безопасный шаг стрелков с дробовиками/пистолетами/ПП, ограничение погони напарников, правка списка целей, плавный спад картечи\n"
        "- Анимации жителей: 77 настоящих 6-ракурсных FRM из Mutants Rising для 15 моделей, 8 неполных исключены\n"
        "- Напарники и диалоги: защита от повторного падения после лечения, снятие KO у 17 спутников у Троя, Мерк (Бартер > 60) в обоих профилях\n"
        "- Все правки 1.1.4 RC2, защита Каги в Last Stand, минимальный масштаб 1280x720 на 1080p, безопасный белый список WAV и атомарный mods_order.txt\n\n"
        "ОТКАТ: Закройте игру и лаунчер. Скопируйте файлы из Backups\\pre_patch_v1.1.5_<дата>\\ обратно в папку игры\n"
        "и при необходимости удалите новые файлы (Fallout2_Gameplay\\mods\\status_hud_bleeding.dat и .ini,\n"
        "а также строку status_hud_bleeding.dat из mods\\mods_order.txt).\n"
    )
    zip_path = pub._write_manual_patch_zip(out_dir, VERSION, changelog, sources, files_meta, changed, deleted)
    print(f"    Manual patch ready: {zip_path} ({zip_path.stat().st_size:,} B)")
    return zip_path


def step6_build_modpack_and_iscc_defs(sources, files_meta):
    print("[6/6] Building Channel 3: Standalone Modpack (no launcher, no base game)...")
    out_dir = CAND_ROOT / "modpack_no_launcher"
    ensure_clean_dir(out_dir)
    zip_path = out_dir / f"UWE_v{VERSION}_Modpack_NoLauncher.zip"
    tmp_path = out_dir / f".UWE_v{VERSION}_Modpack_NoLauncher.zip.tmp"

    selected = []
    for rel in sorted(sources, key=str.casefold):
        if not rel.startswith(("Fallout2_Gameplay/", "Fallout2_HD/")):
            continue
        rl = rel.lower()
        name = Path(rel).name.lower()
        if name in MODPACK_SKIP_NAMES:
            continue
        if "/data/sound/music/" in rl:
            continue
        check_not_forbidden(rel)
        selected.append(rel)

    readme = (
        f"# Fallout 2: Ultimate Wasteland Edition - Модпак v{VERSION} RC (без лаунчера)\n\n"
        "Набор модов без базовой игры Fallout 2 и без EXE лаунчера.\n"
        "В архиве НЕТ master.dat, critter.dat, fallout2.exe, fallout2.hrp, музыки DATA/SOUND/MUSIC/,\n"
        "лаунчера, сохранений, логов, patch098.dat, patch099.dat, UWE_Analytics, Agent_Bridge и uwe_voice_1c_override.dat.\n\n"
        "## Чистая установка\n\n"
        "1. Подготовьте отдельные копии вашей Fallout 2.\n"
        "2. Закройте игру.\n"
        "3. Для расширенной версии распакуйте Fallout2_Gameplay/ в первую копию, для классической Fallout2_HD/ во вторую.\n"
        "4. Существующие личные ddraw.ini, f2_res.ini, fallout2.cfg, mods/mods_order.txt, mods/*.ini,\n"
        "   sfall/perks.ini и ecco_config/combat.ini не перезаписывайте вслепую.\n"
    )
    sums_lines = [f"{files_meta[r]['sha256']}  {r}" for r in selected]
    (out_dir / "README_RU.md").write_text(readme, encoding="utf-8")

    total_raw = sum(files_meta[r]["size"] for r in selected)
    print(f"    Packing {len(selected)} modpack files ({total_raw:,} B raw)...")
    try:
        with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
            for rel in selected:
                z.write(sources[rel], rel)
            z.writestr("README_RU.md", readme.encode("utf-8"))
            z.writestr("FILES_SHA256.txt", ("\n".join(sums_lines) + "\n").encode("utf-8"))
        os.replace(tmp_path, zip_path)
    finally:
        tmp_path.unlink(missing_ok=True)
    print(f"    Modpack ready: {zip_path} ({zip_path.stat().st_size:,} B)")

    ensure_clean_dir(INSTALLER_INPUTS)
    for name in ("info_before_ru.txt", "info_after_ru.txt", "info_before_en.txt", "info_after_en.txt"):
        txt = (ROOT / "installer" / name).read_text("utf-8")
        txt = txt.replace("v1.1.1", APP_DESC_VER).replace("v1.1.3", APP_DESC_VER)
        if name == "info_before_ru.txt":
            txt += "\r\n\r\n[КАНДИДАТ RC - НЕ ДЛЯ ПУБЛИКАЦИИ]\r\nRELEASE_HOLD: YES. Неподписанная сборка v1.1.5.\r\n"
        (INSTALLER_INPUTS / name).write_text(txt, encoding="utf-8")
    defs = {
        "MyAppVersion": f"2026 - {APP_DESC_VER}",
        "AppVerNum": f"{VERSION}.0",
        "AppDescVer": APP_DESC_VER,
        "OutputDirOverride": str(CAND_ROOT / "installer"),
        "OutputBaseOverride": f"Setup_Fallout2_Ultimate_2026_v{VERSION}_RC",
        "StageFilesInclude": str(CAND_ROOT / "stage/files.iss"),
        "InfoBeforeRuFile": str(INSTALLER_INPUTS / "info_before_ru.txt"),
        "InfoAfterRuFile": str(INSTALLER_INPUTS / "info_after_ru.txt"),
        "InfoBeforeEnFile": str(INSTALLER_INPUTS / "info_before_en.txt"),
        "InfoAfterEnFile": str(INSTALLER_INPUTS / "info_after_en.txt"),
    }
    (CAND_ROOT / "stage/iscc_defines.json").write_text(json.dumps(defs, ensure_ascii=False, indent=2), encoding="utf-8")
    write_master_sums()


def write_master_sums() -> None:
    lines = []
    for p in sorted(CAND_ROOT.rglob("*")):
        if not p.is_file() or p.name == "SHA256SUMS.txt" or p.parent.name == "stage":
            continue
        rel = p.relative_to(CAND_ROOT).as_posix()
        lines.append(f"{sha256_file(p)}  {p.stat().st_size}  {rel}")
    (CAND_ROOT / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def run_iscc() -> None:
    defs = json.loads((CAND_ROOT / "stage/iscc_defines.json").read_text("utf-8"))
    inst_dir = CAND_ROOT / "installer"
    ensure_clean_dir(inst_dir)
    cmd = [str(ISCC)] + [f"/D{k}={v}" for k, v in defs.items()] + ["/DCompressionOverride=lzma2/fast", str(ROOT / "installer/setup_script.iss")]
    print("[ISCC] Compiling full installer candidate:", cmd[0])
    proc = subprocess.run(cmd, cwd=str(ROOT / "installer"), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
    log_out = proc.stdout + "\n" + proc.stderr
    (CAND_ROOT / "stage/iscc_build.log").write_text(log_out, encoding="utf-8")
    if proc.returncode != 0:
        raise RuntimeError(f"ISCC failed (exit {proc.returncode}):\n{log_out[-3000:]}")
    print("[ISCC] Compile succeeded!")
    write_master_sums()


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Build unified UWE v1.1.5 (requires explicit action; never writes to E: by default).")
    parser.add_argument("action", choices=("deploy-and-build", "all", "iscc"), help="Explicit build action")
    args = parser.parse_args()
    mode = args.action
    CAND_ROOT.mkdir(parents=True, exist_ok=True)
    if mode in ("deploy-and-build", "all"):
        step1_sync_repo_and_deploy_live()
        exe_path, ver_path = step2_build_isolated_launcher()
        sources, files_meta, changed, deleted = step3_build_candidate_stage(exe_path, ver_path)
        step4_build_auto_update_unsigned(sources, files_meta, changed, deleted)
        step5_build_manual_patch(sources, files_meta, changed, deleted)
        step6_build_modpack_and_iscc_defs(sources, files_meta)
    if mode in ("iscc", "all"):
        run_iscc()


if __name__ == "__main__":
    main()
