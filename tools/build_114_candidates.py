# -*- coding: utf-8 -*-
"""Build all four local UWE 1.1.4 RC candidate channels under
E:\\Projects\\Fallout2_Dist\\Candidates\\v1.1.4\\ without touching:
  - E:\\Games\\Fallout2_Ultimate (remains 1.1.3)
  - E:\\Projects\\Fallout2_Dist\\Updates\\v1.1.3
  - production private keys, Git, GitHub, or cloud storage
  - game / launcher / installer executables (never executed!)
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
V113_DIR = Path(r"E:\Projects\Fallout2_Dist\Updates\v1.1.3")
CAND_ROOT = Path(r"E:\Projects\Fallout2_Dist\Candidates\v1.1.4")
TMP = ROOT / "_tmp_114_rc"
LAUNCHER_BUILD = TMP / "launcher_build"
INSTALLER_INPUTS = TMP / "installer_inputs"
ISCC = Path(r"C:\Users\Геннадий\AppData\Local\Programs\Inno Setup 6\ISCC.exe")

sys.path[:0] = [str(ROOT / "launcher_nextgen"), str(ROOT / "tools")]
import publish_update as pub
import release_staging as rs
import update_scope as scope
import update_trust
import updater
from PyInstaller.archive.readers import CArchiveReader

VERSION = "1.1.4"
APP_DESC_VER = "v1.1.4-rc"
NOW_STR = time.strftime("%Y-%m-%d %H:%M:%S")
FORBIDDEN_SUBSTRINGS = (
    "patch098", "patch099", "uwe_analytics", "uwe_voice_1c_override",
    "play_fallout2.bat", "play_dustlight.bat", "hd_art_missing.txt",
    "savegame", ".pem", ".key", ".pfx", ".p12",
)
MODPACK_SKIP_NAMES = {
    "master.dat", "critter.dat", "fallout2.exe", "fallout2.hrp",
    "checksums.json", "version.json", "launcher_config.json",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while buf := f.read(1024 * 1024):
            h.update(buf)
    return h.hexdigest()


def ensure_clean_dir(p: Path):
    if p.exists():
        shutil.rmtree(p)
    p.mkdir(parents=True, exist_ok=True)


def check_not_forbidden(rel: str):
    rl = rel.replace("\\", "/").lower()
    for bad in FORBIDDEN_SUBSTRINGS:
        if bad in rl:
            raise RuntimeError(f"FORBIDDEN entry detected: {rel} (matched {bad})")


def step1_build_isolated_launcher() -> tuple[Path, Path]:
    print("[1/5] Building isolated 1.1.4 candidate launcher EXE...")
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

    # Set version 1.1.4 ONLY inside isolated build copy
    ver_data = {
        "game_version": VERSION,
        "launcher_version": VERSION,
        "updated_at": NOW_STR,
    }
    ver_path = LAUNCHER_BUILD / "version.json"
    ver_path.write_text(json.dumps(ver_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Point _gp_defaults in isolated .spec to master repo release_defaults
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
        raise RuntimeError(f"PyInstaller failed:\n{proc.stdout[-2000:]}\n{proc.stderr[-2000:]}")

    exe_path = LAUNCHER_BUILD / "dist" / pub.EXE
    if not exe_path.is_file():
        raise RuntimeError(f"Built EXE missing: {exe_path}")

    # Verify EXE contents strictly via CArchiveReader (zero execution)
    arc = CArchiveReader(str(exe_path))
    pyz = pub.verify_bundled_auth(arc, LAUNCHER_BUILD)
    trust = pyz.extract("update_trust")
    assert not update_trust.TEST_ONLY and update_trust.PUBLIC_KEYS_HEX in trust.co_consts
    assert "System" not in pyz.toc
    ver_in = json.loads(arc.extract("version.json").decode("utf-8-sig"))
    assert ver_in["game_version"] == VERSION and ver_in["launcher_version"] == VERSION, ver_in
    assert arc.extract("checksums.json") == (LAUNCHER_BUILD / "checksums.json").read_bytes()

    gp_def = ROOT / "installer/release_defaults/Fallout2_Gameplay"
    for name in sorted(updater.GAMEPLAY_DEFAULTS):
        key = next((k for k in arc.toc if k.replace("\\", "/") == "ini_defaults/" + name), None)
        assert key and arc.extract(key) == (gp_def / "mods" / name).read_bytes(), f"ini_defaults/{name}"
    for rel in sorted(updater.GAMEPLAY_CONFIG_DEFAULTS):
        key = next((k for k in arc.toc if k.replace("\\", "/") == "config_defaults/" + rel), None)
        assert key and arc.extract(key) == (gp_def / rel).read_bytes(), f"config_defaults/{rel}"
    ord_key = next((k for k in arc.toc if k.replace("\\", "/") == "order_defaults/mods_order.txt"), None)
    assert ord_key and arc.extract(ord_key) == (gp_def / "mods/mods_order.txt").read_bytes()

    posters = sorted(k.replace("\\", "/") for k in arc.toc if k.replace("\\", "/").startswith("ui/assets/posters/"))
    assert len(posters) == 57 and all(p.endswith(".webp") for p in posters), len(posters)
    print(f"    EXE verified: {exe_path.stat().st_size:,} B, sha={sha256_file(exe_path)}, ini=8, cfg=2, ord=1, posters=57webp")
    return exe_path, ver_path


def step2_build_candidate_stage(exe_path: Path, ver_path: Path):
    print("[2/5] Preparing unified 1.1.4 candidate stage & PATCH_INPUTS_1_1_4.json...")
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
        elif rel == "Fallout2_HD/CHANGELOG_2026.txt":
            # Sync stale HD copy ONLY inside candidate outputs; live Fallout2_HD remains untouched
            p = ROOT / "CHANGELOG_2026.txt"
        else:
            p = rs.source(ROOT, LIVE, rel)
        sources[rel] = p
        files_meta[rel] = {"size": p.stat().st_size, "sha256": sha256_file(p)}

    # Run release_staging.check_payload() on unified candidate inputs
    ver_info = rs.check_payload(sources, files_meta)
    assert ver_info["game_version"] == VERSION and ver_info["launcher_version"] == VERSION

    # Also assert zero references to forbidden items in mods_order.txt & checksums.json
    for rel in ("Fallout2_Gameplay/mods/mods_order.txt", "Fallout2_HD/mods/mods_order.txt", "checksums.json"):
        txt = sources[rel].read_text("utf-8", errors="ignore").lower()
        for bad in ("patch098", "patch099", "uwe_analytics", "uwe_voice_1c"):
            assert bad not in txt, f"Forbidden ref {bad} in {rel}"

    # Verify AllowDShowSound=1 & ItemInstantMoveKey=29 in both release_defaults ddraw.ini
    for prof in ("Fallout2_Gameplay", "Fallout2_HD"):
        dd = sources[f"{prof}/ddraw.ini"].read_text("latin1")
        assert re.search(r"(?mi)^\s*AllowDShowSound\s*=\s*1\s*$", dd), f"AllowDShowSound!=1 in {prof}"
        assert re.search(r"(?mi)^\s*ItemInstantMoveKey\s*=\s*29\s*$", dd), f"ItemInstantMoveKey!=29 in {prof}"

    # Write candidate allowlist, manifest, files.iss
    lock_obj = {"schema": 1, "files": {k: v["sha256"] for k, v in files_meta.items()}}
    lock_bytes = rs.encode(lock_obj)
    (stage_dir / "allowlist_1_1_4.json").write_bytes(lock_bytes)
    (stage_dir / "manifest.json").write_bytes(rs.as_manifest(files_meta, ver_info, lock_bytes))
    iss_bytes = rs.inno_files(sources, files_meta)
    (stage_dir / "files.iss").write_bytes(iss_bytes)

    # Confirm protection flags in generated files.iss
    iss_txt = iss_bytes.decode("utf-8-sig")
    for must_protect in (
        r'DestName: "perks.ini";',
        r'DestName: "combat.ini";',
        r'DestName: "status_hud_bleeding.ini";',
        r'DestName: "mods_order.txt";',
    ):
        hits = [ln for ln in iss_txt.splitlines() if must_protect in ln and "Fallout2_Gameplay" in ln and "balance_presets" not in ln]
        assert hits, f"Missing in files.iss: {must_protect}"
        for h in hits:
            assert "onlyifdoesntexist uninsneveruninstall" in h, f"Missing protection flag: {h}"

    # Compute exact cumulative delta vs release_baseline.json (1.1.0) AND diff vs actual v1.1.3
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

    # Effective v1.1.3 state (1.1.0 baseline overlaid by real signed v1.1.3 ZIPs + deleted)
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
                eff_113[pub.windows_path_key(nm)] = (nm, hashlib.sha256(raw).hexdigest(), len(raw))
    eff_113[pub.windows_path_key(pub.EXE)] = (
        pub.EXE, v113_manifest["launcher_exe"]["sha256"], v113_manifest["launcher_exe"]["size"]
    )

    # Build expanded PATCH_INPUTS_1_1_4.json (NO wildcards!)
    new_items, replaced_items, migrated_items, deleted_items = [], [], [], []
    all_fix202_ru = set(
        p.relative_to(ROOT / "Backups/pre_FIX202_uncensored_18plus_20261229/gp").as_posix().removesuffix(".DID_NOT_EXIST")
        for p in (ROOT / "Backups/pre_FIX202_uncensored_18plus_20261229/gp").rglob("*") if p.is_file()
    )
    for rel in sorted(files_meta):
        meta = files_meta[rel]
        wk = pub.windows_path_key(rel)
        old_113 = eff_113.get(wk)
        is_mig = scope.personalized(rel) or scope.is_mutable_order(rel) or scope.is_migrated_config(rel)
        changed_vs_113 = (old_113 is None) or (old_113[1] != meta["sha256"])
        if not changed_vs_113:
            continue
        rec = {
            "rel_path": rel,
            "source": str(sources[rel]),
            "profile": scope.lane(rel),
            "size": meta["size"],
            "old_113_sha256": old_113[1] if old_113 else None,
            "old_113_size": old_113[2] if old_113 else None,
            "new_sha256": meta["sha256"],
            "channel": (
                "exe_defaults+manual+modpack+installer" if is_mig
                else ("auto_update+manual+installer" if scope.lane(rel) == "launcher" or "data/sound/music" in rel.lower()
                      else "auto_update+manual+modpack+installer")
            ),
            "tag": (
                "FIX-202" if any(rel.lower().endswith(x.lower()) for x in all_fix202_ru) and "rpu_russian_uncensored.dat" in rel
                else ("FIX-203" if ("scrnset.msg" in rel.lower() or "db_enchanced_miria.dat" in rel.lower() or "turn07_" in rel.lower())
                      else ("FIX-207" if any(x in rel.lower() for x in ("status_hud_bleeding", "combat_ballistics.dat", "ecco_top_compat.dat", "qa_ecco_apcost_fix.dat", "qa_medicine_nagor_revive.dat", "perks.ini", "combat.ini"))
                            else "UWE-1.1.4"))
            ),
        }
        if is_mig:
            rec["migration"] = "preserve_user_settings_and_merge_or_stock_sha_replace"
            migrated_items.append(rec)
        elif old_113 is None:
            new_items.append(rec)
        else:
            replaced_items.append(rec)
    for d in deleted:
        deleted_items.append({"rel_path": d["path"], "old_110_sha256": d["sha256"], "reason": "Removed since 1.1.0 (already in v1.1.3 deleted list)"})

    excluded_list = [
        {"path": "Fallout2_Gameplay/patch098.dat", "reason": "Local Astra AI-VIC-SULIK experiment"},
        {"path": "Fallout2_Gameplay/patch099.dat", "reason": "Local telemetry LOCAL-STATS v3"},
        {"path": "Fallout2_Gameplay/UWE_Analytics/", "reason": "Local telemetry CSV/HTML"},
        {"path": "Fallout2_Gameplay/mods/uwe_voice_1c_override.dat", "reason": "Local 1C override (105 MB, not in mods_order.txt)"},
        {"path": "Fallout2_Gameplay/fallout2.hrp", "reason": "Patched derivative of vanilla fallout2.exe (excluded from modpack)"},
        {"path": "Fallout2_Gameplay/Play_Fallout2.bat", "reason": "Local shortcut (not in allowlist)"},
        {"path": "Fallout2_HD/Play_Dustlight.bat", "reason": "Local shortcut (not in allowlist)"},
        {"path": "Fallout2_HD/hd_art_missing.txt", "reason": "Local diagnostic report"},
        {"path": str(ROOT / "Fallout2_NextGen_Launcher.exe"), "reason": "Stale 126 MB root EXE (revoked key aa048e5c...)"},
        {"path": "*/DATA/SAVEGAME/*, */ddraw.ini (live), */fallout2.cfg (live), Backups/*, *.log, *.key, *.pem", "reason": "Personal/runtime/secrets"},
    ]

    inputs_compat = {r["rel_path"]: [r["tag"], r["new_sha256"]] for r in (new_items + replaced_items + migrated_items)}
    doc = {
        "schema": "uwe_patch_inputs_1_1_4_expanded_v1",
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
            "deleted_since_110": len(deleted_items),
            "excluded": len(excluded_list),
        },
        "caveats": [
            "No full 1.1.3 5 GB installer or 1.1.3 release_baseline.json exists on disk; auto-update and manual patch remain cumulative against 1.1.0 baseline.",
            "RC195_MOD_Beta Setup EXEs and builder script are absent on disk; upgrade compatibility from RC195_MOD_Beta is unverified.",
            "sFall 5.1.5.1 SSL exposes no is_new_game opcode: an untouched 1.1.3 save still in Arroyo Temple (map=126) with level=1, XP=0 in the first game hour is indistinguishable from a new game for Gifted.",
            "Live E:\\Games\\Fallout2_Ultimate remains at version 1.1.3; Fallout2_HD/CHANGELOG_2026.txt was synced ONLY inside candidate outputs (0db7e8bcaabc).",
        ],
        "new": new_items,
        "replaced": replaced_items,
        "migrated_preserve_settings": migrated_items,
        "deleted": deleted_items,
        "excluded": excluded_list,
        "inputs": inputs_compat,
    }
    (ROOT / "Docs/PATCH_INPUTS_1_1_4.json").write_bytes((json.dumps(doc, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    print(f"    Stage ready: {len(files_meta)} total, {len(changed_cum)} cumulative delta, {len(deleted)} deleted")
    print(f"    vs 1.1.3: new={len(new_items)} replaced={len(replaced_items)} migrated={len(migrated_items)} excluded={len(excluded_list)}")
    return sources, files_meta, changed_cum, deleted


def step3_build_auto_update_unsigned(sources: dict[str, Path], files_meta: dict[str, dict], changed: list[str], deleted: list[dict]):
    print("[3/5] Building Channel 1: Auto-update (UNSIGNED candidate)...")
    out_dir = CAND_ROOT / "auto_update"
    out_dir.mkdir(parents=True, exist_ok=True)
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
        "changelog": "UWE v1.1.4 RC (unsigned candidate): Status HUD (bleeding/poison/bombs), Weapon Glow, Gifted cadence, Bruiser/Snakeater/Low BP/Wolverine, per-weapon reload 2/3/4 (Fast Reload 1/1/2), Heave Ho! in V3.2, balance switch A+, FIX-202/203 translations, compact WebP launcher, safe INI migrations.",
        "files": manifest_files,
        "deleted": deleted,
        "launcher_exe": {
            "url": f"https://github.com/{pub.GITHUB_REPO}/releases/download/{tag}/Fallout2_NextGen_Launcher.exe",
            "size": launcher_dst.stat().st_size,
            "sha256": sha256_file(launcher_dst),
        },
    }
    # Validate manifest structure with real updater.validate() (unsigned!)
    updater.validate(manifest)
    # Explicitly confirm personalized/migrated/order files are NOT in any patch_core zip
    for mf in manifest_files:
        if mf["path"].endswith(".zip") and "target_path" not in mf:
            with zipfile.ZipFile(out_dir / mf["path"]) as z:
                for nm in z.namelist():
                    assert not scope.personalized(nm) and not scope.is_mutable_order(nm) and not scope.is_migrated_config(nm), f"Protected file leaked into {mf['path']}: {nm}"
                    check_not_forbidden(nm)

    (out_dir / "manifest.unsigned.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (out_dir / "README_UNSIGNED_RU.txt").write_text(
        "ВНИМАНИЕ: НЕПОДПИСАННЫЙ КАНДИДАТ АВТООБНОВЛЕНИЯ UWE 1.1.4 RC.\n"
        "НЕ ВЫДАВАТЬ ИГРОКАМ. RELEASE_HOLD: YES.\n"
        "Файл manifest.unsigned.json намеренно не содержит _update_signature.\n"
        "Боевой закрытый ключ не использовался.\n",
        encoding="utf-8-sig",
    )
    print(f"    Auto-update ready: {len(manifest_files)} archive(s) + EXE, unsigned manifest validated.")
    return out_dir, manifest


def step4_build_manual_patch(sources: dict[str, Path], files_meta: dict[str, dict], changed: list[str], deleted: list[dict]):
    print("[4/5] Building Channel 2: Manual Patch ZIP...")
    out_dir = CAND_ROOT / "manual_patch"
    changelog = (
        "- Нативные плашки КРОВЬ / ЯД / БОМБА (только Gameplay, отключаются в mods/status_hud_bleeding.ini)\n"
        "- Кровотечение героя с адаптацией Mutants Rising, перки Низкое давление и Росомаха\n"
        "- Одарённый: шаг перков 4 для новых героев; Змееед с 3 уровня; Хулиган +2 ST / -1 AP / +20 lbs\n"
        "- Перезарядка 2/3/4 ОД (Fast Reload 1/1/2), возвращены melee_gore_dmg в [DEATHANIM]\n"
        "- Умеренная подсветка плазмы/импульса/огнемёта в активной руке при наличии заряда\n"
        "- Восстановлен Heave Ho! +2/+4 в AimedV32; переключатель баланса UWE / Classic EcCo\n"
        "- Переводы 18+ (66 RU файлов) и EN scrnset.msg/combatai/pro_crit; компактный WebP-лаунчер 1.1.4\n\n"
        "ОТКАТ: Закройте игру и лаунчер. Скопируйте файлы из Backups\\pre_patch_v1.1.4_<дата>\\ обратно в папку игры\n"
        "и при необходимости удалите новые файлы (Fallout2_Gameplay\\mods\\status_hud_bleeding.dat и .ini,\n"
        "а также строку status_hud_bleeding.dat из mods\\mods_order.txt).\n"
    )
    zip_path = pub._write_manual_patch_zip(out_dir, VERSION, changelog, sources, files_meta, changed, deleted)
    return zip_path


def step5_build_modpack_no_launcher(sources: dict[str, Path], files_meta: dict[str, dict]):
    print("[5/5] Building Channel 3: Standalone Modpack (no launcher, no base game)...")
    out_dir = CAND_ROOT / "modpack_no_launcher"
    out_dir.mkdir(parents=True, exist_ok=True)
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
        f"# Fallout 2: Ultimate Wasteland Edition — Модпак v{VERSION} RC (без лаунчера)\n\n"
        "**Это набор модов без базовой игры Fallout 2 и без EXE лаунчера.**\n"
        "В архиве НЕТ `master.dat`, `critter.dat`, `fallout2.exe`, `fallout2.hrp`, музыки `DATA/SOUND/MUSIC/`,\n"
        "лаунчера, личных сохранений, логов, `patch098.dat`, `patch099.dat`, `UWE_Analytics` и `uwe_voice_1c_override.dat`.\n\n"
        "## Чистая установка на собственную игру\n\n"
        "1. Подготовьте две (или одну нужную) отдельные копии вашей законной Fallout 2 (ожидаемые хэши базы:\n"
        "   `master.dat` `0906a1d639fd...`, `critter.dat` `da83d615967c...`, `fallout2.exe` LAA `b3b100fd6fe4...`).\n"
        "2. Закройте игру.\n"
        "3. Для расширенной версии распакуйте содержимое `Fallout2_Gameplay/` в папку первой копии.\n"
        "   Для классической (чистый RPU без EcCo и авторских механик) распакуйте `Fallout2_HD/` в папку второй копии.\n"
        "4. Если у вас уже есть личные `ddraw.ini`, `f2_res.ini`, `fallout2.cfg`, `mods/mods_order.txt`, `mods/*.ini`,\n"
        "   `sfall/perks.ini` или `ecco_config/combat.ini`, не перезаписывайте их вслепую — перенесите только новые секции и ключи.\n\n"
        "## Обновление со старого модпака\n\n"
        "- Совместимость прямого обновления с `UWE 1.1.1 RC195-MOD Beta` **НЕ подтверждена**: исходные установщики\n"
        "  `Setup_UWE_RC195_MOD_Beta.exe` / `Setup_UWE_RC195_MOD_Locale.exe` и их скрипты сборки отсутствуют на диске.\n"
        "- Безопасный способ: сделайте резервную копию текущей папки `mods\\`, `sfall\\`, `ecco_config\\`, `ddraw.ini`, `f2_res.ini`, `fallout2.cfg`,\n"
        "  затем ставьте модпак в чистую копию или переносите файлы с ручной сверкой `mods_order.txt`, `sfall/perks.ini`, `ecco_config/combat.ini` и `mods/status_hud_bleeding.ini`.\n\n"
        "## Откат\n\n"
        "Закройте игру и восстановите сохранённые до установки папки `mods\\`, `sfall\\`, `ecco_config\\` и конфиги из резервной копии.\n"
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
    return zip_path, len(selected), total_raw


def step6_prepare_installer_inputs() -> dict[str, str]:
    ensure_clean_dir(INSTALLER_INPUTS)
    for name in ("info_before_ru.txt", "info_after_ru.txt", "info_before_en.txt", "info_after_en.txt"):
        txt = (ROOT / "installer" / name).read_text("utf-8")
        txt = txt.replace("v1.1.1", APP_DESC_VER).replace("v1.1.3", APP_DESC_VER)
        if name == "info_before_ru.txt":
            txt += "\r\n\r\n[КАНДИДАТ RC — НЕ ДЛЯ ПУБЛИКАЦИИ]\r\nУстановленная рабочая версия на E: не изменялась.\r\n"
        (INSTALLER_INPUTS / name).write_text(txt, encoding="utf-8")
    return {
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


def write_master_sums():
    lines = []
    for p in sorted(CAND_ROOT.rglob("*")):
        if not p.is_file() or p.name == "SHA256SUMS.txt" or p.parent.name == "stage":
            continue
        rel = p.relative_to(CAND_ROOT).as_posix()
        lines.append(f"{sha256_file(p)}  {p.stat().st_size}  {rel}")
    (CAND_ROOT / "SHA256SUMS.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all_no_iscc"
    CAND_ROOT.mkdir(parents=True, exist_ok=True)
    if mode in ("all_no_iscc", "all"):
        exe_path, ver_path = step1_build_isolated_launcher()
        sources, files_meta, changed, deleted = step2_build_candidate_stage(exe_path, ver_path)
        step3_build_auto_update_unsigned(sources, files_meta, changed, deleted)
        step4_build_manual_patch(sources, files_meta, changed, deleted)
        step5_build_modpack_no_launcher(sources, files_meta)
        defs = step6_prepare_installer_inputs()
        (CAND_ROOT / "stage/iscc_defines.json").write_text(json.dumps(defs, ensure_ascii=False, indent=2), encoding="utf-8")
        write_master_sums()
    if mode in ("iscc", "all"):
        defs = json.loads((CAND_ROOT / "stage/iscc_defines.json").read_text("utf-8"))
        (CAND_ROOT / "installer").mkdir(parents=True, exist_ok=True)
        cmd = [str(ISCC)] + [f"/D{k}={v}" for k, v in defs.items()] + ["/DCompressionOverride=lzma2/fast", str(ROOT / "installer/setup_script.iss")]
        print("[ISCC] Compiling full installer candidate:", cmd[0])
        proc = subprocess.run(cmd, cwd=str(ROOT / "installer"), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=1800)
        log_out = proc.stdout + "\n" + proc.stderr
        (CAND_ROOT / "stage/iscc_build.log").write_text(log_out, encoding="utf-8")
        if proc.returncode != 0:
            raise RuntimeError(f"ISCC failed (exit {proc.returncode}):\n{log_out[-3000:]}")
        print("[ISCC] Compile succeeded!")
        write_master_sums()


if __name__ == "__main__":
    main()
