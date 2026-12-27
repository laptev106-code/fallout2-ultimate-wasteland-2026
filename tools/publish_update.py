# -*- coding: utf-8 -*-
"""Release publisher: signed deltas from a previously verified clean release stage.

Prepare via tools/release_staging.py. The installed root is only a backing
store for individually pinned immutable assets; it is never walked.
"""

import marshal
import os
import re
import types
from pathlib import Path
from PyInstaller.archive.readers import CArchiveReader
import sys
import json
import time
import shutil
import hashlib
import zipfile
import argparse
import subprocess
import webbrowser

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sign_update_manifest as signing
import update_trust
import update_scope as scope
import release_staging as release

GITHUB_REPO = "laptev106-code/fallout2-ultimate-wasteland-2026"
PROJECT_ROOT = r"E:\FALLOUT Ult pjt"
GAME_ROOT = r"E:\Games\Fallout2_Ultimate"
BASELINE_FILE = os.path.join(PROJECT_ROOT, "release_baseline.json")
UPDATES_OUT_ROOT = r"E:\Projects\Fallout2_Dist\Updates"

def managed_mod(rel):
    parts = rel.replace(chr(92), "/").lower().split("/")
    return (len(parts) >= 3 and parts[0] in ("fallout2_gameplay", "fallout2_hd")
            and parts[1] == "mods" and parts[-1].endswith((".dat", ".int", ".msg", ".lip"))
            and all(part and ":" not in part and not part.endswith((".", " "))
                    and "backup" not in part and part != "savegame" for part in parts))


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


def should_skip(rel_path: str) -> bool:
    # Includes AUTOMAP.DB, .sav, volatile .pro and all local graphics/settings.
    return not scope.delta(rel_path)


def scan_game_tree(root):
    """No os.walk/live fallback. Stale, unapproved or missing staging fails closed."""
    sources, approved, version = release.prepare(
        Path(PROJECT_ROOT), Path(root), verify=True)
    return sources, {rel: meta for rel, meta in approved.items() if not should_skip(rel)}, version, approved[EXE]


def _write_asset(src, dst, meta):
    digest = hashlib.sha256()
    size = 0
    with Path(src).open("rb") as stream:
        while block := stream.read(1024 * 1024):
            dst.write(block)
            size += len(block)
            digest.update(block)
    if size != meta["size"] or digest.hexdigest() != meta["sha256"]:
        raise RuntimeError(f"Staged input changed while reading: {src}")


def windows_path_key(rel: str) -> str:
    return rel.replace(chr(92), "/").casefold()


def index_windows_files(files: dict) -> dict:
    """Index metadata by Windows path, refusing ambiguous case aliases."""
    indexed = {}
    for rel, meta in files.items():
        key = windows_path_key(rel)
        if key in indexed:
            raise ValueError(f"Duplicate Windows path: {rel}")
        indexed[key] = meta
    return indexed


def init_baseline(version: str = "1.0.0"):
    baseline = Path(BASELINE_FILE)
    if baseline.exists():
        raise RuntimeError("Эталон уже существует. Новая контрольная точка создаётся через release_staging.py baseline.")
    preflight()
    _, files, info = release.prepare(Path(PROJECT_ROOT), Path(GAME_ROOT), verify=True)
    if version != info["game_version"]:
        raise ValueError("Version differs from the verified stage")
    with baseline.open("xb") as out:
        out.write(release.encode(release.baseline(files, info)))


LIMIT = 1_500_000_000
BIG = 10 * 1024**2
EXE = "Fallout2_NextGen_Launcher.exe"


def _source_code(code):
    return code.replace(co_filename="<source>",
                        co_consts=tuple(_source_code(value) if isinstance(value, types.CodeType) else value
                                        for value in code.co_consts))


def verify_bundled_auth(archive, source):
    pyz = archive.open_embedded_archive("PYZ.pyz")
    required = {"updater", "update_scope", "update_manifest_auth", "update_trust",
                "cryptography.hazmat.primitives.asymmetric.ed25519"}
    if (not required.issubset(pyz.toc) or {"sign_update_manifest", "publish_update"} & set(pyz.toc)
            or not any("cryptography" in k.lower() and k.lower().endswith(".pyd") for k in archive.toc)):
        raise RuntimeError("Rebuild EXE: launcher verification modules do not match")
    for name in ("updater", "update_scope", "update_manifest_auth", "update_trust"):
        expected = compile((source / (name + ".py")).read_bytes(), "<source>", "exec",
                           dont_inherit=True, optimize=0)
        if _source_code(pyz.extract(name)) != _source_code(expected):
            raise RuntimeError(f"Rebuild EXE: bundled {name} differs from source")
    return pyz


def verify_bundle(exe, source):
    """Validate a candidate without running it or writing to an installed profile."""
    source = Path(source)
    archive = CArchiveReader(str(exe))
    pyz = verify_bundled_auth(archive, source)
    trust = pyz.extract("update_trust")
    if (update_trust.TEST_ONLY or not update_trust.PINNED_KEYS
            or update_trust.PUBLIC_KEYS_HEX not in trust.co_consts
            or len(update_trust.PINNED_KEYS) != len(update_trust.PUBLIC_KEYS_HEX)):
        raise RuntimeError("Release trust anchors are missing, ambiguous or stale")
    if "System" in pyz.toc:
        raise RuntimeError("System in PYZ")
    expected_main = compile((source / "main.py").read_bytes(), "<source>", "exec",
                            dont_inherit=True, optimize=0)
    if _source_code(marshal.loads(archive.extract("main"))) != _source_code(expected_main):
        raise RuntimeError("Rebuild EXE: main differs from source")
    assets = {f.relative_to(source).as_posix(): f for group in ("ui", "presets")
              for f in (source / group).rglob("*") if f.is_file()}
    bundled = {name.replace(chr(92), "/"): name for name in archive.toc
               if name.replace(chr(92), "/").startswith(("ui/", "presets/"))}
    if set(assets) != set(bundled):
        raise RuntimeError("Rebuild EXE: asset set differs from source")
    for rel, path in assets.items():
        if archive.extract(bundled[rel]) != path.read_bytes():
            raise RuntimeError(f"Rebuild EXE: {rel}")
    for name in ("checksums.json", "version.json"):
        if archive.extract(name) != (source / name).read_bytes():
            raise RuntimeError(f"Rebuild EXE: {name}")
    for name in ('party_equip.ini', 'combat_ballistics.ini', 'companion_revive.ini', 'survival_rest.ini', 'dynamic_theft.ini'):
        path = source.parent / "installer/release_defaults/Fallout2_Gameplay/mods" / name
        key = next((k for k in archive.toc if k.replace(chr(92), "/") == "ini_defaults/" + name), None)
        if not key or archive.extract(key) != path.read_bytes():
            raise RuntimeError(f"Rebuild EXE: migration template {name}")
    return json.loads((source / "checksums.json").read_bytes())


def preflight():
    root = Path(GAME_ROOT)
    source = Path(PROJECT_ROOT) / "launcher_nextgen"
    exe = root / EXE
    if sha256_file(exe) != sha256_file(Path(PROJECT_ROOT) / "dist" / EXE):
        raise RuntimeError("EXE клиента отличается от dist")
    checks = verify_bundle(exe, source)
    for name in ("version.json", "checksums.json"):
        if (root / name).read_bytes() != (source / name).read_bytes():
            raise RuntimeError(f"Project/install mismatch: {name}")
    for group in ("ui", "presets"):
        for path in (source / group).rglob("*"):
            if path.is_file() and (root / "launcher_nextgen" / path.relative_to(source)).read_bytes() != path.read_bytes():
                raise RuntimeError(f"Project/install mismatch: {path.name}")
    if (root/"CHANGELOG_2026.txt").read_bytes() != (Path(PROJECT_ROOT)/"CHANGELOG_2026.txt").read_bytes():
        raise RuntimeError("Обновите CHANGELOG_2026.txt в клиенте")
    return checks


def build_and_publish(version: str, changelog: str, publish=False, *, signing_key=None, valid_days=90):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Нужна версия X.Y.Z")
    if type(valid_days) is not int or not 1 <= valid_days <= 180:
        raise ValueError("Manifest validity must be 1..180 days")
    if signing_key and any(Path(signing_key).resolve().is_relative_to(Path(p).resolve())
                           for p in (PROJECT_ROOT, GAME_ROOT, UPDATES_OUT_ROOT)):
        raise signing.ManifestAuthError("Store the offline signing key outside project, game and release trees")
    checks = preflight()
    signer = signing.load_offline_signer(signing_key)
    if not os.path.exists(BASELINE_FILE):
        print("ОШИБКА: Не найден release_baseline.json. Сначала выполните --init-baseline.")
        sys.exit(1)

    with open(BASELINE_FILE, "r", encoding="utf-8") as f:
        baseline = json.load(f)
    base_files = baseline["files"]
    previous_by_path = index_windows_files(base_files)
    if tuple(map(int,version.split("."))) <= tuple(map(int,baseline["baseline_version"].split("."))):
        raise ValueError("Версия не новее эталона")

    print(f"\n[1/4] Поиск изменённых файлов относительно базовой v{baseline.get('baseline_version')}...")
    sources, current_files, staged_version, launcher_meta = scan_game_tree(GAME_ROOT)
    if version != staged_version["game_version"] or version != staged_version["launcher_version"]:
        raise ValueError("Target version and verified stage must match")
    current_by_path = index_windows_files(current_files)
    present = current_by_path.keys()
    deleted = [{"path": key, "sha256": meta["sha256"]} for key, meta in base_files.items()
               if windows_path_key(key) not in present and managed_mod(key) and not should_skip(key)
               and meta.get("sha256")]
    changed = []
    for rel, meta in sorted(current_files.items()):
        old = previous_by_path.get(windows_path_key(rel))
        if not old or old.get("sha256") != meta["sha256"]:
            changed.append(rel)

    for rel, expected in checks.items():
        # Approved INI templates are verified by release.prepare, never sent as delta.
        if scope.personalized(rel):
            if rel not in sources or sha256_file(sources[rel]) != expected["sha256"]:
                raise RuntimeError(f"Invalid INI template: {rel}")
            continue
        if current_by_path.get(windows_path_key(rel), {}).get("sha256") != expected["sha256"]:
            raise RuntimeError(f"Проверьте эталонный файл: {rel}")
    for rel in ("checksums.json", "CHANGELOG_2026.txt"):
        if rel not in changed:
            changed.append(rel)
    added = sum(windows_path_key(f) not in previous_by_path for f in changed)
    size = sum(current_files[f]["size"] for f in changed)
    print(f"Добавлено {added}, замен {len(changed)-added}, удалений {len(deleted)}. До сжатия {size:,} байт + EXE.")
    out_dir = Path(UPDATES_OUT_ROOT)/f"v{version}"
    out_dir.mkdir(exist_ok=False, parents=True)
    tag = f"v{version}"
    manifest_files = []

    def register(path, **fields):
        if not 0 < path.stat().st_size <= LIMIT:
            raise RuntimeError(f"Размер файла вне лимита: {path}")
        manifest_files.append(dict(path=path.name, size=path.stat().st_size,
            url=f"https://github.com/{GITHUB_REPO}/releases/download/{tag}/{path.name}",
            sha256=sha256_file(path), **fields))

    # Split by component as well as size. An older mixed ZIP is still
    # filtered member-by-member by the receiving launcher.
    batches = []
    large = []
    for component in ("launcher", "gameplay", "hd"):
        batch, total = [], 0
        for rel in changed:
            if scope.lane(rel) != component:
                continue
            n = current_files[rel]["size"]
            if n >= BIG:
                large.append(rel)
                continue
            if batch and total + n + 2048 > LIMIT - 10_000_000:
                batches.append((component, batch))
                batch, total = [], 0
            batch.append(rel)
            total += n + 2048
        if batch:
            batches.append((component, batch))
    for i, (component, batch) in enumerate(batches):
        suffix = f"_{i+1}" if i else ""
        path = out_dir / f"patch_core_{tag}{suffix}.zip"
        with zipfile.ZipFile(path, "x", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for rel in batch:
                with z.open(rel, "w") as dst:
                    _write_asset(sources[rel], dst, current_files[rel])
        register(path, component=component)
    for i, rel in enumerate(large):
        meta = current_files[rel]
        fields = dict(target_path=rel, target_sha256=meta["sha256"], component=scope.lane(rel))
        src = sources[rel]
        if meta["size"] < LIMIT-65536:
            # One stored member also works with the original ZIP-only client.
            path = out_dir/f"asset_{i:04}_{tag}.zip"
            with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
                with z.open(rel, "w") as dst:
                    _write_asset(src, dst, meta)
            register(path, **fields, encoding="zip")
        else:
            digest = hashlib.sha256()
            written = 0
            with src.open("rb") as stream:
                for part in range((meta["size"]+LIMIT-1)//LIMIT):
                    path = out_dir/f"asset_{i:04}_{tag}_{part:04}.bin"
                    left = LIMIT
                    with path.open("wb") as out:
                        while left and (buf := stream.read(min(left, 1024**2))):
                            out.write(buf)
                            digest.update(buf)
                            written += len(buf)
                            left -= len(buf)
                    register(path, **fields, part=part)

                if stream.read(1) or written != meta["size"] or digest.hexdigest() != meta["sha256"]:
                    raise RuntimeError(f"Changed multipart source: {rel}")

    launcher_dst = out_dir / EXE
    with launcher_dst.open("xb") as out:
        _write_asset(sources[EXE], out, launcher_meta)

    manifest = {
        "game_version": version,
        "launcher_version": version,
        "released_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "changelog": changelog,
        "files": manifest_files,
        "deleted": deleted,
        "launcher_exe": {
            "url": f"https://github.com/{GITHUB_REPO}/releases/download/{tag}/Fallout2_NextGen_Launcher.exe",
            "size": os.path.getsize(launcher_dst),
            "sha256": sha256_file(launcher_dst),
        },
    }

    manifest_path = os.path.join(out_dir, "manifest.json")
    signed = signing.sign_manifest(json.dumps(manifest).encode("utf-8"), signer,
                                   pins=update_trust.PINNED_KEYS, valid_days=valid_days)
    with open(manifest_path, "xb") as mf:
        mf.write(signed)
    if signing.authenticate(Path(manifest_path).read_bytes(), update_trust.PINNED_KEYS) != manifest:
        raise signing.ManifestAuthError("Signed release differs from the planned release")

    print(f"[3/4] Готово! Файлы для релиза собраны в:\n      {out_dir}")

    print(f"Итого с EXE: {sum(item['size'] for item in manifest_files)+os.path.getsize(launcher_dst):,} байт")
    print("После релиза сохраните release_baseline.json v1.0.0 без изменений. Новый эталон нужен только при выпуске нового полного клиента.")
    if not publish or input("Для публикации введите тег " + tag + ": ").strip() != tag:
        print("Пакет остался на диске.")
        return
    # Check if gh CLI is authenticated
    gh_exe = shutil.which("gh")
    uploaded = False
    if gh_exe:
        auth = subprocess.run([gh_exe, "auth", "status"], capture_output=True)
        if auth.returncode == 0:
            print(f"[4/4] Загрузка релиза {tag} на GitHub через gh CLI...")
            assets = [manifest_path, launcher_dst] + [os.path.join(out_dir, x["path"]) for x in manifest_files]
            cmd = [
                gh_exe, "release", "create", tag,
                "--repo", GITHUB_REPO,
                "--title", f"Fallout 2 Ultimate Wasteland {tag}",
                "--notes", changelog,
            ] + assets
            res = subprocess.run(cmd)
            if res.returncode == 0:
                print(f"\nУСПЕХ! Обновление {tag} опубликовано на GitHub.")
                uploaded = True

    if not uploaded:
        print("\n[4/4] Авто-авторизация gh CLI не выполнена. Открываю папку с файлами и страницу создания релиза на GitHub:")
        print("      Просто перетащи ВСЕ файлы из открывшейся папки в окно GitHub и нажми 'Publish release'.")
        os.startfile(out_dir)
        webbrowser.open(f"https://github.com/{GITHUB_REPO}/releases/new?tag={tag}&title=Fallout+2+Ultimate+{tag}")


def main():
    parser = argparse.ArgumentParser(description="Fallout 2 Ultimate Update Publisher")
    parser.add_argument("--init-baseline", action="store_true", help="Fix baseline SHA-256 snapshot")
    parser.add_argument("--version", default="", help="Target version, e.g. 1.0.1")
    parser.add_argument("--notes", default="", help="Changelog text")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--signing-key", type=Path, help="Encrypted offline Ed25519 PKCS#8 PEM")
    parser.add_argument("--valid-days", type=int, default=90, help="Manifest lifetime, 1..180 days")
    args = parser.parse_args()

    if args.init_baseline:
        init_baseline(args.version or "1.0.0")
        return

    ver = args.version.strip()
    if not ver:
        ver = input("Введите номер новой версии (например 1.0.1): ").strip()
    if not ver:
        print("Версия не указана. Отмена.")
        return

    notes = args.notes.strip()
    if not notes:
        notes = input("Короткое описание изменений (что нового): ").strip() or f"Обновление {ver}"

    build_and_publish(ver, notes, args.publish, signing_key=args.signing_key, valid_days=args.valid_days)


if __name__ == "__main__":
    main()
