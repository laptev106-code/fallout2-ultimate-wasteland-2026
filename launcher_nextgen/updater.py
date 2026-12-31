# -*- coding: utf-8 -*-
"""
Fallout 2 Ultimate Wasteland Edition // GitHub Releases Auto-Updater
Supports:
- Background manifest check (non-blocking, safe offline)
- HTTP Range resumable downloads with ETag validation
- Streaming SHA-256 integrity checks
- Protected paths whitelist (never overwrites savegame/, Backups/, launcher_config.json)
- Self-update swapper for Fallout2_NextGen_Launcher.exe
"""

import os
import re
import traceback
from pathlib import Path
from urllib.parse import urlparse
import sys
import json
import time
import shutil
import hashlib
import zipfile
import threading
import subprocess
import urllib.request
import urllib.error
from update_manifest_auth import MAX_MANIFEST, ManifestAuthError, authenticate
import update_trust
import update_scope as scope
from update_scope import installed_profiles


GITHUB_REPO = "laptev106-code/fallout2-ultimate-wasteland-2026"
MANIFEST_URL = f"https://github.com/{GITHUB_REPO}/releases/latest/download/manifest.json"
MANIFEST_URLS = [MANIFEST_URL]
DEFAULT_VERSION = "1.0.0"

PROTECTED_EXACT = {
    "launcher_config.json",
    "fallout2.cfg", "version.json",
}

PROTECTED_PREFIXES = (
    "savegame/",
    "backups/",
    "_update_staging/",
    "data/savegame/",
    "fallout2_gameplay/data/savegame/",
    "fallout2_hd/data/savegame/",
)


def managed_mod(rel):
    parts = rel.replace(chr(92), "/").lower().split("/")
    return (len(parts) >= 3 and parts[0] in ("fallout2_gameplay", "fallout2_hd")
            and parts[1] == "mods" and parts[-1].endswith((".dat", ".int", ".msg", ".lip"))
            and all(part and ":" not in part and not part.endswith((".", " "))
                    and "backup" not in part and part != "savegame" for part in parts))


def parse_semver(ver: str) -> tuple:
    parts = []
    for token in str(ver or "0").strip().lstrip("vV").split("."):
        num = ""
        for ch in token:
            if ch.isdigit():
                num += ch
            else:
                break
        parts.append(int(num) if num else 0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:4])


def is_protected_relpath(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lstrip("/").lower()
    if os.path.basename(norm) in PROTECTED_EXACT or "/backups/" in "/" + norm:
        return True
    if any(norm.startswith(p) for p in PROTECTED_PREFIXES):
        return True
    if "/savegame/" in f"/{norm}":
        return True
    return False


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            chunk = f.read(1024 * 1024)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest().lower()


def is_game_running() -> bool:
    """Fail closed. No tasklist child process, locale assumptions or UI flash."""
    try:
        import ctypes as ct
        from ctypes import wintypes as wt

        class ProcessEntry(ct.Structure):
            _fields_ = [
                ("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                ("th32DefaultHeapID", ct.c_size_t), ("th32ModuleID", wt.DWORD),
                ("cntThreads", wt.DWORD), ("th32ParentProcessID", wt.DWORD),
                ("pcPriClassBase", wt.LONG), ("dwFlags", wt.DWORD), ("szExeFile", wt.WCHAR * 260),
            ]

        kernel = ct.WinDLL("kernel32", use_last_error=True)
        snapshot = kernel.CreateToolhelp32Snapshot
        snapshot.argtypes, snapshot.restype = (wt.DWORD, wt.DWORD), wt.HANDLE
        for query in (kernel.Process32FirstW, kernel.Process32NextW):
            query.argtypes, query.restype = (wt.HANDLE, ct.POINTER(ProcessEntry)), wt.BOOL
        kernel.CloseHandle.argtypes, kernel.CloseHandle.restype = (wt.HANDLE,), wt.BOOL
        handle = snapshot(0x00000002, 0)  # TH32CS_SNAPPROCESS
        if not handle or handle == ct.c_void_p(-1).value:
            return True
        try:
            entry = ProcessEntry()
            entry.dwSize = ct.sizeof(entry)
            if not kernel.Process32FirstW(handle, ct.byref(entry)):
                return True
            while True:
                if entry.szExeFile.casefold() in {
                        "fallout2.exe", "dustlight.exe", "fallout2_hd.exe", "fallout2-ce.exe"}:
                    return True
                if not kernel.Process32NextW(handle, ct.byref(entry)):
                    return ct.get_last_error() != 18  # ERROR_NO_MORE_FILES
        finally:
            kernel.CloseHandle(handle)
    except Exception:
        return True


class GameUpdater:
    def __init__(self, root_dir: str):
        self.root_dir = str(Path(root_dir).resolve())
        self.version_file = os.path.join(self.root_dir, "version.json")
        self.staging_dir = os.path.join(self.root_dir, "_update_staging")
        self.gate = threading.RLock()
        self._lock = threading.Lock()
        self._pause_event = threading.Event()
        self._worker = None
        self._manifest = None
        self._signed_raw = None
        self._profile_snapshot = None
        self.state = {
            "phase": "idle",  # idle | checking | available | up_to_date | downloading | paused | verifying | installing | restarting | done | error
            "current_version": self.get_local_version(),
            "latest_version": "",
            "changelog": "",
            "downloaded_bytes": 0,
            "total_bytes": 0,
            "percent": 0.0,
            "speed_mbps": 0.0,
            "current_file": "",
            "has_partial": False,
            "error": "",
            "offline": False,
        }

    def get_local_version(self) -> str:
        if os.path.exists(self.version_file):
            try:
                with open(self.version_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                return str(data.get("game_version") or DEFAULT_VERSION)
            except Exception:
                pass
        return DEFAULT_VERSION

    def _save_local_version(self, game_ver: str, launcher_ver: str, pending=None):
        data = read_json(Path(self.version_file))
        data.update(game_version=game_ver, launcher_version=launcher_ver,
                    updated_at=time.strftime("%Y-%m-%d %H:%M:%S"))
        write_json(Path(pending or self.version_file), data)

    def _set_state(self, **kwargs):
        with self._lock:
            self.state.update(kwargs)

    def get_status(self) -> dict:
        with self._lock:
            return dict(self.state)

    def _calc_partial_bytes(self, manifest: dict) -> int:
        if not manifest or not os.path.exists(self.staging_dir):
            return 0
        total = 0
        items = list(manifest.get("files", []))
        if manifest.get("launcher_exe"):
            items.append({"path": "Fallout2_NextGen_Launcher.new.exe"})
        for item in items:
            name = os.path.basename(item.get("path", ""))
            if not name:
                continue
            part = os.path.join(self.staging_dir, f"{name}.part")
            done = os.path.join(self.staging_dir, name)
            if os.path.exists(done):
                total += os.path.getsize(done)
            elif os.path.exists(part):
                total += os.path.getsize(part)
        return total

    def check_for_updates(self, timeout: float = 4.5) -> dict:
        if not self.gate.acquire(False):
            return self.get_status()
        try:
            if self.busy():
                return self.get_status()
            return self._check(timeout)
        except Exception as exc:
            self._set_state(phase="error", error=str(exc))
            return self.get_status()
        finally:
            self.gate.release()

    def busy(self):
        return (self._worker and self._worker.is_alive()) or self.state["phase"] in ("installing", "restarting")

    def _plan(self, raw):
        manifest = authenticate(raw, update_trust.PINNED_KEYS)
        validate(manifest)
        profiles = installed_profiles(self.root_dir)
        lanes = {"launcher", *(scope.PROFILES[name] for name in profiles)}
        keep = []
        matched = {}
        for item in manifest["files"]:
            if item.get("component", "launcher") not in lanes:
                continue
            if "target_path" in item:
                rel = item["target_path"]
                if not allowed(rel) or scope.lane(rel) not in lanes:
                    continue
                dest = target(self.root_dir, rel)
                if dest not in matched:
                    matched[dest] = sha256_file(dest) if dest.is_file() else None
                if matched[dest] == item["target_sha256"]:
                    continue
            keep.append(item)
        plan = dict(manifest, files=keep)
        if "deleted" in manifest:
            plan["deleted"] = [entry for entry in manifest["deleted"]
                               if allowed(entry["path"]) and managed_mod(entry["path"])
                               and scope.lane(entry["path"]) in lanes]
        return plan

    def _recheck(self):
        if (not self._signed_raw or self._plan(self._signed_raw) != self._manifest
                or installed_profiles(self.root_dir) != self._profile_snapshot):
            raise ManifestAuthError("Signed update plan changed. Check for updates again.")

    def _check(self, timeout):
        local_ver = self.get_local_version()
        self._manifest = None
        self._signed_raw = None
        self._set_state(phase="checking", current_version=local_ver, error="", offline=False,
                        no_release=False, denied=False, has_partial=False, latest_version="", percent=0)
        if not update_trust.PINNED_KEYS:
            self._set_state(phase="error", offline=False,
                            error="Ключ обновлений не настроен. Можно играть без сети.")
            return self.get_status()
        failures = []
        auth_failure = None
        mirrors = read_json(Path(self.root_dir)/"update_sources.json").get("manifest_urls", [])
        for url in dict.fromkeys([*MANIFEST_URLS, *mirrors]):
            try:
                req = urllib.request.Request(channel(url), headers={"Cache-Control":"no-cache"})
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    raw = resp.read(MAX_MANIFEST + 1)
                manifest = self._plan(raw)
                break
            except ManifestAuthError as e:
                auth_failure = str(e)
            except urllib.error.HTTPError as e:
                failures.append(e.code)
            except Exception as e:
                failures.append(str(e))
        else:
            if auth_failure:
                self._set_state(phase="error", offline=False, error=auth_failure)
                return self.get_status()
            denied = any(x in (401,403) for x in failures)
            absent = all(x == 404 for x in failures)
            self._set_state(phase="unavailable", denied=denied, no_release=absent,
                            offline=not (denied or absent), error=", ".join(map(str, failures)))
            return self.get_status()
        if parse_semver(manifest["game_version"]) > parse_semver(local_ver):
            self._signed_raw = raw
            self._manifest = manifest
            self._profile_snapshot = installed_profiles(self.root_dir)
        latest_ver = str(manifest.get("game_version") or local_ver)
        changelog = str(manifest.get("changelog") or "")
        items = list(manifest.get("files", []))
        total_bytes = sum(int(x.get("size", 0)) for x in items)
        if manifest.get("launcher_exe"):
            total_bytes += int(manifest["launcher_exe"].get("size", 0))

        has_update = parse_semver(latest_ver) > parse_semver(local_ver)
        partial_bytes = self._calc_partial_bytes(manifest) if has_update else 0
        pct = round((partial_bytes / total_bytes) * 100, 1) if (has_update and total_bytes > 0) else 0.0

        self._set_state(
            phase="available" if has_update else "up_to_date",
            current_version=local_ver,
            latest_version=latest_ver,
            changelog=changelog,
            total_bytes=total_bytes,
            downloaded_bytes=partial_bytes,
            percent=pct,
            has_partial=partial_bytes > 0,
            offline=False,
        )
        return self.get_status()

    def pause_update(self) -> dict:
        if self.state.get("phase") == "downloading":
            self._pause_event.set()
        return self.get_status()

    def start_update(self) -> dict:
        if not self.gate.acquire(False):
            return self.get_status()
        try:
            return self._start()
        finally:
            self.gate.release()

    def _start(self):
        with self._lock:
            if self._worker and self._worker.is_alive():
                return dict(self.state)
            if not self._manifest:
                return {"phase": "error", "error": "Сначала выполните проверку обновлений."}
        try:
            self._recheck()
        except (ValueError, OSError) as exc:
            self._manifest = self._signed_raw = None
            self._set_state(phase="error", error=str(exc))
            return self.get_status()
        if is_game_running():
            self._set_state(phase="error", error="Закройте игру (Fallout 2) перед установкой обновления.")
            return self.get_status()

        self._pause_event.clear()
        self._set_state(phase="downloading", error="")
        self._worker = threading.Thread(target=self._run_update_worker, daemon=True)
        self._worker.start()
        return self.get_status()

    def _head_probe(self, url: str) -> tuple:
        req = urllib.request.Request(
            url,
            method="HEAD",
            headers={"User-Agent": "Fallout2-NextGen-Launcher/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                etag = (resp.headers.get("ETag") or "").strip()
                cl = int(resp.headers.get("Content-Length") or 0)
                accept_ranges = (resp.headers.get("Accept-Ranges") or "").lower() == "bytes"
                return etag, cl, accept_ranges
        except Exception:
            return "", 0, True

    def _download_with_resume(self, url: str, target_name: str, expected_size: int, expected_sha: str, base_offset: int, grand_total: int):
        part_path = os.path.join(self.staging_dir, f"{target_name}.part")
        etag_path = os.path.join(self.staging_dir, f"{target_name}.etag")
        final_path = os.path.join(self.staging_dir, target_name)

        if os.path.exists(final_path):
            if not expected_sha or sha256_file(final_path) == expected_sha.lower():
                return final_path
            os.remove(final_path)

        remote_etag, remote_len, supports_range = self._head_probe(url)
        if expected_size <= 0 and remote_len > 0:
            expected_size = remote_len

        offset = 0
        strong_etag = remote_etag if re.fullmatch(r'"[^"\r\n]*"', remote_etag) else ""
        if os.path.exists(part_path):
            saved_etag = ""
            if os.path.exists(etag_path):
                with open(etag_path, "r", encoding="utf-8") as ef:
                    saved_etag = ef.read().strip()
            cur = os.path.getsize(part_path)
            if (expected_size > 0 and cur == expected_size and expected_sha
                    and sha256_file(part_path) == expected_sha.lower()):
                offset = cur
            elif (supports_range and strong_etag and saved_etag == strong_etag
                  and 0 < cur < expected_size):
                offset = cur
            else:
                os.remove(part_path)

        if strong_etag:
            with open(etag_path, "w", encoding="utf-8") as ef:
                ef.write(strong_etag)
        elif os.path.exists(etag_path):
            os.remove(etag_path)

        if expected_size > 0 and offset == expected_size:
            os.replace(part_path, final_path)
            return final_path

        headers = {"User-Agent": "Fallout2-NextGen-Launcher/1.0"}
        mode = "wb"
        if offset > 0:
            headers["Range"] = f"bytes={offset}-"
            headers["If-Range"] = strong_etag
            mode = "ab"

        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as resp:
            if offset > 0 and resp.status == 200:
                offset = 0
                mode = "wb"
            elif offset > 0 and resp.status == 206:
                expected_range = f"bytes {offset}-{expected_size - 1}/{expected_size}"
                if (resp.headers.get("Content-Range") != expected_range
                        or resp.headers.get("ETag", strong_etag) != strong_etag):
                    resp.close()
                    os.remove(part_path)
                    return self._download_with_resume(
                        url, target_name, expected_size, expected_sha, base_offset, grand_total)
            elif resp.status != 200:
                raise ValueError(f"Unexpected download response: HTTP {resp.status}")
            written = offset
            t0 = time.monotonic()
            bytes_since = 0
            with open(part_path, mode) as out:
                while True:
                    if self._pause_event.is_set():
                        return None
                    chunk = resp.read(131072)
                    if not chunk:
                        break
                    if expected_size > 0 and written + len(chunk) > expected_size:
                        raise ValueError(f"Download exceeded expected size: {target_name}")
                    out.write(chunk)
                    written += len(chunk)
                    bytes_since += len(chunk)
                    now = time.monotonic()
                    dt = now - t0
                    if dt >= 0.25:
                        speed = round((bytes_since / (1024 * 1024)) / dt, 2)
                        t0 = now
                        bytes_since = 0
                        total_done = base_offset + written
                        pct = round((total_done / grand_total) * 100, 1) if grand_total > 0 else 0.0
                        self._set_state(
                            downloaded_bytes=total_done,
                            percent=min(pct, 99.9),
                            speed_mbps=speed,
                            current_file=target_name,
                            has_partial=True,
                        )

        if expected_size > 0 and written != expected_size:
            raise OSError(f"Incomplete download: {target_name} ({written}/{expected_size})")
        os.replace(part_path, final_path)
        if os.path.exists(etag_path):
            os.remove(etag_path)
        return final_path

    def _run_update_worker(self):
        try:
            os.makedirs(self.staging_dir, exist_ok=True)
            manifest = self._manifest
            items = list(manifest.get("files", []))
            launcher_info = manifest.get("launcher_exe")
            grand_total = sum(int(x.get("size", 0)) for x in items)
            if launcher_info:
                grand_total += int(launcher_info.get("size", 0))

            self._set_state(phase="downloading", total_bytes=grand_total, error="")

            stage = Path(self.staging_dir)
            root = Path(self.root_dir)
            if stage.is_junction() or stage.is_symlink() or (stage/"transaction.json").exists():
                raise RuntimeError("Незавершённая установка. Перезапустите лаунчер.")
            if launcher_info:
                if not getattr(sys, "frozen", False) or Path(sys.executable) != root/EXE:
                    raise RuntimeError("Запустите EXE из папки игры.")
                items.append(dict(launcher_info, path=NEW))
            offset = 0
            for item in items:
                name, size, digest = item["path"], item["size"], item["sha256"]
                sources = list(dict.fromkeys([item["url"], *item.get("urls", [])]))
                for url in sources:
                    try:
                        result = self._download_with_resume(channel(url), name, size, digest, offset, grand_total)
                        if not result:
                            self._set_state(phase="paused", speed_mbps=0, has_partial=True)
                            return
                        self._set_state(phase="verifying", speed_mbps=0)
                        if os.stat(result).st_size != size or sha256_file(result) != digest:
                            os.remove(result)
                            raise ValueError(f"SHA-256: {name}")
                        break
                    except Exception:
                        if url == sources[-1]:
                            raise
                offset += size
                self._set_state(downloaded_bytes=offset, phase="downloading", percent=100*offset/grand_total)
            with self.gate:
                self._set_state(phase="installing", percent=100)
                if is_game_running():
                    raise RuntimeError("Закройте игру перед установкой.")
                self._recheck()
                install(self, root, stage, manifest)
            self._manifest = self._signed_raw = None
            self._set_state(phase="done", current_version=self.get_local_version(), has_partial=False)
        except Exception as exc:
            self._set_state(phase="error", error=str(exc), speed_mbps=0)
            log_error(Path(self.staging_dir))


EXE = "Fallout2_NextGen_Launcher.exe"
NEW = "Fallout2_NextGen_Launcher.new.exe"
LIMIT = 1500_000_000


def channel(url):
    u = urlparse(url)
    if u.scheme != "https" and not (u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost")):
        raise ValueError("Для зеркала нужен HTTPS")
    return url


def validate(m):
    if not re.fullmatch(r"\d+\.\d+\.\d+", m["game_version"]):
        raise ValueError("Неверная версия")
    names = set()
    for item in m["files"] + ([dict(m["launcher_exe"], path=NEW)] if m.get("launcher_exe") else []):
        name = item["path"].lower()
        if (name.endswith(".exe") and name != NEW.lower()) or name in names or not re.fullmatch(r"[\w-][\w.-]*\.(zip|bin|dat|exe)", name):
            raise ValueError(name)
        names.add(name)
        if not 0 < item["size"] <= LIMIT or not re.fullmatch("[0-9a-f]{64}", item["sha256"]):
            raise ValueError(name)
        channel(item["url"])
        if item.get("component", "launcher") not in ("gameplay", "hd", "launcher"):
            raise ValueError("Invalid component")
        if "target_path" in item and "component" in item and item["component"] != scope.lane(item["target_path"]):
            raise ValueError("Mismatched target component")
        if "target_path" in item and not re.fullmatch("[0-9a-f]{64}", item["target_sha256"]):
            raise ValueError(name)


def read_json(p):
    return json.loads(p.read_text("utf-8-sig")) if p.exists() else {}


def write_json(p, data):
    tmp = p.with_suffix(".json.tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, p)


def target(root, rel):
    root = Path(root).resolve()
    parts = rel.replace("\\", "/").split("/")
    if any(not x or x.endswith((" ", ".")) or os.path.isreserved(x) for x in parts):
        raise ValueError(rel)
    p = root.joinpath(*parts)
    if p.resolve() != p or not p.resolve().is_relative_to(root):
        raise ValueError(rel)
    return p


def allowed(rel):
    return not is_protected_relpath(rel) and scope.delta(rel)


def log_error(stage):
    stage.mkdir(exist_ok=True)
    with (stage/"update_error.log").open("a", encoding="utf-8") as f:
        print(time.ctime(), traceback.format_exc(), file=f)


def retry(action):
    for attempt in range(40):
        try:
            return action()
        except OSError:
            if attempt == 39:
                raise
            time.sleep(.5)


_CONFIG_FILES = (
    "fallout2.cfg", "ddraw.ini", "f2_res.ini", "mods/mods_order.txt", "mods/fo2tweaks.ini",
    "mods/gl_highlighting.ini", "mods/gl_qol_interface.ini", "mods/gl_map_blur_fx.ini",
    "mods/wasteland_voices.ini", "mods/gl_laststand.ini", "mods/dynamic_theft.ini",
    "mods/npc_variety.ini", "mods/smooth_arrow.ini", "mods/tactical_encounters.ini",
    "mods/survival_rest.ini", "mods/companion_revive.ini",
)


# Gameplay defaults are embedded in the signed update's launcher. Never
# replace a user's INI with a packaged file or source defaults from the client.
# Only byte-identical, untouched 1.1.0 defaults qualify for canonical replacement.
_STOCK_110 = {
    "dynamic_theft.ini": "ca1f5966f572c73d3a1bc34025d3184d483860211bdddb76974c8009d5a28506",
    "companion_revive.ini": "56cd63953714d1d712ad584dc18a7f9ab4bd4cbc4d207702e876b2f41e269249",
    "survival_rest.ini": "308f83763ee6c70a52328b939e9c5ffb9886b1ada9c3d3e808160d2b9cd63f51",
}

GAMEPLAY_DEFAULTS = {
    "dynamic_theft.ini": "dynamic_theft.dat",
    "combat_ballistics.ini": "combat_ballistics.dat",
    "party_equip.ini": "party_equip.dat",
    "companion_revive.ini": "qa_medicine_nagor_revive.dat",
    "survival_rest.ini": "qa_medicine_nagor_revive.dat",
    "npc_variety.ini": "npc_variety.dat",
    "rpg_balance_2026.ini": "ecco_top_compat.dat",
    "status_hud_bleeding.ini": "status_hud_bleeding.dat",
}

# Canonical non-mods INI templates delivered via config_defaults/ and migrated
# safely by SHA-256 (factory -> replace, customized -> surgical merge or conflict flag).
GAMEPLAY_CONFIG_DEFAULTS = {
    "sfall/perks.ini": "rpu_y_ecco.dat",
    "ecco_config/combat.ini": "qa_ecCo_apcost_fix.dat",
}

_STOCK_CONFIG = {
    "sfall/perks.ini": frozenset({
        "52908b3f85045e2fd4eeb866690c796826af6f47d92a027489099becaba52e7d",  # 1.1.0
        "c59770f80580b188fc44c5d261cce7ab34a2f220d12ac328f96fd33f669813c6",  # 1.1.3
    }),
    "ecco_config/combat.ini": frozenset({
        "17ccb14089ed1be2d87c36e543bad045fdafda6ad69a179dcf2706ef610e3ebe",  # 1.1.0 / 1.1.3
    }),
}


def _scan_ini_sections(raw: bytes) -> dict:
    """Return {section_lower: {key_lower: value_str}} ignoring comments/inline comments."""
    out = {}
    body = raw.removeprefix(b"\xef\xbb\xbf")
    section = None
    for row in body.splitlines():
        item = row.strip()
        if not item or item.startswith((b";", b"#")):
            continue
        if item.startswith(b"["):
            name, sep, _ = item[1:].partition(b"]")
            if not sep or not name.strip():
                raise ValueError("Invalid INI section")
            section = name.strip().lower().decode("latin1")
            out.setdefault(section, {})
        elif section is not None and b"=" in item:
            k, v = item.split(b"=", 1)
            k_lo = k.strip().lower().decode("latin1")
            v_clean = v.split(b";", 1)[0].strip().decode("latin1")
            out[section][k_lo] = v_clean
    return out


def _replace_ini_key_value_preserve(raw: bytes, section: str, key: str, new_value: str) -> bytes:
    """Replace one key's value in place, preserving BOM, indentation, inline comment, and EOL."""
    bom = b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b""
    body = raw[len(bom):]
    lines = body.splitlines(keepends=True)
    sec_lo = section.strip().lower().encode("ascii")
    key_lo = key.strip().lower().encode("ascii")
    val_b = str(new_value).encode("ascii")
    cur_sec = None
    pat = re.compile(rb"^([ \t]*[^=;#\s][^=;#]*?[ \t]*=[ \t]*)([^;#\r\n]*?)([ \t]*(?:[;#][^\r\n]*)?)(\r?\n?)$")
    for idx, line in enumerate(lines):
        stripped = line.strip()
        if not stripped or stripped.startswith((b";", b"#")):
            continue
        if stripped.startswith(b"[") and b"]" in stripped:
            cur_sec = stripped[1:].split(b"]", 1)[0].strip().lower()
            continue
        if cur_sec == sec_lo:
            m = pat.match(line)
            if m and m.group(1).split(b"=", 1)[0].strip().lower() == key_lo:
                lines[idx] = m.group(1) + val_b + m.group(3) + m.group(4)
                return bom + b"".join(lines)
    return raw


def _plan_perks_migration(old: bytes, template: bytes):
    """Section/key-aware perks.ini migration matching apply_patch.ps1 exactly.

    - Empty file -> full template.
    - Exact stock 1.1.0/1.1.3 SHA -> full template.
    - Stock trait block ([Traits] Enable=0 with no extra keys, no [t1], no foreign [tN])
      -> flip Enable=1 in place and add [t1] even if comments/unrelated keys were added.
    - Foreign [t2]/custom [t1]/custom [Traits] -> keep entire trait block untouched + warn;
      still apply independent [30] Level=3 if missing.
    - Custom [30] Level!=3 -> preserve user value + warn; still upgrade stock trait block.
    - Corrupt / NUL bytes -> preserve original untouched + warn.
    """
    if not old or not old.strip():
        return template, []
    if b"\x00" in old:
        return old, ["sfall/perks.ini: binary/NUL bytes detected, original preserved"]
    old_sha = hashlib.sha256(old).hexdigest().lower()
    if old_sha in _STOCK_CONFIG["sfall/perks.ini"] or old == template:
        return template, []
    try:
        cur = _scan_ini_sections(old)
    except ValueError as exc:
        return old, [f"sfall/perks.ini: unreadable INI ({exc}), original preserved"]

    conflicts = []
    exclude = set()

    # Independent field: [30] Level=3 (Snakeater)
    s30_lvl = cur.get("30", {}).get("level")
    if s30_lvl is not None and s30_lvl != "3":
        exclude.add("30")
        conflicts.append(f"sfall/perks.ini: [30] Level={s30_lvl} (user value preserved, expected 3)")

    # Coupled trait group: [Traits] Enable=1 + [t1] NoHardcode=0, StatMod=8|1|12|20
    foreign_traits = sorted(s for s in cur if re.fullmatch(r"t\d+", s) and s != "t1")
    traits_sec = cur.get("traits", {})
    t1_sec = cur.get("t1", {})
    trait_conflict = False
    if foreign_traits:
        trait_conflict = True
        label = ", ".join(f"[{s}]" for s in foreign_traits)
        conflicts.append(f"sfall/perks.ini: [Traits] custom trait section(s) {label} detected, trait block preserved")
    elif "enable" in traits_sec and traits_sec["enable"] not in ("0", "1"):
        trait_conflict = True
        conflicts.append(f"sfall/perks.ini: [Traits] Enable={traits_sec['enable']} invalid/custom, trait block preserved")
    elif traits_sec.get("enable") == "0" and ("t1" in cur or set(traits_sec) - {"enable"}):
        trait_conflict = True
        conflicts.append("sfall/perks.ini: [Traits] Enable=0 with existing [t1] or custom [Traits] keys, trait block preserved")
    if not trait_conflict:
        if "nohardcode" in t1_sec and t1_sec["nohardcode"] != "0":
            trait_conflict = True
            conflicts.append(f"sfall/perks.ini: [t1] NoHardcode={t1_sec['nohardcode']} (user value preserved, expected 0)")
        if "statmod" in t1_sec and t1_sec["statmod"] != "8|1|12|20":
            trait_conflict = True
            conflicts.append(f"sfall/perks.ini: [t1] StatMod={t1_sec['statmod']} (user value preserved, expected 8|1|12|20)")

    updated = old
    if trait_conflict:
        exclude.update(("traits", "t1"))
    elif traits_sec == {"enable": "0"} and "t1" not in cur:
        # Untouched 1.1.0/1.1.3 factory trait block (even with comments or unrelated edits)
        updated = _replace_ini_key_value_preserve(updated, "Traits", "Enable", "1")

    try:
        merged = merge_ini(updated, template, exclude_sections=exclude)
    except ValueError as exc:
        return old, [f"sfall/perks.ini: merge aborted ({exc}), original preserved"]
    return merged, conflicts


def merge_ini(raw, template, *, exclude_sections=()):
    """Insert absent keys/sections, preserving original bytes, comments, BOM and explicit zeroes."""
    if not raw or not raw.strip():
        return template
    if b"\0" in raw:
        raise ValueError("Unsupported INI encoding")
    skip_secs = {s.strip().lower().encode("latin1") if isinstance(s, str) else s.strip().lower() for s in exclude_sections}
    bom = b"\xef\xbb\xbf"
    prefix = bom if raw.startswith(bom) else b""
    nl = b"\r\n" if b"\r\n" in raw else b"\n"
    lines = raw[len(prefix):].splitlines(keepends=True)
    sections, keys, additions = {}, set(), {}

    def scan(rows, defaults):
        section = None
        for index, row in enumerate(rows):
            item = row.strip()
            if not item or item.startswith((b";", b"#")):
                continue
            if item.startswith(b"["):
                name, sep, _ = item[1:].partition(b"]")
                if not sep or not name.strip():
                    raise ValueError("Invalid INI section")
                section = name.strip().lower()
                if defaults:
                    if section not in skip_secs:
                        additions[section] = [b"[" + name + b"]"]
                else:
                    sections.setdefault(section, index + 1)
            elif section and b"=" in item:
                pair = (section, item.split(b"=", 1)[0].strip().lower())
                if defaults and section not in skip_secs and pair not in keys:
                    additions[section].append(item)
                keys.add(pair)

    scan(lines, False)
    scan(template.removeprefix(bom).splitlines(), True)
    inserts = []
    appends = []
    for section, rows in additions.items():
        if len(rows) == 1:
            continue
        if section in sections:
            inserts.append((sections[section], rows[1:]))
        else:
            appends.append(rows)
    for pos, rows in sorted(inserts, key=lambda x: x[0], reverse=True):
        pos = min(pos, len(lines))
        chunk = nl.join(rows) + nl
        if pos and not lines[pos - 1].endswith((b"\n", b"\r")):
            chunk = nl + chunk
        lines[pos:pos] = [chunk]
    for rows in appends:
        chunk = nl.join(rows) + nl
        if lines and not lines[-1].endswith((b"\n", b"\r")):
            chunk = nl + chunk
        lines.append(chunk)
    return prefix + b"".join(lines)


def _migrate_v112_music_and_cleanup(root):
    """One-time v1.1.2 migration: move root 44.1kHz WAVs to data\\sound\\music, enable AllowDShowSound=1, archive unused qa_dyn_blk.dat."""
    gp = target(root, "Fallout2_Gameplay")
    if not gp.is_dir():
        return
    music_dir = gp / "data" / "sound" / "music"
    wavs = sorted(p for p in gp.iterdir() if p.is_file() and p.suffix.lower() == ".wav")
    if wavs:
        music_dir.mkdir(parents=True, exist_ok=True)
        for wav in wavs:
            dst = music_dir / wav.name
            if not dst.exists():
                os.replace(wav, dst)
    # Remove obsolete qa_dyn_blk.dat only when NOT referenced in mods_order.txt
    order_path = gp / "mods" / "mods_order.txt"
    old_blk = gp / "mods" / "qa_dyn_blk.dat"
    if old_blk.is_file():
        order_txt = order_path.read_text("utf-8", errors="ignore").lower() if order_path.is_file() else ""
        if "qa_dyn_blk.dat" not in order_txt:
            obsolete_sha = "0c92afad73429018f086ed7d0bd44eb8634e60d1cae24d01b1f8ea31a3b5821c"
            if sha256_file(old_blk) == obsolete_sha:
                backup_dir = target(root, "Backups/pre_v1_1_2_cleanup")
                backup_dir.mkdir(parents=True, exist_ok=True)
                dst_blk = backup_dir / "qa_dyn_blk.dat"
                if not dst_blk.exists():
                    os.replace(old_blk, dst_blk)
                elif sha256_file(dst_blk) == obsolete_sha:
                    old_blk.unlink(missing_ok=True)
                else:
                    alt_blk = backup_dir / f"qa_dyn_blk_{int(time.time())}.dat"
                    os.replace(old_blk, alt_blk)
    # Ensure AllowDShowSound=1 when WAV music exists in data\sound\music
    ddraw_path = gp / "ddraw.ini"
    if ddraw_path.is_file() and music_dir.is_dir() and any(p.suffix.lower() == ".wav" for p in music_dir.iterdir()):
        raw = ddraw_path.read_bytes()
        updated = re.sub(rb"(?mi)^(\s*AllowDShowSound\s*=\s*)0(\s*)$", rb"\g<1>1\g<2>", raw)
        if updated != raw:
            import tempfile
            with tempfile.NamedTemporaryFile(dir=ddraw_path.parent, delete=False) as out:
                tmp = Path(out.name)
            try:
                tmp.write_bytes(updated)
                os.replace(tmp, ddraw_path)
            finally:
                tmp.unlink(missing_ok=True)


def migrate_gameplay(root):
    result = {"updated": [], "conflicts": []}
    if "Fallout2_Gameplay" not in installed_profiles(root):
        return result
    try:
        _migrate_v112_music_and_cleanup(root)
    except Exception:
        pass
    base = Path(__file__).resolve().parent
    defaults = (base / "ini_defaults" if getattr(sys, "frozen", False) else
                base.parent / "installer/release_defaults/Fallout2_Gameplay/mods")
    cfg_defaults = (base / "config_defaults" if getattr(sys, "frozen", False) else
                    base.parent / "installer/release_defaults/Fallout2_Gameplay")
    todo = []
    for name, pack in GAMEPLAY_DEFAULTS.items():
        if not target(root, "Fallout2_Gameplay/mods/" + pack).is_file():
            continue
        path = target(root, "Fallout2_Gameplay/mods/" + name)
        old = path.read_bytes() if path.exists() else None
        template = (defaults / name).read_bytes()
        stock = old and hashlib.sha256(old).hexdigest() == _STOCK_110.get(name)
        try:
            new = template if stock else merge_ini(old or b"", template)
        except ValueError as exc:
            result["conflicts"].append(f"mods/{name}: unreadable INI ({exc}), original preserved")
            continue
        if new != old:
            todo.append((path, old, new, "mods/" + name))
    for rel, pack in GAMEPLAY_CONFIG_DEFAULTS.items():
        if not target(root, "Fallout2_Gameplay/mods/" + pack).is_file():
            continue
        tmpl_path = cfg_defaults / rel
        if not tmpl_path.is_file():
            continue
        path = target(root, "Fallout2_Gameplay/" + rel)
        old = path.read_bytes() if path.exists() else None
        template = tmpl_path.read_bytes()
        if old is None:
            new, conflicts = template, []
        elif rel == "sfall/perks.ini":
            new, conflicts = _plan_perks_migration(old, template)
        else:
            old_sha = hashlib.sha256(old).hexdigest().lower()
            try:
                new = template if old_sha in _STOCK_CONFIG.get(rel, ()) else merge_ini(old, template)
                conflicts = []
            except ValueError as exc:
                new, conflicts = old, [f"{rel}: unreadable INI ({exc}), original preserved"]
        if conflicts:
            result["conflicts"].extend(conflicts)
        if new != old:
            todo.append((path, old, new, rel))
    if result["conflicts"]:
        try:
            log_path = target(root, "Backups/migration_conflicts.log")
            log_path.parent.mkdir(parents=True, exist_ok=True)
            stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            with log_path.open("a", encoding="utf-8") as lf:
                for line in result["conflicts"]:
                    lf.write(f"{stamp} {line}\n")
        except OSError:
            pass
    if not todo:
        return result
    import tempfile

    def commit(path, data):
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as out:
            tmp = Path(out.name)
        try:
            tmp.write_bytes(data)
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)

    done = []
    try:
        for path, old, new, label in todo:
            if (path.read_bytes() if path.exists() else None) != old:
                raise RuntimeError("INI changed during migration: " + path.name)
            path.parent.mkdir(parents=True, exist_ok=True)
            commit(path, new)
            done.append((path, old, new, label))
    except Exception:
        for path, old, new, _ in reversed(done):
            if path.read_bytes() == new:
                if old is None:
                    path.unlink()
                else:
                    commit(path, old)
        raise
    result["updated"] = [label for _, _, _, label in done]
    return result


BALANCE_RECOVERY_REL = "Backups/balance_switch_recovery.json"


def _atomic_write_bytes(path: Path, data: bytes):
    import tempfile
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", suffix=".tmp", delete=False) as out:
        tmp = Path(out.name)
        try:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        except Exception:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


BALANCE_LOCK_REL = ".balance_switch.lock"
BALANCE_PENDING_REL = "Backups/balance_switch_pending.json"
RETIRED_MANAGED_MODS = ()  # Prior managed canonical entries retired in upgrades; custom user rows are never listed here.


def balance_lock(root):
    """Context manager acquiring the shared non-blocking .balance_switch.lock."""
    import contextlib
    import msvcrt

    @contextlib.contextmanager
    def _cm():
        lock_path = Path(root) / BALANCE_LOCK_REL
        lock_fd = open(lock_path, "a+b")
        try:
            lock_fd.seek(0)
            msvcrt.locking(lock_fd.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            lock_fd.close()
            raise BlockingIOError("balance_switch_locked")
        try:
            yield lock_path
        finally:
            try:
                lock_fd.seek(0)
                msvcrt.locking(lock_fd.fileno(), msvcrt.LK_UNLCK, 1)
            except OSError:
                pass
            lock_fd.close()

    return _cm()


def read_balance_pending(root):
    p = target(root, BALANCE_PENDING_REL)
    if not p.exists():
        return None
    try:
        data = read_json(p)
        return data if isinstance(data, dict) else {"reason": "corrupt_pending"}
    except Exception as exc:
        return {"reason": f"unreadable_pending:{exc}"}


def write_balance_pending(root, payload):
    p = target(root, BALANCE_PENDING_REL)
    p.parent.mkdir(parents=True, exist_ok=True)
    _atomic_write_bytes(p, (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))


def clear_balance_pending(root):
    try:
        target(root, BALANCE_PENDING_REL).unlink(missing_ok=True)
    except OSError:
        pass


def reconcile_balance_pending(root):
    """P1-27: reconcile interrupted balance switch journal on startup.

    Returns dict(status='none'|'reconciled'|'blocked', reason=...).
    """
    pend = read_balance_pending(root)
    if pend is None:
        return {"status": "none", "reason": ""}
    if pend.get("reason"):
        return {"status": "blocked", "reason": str(pend["reason"])}
    files = pend.get("files")
    if not isinstance(files, list) or not files:
        return {"status": "blocked", "reason": "invalid_balance_pending_journal"}
    # Determine whether live files match old/new snapshots cleanly.
    all_new = True
    all_old = True
    mismatched = []
    for rec in files:
        rel = rec.get("rel")
        old_sha = rec.get("old_sha")
        new_sha = rec.get("new_sha")
        if not rel:
            return {"status": "blocked", "reason": "missing_rel_in_balance_pending"}
        fp = target(root, rel)
        cur_sha = hashlib.sha256(fp.read_bytes()).hexdigest() if fp.is_file() else None
        if cur_sha != new_sha:
            all_new = False
        if cur_sha != old_sha:
            all_old = False
        if cur_sha not in (old_sha, new_sha):
            mismatched.append(rel)
    if all_new or all_old:
        clear_balance_pending(root)
        return {"status": "reconciled", "reason": "complete" if all_new else "unapplied"}
    if mismatched:
        return {"status": "blocked", "reason": "ambiguous_balance_pending:" + ",".join(mismatched)}
    # Partial commit (e.g. power lost between order and prefs): restore old snapshots from balance_switch_last if available.
    bak_dir = Path(root) / "Backups" / "balance_switch_last"
    for rec in files:
        rel = rec.get("rel")
        old_sha = rec.get("old_sha")
        bak_p = bak_dir / Path(rel).name
        dst = target(root, rel)
        cur_sha = hashlib.sha256(dst.read_bytes()).hexdigest() if dst.is_file() else None
        if cur_sha == old_sha:
            continue
        if old_sha is None:
            dst.unlink(missing_ok=True)
            continue
        if not bak_p.is_file():
            return {"status": "blocked", "reason": f"missing_backup_for_pending:{rel}"}
        bak_b = bak_p.read_bytes()
        if hashlib.sha256(bak_b).hexdigest() != old_sha:
            return {"status": "blocked", "reason": f"corrupt_backup_for_pending:{rel}"}
        _atomic_write_bytes(dst, bak_b)
    clear_balance_pending(root)
    return {"status": "reconciled", "reason": "rolled_back_partial"}


def read_balance_recovery_marker(root):
    marker = target(root, BALANCE_RECOVERY_REL)
    if not marker.exists():
        return None
    try:
        data = read_json(marker)
        if isinstance(data, dict):
            return data
        return {"reason": "corrupt_recovery_marker", "path": BALANCE_RECOVERY_REL}
    except Exception as exc:
        return {"reason": f"unreadable_recovery_marker:{exc}", "path": BALANCE_RECOVERY_REL}


def write_balance_recovery_marker(root, *, source, error, rollback_failed, target_mode=""):
    marker = target(root, BALANCE_RECOVERY_REL)
    payload = {
        "source": str(source),
        "error": str(error),
        "rollback_failed": list(rollback_failed),
        "target_mode": str(target_mode or ""),
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    raw = (json.dumps(payload, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    try:
        _atomic_write_bytes(marker, raw)
        return BALANCE_RECOVERY_REL, ""
    except Exception as exc:
        return "", str(exc)


def migrate_gameplay_order(root, old_canonical=None):
    """Transactional merge of Gameplay mods_order.txt and rpg_balance_2026.ini.

    Preserves user voice, balance mode, and custom entries. Never modifies Fallout2_HD.
    Fails closed (no destructive write) if a recovery marker exists, mods_order.ini
    competes, ClassicCombat is invalid, or live mods_order.txt is invalid/duplicated.
    """
    if "Fallout2_Gameplay" not in installed_profiles(root):
        return {"status": "skipped", "reason": "hd_only"}
    try:
        with balance_lock(root):
            return _migrate_gameplay_order_locked(root, old_canonical=old_canonical)
    except BlockingIOError:
        return {"status": "blocked", "reason": "balance_switch_locked"}


def _migrate_gameplay_order_locked(root, old_canonical=None):
    if read_balance_recovery_marker(root) is not None:
        return {
            "status": "blocked",
            "reason": "unresolved_balance_recovery_marker",
            "recovery_marker": BALANCE_RECOVERY_REL,
        }
    rec = reconcile_balance_pending(root)
    if rec["status"] == "blocked":
        return {"status": "blocked", "reason": rec["reason"]}
    mods_dir = target(root, "Fallout2_Gameplay/mods")
    order_path = mods_dir / "mods_order.txt"
    if not order_path.is_file():
        return {"status": "skipped", "reason": "missing_order"}
    if (mods_dir / "mods_order.ini").is_file():
        return {"status": "blocked", "reason": "competing_mods_order_ini"}
    base = Path(__file__).resolve().parent
    canon_path = (base / "order_defaults/mods_order.txt" if getattr(sys, "frozen", False) else
                  base.parent / "installer/release_defaults/Fallout2_Gameplay/mods/mods_order.txt")
    if not canon_path.is_file():
        return {"status": "skipped", "reason": "missing_canonical_template"}

    live_raw = order_path.read_bytes()
    canon_raw = canon_path.read_bytes()
    # P1-26: fall back to bundled previous canonical snapshot when caller does not supply old_canonical.
    if old_canonical is None:
        prev_path = (base / "order_defaults/mods_order_prev.txt" if getattr(sys, "frozen", False) else
                     base.parent / "installer/release_defaults/Fallout2_Gameplay/mods/mods_order_prev.txt")
        if prev_path.is_file():
            old_canonical = prev_path.read_bytes()
        elif RETIRED_MANAGED_MODS:
            old_canonical = ("\n".join(RETIRED_MANAGED_MODS) + "\n").encode("utf-8")
    avail = {p.name for p in mods_dir.iterdir()} if mods_dir.is_dir() else set()
    try:
        merged, info = scope.merge_mods_order(old_canonical, live_raw, canon_raw, available_files=avail)
    except ValueError as exc:
        return {"status": "blocked", "reason": str(exc)}

    ini_path = mods_dir / "rpg_balance_2026.ini"
    old_ini = ini_path.read_bytes() if ini_path.is_file() else None
    new_ini = old_ini
    if old_ini is not None and info.get("balance") in scope.BALANCE_MODES:
        old_cc_raw = scope.read_ini_key_bytes(old_ini, "BalanceMode", "ClassicCombat", None)
        if old_cc_raw is not None and str(old_cc_raw).strip() not in ("0", "1"):
            return {
                "status": "blocked",
                "reason": f"invalid_classic_combat_value:{str(old_cc_raw).strip()}",
            }
        desired_cc = "1" if info["balance"] == "classic_ecco" else "0"
        try:
            new_ini = scope.patch_ini_key_bytes(old_ini, "BalanceMode", "ClassicCombat", desired_cc)
        except ValueError as exc:
            return {"status": "blocked", "reason": f"invalid_rpg_balance_ini:{exc}"}

    snapshots = [(order_path, live_raw, "mods_order.txt")]
    if old_ini is not None:
        snapshots.append((ini_path, old_ini, "rpg_balance_2026.ini"))
    plan = []
    if merged != live_raw:
        plan.append((order_path, live_raw, merged, "mods_order.txt"))
    if old_ini is not None and new_ini != old_ini:
        plan.append((ini_path, old_ini, new_ini, "rpg_balance_2026.ini"))
    if not plan:
        return {"status": "ok", "changed": [], **info}

    if (mods_dir / "mods_order.ini").is_file():
        return {"status": "blocked", "reason": "competing_mods_order_ini"}
    for path, snap_b, label in snapshots:
        cur_b = path.read_bytes() if path.is_file() else None
        if cur_b != snap_b:
            return {"status": "blocked", "reason": f"{label}_changed_concurrently"}

    written = []
    changed = []
    try:
        for path, old_b, new_b, label in plan:
            cur_b = path.read_bytes() if path.is_file() else None
            if cur_b != old_b:
                raise RuntimeError(f"{label}_changed_concurrently")
            _atomic_write_bytes(path, new_b)
            written.append((path, old_b, new_b, label))
            if not path.is_file() or path.read_bytes() != new_b:
                raise RuntimeError(f"post_write_verify_failed:{label}")
            changed.append(label)
    except Exception as exc:
        rollback_failed = []
        for path, old_b, new_b, label in reversed(written):
            try:
                cur_b = path.read_bytes() if path.is_file() else None
                if cur_b == old_b:
                    continue
                if cur_b == new_b or cur_b is None:
                    if old_b is None:
                        path.unlink(missing_ok=True)
                    else:
                        _atomic_write_bytes(path, old_b)
                    after_b = path.read_bytes() if path.is_file() else None
                    if after_b != old_b:
                        rollback_failed.append(f"{label}:verify_mismatch")
                else:
                    rollback_failed.append(f"{label}:concurrent_modification")
            except Exception as rb_exc:
                rollback_failed.append(f"{label}:{rb_exc}")
        if rollback_failed:
            marker_path, marker_err = write_balance_recovery_marker(
                root,
                source="migrate_gameplay_order",
                error=str(exc),
                rollback_failed=rollback_failed,
                target_mode=info.get("balance", ""),
            )
            return {
                "status": "blocked",
                "reason": "migration_rollback_failed",
                "error": str(exc),
                "rollback_failed": rollback_failed,
                "recovery_marker": marker_path,
                "recovery_marker_error": marker_err,
                "rolled_back": False,
            }
        return {
            "status": "blocked",
            "reason": f"migration_failed_rolled_back:{exc}",
            "error": str(exc),
            "rollback_failed": [],
            "rolled_back": True,
        }
    return {"status": "ok", "changed": changed, **info}


def config_targets(root):
    """Cover both current and next bundle; never create a missing profile."""
    profiles = installed_profiles(root)
    touched = {"launcher_config.json"}
    for profile in profiles:
        touched.update(profile + "/" + name for name in _CONFIG_FILES)
    if "Fallout2_Gameplay" in profiles:
        prefix = "Fallout2_Gameplay/"
        touched.update(prefix + "mods/" + name for name in GAMEPLAY_DEFAULTS)
        touched.update(prefix + rel for rel in GAMEPLAY_CONFIG_DEFAULTS)
        touched.update(prefix + name for name in ("d3d9.dll", "d3d9.dll.off", "ReShade.ini",
                       "ReShadePreset.ini", "reshade-shaders/Textures/lut.png"))
        # Same priority as LauncherBridge._apply_config, also for a frozen app.
        presets = Path(__file__).resolve().parent / "presets/reshade"
        if not presets.is_dir():
            presets = Path(root) / "launcher_nextgen/presets/reshade"
        shaders = presets / "reshade-shaders"
        if shaders.is_dir():
            for src in shaders.rglob("*"):
                if src.resolve() != src or src.is_junction() or src.is_symlink():
                    raise ValueError(f"Redirected shader: {src.name}")
                if src.is_file():
                    touched.add(prefix + src.relative_to(presets).as_posix())
    return touched


def _snapshot(root, tx, paths, archive):
    known = {name.casefold() for name in [*tx["old"], *tx["added"]]}
    for rel in sorted(paths):
        if rel.casefold() in known:
            continue
        known.add(rel.casefold())
        dest = target(root, rel)
        if dest.exists():
            tx["old"][rel] = sha256_file(dest)
            archive.write(dest, rel)
            if sha256_file(dest) != tx["old"][rel]:
                raise RuntimeError(f"Changed during backup: {rel}")
        else:
            tx["added"].append(rel)


def enlist_config(root):
    """Extend an older updater's rollback ZIP before the new launcher writes anything."""
    root = Path(root).resolve()
    journal = target(root, "_update_staging/transaction.json")
    tx = read_json(journal)
    if not tx or not re.fullmatch(r"Backups/pre_update_v\d+\.\d+\.\d+_to_v\d+\.\d+\.\d+(?:_cfg_[a-z0-9_]+)?\.zip", tx["backup"]):
        raise RuntimeError("Missing or invalid updater transaction")
    backup = target(root, tx["backup"])
    if not backup.is_file():
        raise RuntimeError("Missing updater rollback ZIP")
    known = {name.casefold() for name in [*tx["old"], *tx["added"]]}
    missing = {rel for rel in config_targets(root) if rel.casefold() not in known}
    if not missing:
        return
    if not any(target(root, rel).exists() for rel in missing):
        tx["added"].extend(sorted(missing))
        write_json(journal, tx)
        return
    # One-time transition from a narrower snapshot. Build a complete sibling
    # archive, then atomically switch the journal; both old/new states can roll back.
    import tempfile
    with tempfile.NamedTemporaryFile(dir=backup.parent, prefix=backup.stem + "_cfg_",
                                     suffix=".zip", delete=False) as dst:
        extended = Path(dst.name)
    committed = False
    try:
        shutil.copyfile(backup, extended)
        with zipfile.ZipFile(extended, "a", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
            _snapshot(root, tx, missing, z)
        tx["backup"] = extended.relative_to(root).as_posix()
        write_json(journal, tx)
        committed = True
    finally:
        if not committed:
            extended.unlink(missing_ok=True)
    try:
        backup.unlink(missing_ok=True)
    except OSError:
        pass  # The normal retention policy will expire the unreferenced archive.


def rollback(root):
    root = Path(root).resolve()
    stage = root/"_update_staging"
    journal = stage/"transaction.json"
    tx = read_json(journal)
    if not tx:
        return
    bak = stage/(EXE+".bak")
    if bak.exists():
        if (root/EXE).exists() and sha256_file(root/EXE) == sha256_file(bak):
            bak.unlink()
        else:
            retry(lambda: os.replace(bak, root/EXE))
    with zipfile.ZipFile(target(root, tx["backup"])) as z:
        for rel in tx["added"]:
            target(root, rel).unlink(missing_ok=True)
        for rel in z.namelist():
            dest = target(root, rel)
            if dest.is_file() and sha256_file(dest) == tx["old"][rel]:
                continue
            with z.open(rel) as src, (stage/"restore.tmp").open("wb") as out:
                shutil.copyfileobj(src, out)
            if sha256_file(stage/"restore.tmp") != tx["old"][rel]:
                raise RuntimeError(f"Rollback SHA-256: {rel}")
            dest.parent.mkdir(parents=True, exist_ok=True)
            os.replace(stage/"restore.tmp", dest)
    journal.unlink()


def install(up, root, stage, m):
    root = Path(root).resolve()
    stage = Path(stage).resolve()
    old, new = up.get_local_version(), m["game_version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", old) or parse_semver(new) <= parse_semver(old):
        raise ValueError(old)
    extracted = stage/"extracted"
    if extracted.exists():
        shutil.rmtree(extracted)
    extracted.mkdir()
    profiles = installed_profiles(root)
    lanes = {"launcher", *(scope.PROFILES[name] for name in profiles)}
    files, groups = {}, {}
    for item in m["files"]:
        if item.get("component", "launcher") not in lanes:
            continue
        if "target_path" in item:
            groups.setdefault(item["target_path"], []).append(item)
            continue
        with zipfile.ZipFile(stage/item["path"]) as z:
            for info in z.infolist():
                rel = info.filename.replace("\\", "/")
                if info.is_dir() or not allowed(rel):
                    continue
                if "component" in item and scope.lane(rel) != item["component"]:
                    raise ValueError(f"Mismatched archive component: {rel}")
                if scope.lane(rel) not in lanes:
                    continue
                target(root, rel)
                out = target(extracted, rel)
                out.parent.mkdir(parents=True, exist_ok=True)
                with z.open(info) as src, out.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
                files[rel] = out
    for rel, chunks in groups.items():
        if not allowed(rel) or scope.lane(rel) not in lanes:
            continue
        target(root, rel)
        out = target(extracted, rel)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("xb") as dst:
            for item in sorted(chunks, key=lambda x:x.get("part",0)):
                if item.get("encoding") == "zip":
                    with zipfile.ZipFile(stage/item["path"]) as z, z.open(rel) as src:
                        shutil.copyfileobj(src, dst)
                else:
                    with (stage/item["path"]).open("rb") as src:
                        shutil.copyfileobj(src, dst)
        if sha256_file(out) != chunks[0]["target_sha256"]:
            raise ValueError(rel)
        files[rel] = out
    for entry in m.get("deleted", []):
        rel = entry["path"].replace("\\", "/")
        if allowed(rel) and managed_mod(rel) and scope.lane(rel) in lanes:
            dest = target(root, rel)
            if dest.is_file() and sha256_file(dest) == entry["sha256"]:
                files.setdefault(rel, None)
    pending = stage/"version.pending.json"
    up._save_local_version(new, m.get("launcher_version", new), pending)
    if not m.get("launcher_exe"):
        files["version.json"] = pending
    backup = target(root, f"Backups/pre_update_v{old}_to_v{new}.zip")
    backup.parent.mkdir(exist_ok=True)
    tx = dict(backup=backup.relative_to(root).as_posix(), added=[], old={})
    touched = set(files) | {"version.json"}
    if m.get("launcher_exe"):
        touched.update(config_targets(root))
    with zipfile.ZipFile(stage/"backup.tmp", "w", zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        _snapshot(root, tx, touched, z)
    os.replace(stage/"backup.tmp", backup)
    journal = stage/"transaction.json"
    if installed_profiles(root) != profiles or is_game_running():
        raise RuntimeError("Профили изменились или игра запущена. Повторите проверку.")
    write_json(journal, tx)
    try:
        for rel, src in files.items():
            dest = target(root, rel)
            if src:
                dest.parent.mkdir(parents=True, exist_ok=True)
                os.replace(src, dest)
            else:
                dest.unlink()
        if m.get("launcher_exe"):
            up._set_state(phase="restarting")
            (stage/"ready").unlink(missing_ok=True)
            shutil.copyfile(sys.executable, stage/"finish.exe")
            (stage/"apply_launcher_update.bat").write_text(
                '@echo off\n"%~dp0finish.exe" --finish-update\n', encoding="ascii")
            subprocess.Popen(["cmd.exe", "/d", "/c", "apply_launcher_update.bat"],
                             cwd=stage, env=dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1"),
                             creationflags=0x08000000)
            os._exit(0)
        journal.unlink()
    except Exception:
        log_error(stage)
        rollback(root)
        raise
    cleanup(root)


def cleanup(root):
    stage = root/"_update_staging"
    for p in sorted((root/"Backups").glob("pre_update_v*_to_v*.zip"), key=lambda p:p.stat().st_mtime, reverse=True)[3:]:
        p.unlink(missing_ok=True)
    if stage.exists() and not (stage/"transaction.json").exists():
        retry(lambda: shutil.rmtree(stage, ignore_errors=False) if stage.exists() else None)


def recover(root):
    # Restore a onefile executable from a separate process, never over the running image.
    stage = root/"_update_staging"
    if (stage/"finish.exe").is_file():
        try:
            os.replace(stage/"finish.exe",stage/"recovery.exe")
        except PermissionError:
            return
    else:
        shutil.copyfile(sys.executable,stage/"recovery.exe")
    subprocess.Popen([stage/"recovery.exe","--finish-update","--rollback"],cwd=root,
                     env=dict(os.environ,PYINSTALLER_RESET_ENVIRONMENT="1"))


def finish():
    stage = Path(sys.executable).parent
    root = stage.parent
    if stage.name != "_update_staging" or not (stage/"transaction.json").exists():
        return
    exe = root/EXE
    env = dict(os.environ, PYINSTALLER_RESET_ENVIRONMENT="1")
    try:
        if "--rollback" in sys.argv:
            raise RuntimeError("Установка была прервана")
        retry(lambda: shutil.copyfile(exe, stage/"old.tmp"))
        os.replace(stage/"old.tmp", stage/(EXE+".bak"))
        retry(lambda: os.replace(stage/NEW, exe))
        retry(lambda: os.replace(stage/"version.pending.json", root/"version.json"))
        child = subprocess.Popen([exe, "--updated"], cwd=root, env=env)
        for _ in range(450):
            if (stage/"ready").exists():
                (stage/"transaction.json").unlink()
                return
            if child.poll() is not None:
                break
            time.sleep(.2)
        raise RuntimeError("Нет подтверждения запуска WebView2")
    except Exception:
        log_error(stage)
        try:
            rollback(root)
            subprocess.Popen([exe,"--rolled-back"], cwd=root, env=env)
        except Exception:
            log_error(stage)
