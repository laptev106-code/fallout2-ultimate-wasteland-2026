"""Turn07-only candidate check; never installs/replaces/publishes. No generic path overrides."""
import argparse
from collections import Counter
import hashlib
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[2]
TURN = HERE.parent
if HERE != PROJECT / "Agent_Bridge/Turn07/Release":
    raise RuntimeError("Run only in the isolated Turn07 folder")
INTEGRATION = TURN / "Integration"
LAUNCHER = INTEGRATION / "LauncherCandidate"
GAME = Path(r"E:\Games\Fallout2_Ultimate")
sys.path[:0] = [str(HERE/"tools"), str(HERE/"launcher_nextgen"),
                str(PROJECT/"tools"), str(PROJECT/"launcher_nextgen")]
import release_staging as st
import publish_update as publisher

G = "Fallout2_Gameplay/mods/"
H = "Fallout2_HD/mods/"
ADDED = {G + "turn07_gameplay_fixes.dat", H + "turn07_hd_common_fixes.dat"}
PROJECTED = ADDED | {G + "mods_order.txt", H + "mods_order.txt", G + "qa_medicine_nagor_revive.dat"}


# External 2026-12-17 01:34:18 edit: all three copies in P/G/H were checked
# byte-for-byte, all 18 FRMs parsed to EOF (262 x 200, 4/9 frames, 10 fps).
BOB = {
    "f1": "ecaa6b47fdb17d616eaa401d0cbeac231567b3b0e6ff2531d85b2bbce4c353db",
    "p": "ae33da6c553ab6825982272a6599a0f93f3f73f7bfd891e8432fe6e6cd30920c",
}
EXTERNAL = {
    prefix + f"rpu_russian_uncensored.dat/art/heads/kcbob{mood}{kind}.frm": sha
    for prefix in (G, H) for mood in "bgn" for kind, sha in BOB.items()
}


def staged(path):
    if not (path.is_relative_to(TURN) and path.resolve() == path and path.is_file()):
        raise ValueError(f"Missing/redirected staged file: {path}")
    return path


def preview(*, write=False, preliminary=False):
    if write and preliminary:
        raise ValueError("No outputs allowed from a preliminary check")
    pins = st.lockfile(HERE)
    override = {st.EXE: INTEGRATION / "launcher_dist" / st.EXE,
                "version.json": LAUNCHER / "version.json",
                "checksums.json": (LAUNCHER/"checksums.json" if preliminary
                                   else INTEGRATION / "Manifest129/checksums.json")}
    if not preliminary:
        override.update({rel: INTEGRATION / "Projection" / rel for rel in PROJECTED})
        for prefix in (G, H):
            for file in (INTEGRATION / "Projection" / prefix).iterdir():
                if prefix + file.name not in PROJECTED:
                    raise ValueError(f"Unreviewed candidate file: {prefix + file.name}")
    for rel in pins:
        if rel.startswith(("launcher_nextgen/ui/", "launcher_nextgen/presets/")):
            override[rel] = LAUNCHER / rel.split("/", 1)[1]
    if set(override) - set(pins) != (set() if preliminary else ADDED):
        raise ValueError("Unexpected projection destinations")
    for path in override.values():
        staged(path)
    for name in ("update_scope.py", "updater.py", "Fallout2_NextGen_Launcher.spec"):
        if (LAUNCHER/name).read_bytes() != (HERE/"launcher_nextgen"/name).read_bytes():
            raise ValueError(f"Stale staged release source: {name}")
    for name in ("main.py", "ui/js/app.js", "ui/js/i18n.js", "ui/js/mods_data.js", "ui/index.html"):
        original = TURN/"UI/launcher_nextgen"/name
        if original.is_file() and (LAUNCHER/name).read_bytes() != original.read_bytes():
            raise ValueError(f"Stale staged UI source: {name}")
    if override["checksums.json"].read_bytes() != (LAUNCHER/"checksums.json").read_bytes():
        raise ValueError("Rebuild candidate with final checksums.json")
    if override["version.json"].read_bytes() != (GAME/"version.json").read_bytes():
        raise ValueError("Candidate version differs from installed v1.1.0")
    checks = publisher.verify_bundle(override[st.EXE], LAUNCHER)
    if not preliminary:
        if len(checks) != 129 or not {k.casefold() for k in ADDED} <= {
                k.replace("\\", "/").casefold() for k in checks}:
            raise ValueError("129-entry integrity manifest including both overlays required")
    if not preliminary:
        for index, name in enumerate(("turn07_gameplay_fixes.dat", "turn07_hd_common_fixes.dat")):
            order = override[(G, H)[index] + "mods_order.txt"].read_bytes()
            active = [s.partition(b";")[0].strip().lower() for s in order.splitlines() if s.partition(b";")[0].strip()]
            if active.count(name.encode()) != 1 or active[-1] != name.encode():
                raise ValueError(f"Unexpected active order: {name}")

    allowed_drift = set(override) | {"README.md", "CREDITS.md", "PRODUCT.md", "PROJECT_MAP.md",
        "MASTER_CHANGELOG.md", "CHANGELOG_2026.txt",
        "Fallout2_Gameplay/CHANGELOG_2026.txt", "Fallout2_HD/CHANGELOG_2026.txt"}
    sources, files, changed = {}, {}, {}
    for rel in sorted(set(pins) | set(override), key=str.casefold):
        if not st.approved_path(rel):
            raise ValueError(f"Forbidden candidate: {rel}")
        src = override.get(rel)
        if src is None:
            src = st.source(HERE if st.scope.personalized(rel) or rel in st.PRESET_RATES else PROJECT, GAME, rel)
        sources[rel] = src
        sha = st.digest(src)
        files[rel] = {"size": src.stat().st_size, "sha256": sha}
        if rel in EXTERNAL:
            master = PROJECT / rel.split("/", 1)[1]
            if sha != EXTERNAL[rel] or st.digest(master) != sha:
                raise ValueError(f"External FRM changed again: {rel}")
        if pins.get(rel) != sha:
            changed[rel] = {"previous":pins.get(rel), "sha256":sha}
            if rel not in allowed_drift and rel not in EXTERNAL:
                raise ValueError(f"Unexplained drift in backing assets: {rel}")
    version = st.check_payload(sources, files)
    if version["game_version"] != "1.1.0" or version["launcher_version"] != "1.1.0":
        raise ValueError("No public version bump authorized")
    lock = st.encode({"schema":1,"files":{rel:meta["sha256"] for rel,meta in files.items()}})
    manifest = st.as_manifest(files, version, lock)
    include = st.inno_files(sources, files)
    baseline = st.encode(st.baseline(files, version))
    summary = {"scope":"unpublished Turn07 preview", "preliminary":preliminary,
               "files":len(files), "bytes":sum(f["size"] for f in files.values()),
               "components":Counter(st.component(x) for x in files),
               "integrity":len(checks), "delta":sum(st.scope.delta(x) for x in files),
               "defaults":sum(st.scope.personalized(x) for x in files), "preset_rate_only":len(st.PRESET_RATES),
               "allowlist_sha256":hashlib.sha256(lock).hexdigest(),
               "baseline_sha256":hashlib.sha256(baseline).hexdigest(),
               "inno_sha256":hashlib.sha256(include).hexdigest(),
               "exe_sha256":files[st.EXE]["sha256"], "changes":changed,
               "external_kcbob_rechecked": sorted(EXTERNAL)}
    print(st.encode(summary).decode("utf-8"))
    if write:
        out = HERE / "preview"
        if out.resolve() != out:
            raise RuntimeError("Untrusted output path")
        for name, data in [("release_allowlist.json",lock), ("manifest.json",manifest),
                           ("files.iss",include), ("release_baseline.json",baseline),
                           ("validation.json",st.encode(summary))]:
            st.atomic(out/name, data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--preliminary", action="store_true", help="Pre-overlay EXE/asset check; read only")
    group.add_argument("--write", action="store_true", help="Write only metadata and exact Inno list to Release/preview")
    opt = parser.parse_args()
    preview(write=opt.write, preliminary=opt.preliminary)
