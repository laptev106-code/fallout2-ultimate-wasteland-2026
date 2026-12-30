"""Build a SHA-pinned, zero-copy release view. Never enumerate player profiles.

review prints changes to already approved destinations, prepare writes only a
small manifest and an exact Inno include, verify rechecks both and all inputs.
New paths require an explicit reviewed edit to installer/release_allowlist.json.
No CLI action installs, signs, publishes or modifies an installed game.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile

PROJECT = Path(__file__).resolve().parents[1]
INSTALLED = Path(r"E:\Games\Fallout2_Ultimate")
sys.path.insert(0, str(PROJECT / "launcher_nextgen"))
import update_scope as scope

EXE = "Fallout2_NextGen_Launcher.exe"
LOCK = "installer/release_allowlist.json"
STAGE = "installer/release_stage"
PRESET_RATES = {"balance_presets/baseline_verified/ddraw.ini": 14,
                "balance_presets/rework_2026/ddraw.ini": 28}
ROOT_FILES = {EXE, "checksums.json", "version.json", "CHANGELOG_2026.txt",
              "README.md", "CREDITS.md", "MASTER_CHANGELOG.md", "ENGINE_AUDIT_PROTOCOL.md",
              "FALLOUT_LORE_CANON.md", "PROJECT_MAP.md", "PRODUCT.md"}
GUIDES = {"Docs/Fallout2_Manual.pdf", "Docs/Restoration_Project_Walkthrough.html",
          "Docs/Fallout_Bible.pdf", "Docs/Nearly_Ultimate_Fallout2_Guide.html",
          "Docs/RP_Walkthrough_(RU).pdf"}
REQUIRED = {EXE, "checksums.json", "version.json", "CHANGELOG_2026.txt",
            "launcher_nextgen/ui/index.html", "launcher_nextgen/presets/reshade/d3d9.dll"}


def digest(path):
    with Path(path).open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def encode(obj):
    return (json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def unique(pairs):
    out = {}
    seen = set()
    for key, value in pairs:
        if key.casefold() in seen:
            raise ValueError(f"Duplicate Windows key: {key}")
        out[key] = value
        seen.add(key.casefold())
    return out


def read(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique)


def atomic(path, data):
    path = Path(path)
    if path.resolve() != path.absolute():
        raise ValueError(f"Redirected output: {path.name}")
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
        tmp = Path(out.name)
        out.write(data)
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def approved_path(rel):
    if "\\" in rel or scope.runtime(rel):
        return False
    if rel in ROOT_FILES or rel in GUIDES or rel in PRESET_RATES:
        return True
    if rel.startswith(("launcher_nextgen/ui/", "launcher_nextgen/presets/")):
        return Path(rel).suffix.casefold() in {
            ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".ico", ".acm", ".ogg",
            ".css", ".js", ".html", ".woff", ".woff2", ".ttf", ".wav", ".mp3",
            ".fx", ".fxh", ".md", ".ini", ".dll"}
    if rel.startswith("balance_presets/"):
        return bool(re.fullmatch(
            r"balance_presets/(?:baseline_verified|rework_2026)/(?:mods|sfall|ecco_config)/[^/]+\.ini",
            rel, re.I))
    return (rel.partition("/")[0] in scope.PROFILES and "/" in rel
            and not rel.casefold().endswith((".bat", ".cmd", ".ps1", ".py", ".vbs")))


def component(rel):
    return "gameplay" if rel.startswith("balance_presets/") else scope.lane(rel)


def source(project, installed, rel):
    if not approved_path(rel):
        raise ValueError(f"Forbidden release destination: {rel}")
    base = Path(project).absolute()
    name = rel
    if scope.personalized(rel) or scope.is_mutable_order(rel) or scope.is_migrated_config(rel) or rel in PRESET_RATES:
        name = "installer/release_defaults/" + rel
    elif scope.lane(rel) != "launcher":
        base = Path(installed).absolute()
    elif rel == EXE:
        name = "dist/" + rel
    elif rel in {"checksums.json", "version.json"}:
        name = "launcher_nextgen/" + rel
    elif rel == "ENGINE_AUDIT_PROTOCOL.md":
        name = "Docs/" + rel
    path = base / name
    if path.resolve() != path or not path.is_file() or any(ch in str(path) for ch in '{}"\n\r'):
        raise ValueError(f"Missing, unsafe or redirected release source: {rel}")
    return path


def lockfile(project):
    raw = read(Path(project) / LOCK)
    if raw.get("schema") != 1 or not isinstance(raw.get("files"), dict) or not raw["files"]:
        raise ValueError("Invalid or empty release allowlist")
    for rel, pin in raw["files"].items():
        if not approved_path(rel) or not re.fullmatch("[0-9a-f]{64}", pin):
            raise ValueError(f"Invalid allowlist entry: {rel}")
    return raw["files"]


def inspect(project, installed):
    pins = lockfile(project)
    sources, files = {}, {}
    for rel in sorted(pins, key=str.casefold):
        path = source(project, installed, rel)
        sources[rel] = path
        files[rel] = {"size": path.stat().st_size, "sha256": digest(path)}
    wanted = {name: data["sha256"] for name, data in files.items()}
    next_lock = encode({"schema": 1, "files": wanted})
    changes = {rel: (pins[rel], sha) for rel, sha in wanted.items() if pins[rel] != sha}
    return sources, files, next_lock, changes


def check_payload(sources, files):
    indexed = {name.casefold(): meta for name, meta in files.items()}
    if not REQUIRED.issubset(files) or len(indexed) != len(files):
        raise ValueError("Missing or ambiguous release files")
    if any(rel.startswith("balance_presets/") for rel in files):
        for rel, rate in PRESET_RATES.items():
            body = f"[Misc]\nWorldMapEncounterRate={rate}\n".encode("ascii")
            if rel not in files or sources[rel].read_bytes().replace(b"\r\n", b"\n") != body:
                raise ValueError(f"Unreviewed or missing preset projection: {rel}")
    for profile in scope.PROFILES:
        for name in sorted(scope.PROFILE_DEFAULTS | {
                "mods/mods_order.txt", "master.dat", "critter.dat", "fallout2.exe", "ddraw.dll"}):
            rel = (profile + "/" + name).casefold()
            if rel not in indexed:
                raise ValueError(f"Missing profile file: {rel}")
        order = sources[profile + "/mods/mods_order.txt"]
        for raw in order.read_bytes().splitlines():
            item = raw.removeprefix(b"\xef\xbb\xbf").partition(b";")[0].strip()
            if not item:
                continue
            key = (profile + "/mods/" + item.decode("ascii")).casefold()
            if key not in indexed and not any(k.startswith(key + "/") for k in indexed):
                raise ValueError(f"Missing ordered mod: {key}")
            if profile == "Fallout2_HD" and "ecco" in key:
                raise ValueError(f"EcCo enabled in HD: {key}")
        for name in sorted(scope.PROFILE_DEFAULTS):
            data = sources[profile + "/" + name].read_bytes()
            if re.search(rb"(?m)^[^;\r\n]*[a-zA-Z]:[\\/]", data):
                raise ValueError(f"Machine-dependent path: {profile}/{name}")
            fields = {}
            for line in data.splitlines():
                key, sep, val = line.strip().partition(b"=")
                if sep and not key.startswith(b";"):
                    fields[key.strip().lower()] = val.strip()
            if name == "ddraw.ini":
                if (fields.get(b"limitfps") != b"0" or fields.get(b"graphicswidth") != b"1280"
                        or fields.get(b"graphicsheight") != b"720" or fields.get(b"autoquicksave") != b"0"):
                    raise ValueError(f"Non-default graphics or F5: {profile}")
                if profile == "Fallout2_HD" and any(k in fields for k in (
                        b"derivedstats", b"skillsfile", b"perksfile", b"booksfile", b"drugsfile")):
                    raise ValueError("HD contains active EcCo configuration")
            elif name == "f2_res.ini":
                if (fields.get(b"scr_width"), fields.get(b"scr_height"), fields.get(b"refresh_rate")) != (
                        b"1280", b"720", b"0"):
                    raise ValueError(f"Non-default HRP settings: {profile}")
    checks = read(sources["checksums.json"])
    if not checks or {scope.lane(name) for name in checks} != {"gameplay", "hd"}:
        raise ValueError("Both profiles require integrity checks")
    for rel, entry in checks.items():
        key = rel.replace("\\", "/").casefold()
        real = indexed.get(key)
        if not real or real["size"] != entry["size"] or real["sha256"] != entry["sha256"]:
            raise ValueError(f"Integrity mismatch: {rel}")
        if "order_variants" in entry:
            if not isinstance(entry["order_variants"], list) or not entry["order_variants"]:
                raise ValueError(f"Invalid order_variants: {rel}")
            for var in entry["order_variants"]:
                if (not isinstance(var, dict) or var.get("mode") not in scope.BALANCE_MODES
                        or var.get("voice") not in ("russian", "english")
                        or not re.fullmatch("[0-9a-f]{64}", str(var.get("sha256", "")))
                        or not isinstance(var.get("size"), int) or var["size"] <= 0):
                    raise ValueError(f"Invalid order_variants entry: {rel}")
            if scope.is_mutable_order(rel) and "fallout2_gameplay/mods/combat_ballistics.dat" not in indexed:
                raise ValueError("Missing combat_ballistics.dat required for balance switcher")
    version = read(sources["version.json"])
    for key in ("game_version", "launcher_version"):
        if not re.fullmatch(r"\d+\.\d+\.\d+", version[key]):
            raise ValueError(f"Invalid {key}")
    return version


def inno_files(sources, files):
    lines = ["; Generated by release_staging.py. Verify before ISCC; do not edit."]
    for rel in sorted(files, key=str.casefold):
        dest = Path(rel)
        folder = "{app}" + (("\\" + str(dest.parent).replace("/", "\\")) if dest.parent != Path(".") else "")
        flags = "ignoreversion"
        if scope.personalized(rel) or scope.is_mutable_order(rel) or scope.is_migrated_config(rel):
            flags += " onlyifdoesntexist uninsneveruninstall"
        lines.append(f'Source: "{sources[rel]}"; DestDir: "{folder}"; DestName: "{dest.name}"; '
                     f'Hash: "{files[rel]["sha256"]}"; Flags: {flags}; Components: {component(rel)}')
    return ("\r\n".join(lines) + "\r\n").encode("utf-8-sig")


def as_manifest(files, version, lock_bytes):
    return encode({"schema": 1, "allowlist_sha256": hashlib.sha256(lock_bytes).hexdigest(),
                   "version": version, "files": files})


def prepare(project, installed, approval=None, verify=False, candidate=False):
    project, installed = Path(project), Path(installed)
    stage = project / STAGE
    sources, files, lock, changes = inspect(project, installed)
    if changes and (verify or not approval or approval != hashlib.sha256(lock).hexdigest()):
        raise ValueError(f"{len(changes)} unapproved SHA changes. Run review first.")
    version = check_payload(sources, files)
    for rel in (EXE, "version.json", "checksums.json", "CHANGELOG_2026.txt"):
        # A local, unpublished candidate may precede deployment to the live game.
        # Keep the reviewed file pins, integrity manifest and version checks mandatory.
        if candidate and rel in (EXE, "checksums.json"):
            continue
        if digest(Path(installed) / rel) != files[rel]["sha256"]:
            raise ValueError(f"Project/install mismatch: {rel}")
    manifest = as_manifest(files, version, lock)
    include = inno_files(sources, files)
    if verify:
        if (stage / "manifest.json").read_bytes() != manifest or (stage / "files.iss").read_bytes() != include:
            raise ValueError("Stale or modified stage, run prepare")
    else:
        if changes:
            atomic(project / LOCK, lock)
        atomic(stage / "manifest.json", manifest)
        atomic(stage / "files.iss", include)
    return sources, files, version


def baseline(files, version):
    return {"baseline_version": version["game_version"], "created_at": version["updated_at"],
            "launcher_sha256": files[EXE]["sha256"], "files": {k: v for k, v in files.items() if k != EXE}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("review", "prepare", "verify", "baseline"))
    parser.add_argument("--installed", type=Path, default=INSTALLED)
    parser.add_argument("--candidate", action="store_true", help="Build before deploying launcher/checksums to the live runtime")
    parser.add_argument("--approve", help="SHA-256 of a reviewed replacement lock, never adds new paths")
    args = parser.parse_args()
    if args.approve and args.action != "prepare":
        parser.error("--approve is only valid for prepare")
    if args.action == "review":
        _, files, lock, changes = inspect(PROJECT, args.installed)
        for rel, (old, new) in changes.items():
            print(f"{rel}: {old} -> {new}")
        print(f"files={len(files)} changes={len(changes)} lock={hashlib.sha256(lock).hexdigest()}")
        return
    sources, files, version = prepare(PROJECT, args.installed, args.approve, args.action != "prepare", args.candidate)
    if args.action == "baseline":
        # Explicit output, not an implicit rewrite of the last published baseline.
        atomic(PROJECT / STAGE / "release_baseline.json", encode(baseline(files, version)))
    print(f"{args.action}: {len(files)} files, {sum(x['size'] for x in files.values())} bytes; "
          f"{sum(scope.delta(rel) for rel in files)} delta-eligible; {version['game_version']}")


if __name__ == "__main__":
    main()
