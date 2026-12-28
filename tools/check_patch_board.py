"""Read-only UWE coordination check. No launcher, network or signing."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    out = {}
    for key, value in pairs:
        require(key not in out, f"Duplicate key {key}")
        out[key] = value
    return out


def check(root, stage=False, release=False):
    def load(name):
        return json.loads((root / name).read_bytes(), object_pairs_hook=unique)

    board = (root / "NEXT_PATCH.md").read_text(encoding="utf-8-sig")
    config = unique(re.findall(r"^([A-Z_]+): *(.+)$", board, re.M))
    version = config["TARGET_VERSION"]
    require(re.fullmatch(r"\d+\.\d+\.\d+", version), "Invalid version")
    require(config["PATCH_STATUS"] in ("OPEN", "RELEASED"), "Unknown window status")
    require(config["RELEASE_HOLD"] in ("YES", "NO"), "Unknown hold")
    tasks = {}
    for line in board.splitlines():
        if line.startswith("| ") and not line.startswith("| ID |") and line.count("|") == 5:
            key, status, owner, note = (x.strip() for x in line.strip("|").split("|"))
            require(key and key not in tasks and owner and note, f"Invalid task {key}")
            require(status in ("PLANNED","IMPLEMENTING","TESTING","READY","RELEASED"), key)
            require(status != "IMPLEMENTING" or owner != "UNASSIGNED", key)
            tasks[key] = (status, owner)

    base = load("release_baseline.json")
    pins = load("Docs/PATCH_INPUTS.json")
    require(base["baseline_version"] == config["BASE_RELEASE_BASELINE"] == pins["base"], "Wrong baseline")
    require(version == pins["version"], "Wrong target")
    require(pins["inputs"] or not (stage or release), "Empty candidate inventory")
    expected = {p: m["sha256"] for p, m in base["files"].items()}
    used = set()
    for path, (task, digest) in pins["inputs"].items():
        require(not path.startswith("/") and not set(path.split("/")) & {"", ".", ".."} and ":" not in path and chr(92) not in path, f"Invalid path {path}")
        require(task in tasks, f"Missing owner row for {path}")
        used.add(task)
        require(expected.get(path) != digest, f"Not a delta: {path}")
        if digest is None:
            del expected[path]
        else:
            require(re.fullmatch("[0-9a-f]{64}", digest), path)
            expected[path] = digest
    require(len({p.casefold() for p in expected}) == len(expected), "Windows path collision")

    if stage or release:
        lock = "installer/release_allowlist.json"
        files = load(lock)["files"]
        manifest = load("installer/release_stage/manifest.json")
        for field in ("game_version", "launcher_version"):
            require(manifest["version"][field] == version, field)
        for label, actual in (("allowlist", files), ("stage", {p:m["sha256"] for p,m in manifest["files"].items()})):
            diff = sorted(p for p in actual.keys() | expected.keys() if actual.get(p) != expected.get(p))
            require(not diff, f"{label} drift ({len(diff)}): {diff[:8]}")
        require(hashlib.sha256((root / lock).read_bytes()).hexdigest() == manifest["allowlist_sha256"], "Stale stage lock")

    required = used | {key for key, (state, _) in tasks.items() if state in ("IMPLEMENTING", "TESTING")}
    blocked = [key for key in sorted(required) if tasks[key][0] != "READY" or tasks[key][1] == "UNASSIGNED"]
    if config["RELEASE_HOLD"] != "NO":
        blocked.append("HOLD")
    if config["RELEASE_OWNER"].strip() in ("", "UNASSIGNED"):
        blocked.append("RELEASE_OWNER")
    if config["PATCH_STATUS"] != "OPEN":
        blocked.append("CLOSED")
    print(version, "tasks", len(tasks), "inputs", len(pins["inputs"]), "blockers", blocked)
    if release:
        require(not blocked, "Release blocked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", action="store_true")
    parser.add_argument("--release", action="store_true")
    args = parser.parse_args()
    try:
        check(ROOT, args.stage, args.release)
    except (OSError, KeyError, TypeError, ValueError, AttributeError) as exc:
        sys.exit(f"FAIL: {exc}")
