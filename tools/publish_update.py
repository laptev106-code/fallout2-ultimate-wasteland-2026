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
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "launcher_nextgen"))
import sign_update_manifest as signing
import update_trust
import update_scope as scope
import release_staging as release
from updater import GAMEPLAY_DEFAULTS, GAMEPLAY_CONFIG_DEFAULTS, _STOCK_110, _STOCK_CONFIG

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
    gp_defaults = source.parent / "installer/release_defaults/Fallout2_Gameplay"
    for name in sorted(GAMEPLAY_DEFAULTS):
        path = gp_defaults / "mods" / name
        if not path.is_file():
            raise RuntimeError(f"Missing required migration template: mods/{name}")
        key = next((k for k in archive.toc if k.replace(chr(92), "/") == "ini_defaults/" + name), None)
        if not key or archive.extract(key) != path.read_bytes():
            raise RuntimeError(f"Rebuild EXE: migration template {name}")
    for rel in sorted(GAMEPLAY_CONFIG_DEFAULTS):
        path = gp_defaults / rel
        if not path.is_file():
            raise RuntimeError(f"Missing required config migration template: {rel}")
        key = next((k for k in archive.toc if k.replace(chr(92), "/") == "config_defaults/" + rel), None)
        if not key or archive.extract(key) != path.read_bytes():
            raise RuntimeError(f"Rebuild EXE: config migration template {rel}")
    ord_path = gp_defaults / "mods/mods_order.txt"
    ord_key = next((k for k in archive.toc if k.replace(chr(92), "/") == "order_defaults/mods_order.txt"), None)
    if not ord_key or archive.extract(ord_key) != ord_path.read_bytes():
        raise RuntimeError("Rebuild EXE: migration template mods_order.txt")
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


def _collect_release_delta(version: str):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Нужна версия X.Y.Z")
    checks = preflight()
    if not os.path.exists(BASELINE_FILE):
        print("ОШИБКА: Не найден release_baseline.json. Сначала выполните --init-baseline.")
        sys.exit(1)

    with open(BASELINE_FILE, "r", encoding="utf-8") as f:
        baseline = json.load(f)
    base_files = baseline["files"]
    previous_by_path = index_windows_files(base_files)
    if tuple(map(int, version.split("."))) <= tuple(map(int, baseline["baseline_version"].split("."))):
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
        # Approved INI templates, migrated configs and mutable Gameplay mods_order.txt are verified by release.prepare, never sent as delta.
        if scope.personalized(rel) or scope.is_mutable_order(rel) or scope.is_migrated_config(rel):
            if rel not in sources or sha256_file(sources[rel]) != expected["sha256"]:
                raise RuntimeError(f"Invalid template: {rel}")
            continue
        if current_by_path.get(windows_path_key(rel), {}).get("sha256") != expected["sha256"]:
            raise RuntimeError(f"Проверьте эталонный файл: {rel}")
    for rel in ("checksums.json", "CHANGELOG_2026.txt"):
        if rel not in changed:
            changed.append(rel)
    added = sum(windows_path_key(f) not in previous_by_path for f in changed)
    size = sum(current_files[f]["size"] for f in changed)
    print(f"Добавлено {added}, замен {len(changed)-added}, удалений {len(deleted)}. До сжатия {size:,} байт + EXE.")
    return checks, sources, current_files, launcher_meta, changed, deleted


def _stock_root_wavs() -> dict:
    """Trusted stock 44.1 kHz WAV filenames + SHA-256 from release_baseline.json (v1.1.0)."""
    bl_path = Path(BASELINE_FILE)
    if not bl_path.is_file():
        return {}
    bl = json.loads(bl_path.read_text("utf-8")).get("files", {})
    out = {}
    prefix = "fallout2_gameplay/"
    for rel, meta in bl.items():
        norm = rel.replace("\\", "/").lower()
        if norm.startswith(prefix) and "/" not in norm[len(prefix):] and norm.endswith(".wav"):
            if meta.get("sha256"):
                out[norm[len(prefix):]] = meta["sha256"].lower()
    return out


def _manual_patch_ps1(version: str, deleted_entries: list) -> bytes:
    del_items = []
    for entry in deleted_entries:
        if isinstance(entry, dict):
            p = str(entry.get("path", "")).replace('"', "")
            h = str(entry.get("sha256", "")).lower().replace('"', "")
        else:
            p = str(entry).replace('"', "")
            h = ""
        if p:
            del_items.append(f'@{{ path = "{p}"; sha256 = "{h}" }}')
    deleted_literal = "@(" + ", ".join(del_items) + ")"
    stock_wavs = _stock_root_wavs()
    stock_wav_literal = "; ".join(f'"{k}" = "{v}"' for k, v in sorted(stock_wavs.items()))
    stock110_items = "; ".join(f'"{k.lower()}" = "{v.lower()}"' for k, v in sorted(_STOCK_110.items()))
    stock_cfg_items = "; ".join(
        f'"{k.lower()}" = @(' + ", ".join(f'"{h.lower()}"' for h in sorted(vs)) + ")"
        for k, vs in sorted(_STOCK_CONFIG.items())
    )
    script = f"""[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$ErrorActionPreference = "Stop"

Write-Host "=== Fallout 2 UWE v{version} (Cumulative Manual Patch) ===" -ForegroundColor Cyan

$procs = Get-Process -Name "Fallout2*", "fallout2*", "dustlight*", "fallout2-ce*" -ErrorAction SilentlyContinue
if ($procs) {{
    Write-Host "ЗАКРОЙТЕ ИГРУ И ЛАУНЧЕР перед установкой патча!" -ForegroundColor Red
    $procs | Select-Object Name, Id | Format-Table -AutoSize
    exit 1
}}

$default = $null
foreach ($c in @("E:\\Games\\Fallout2_Ultimate", "D:\\Games\\Fallout2_Ultimate", "C:\\Games\\Fallout2_Ultimate", "C:\\AI\\Fallout2_Ultimate", "$env:LOCALAPPDATA\\Games\\Fallout2_Ultimate")) {{
    if (-not (Test-Path -LiteralPath $c -PathType Container -ErrorAction SilentlyContinue)) {{ continue }}
    if (Test-Path -LiteralPath (Join-Path $c "Fallout2_NextGen_Launcher.exe")) {{ $default = $c; break }}
    if (Test-Path -LiteralPath (Join-Path $c "Fallout2_Gameplay\\master.dat")) {{ $default = $c; break }}
    if (Test-Path -LiteralPath (Join-Path $c "Fallout2_HD\\master.dat")) {{ $default = $c; break }}
}}
if ($default) {{
    $inputDir = Read-Host "Папка игры [$default] (Enter = использовать)"
    $root = if ([string]::IsNullOrWhiteSpace($inputDir)) {{ $default }} else {{ $inputDir.Trim('"') }}
}} else {{
    $root = (Read-Host "Укажите полный путь к папке Fallout2_Ultimate").Trim('"')
}}

if ([string]::IsNullOrWhiteSpace($root) -or -not (Test-Path -LiteralPath $root -PathType Container)) {{
    Write-Host "Папка не найдена: $root" -ForegroundColor Red
    exit 1
}}

function Test-ReparsePoint($path) {{
    try {{
        $item = Get-Item -LiteralPath $path -Force -ErrorAction Stop
        return (($item.Attributes -band [System.IO.FileAttributes]::ReparsePoint) -ne 0)
    }} catch {{
        return $true
    }}
}}

function Test-InstalledProfile($baseDir, $profileName) {{
    $pDir = Join-Path $baseDir $profileName
    if (-not (Test-Path -LiteralPath $pDir -PathType Container)) {{ return $false }}
    if (Test-ReparsePoint $pDir) {{
        throw "Перенаправленная папка профиля (симлинк/junction): $profileName"
    }}
    $markers = @("fallout2.exe", "master.dat", "critter.dat", "ddraw.dll", "mods\\mods_order.txt", "dustlight.exe")
    foreach ($m in $markers) {{
        if (Test-Path -LiteralPath (Join-Path $pDir $m) -PathType Leaf) {{ return $true }}
    }}
    return $false
}}

function Parse-SemverTuple($verStr) {{
    $nums = [System.Collections.Generic.List[int]]::new()
    $clean = ([string]$verStr).Trim().TrimStart('v', 'V')
    foreach ($tok in ($clean -split "\\.")) {{
        $d = ""
        foreach ($ch in $tok.ToCharArray()) {{
            if ([char]::IsDigit($ch)) {{ $d += $ch }} else {{ break }}
        }}
        if ($d) {{ $nums.Add([int]$d) }} else {{ $nums.Add(0) }}
    }}
    while ($nums.Count -lt 3) {{ $nums.Add(0) }}
    return @($nums[0], $nums[1], $nums[2])
}}

function Compare-Semver($a, $b) {{
    $ta = Parse-SemverTuple $a
    $tb = Parse-SemverTuple $b
    for ($i = 0; $i -lt 3; $i++) {{
        if ($ta[$i] -lt $tb[$i]) {{ return -1 }}
        if ($ta[$i] -gt $tb[$i]) {{ return 1 }}
    }}
    return 0
}}

if (Test-ReparsePoint $root) {{
    Write-Host "Корневая папка игры является ссылкой/junction — установка отменена: $root" -ForegroundColor Red
    exit 1
}}

try {{
    $hasGP = Test-InstalledProfile $root "Fallout2_Gameplay"
    $hasHD = Test-InstalledProfile $root "Fallout2_HD"
}} catch {{
    Write-Host "[ERROR] $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}}
if (-not $hasGP -and -not $hasHD) {{
    Write-Host "В папке $root не найдены установленные профили Fallout2_Gameplay или Fallout2_HD (папка только с сохранениями не считается установленной игрой)." -ForegroundColor Red
    exit 1
}}

$verPath = Join-Path $root "version.json"
$targetVer = "{version}"
if (Test-Path -LiteralPath $verPath -PathType Leaf) {{
    try {{
        $vObj = Get-Content -LiteralPath $verPath -Raw -Encoding UTF8 | ConvertFrom-Json
        $instVer = [string]$vObj.game_version
        if ($instVer -and (Compare-Semver $instVer $targetVer) -gt 0) {{
            Write-Host "Отказ: установлена более новая версия v$instVer. Понижение до v$targetVer запрещено." -ForegroundColor Red
            exit 1
        }}
        if ($instVer -and (Compare-Semver $instVer $targetVer) -eq 0) {{
            Write-Host "  [INFO] Повторное ручное применение v$targetVer (состав будет сверен)." -ForegroundColor Cyan
        }}
    }} catch {{
        Write-Host "  [WARN] Не удалось прочитать текущий version.json — продолжаем с резервной копией." -ForegroundColor Yellow
    }}
}}

$bak = Join-Path $root ("Backups\\pre_patch_v{version}_" + (Get-Date -Format "yyyyMMdd_HHmmss"))
New-Item -ItemType Directory -Force -Path $bak | Out-Null
$txPath = Join-Path $bak "tx_journal.json"

$opCreated = [System.Collections.Generic.List[string]]::new()
$opModified = [System.Collections.Generic.List[string]]::new()
$opMoved = [System.Collections.Generic.List[psobject]]::new()
$opBacked = @{{}}
$hasConflict = $false

function Save-TxJournal {{
    $obj = [ordered]@{{
        version = "{version}"
        status = "in_progress"
        created = @($opCreated)
        modified = @($opModified)
        moved = @($opMoved)
        conflict = [bool]$hasConflict
    }}
    $json = $obj | ConvertTo-Json -Depth 6
    [IO.File]::WriteAllText($txPath, $json, [System.Text.UTF8Encoding]::new($false))
}}

function Get-FileSha256Lower($p) {{
    return (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant()
}}

function Backup-Target($relPath) {{
    $src = Join-Path $root $relPath
    if (Test-Path -LiteralPath $src -PathType Leaf) {{
        $k = $relPath.Replace("/", "\\").ToLowerInvariant()
        if (-not $opBacked.ContainsKey($k)) {{
            $dst = Join-Path $bak $relPath
            $dir = Split-Path -Parent $dst
            if (-not (Test-Path -LiteralPath $dir)) {{ New-Item -ItemType Directory -Force -Path $dir | Out-Null }}
            Copy-Item -LiteralPath $src -Destination $dst -Force
            $opBacked[$k] = $true
            $opModified.Add($relPath)
            Save-TxJournal
        }}
    }}
}}

function Mark-Created($relPath) {{
    $k = $relPath.Replace("/", "\\").ToLowerInvariant()
    if (-not $opBacked.ContainsKey($k) -and -not ($opCreated -contains $relPath)) {{
        $opCreated.Add($relPath)
        Save-TxJournal
    }}
}}

function Rollback-Patch {{
    Write-Host "`n[ROLLBACK] Откат операции..." -ForegroundColor Yellow
    foreach ($mv in @($opMoved | Sort-Object -Descending -Property order)) {{
        $src = Join-Path $root $mv.src
        $dst = Join-Path $root $mv.dst
        $srcBak = Join-Path $bak $mv.src
        if (-not $mv.hadDst -and (Test-Path -LiteralPath $dst -PathType Leaf)) {{
            try {{
                if ((Get-FileSha256Lower $dst) -eq $mv.srcSha) {{
                    Remove-Item -LiteralPath $dst -Force -ErrorAction SilentlyContinue
                }}
            }} catch {{ }}
        }}
        if (Test-Path -LiteralPath $srcBak -PathType Leaf) {{
            $sd = Split-Path -Parent $src
            if (-not (Test-Path -LiteralPath $sd)) {{ New-Item -ItemType Directory -Force -Path $sd | Out-Null }}
            Copy-Item -LiteralPath $srcBak -Destination $src -Force
        }}
    }}
    foreach ($rel in $opCreated) {{
        $fp = Join-Path $root $rel
        if (Test-Path -LiteralPath $fp -PathType Leaf) {{ Remove-Item -LiteralPath $fp -Force -ErrorAction SilentlyContinue }}
    }}
    foreach ($rel in $opModified) {{
        $src = Join-Path $bak $rel
        $dst = Join-Path $root $rel
        if (Test-Path -LiteralPath $src -PathType Leaf) {{
            $d = Split-Path -Parent $dst
            if (-not (Test-Path -LiteralPath $d)) {{ New-Item -ItemType Directory -Force -Path $d | Out-Null }}
            Copy-Item -LiteralPath $src -Destination $dst -Force
        }}
    }}
    $doneObj = [ordered]@{{ version = "{version}"; status = "rolled_back"; created = @($opCreated); modified = @($opModified); moved = @($opMoved) }}
    [IO.File]::WriteAllText($txPath, ($doneObj | ConvertTo-Json -Depth 6), [System.Text.UTF8Encoding]::new($false))
    Write-Host "[ROLLBACK] Восстановлены изменённые/перемещённые файлы и удалены созданные текущей операцией." -ForegroundColor Yellow
}}

function Write-Conflict($line) {{
    $logP = Join-Path $root "Backups\\migration_conflicts.log"
    $stamp = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
    Add-Content -Path $logP -Value "$stamp $line" -Encoding UTF8
}}

function Read-IniSections($rawBytes, [ref]$errMsg) {{
    $errMsg.Value = $null
    if ($rawBytes -contains [byte]0) {{ $errMsg.Value = "binary/NUL bytes"; return $null }}
    $latin1 = [System.Text.Encoding]::GetEncoding(28591)
    $start = if ($rawBytes.Length -ge 3 -and $rawBytes[0] -eq 0xEF -and $rawBytes[1] -eq 0xBB -and $rawBytes[2] -eq 0xBF) {{ 3 }} else {{ 0 }}
    $body = if ($start -gt 0) {{ $latin1.GetString($rawBytes, $start, $rawBytes.Length - $start) }} else {{ $latin1.GetString($rawBytes) }}
    $map = @{{}}
    $curS = $null
    foreach ($ln in [regex]::Split($body, "\\r?\\n")) {{
        $t = $ln.Trim()
        if (-not $t -or $t.StartsWith(";") -or $t.StartsWith("#")) {{ continue }}
        if ($t.StartsWith("[")) {{
            $close = $t.IndexOf("]")
            if ($close -le 1) {{ $errMsg.Value = "invalid INI section"; return $null }}
            $curS = $t.Substring(1, $close - 1).Trim().ToLowerInvariant()
            if (-not $curS) {{ $errMsg.Value = "empty INI section"; return $null }}
            if (-not $map.ContainsKey($curS)) {{ $map[$curS] = @{{}} }}
        }} elseif ($curS -and $t.Contains("=")) {{
            $eq = $t.IndexOf("=")
            $k = $t.Substring(0, $eq).Trim().ToLowerInvariant()
            $v = ($t.Substring($eq + 1) -split ";", 2)[0].Trim()
            $map[$curS][$k] = $v
        }}
    }}
    return $map
}}

function Set-IniKeyValuePreserve($rawBytes, $section, $key, $newValue) {{
    $latin1 = [System.Text.Encoding]::GetEncoding(28591)
    $hasBom = ($rawBytes.Length -ge 3 -and $rawBytes[0] -eq 0xEF -and $rawBytes[1] -eq 0xBB -and $rawBytes[2] -eq 0xBF)
    $bomBytes = if ($hasBom) {{ [byte[]](0xEF,0xBB,0xBF) }} else {{ [byte[]]@() }}
    $text = if ($hasBom) {{ $latin1.GetString($rawBytes, 3, $rawBytes.Length - 3) }} else {{ $latin1.GetString($rawBytes) }}
    $matches = [regex]::Matches($text, "[^\\n]*\\n|[^\\n]+$")
    $secLo = $section.Trim().ToLowerInvariant()
    $keyLo = $key.Trim().ToLowerInvariant()
    $curSec = $null
    $out = [System.Text.StringBuilder]::new($text.Length + 16)
    $replaced = $false
    foreach ($m in $matches) {{
        $line = $m.Value
        $t = $line.Trim()
        if (-not $replaced -and $t -and -not $t.StartsWith(";") -and -not $t.StartsWith("#")) {{
            if ($t.StartsWith("[") -and $t.Contains("]")) {{
                $curSec = $t.Substring(1, $t.IndexOf("]") - 1).Trim().ToLowerInvariant()
            }} elseif ($curSec -eq $secLo) {{
                $km = [regex]::Match($line, "^([ \\t]*[^=;#\\s][^=;#]*?[ \\t]*=[ \\t]*)([^;#\\r\\n]*?)([ \\t]*(?:[;#][^\\r\\n]*)?)(\\r?\\n?)$")
                if ($km.Success -and ($km.Groups[1].Value -split "=", 2)[0].Trim().ToLowerInvariant() -eq $keyLo) {{
                    $line = $km.Groups[1].Value + $newValue + $km.Groups[3].Value + $km.Groups[4].Value
                    $replaced = $true
                }}
            }}
        }}
        [void]$out.Append($line)
    }}
    return $bomBytes + $latin1.GetBytes($out.ToString())
}}

function Merge-IniBytes($curRaw, $tmplRaw, $excludeSecs, [ref]$errMsg) {{
    $errMsg.Value = $null
    $latin1 = [System.Text.Encoding]::GetEncoding(28591)
    if ($curRaw.Length -eq 0 -or $latin1.GetString($curRaw).Trim().Length -eq 0) {{ return $tmplRaw }}
    if ($curRaw -contains [byte]0) {{ $errMsg.Value = "binary/NUL bytes"; return $null }}
    $skipSet = @{{}}
    if ($excludeSecs) {{ foreach ($es in $excludeSecs) {{ $skipSet[$es.ToLowerInvariant()] = $true }} }}
    $hasBom = ($curRaw.Length -ge 3 -and $curRaw[0] -eq 0xEF -and $curRaw[1] -eq 0xBB -and $curRaw[2] -eq 0xBF)
    $curBom = if ($hasBom) {{ [byte[]](0xEF,0xBB,0xBF) }} else {{ [byte[]]@() }}
    $bodyStr = if ($hasBom) {{ $latin1.GetString($curRaw, 3, $curRaw.Length - 3) }} else {{ $latin1.GetString($curRaw) }}
    $nl = if ($bodyStr.Contains("`r`n")) {{ "`r`n" }} else {{ "`n" }}
    $curLines = [System.Collections.Generic.List[string]]::new()
    foreach ($lm in [regex]::Matches($bodyStr, "[^\\n]*\\n|[^\\n]+$")) {{
        $curLines.Add($lm.Value)
    }}
    $tStart = if ($tmplRaw.Length -ge 3 -and $tmplRaw[0] -eq 0xEF -and $tmplRaw[1] -eq 0xBB -and $tmplRaw[2] -eq 0xBF) {{ 3 }} else {{ 0 }}
    $tmplStr = if ($tStart -gt 0) {{ $latin1.GetString($tmplRaw, $tStart, $tmplRaw.Length - $tStart) }} else {{ $latin1.GetString($tmplRaw) }}
    $tmplLines = [regex]::Split($tmplStr, "\\r?\\n")
    $existingSections = @{{}}
    $existingKeys = @{{}}
    $sec = $null
    for ($i = 0; $i -lt $curLines.Count; $i++) {{
        $t = $curLines[$i].Trim()
        if (-not $t -or $t.StartsWith(";") -or $t.StartsWith("#")) {{ continue }}
        if ($t.StartsWith("[")) {{
            $close = $t.IndexOf("]")
            if ($close -le 1) {{ $errMsg.Value = "invalid INI section"; return $null }}
            $sec = $t.Substring(1, $close - 1).Trim().ToLowerInvariant()
            if (-not $existingSections.ContainsKey($sec)) {{ $existingSections[$sec] = $i + 1 }}
        }} elseif ($sec -and $t.Contains("=")) {{
            $existingKeys[($sec + "|" + ($t -split "=", 2)[0].Trim().ToLowerInvariant())] = $true
        }}
    }}
    $addBySec = [ordered]@{{}}
    $secHeaderByKey = @{{}}
    $tSec = $null
    foreach ($ln in $tmplLines) {{
        $t = $ln.Trim()
        if (-not $t -or $t.StartsWith(";") -or $t.StartsWith("#")) {{ continue }}
        if ($t.StartsWith("[")) {{
            $close = $t.IndexOf("]")
            if ($close -le 1) {{ continue }}
            $rawName = $t.Substring(1, $close - 1).Trim()
            $tSec = $rawName.ToLowerInvariant()
            if (-not $skipSet.ContainsKey($tSec)) {{
                if (-not $addBySec.Contains($tSec)) {{ $addBySec[$tSec] = [System.Collections.Generic.List[string]]::new() }}
                $secHeaderByKey[$tSec] = "[" + $rawName + "]"
            }}
        }} elseif ($tSec -and -not $skipSet.ContainsKey($tSec) -and $t.Contains("=")) {{
            $k = $tSec + "|" + ($t -split "=", 2)[0].Trim().ToLowerInvariant()
            if (-not $existingKeys.ContainsKey($k)) {{
                $addBySec[$tSec].Add($t)
                $existingKeys[$k] = $true
            }}
        }}
    }}
    $inserts = [System.Collections.Generic.List[psobject]]::new()
    $appends = [System.Collections.Generic.List[psobject]]::new()
    foreach ($sKey in $addBySec.Keys) {{
        $items = $addBySec[$sKey]
        if ($items.Count -eq 0) {{ continue }}
        if ($existingSections.ContainsKey($sKey)) {{
            $inserts.Add([pscustomobject]@{{ pos = $existingSections[$sKey]; rows = $items }})
        }} else {{
            $allRows = [System.Collections.Generic.List[string]]::new()
            $allRows.Add($secHeaderByKey[$sKey])
            foreach ($r in $items) {{ $allRows.Add($r) }}
            $appends.Add($allRows)
        }}
    }}
    if ($inserts.Count -eq 0 -and $appends.Count -eq 0) {{ return $curRaw }}
    $sortedIns = @($inserts | Sort-Object -Property pos -Descending)
    foreach ($ins in $sortedIns) {{
        $pos = [Math]::Min($ins.pos, $curLines.Count)
        $chunk = [string]::Join($nl, $ins.rows) + $nl
        if ($pos -gt 0 -and -not $curLines[$pos - 1].EndsWith("`n") -and -not $curLines[$pos - 1].EndsWith("`r")) {{
            $chunk = $nl + $chunk
        }}
        $curLines.Insert($pos, $chunk)
    }}
    foreach ($app in $appends) {{
        $chunk = [string]::Join($nl, $app) + $nl
        if ($curLines.Count -gt 0 -and -not $curLines[$curLines.Count - 1].EndsWith("`n") -and -not $curLines[$curLines.Count - 1].EndsWith("`r")) {{
            $chunk = $nl + $chunk
        }}
        $curLines.Add($chunk)
    }}
    $sb = [System.Text.StringBuilder]::new($bodyStr.Length + 256)
    foreach ($seg in $curLines) {{ [void]$sb.Append($seg) }}
    return $curBom + $latin1.GetBytes($sb.ToString())
}}

function Compare-ByteArrays($a, $b) {{
    if ($a.Length -ne $b.Length) {{ return $false }}
    for ($i = 0; $i -lt $a.Length; $i++) {{ if ($a[$i] -ne $b[$i]) {{ return $false }} }}
    return $true
}}

function Merge-IniFile($targetIni, $templateIni, $backupRel, $excludeSecs) {{
    $tmplRaw = [IO.File]::ReadAllBytes($templateIni)
    if (-not (Test-Path $targetIni)) {{
        $tDir = Split-Path -Parent $targetIni
        if (-not (Test-Path $tDir)) {{ New-Item -ItemType Directory -Force -Path $tDir | Out-Null }}
        Mark-Created $backupRel
        [IO.File]::WriteAllBytes($targetIni, $tmplRaw)
        Write-Host "  [OK] Создан шаблон $backupRel" -ForegroundColor Green
        return
    }}
    $curRaw = [IO.File]::ReadAllBytes($targetIni)
    $err = $null
    $merged = Merge-IniBytes $curRaw $tmplRaw $excludeSecs ([ref]$err)
    if ($err) {{
        Write-Conflict "$backupRel unreadable INI ($err), original preserved"
        Write-Host "  [WARN] $backupRel не прочитан ($err), оставлен без изменений." -ForegroundColor Yellow
        return
    }}
    if (-not (Compare-ByteArrays $curRaw $merged)) {{
        Backup-Target $backupRel
        [IO.File]::WriteAllBytes($targetIni, $merged)
        Write-Host "  [OK] Дополнены новые ключи в $backupRel" -ForegroundColor Green
    }}
}}

$stock110 = @{{ {stock110_items} }}
$stockCfg = @{{ {stock_cfg_items} }}
$stockRootWavs = @{{ {stock_wav_literal} }}

try {{
$payload = Join-Path $PSScriptRoot "payload"
$deferredVersionSrc = $null
$copied = 0
Get-ChildItem -LiteralPath $payload -Recurse -File | ForEach-Object {{
    $rel = $_.FullName.Substring($payload.Length).TrimStart("\\", "/")
    $relNorm = $rel.Replace("\\", "/").ToLowerInvariant()
    if ($relNorm -eq "version.json") {{
        $deferredVersionSrc = $_.FullName
        return
    }}
    $top = ($rel -split "[\\\\/]")[0]
    if ($top -ieq "Fallout2_Gameplay" -and -not $hasGP) {{ return }}
    if ($top -ieq "Fallout2_HD" -and -not $hasHD) {{ return }}
    $dst = Join-Path $root $rel
    if (Test-Path -LiteralPath $dst -PathType Leaf) {{ Backup-Target $rel }} else {{ Mark-Created $rel }}
    $dstDir = Split-Path -Parent $dst
    if (-not (Test-Path -LiteralPath $dstDir)) {{ New-Item -ItemType Directory -Force -Path $dstDir | Out-Null }}
    Copy-Item -LiteralPath $_.FullName -Destination $dst -Force
    $copied++
}}
Write-Host "  [OK] Обновлено файлов: $copied" -ForegroundColor Green

$deletedList = {deleted_literal}
foreach ($del in $deletedList) {{
    $rel = $del.path
    $expectedSha = $del.sha256
    $top = ($rel -split "[\\\\/]")[0]
    if ($top -ieq "Fallout2_Gameplay" -and -not $hasGP) {{ continue }}
    if ($top -ieq "Fallout2_HD" -and -not $hasHD) {{ continue }}
    $fp = Join-Path $root $rel
    if (Test-Path -LiteralPath $fp -PathType Leaf) {{
        $curSha = Get-FileSha256Lower $fp
        if ($expectedSha -and ($curSha -eq $expectedSha)) {{
            Backup-Target $rel
            Remove-Item -LiteralPath $fp -Force
            Write-Host "  [OK] Устаревший файл перенесён в бэкап: $rel" -ForegroundColor Yellow
        }} else {{
            $hasConflict = $true
            Write-Conflict "delete conflict: $rel sha=$curSha expected=$expectedSha (preserved)"
            Write-Host "  [WARN] Файл $rel отличается от старой ревизии — оставлен без удаления!" -ForegroundColor Yellow
        }}
    }}
}}

$iniDefaults = Join-Path $PSScriptRoot "ini_defaults"
if ($hasGP -and (Test-Path $iniDefaults)) {{
    $gpMods = Join-Path $root "Fallout2_Gameplay\\mods"
    Get-ChildItem $iniDefaults -Filter "*.ini" -File | ForEach-Object {{
        $targetIni = Join-Path $gpMods $_.Name
        $bRel = "Fallout2_Gameplay\\mods\\" + $_.Name
        $k = $_.Name.ToLowerInvariant()
        if ((Test-Path $targetIni) -and $stock110.ContainsKey($k) -and (Get-FileSha256Lower $targetIni) -eq $stock110[$k]) {{
            Backup-Target $bRel
            Copy-Item $_.FullName $targetIni -Force
            Write-Host "  [OK] Обновлён заводской шаблон $bRel" -ForegroundColor Green
            return
        }}
        Merge-IniFile $targetIni $_.FullName $bRel @()
    }}
}}

$cfgDefaults = Join-Path $PSScriptRoot "config_defaults"
if ($hasGP -and (Test-Path $cfgDefaults)) {{
    Get-ChildItem $cfgDefaults -Recurse -File | ForEach-Object {{
        $cfgRel = $_.FullName.Substring($cfgDefaults.Length).TrimStart("\\", "/")
        $cfgKey = $cfgRel.Replace("\\", "/").ToLowerInvariant()
        $targetCfg = Join-Path (Join-Path $root "Fallout2_Gameplay") $cfgRel
        $bRel = "Fallout2_Gameplay\\" + $cfgRel
        $tmplRaw = [IO.File]::ReadAllBytes($_.FullName)
        if (-not (Test-Path $targetCfg)) {{
            $cDir = Split-Path -Parent $targetCfg
            if (-not (Test-Path $cDir)) {{ New-Item -ItemType Directory -Force -Path $cDir | Out-Null }}
            Mark-Created $bRel
            [IO.File]::WriteAllBytes($targetCfg, $tmplRaw)
            Write-Host "  [OK] Создан шаблон $bRel" -ForegroundColor Green
            return
        }}
        $curRaw = [IO.File]::ReadAllBytes($targetCfg)
        $latin1 = [System.Text.Encoding]::GetEncoding(28591)
        if ($curRaw.Length -eq 0 -or ($curRaw -notcontains [byte]0 -and $latin1.GetString($curRaw).Trim().Length -eq 0)) {{
            Backup-Target $bRel
            [IO.File]::WriteAllBytes($targetCfg, $tmplRaw)
            Write-Host "  [OK] Восстановлен пустой конфиг $bRel" -ForegroundColor Green
            return
        }}
        $curSha = Get-FileSha256Lower $targetCfg
        $tmplSha = Get-FileSha256Lower $_.FullName
        if ($curSha -eq $tmplSha) {{ return }}
        if ($stockCfg.ContainsKey($cfgKey) -and ($stockCfg[$cfgKey] -contains $curSha)) {{
            Backup-Target $bRel
            [IO.File]::WriteAllBytes($targetCfg, $tmplRaw)
            Write-Host "  [OK] Обновлён заводской конфиг $bRel" -ForegroundColor Green
            return
        }}
        if ($cfgKey -eq "sfall/perks.ini") {{
            $err = $null
            $secMap = Read-IniSections $curRaw ([ref]$err)
            if ($err) {{
                Write-Conflict "sfall/perks.ini: unreadable INI ($err), original preserved"
                Write-Host "  [WARN] sfall\\perks.ini не прочитан ($err), оставлен без изменений." -ForegroundColor Yellow
                return
            }}
            $conflicts = [System.Collections.Generic.List[string]]::new()
            $exclude = [System.Collections.Generic.List[string]]::new()
            if ($secMap.ContainsKey("30") -and $secMap["30"].ContainsKey("level") -and $secMap["30"]["level"] -ne "3") {{
                $exclude.Add("30")
                $conflicts.Add("sfall/perks.ini: [30] Level=$($secMap['30']['level']) (user value preserved, expected 3)")
            }}
            $foreignTraits = @($secMap.Keys | Where-Object {{ $_ -match "^t\\d+$" -and $_ -ne "t1" }} | Sort-Object)
            $traitsSec = if ($secMap.ContainsKey("traits")) {{ $secMap["traits"] }} else {{ @{{}} }}
            $t1Sec = if ($secMap.ContainsKey("t1")) {{ $secMap["t1"] }} else {{ @{{}} }}
            $traitConflict = $false
            if ($foreignTraits.Count -gt 0) {{
                $traitConflict = $true
                $lbl = ($foreignTraits | ForEach-Object {{ "[$_]" }}) -join ", "
                $conflicts.Add("sfall/perks.ini: [Traits] custom trait section(s) $lbl detected, trait block preserved")
            }} elseif ($traitsSec.ContainsKey("enable") -and $traitsSec["enable"] -notin @("0", "1")) {{
                $traitConflict = $true
                $conflicts.Add("sfall/perks.ini: [Traits] Enable=$($traitsSec['enable']) invalid/custom, trait block preserved")
            }} elseif ($traitsSec.ContainsKey("enable") -and $traitsSec["enable"] -eq "0" -and ($secMap.ContainsKey("t1") -or $traitsSec.Count -gt 1)) {{
                $traitConflict = $true
                $conflicts.Add("sfall/perks.ini: [Traits] Enable=0 with existing [t1] or custom [Traits] keys, trait block preserved")
            }}
            if (-not $traitConflict) {{
                if ($t1Sec.ContainsKey("nohardcode") -and $t1Sec["nohardcode"] -ne "0") {{
                    $traitConflict = $true
                    $conflicts.Add("sfall/perks.ini: [t1] NoHardcode=$($t1Sec['nohardcode']) (user value preserved, expected 0)")
                }}
                if ($t1Sec.ContainsKey("statmod") -and $t1Sec["statmod"] -ne "8|1|12|20") {{
                    $traitConflict = $true
                    $conflicts.Add("sfall/perks.ini: [t1] StatMod=$($t1Sec['statmod']) (user value preserved, expected 8|1|12|20)")
                }}
            }}
            $updatedRaw = $curRaw
            if ($traitConflict) {{
                $exclude.Add("traits")
                $exclude.Add("t1")
            }} elseif ($traitsSec.Count -eq 1 -and $traitsSec.ContainsKey("enable") -and $traitsSec["enable"] -eq "0" -and -not $secMap.ContainsKey("t1")) {{
                $updatedRaw = Set-IniKeyValuePreserve $updatedRaw "Traits" "Enable" "1"
            }}
            foreach ($cf in $conflicts) {{
                Write-Conflict $cf
                Write-Host "  [WARN] $cf" -ForegroundColor Yellow
            }}
            $mErr = $null
            $mergedRaw = Merge-IniBytes $updatedRaw $tmplRaw $exclude ([ref]$mErr)
            if ($mErr) {{
                Write-Conflict "sfall/perks.ini: merge aborted ($mErr), original preserved"
                Write-Host "  [WARN] sfall\\perks.ini merge aborted ($mErr), оставлен без изменений." -ForegroundColor Yellow
                return
            }}
            if (-not (Compare-ByteArrays $curRaw $mergedRaw)) {{
                Backup-Target $bRel
                [IO.File]::WriteAllBytes($targetCfg, $mergedRaw)
                Write-Host "  [OK] Обновлён $bRel с сохранением пользовательских правок" -ForegroundColor Green
            }}
            return
        }}
        Merge-IniFile $targetCfg $_.FullName $bRel @()
    }}
}}

$orderDefaults = Join-Path $PSScriptRoot "order_defaults\\mods_order.txt"
if ($hasGP -and (Test-Path $orderDefaults)) {{
    $recMarker = Join-Path $root "Backups\\balance_switch_recovery.json"
    $gpMods = Join-Path $root "Fallout2_Gameplay\\mods"
    $liveOrder = Join-Path $gpMods "mods_order.txt"
    $competingIni = Join-Path $gpMods "mods_order.ini"
    if (Test-Path $recMarker) {{
        Write-Host "  [WARN] Найден Backups\\balance_switch_recovery.json — порядок модов не изменён." -ForegroundColor Yellow
    }} elseif (Test-Path $competingIni) {{
        Write-Host "  [WARN] Найден конкурирующий mods\\mods_order.ini — порядок модов не изменён." -ForegroundColor Yellow
    }} elseif (Test-Path $liveOrder) {{
        $utf8 = [System.Text.UTF8Encoding]::new($false)
        $liveBytes = [IO.File]::ReadAllBytes($liveOrder)
        $hasBom = ($liveBytes.Length -ge 3 -and $liveBytes[0] -eq 0xEF -and $liveBytes[1] -eq 0xBB -and $liveBytes[2] -eq 0xBF)
        $bodyB = if ($hasBom) {{ $liveBytes[3..($liveBytes.Length - 1)] }} else {{ $liveBytes }}
        $liveTxt = $utf8.GetString($bodyB)
        $oNl = if ($liveTxt.Contains("`r`n")) {{ "`r`n" }} else {{ "`n" }}
        $trailNl = $liveTxt.EndsWith("`n")
        $oLines = [System.Collections.Generic.List[string]]::new([regex]::Split($liveTxt, "\\r?\\n"))
        if ($trailNl -and $oLines.Count -gt 0 -and $oLines[$oLines.Count - 1] -eq "") {{ $oLines.RemoveAt($oLines.Count - 1) }}
        $parseEntry = {{ param($ln)
            $s = $ln.Trim()
            if (-not $s) {{ return $null }}
            if ($s.StartsWith(";") -or $s.StartsWith("#")) {{
                $r = $s.Substring(1).Trim()
                if ($r.ToLowerInvariant().EndsWith(".dat") -and $r -notmatch '[ \\t<>:"|?*]') {{ return $r.ToLowerInvariant() }}
                return $null
            }}
            if ($s.ToLowerInvariant().EndsWith(".dat") -and $s -notmatch '[<>:"|?*]') {{ return $s.ToLowerInvariant() }}
            if ($s.Contains(";")) {{
                $left = ($s -split ";", 2)[0].Trim()
                if ($left.ToLowerInvariant().EndsWith(".dat")) {{ return $left.ToLowerInvariant() }}
            }}
            return $null
        }}
        $present = @{{}}
        $hasDup = $false
        foreach ($ln in $oLines) {{
            $k = & $parseEntry $ln
            if ($k) {{
                if ($present.ContainsKey($k)) {{ $hasDup = $true; break }}
                $present[$k] = $true
            }}
        }}
        if ($hasDup) {{
            Write-Host "  [WARN] Обнаружены дубликаты в mods\\mods_order.txt — порядок модов не изменён." -ForegroundColor Yellow
        }} else {{
            $canonLines = [regex]::Split($utf8.GetString([IO.File]::ReadAllBytes($orderDefaults)).TrimStart([char]0xFEFF), "\\r?\\n")
            $canonEntries = [System.Collections.Generic.List[psobject]]::new()
            foreach ($ln in $canonLines) {{
                $k = & $parseEntry $ln
                if ($k) {{ $canonEntries.Add([pscustomobject]@{{ key = $k; raw = $ln.Trim() }}) }}
            }}
            $addedOrder = [System.Collections.Generic.List[string]]::new()
            for ($ci = 0; $ci -lt $canonEntries.Count; $ci++) {{
                $ent = $canonEntries[$ci]
                if ($present.ContainsKey($ent.key)) {{ continue }}
                $insAt = -1
                for ($b = $ci - 1; $b -ge 0; $b--) {{
                    $bk = $canonEntries[$b].key
                    for ($li = 0; $li -lt $oLines.Count; $li++) {{
                        if ((& $parseEntry $oLines[$li]) -eq $bk) {{ $insAt = $li + 1; break }}
                    }}
                    if ($insAt -ge 0) {{ break }}
                }}
                if ($insAt -lt 0) {{ $insAt = $oLines.Count }}
                $oLines.Insert($insAt, $ent.raw)
                $present[$ent.key] = $true
                $addedOrder.Add($ent.raw)
            }}
            if ($addedOrder.Count -gt 0) {{
                Backup-Target "Fallout2_Gameplay\\mods\\mods_order.txt"
                $outTxt = [string]::Join($oNl, $oLines) + $(if ($trailNl) {{ $oNl }} else {{ "" }})
                $outB = $(if ($hasBom) {{ [byte[]](0xEF,0xBB,0xBF) }} else {{ [byte[]]@() }}) + $utf8.GetBytes($outTxt)
                $ordTmp = $liveOrder + ".uwe_tmp"
                [IO.File]::WriteAllBytes($ordTmp, $outB)
                if (Test-Path -LiteralPath $liveOrder -PathType Leaf) {{
                    [IO.File]::Replace($ordTmp, $liveOrder, [NullString]::Value)
                }} else {{
                    Move-Item -LiteralPath $ordTmp -Destination $liveOrder -Force
                }}
                Write-Host "  [OK] Подключены новые архивы в mods_order.txt: $($addedOrder -join ', ')" -ForegroundColor Green
            }}
        }}
    }}
}}

if ($hasGP) {{
    $gpDir = Join-Path $root "Fallout2_Gameplay"
    $rootWavs = Get-ChildItem -LiteralPath $gpDir -Filter "*.wav" -File -ErrorAction SilentlyContinue
    $musDir = Join-Path $gpDir "data\\sound\\music"
    $movedCnt = 0
    $moveSeq = 0
    foreach ($w in $rootWavs) {{
        $wName = $w.Name.ToLowerInvariant()
        if (-not $stockRootWavs.ContainsKey($wName)) {{
            continue
        }}
        $expectedWavSha = $stockRootWavs[$wName]
        $srcSha = Get-FileSha256Lower $w.FullName
        $relSrc = "Fallout2_Gameplay\\" + $w.Name
        $relDst = "Fallout2_Gameplay\\data\\sound\\music\\" + $w.Name
        if ($srcSha -ne $expectedWavSha) {{
            $hasConflict = $true
            Write-Conflict "wav conflict (modified stock name): $relSrc sha=$srcSha expected=$expectedWavSha (both preserved)"
            Write-Host "  [WARN] $relSrc изменён пользователем — оставлен на месте." -ForegroundColor Yellow
            continue
        }}
        $dstPath = Join-Path $musDir $w.Name
        if (-not (Test-Path -LiteralPath $dstPath)) {{
            New-Item -ItemType Directory -Force -Path $musDir | Out-Null
            $srcBak = Join-Path $bak $relSrc
            $sbDir = Split-Path -Parent $srcBak
            if (-not (Test-Path -LiteralPath $sbDir)) {{ New-Item -ItemType Directory -Force -Path $sbDir | Out-Null }}
            Copy-Item -LiteralPath $w.FullName -Destination $srcBak -Force
            if ((Get-FileSha256Lower $srcBak) -ne $srcSha) {{
                throw "Ошибка проверки резервной копии $relSrc"
            }}
            $moveSeq++
            $opMoved.Add([pscustomobject]@{{ order = $moveSeq; src = $relSrc; dst = $relDst; hadDst = $false; sameContent = $false; srcSha = $srcSha; dstSha = $null }})
            Save-TxJournal
            Copy-Item -LiteralPath $w.FullName -Destination $dstPath
            if ((Get-FileSha256Lower $dstPath) -ne $srcSha) {{
                throw "Ошибка проверки скопированного файла $relDst"
            }}
            Remove-Item -LiteralPath $w.FullName -Force
            $movedCnt++
        }} else {{
            $dstSha = Get-FileSha256Lower $dstPath
            if ($dstSha -eq $srcSha) {{
                $srcBak = Join-Path $bak $relSrc
                $sbDir = Split-Path -Parent $srcBak
                if (-not (Test-Path -LiteralPath $sbDir)) {{ New-Item -ItemType Directory -Force -Path $sbDir | Out-Null }}
                Copy-Item -LiteralPath $w.FullName -Destination $srcBak -Force
                $moveSeq++
                $opMoved.Add([pscustomobject]@{{ order = $moveSeq; src = $relSrc; dst = $relDst; hadDst = $true; sameContent = $true; srcSha = $srcSha; dstSha = $dstSha }})
                Save-TxJournal
                Remove-Item -LiteralPath $w.FullName -Force
                $movedCnt++
            }} else {{
                $hasConflict = $true
                Write-Conflict "wav collision (different bytes): $relSrc ($srcSha) vs $relDst ($dstSha) - both preserved"
                Write-Host "  [WARN] Конфликт музыки $relSrc и $relDst (разные файлы) — обе копии сохранены!" -ForegroundColor Yellow
            }}
        }}
    }}
    if ($movedCnt -gt 0) {{
        Write-Host "  [OK] Перенесено штатных WAV в data\\sound\\music\\: $movedCnt" -ForegroundColor Green
    }}
    $ddPath = Join-Path $gpDir "ddraw.ini"
    if (Test-Path -LiteralPath $ddPath -PathType Leaf) {{
        $latin1 = [System.Text.Encoding]::GetEncoding(28591)
        $ddText = [IO.File]::ReadAllText($ddPath, $latin1)
        if ($ddText -match "(?m)^AllowDShowSound=0\\s*$") {{
            Backup-Target "Fallout2_Gameplay\\ddraw.ini"
            $ddText = [regex]::Replace($ddText, "(?m)^AllowDShowSound=0\\s*$", "AllowDShowSound=1")
            [IO.File]::WriteAllText($ddPath, $ddText, $latin1)
            Write-Host "  [OK] Включён AllowDShowSound=1 в ddraw.ini" -ForegroundColor Green
        }}
    }}
}}

if ($hasConflict) {{
    Save-TxJournal
    Write-Host "`n[PAUSED] Обнаружены конфликты файлов — version.json НЕ обновлён. Обе стороны сохранены." -ForegroundColor Yellow
    Write-Host "Подробности: $root\\Backups\\migration_conflicts.log" -ForegroundColor Yellow
    exit 2
}}

if ($deferredVersionSrc) {{
    if (Test-Path -LiteralPath $verPath -PathType Leaf) {{ Backup-Target "version.json" }} else {{ Mark-Created "version.json" }}
    Copy-Item -LiteralPath $deferredVersionSrc -Destination $verPath -Force
}}
$doneObj = [ordered]@{{ version = "{version}"; status = "committed"; created = @($opCreated); modified = @($opModified); moved = @($opMoved); conflict = $false }}
[IO.File]::WriteAllText($txPath, ($doneObj | ConvertTo-Json -Depth 6), [System.Text.UTF8Encoding]::new($false))
}} catch {{
    Write-Host "`n[ERROR] $($_.Exception.Message)" -ForegroundColor Red
    Rollback-Patch
    exit 1
}}

Write-Host "`nГОТОВО! Установлен накопительный патч UWE v{version}. Бэкап: $bak" -ForegroundColor Cyan
Write-Host "Новые ключи INI, конфиги и порядок модов применены автоматически с сохранением ваших настроек." -ForegroundColor Green
"""
    return b"\xef\xbb\xbf" + script.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")


def _write_manual_patch_zip(out_dir: Path, version: str, changelog: str, sources: dict,
                            current_files: dict, changed: list, deleted: list):
    out_dir.mkdir(exist_ok=True, parents=True)
    zip_path = out_dir / f"Patch_UWE_v{version}_Manual.zip"
    tmp_path = out_dir / f".Patch_UWE_v{version}_Manual.zip.tmp"
    payload_rels = list(dict.fromkeys([*changed, EXE, "version.json"]))
    gp_defaults = Path(PROJECT_ROOT) / "installer/release_defaults/Fallout2_Gameplay"
    defaults_dir = gp_defaults / "mods"

    readme = (
        f"Fallout 2: Ultimate Wasteland Edition (2026) — Накопительный патч v{version}\r\n"
        f"{'=' * 74}\r\n"
        f"1. Закройте игру и лаунчер.\r\n"
        f"2. Распакуйте архив в любую временную папку и запустите Apply_Patch.bat.\r\n"
        f"3. Подтвердите путь к папке Fallout2_Ultimate.\r\n"
        f"   Патч автоматически сделает резервную копию в Backups\\, обновит файлы\r\n"
        f"   установленных профилей, лаунчер и аккуратно допишет только новые ключи INI.\r\n"
        f"   Чужие музыкальные файлы и отличающиеся файлы с тем же именем НЕ перезаписываются.\r\n\r\n"
        f"ВАЖНО ДЛЯ ВЛАДЕЛЬЦЕВ ПЕРВОГО РУЧНОГО АРХИВА v1.1.3:\r\n"
        f"   Если вы ставили самый ранний архив v1.1.3 (SHA c279cdb3..., встроенный ключ dc204732cdfdf7c4),\r\n"
        f"   автообновление не примет манифесты с новым ключом (fcbada4fc855b1a1).\r\n"
        f"   Выполните один ручной переход этим патчем — после него проверка подписи работает штатно.\r\n\r\n"
        f"Изменения:\r\n{changelog}\r\n"
    ).encode("utf-8-sig")

    bat = b"@echo off\r\nchcp 65001 >nul\r\npowershell -NoProfile -ExecutionPolicy Bypass -File \"%~dp0apply_patch.ps1\"\r\npause\r\n"
    ps1 = _manual_patch_ps1(version, deleted)

    try:
        with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for rel in payload_rels:
                meta = current_files.get(rel)
                if not meta:
                    meta = {"size": Path(sources[rel]).stat().st_size, "sha256": sha256_file(sources[rel])}
                with z.open("payload/" + rel.replace("\\", "/"), "w") as dst:
                    _write_asset(sources[rel], dst, meta)
            for ini_name in sorted(GAMEPLAY_DEFAULTS):
                ini_src = defaults_dir / ini_name
                if not ini_src.is_file():
                    raise RuntimeError(f"Missing required manual patch template: mods/{ini_name}")
                z.writestr("ini_defaults/" + ini_name, ini_src.read_bytes())
            for cfg_rel in sorted(GAMEPLAY_CONFIG_DEFAULTS):
                cfg_src = gp_defaults / cfg_rel
                if not cfg_src.is_file():
                    raise RuntimeError(f"Missing required manual patch config template: {cfg_rel}")
                z.writestr("config_defaults/" + cfg_rel, cfg_src.read_bytes())
            ord_src = defaults_dir / "mods_order.txt"
            if not ord_src.is_file():
                raise RuntimeError("Missing required manual patch template: mods/mods_order.txt")
            z.writestr("order_defaults/mods_order.txt", ord_src.read_bytes())
            z.writestr("Apply_Patch.bat", bat)
            z.writestr("apply_patch.ps1", ps1)
            z.writestr("README_RU.txt", readme)
        os.replace(tmp_path, zip_path)
    finally:
        tmp_path.unlink(missing_ok=True)
    print(f"[MANUAL] Ручной накопительный патч: {zip_path} ({zip_path.stat().st_size:,} байт)")
    return zip_path


def build_manual_patch(version: str, changelog: str):
    _, sources, current_files, _, changed, deleted = _collect_release_delta(version)
    out_dir = Path(UPDATES_OUT_ROOT) / f"v{version}"
    return _write_manual_patch_zip(out_dir, version, changelog, sources, current_files, changed, deleted)


def build_and_publish(version: str, changelog: str, publish=False, *, signing_key=None, valid_days=90, manual_zip=False):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Нужна версия X.Y.Z")
    if type(valid_days) is not int or not 1 <= valid_days <= 180:
        raise ValueError("Manifest validity must be 1..180 days")
    if signing_key and any(Path(signing_key).resolve().is_relative_to(Path(p).resolve())
                           for p in (PROJECT_ROOT, GAME_ROOT, UPDATES_OUT_ROOT)):
        raise signing.ManifestAuthError("Store the offline signing key outside project, game and release trees")
    checks = preflight()
    signer = signing.load_offline_signer(signing_key)
    _, sources, current_files, launcher_meta, changed, deleted = _collect_release_delta(version)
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
    if manual_zip:
        _write_manual_patch_zip(out_dir, version, changelog, sources, current_files, changed, deleted)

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
                "--latest",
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
    parser.add_argument("--manual-zip", action="store_true", help="Also build Patch_UWE_vX.Y.Z_Manual.zip alongside online delta")
    parser.add_argument("--manual-only", action="store_true", help="Build only Patch_UWE_vX.Y.Z_Manual.zip without online signing")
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

    if args.manual_only:
        build_manual_patch(ver, notes)
    else:
        build_and_publish(ver, notes, args.publish, signing_key=args.signing_key, valid_days=args.valid_days, manual_zip=args.manual_zip)


if __name__ == "__main__":
    main()
