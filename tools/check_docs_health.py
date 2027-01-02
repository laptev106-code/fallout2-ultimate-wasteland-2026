#!/usr/bin/env python3
"""Read-only UWE coordination and documentation health checker.

Report mode by default (exit 0); pass --strict to exit 1 when errors are found.
Delegates board/manifest validation to tools/check_patch_board.py.
"""

from __future__ import annotations

import argparse
import configparser
import io
import os
import posixpath
import re
import sys
from contextlib import redirect_stdout
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_patch_board  # noqa: E402

# Official §0 rotation threshold from GEMINI.md §4.3 (~100 KB; review tracked in DEC-021)
SECTION0_WARN_BYTES = 85_000
SECTION0_MAX_BYTES = 102_400

VALID_DECISION_STATUSES = {
    "PROPOSAL",
    "OPEN_QUESTION",
    "ACCEPTED",
    "DEFERRED",
    "REJECTED",
    "SUPERSEDED",
}

EXCLUDED_DIRS = {
    ".git",
    "_archive_unused",
    "Agent_Bridge",
    "Backups",
    "cache",
    "downloads",
    "dist",
    "build",
    "build_launcher",
    "build_nextgen",
    "build_pipboy",
    "_tmp_114_rc",
    "_tmp_114_rc2",
    "_old_files",
    "QA_ui_20261214",
    "launcher_tv_art_drafts",
}

# Matched INI template groups for the same profile (Gameplay) and purpose (UWE defaults).
# User live settings, HD, and Classic EcCo are intentionally excluded from equality checks.
ALIGNED_INI_GROUPS = [
    (
        "Gameplay gl_qol_interface.ini [QuickPickup]",
        [
            "mods/gl_qol_interface.ini",
            "installer/release_defaults/Fallout2_Gameplay/mods/gl_qol_interface.ini",
            "balance_presets/rework_2026/mods/gl_qol_interface.ini",
        ],
        "QuickPickup",
        [
            "Enabled",
            "HudButton",
            "Hotkey",
            "Radius",
            "AutoThrownRadius",
            "AutoCollectThrownAfterCombat",
            "CollectAllGroundItems",
            "AutoEquipThrown",
            "ShowMessage",
        ],
    ),
]

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
LOCK_RE = re.compile(r"lock\[([^\]]+)\]", re.IGNORECASE)
DEC_REF_RE = re.compile(r"\bDEC-\d{3}\b")
IDEA_ID_RE = re.compile(r"`(IDEA-\d{3})`")


@dataclass
class Issue:
    severity: str  # "ERROR" or "WARNING"
    code: str
    file: str
    message: str


@dataclass
class Report:
    errors: List[Issue] = field(default_factory=list)
    warnings: List[Issue] = field(default_factory=list)
    board_summary: str = ""
    section0_bytes: int = 0

    def add(self, severity: str, code: str, file: str, message: str) -> None:
        item = Issue(severity=severity, code=code, file=file, message=message)
        if severity == "ERROR":
            self.errors.append(item)
        else:
            self.warnings.append(item)


def _read_text(root: Path, rel: str, overrides: Optional[Dict[str, str]] = None) -> Optional[str]:
    norm = rel.replace("\\", "/")
    if overrides and norm in overrides:
        return overrides[norm]
    p = root / norm
    if not p.is_file():
        return None
    return p.read_text(encoding="utf-8-sig", errors="replace")


def _exists(root: Path, path: Path, overrides: Optional[Dict[str, str]] = None) -> bool:
    if overrides:
        try:
            rel = path.resolve().relative_to(root.resolve()).as_posix()
            if rel in overrides:
                return True
        except ValueError:
            pass
    return path.exists()


def _parse_next_patch_tasks(text: str) -> List[Tuple[int, str, str, str, str]]:
    """Return list of (line_no, task_id, status, owner, note) matching check_patch_board."""
    rows: List[Tuple[int, str, str, str, str]] = []
    for idx, line in enumerate(text.splitlines(), 1):
        if line.startswith("| ") and not line.startswith("| ID |") and line.count("|") == 5:
            parts = [x.strip() for x in line.strip("|").split("|")]
            if len(parts) == 4 and not all(set(p) <= {"-", ":"} for p in parts):
                rows.append((idx, parts[0], parts[1], parts[2], parts[3]))
    return rows


def check_board_integration(root: Path, report: Report, overrides: Optional[Dict[str, str]] = None) -> None:
    """Delegate core board/manifest checks to tools/check_patch_board.py."""
    if overrides:
        # When running in-memory tests, only run disk check_patch_board if board wasn't overridden
        if "NEXT_PATCH.md" not in overrides and "Docs/PATCH_INPUTS.json" not in overrides:
            pass
        else:
            return
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            check_patch_board.check(root, stage=False, release=False)
        report.board_summary = buf.getvalue().strip()
    except Exception as exc:
        report.add("ERROR", "BOARD_FAIL", "NEXT_PATCH.md", f"check_patch_board failed: {exc}")


REQUIRED_LOCK_FIELDS = ("pc", "base", "paths", "utc")


def _normalize_lock_path(raw: str) -> Optional[str]:
    """Normalize a relative Windows/POSIX lock path for conflict comparison."""
    cleaned = raw.strip().strip("`\"'")
    if not cleaned:
        return None
    cleaned = cleaned.replace("\\", "/")
    norm = posixpath.normpath(cleaned)
    while norm.startswith("./"):
        norm = norm[2:]
    norm = norm.lstrip("/")
    if not norm or norm in (".", ".."):
        return None
    return norm.casefold()


def check_next_patch_locks_and_ids(
    root: Path, report: Report, overrides: Optional[Dict[str, str]] = None
) -> None:
    text = _read_text(root, "NEXT_PATCH.md", overrides)
    if text is None:
        report.add("ERROR", "MISSING_CORE", "NEXT_PATCH.md", "NEXT_PATCH.md not found")
        return

    rows = _parse_next_patch_tasks(text)
    seen_ids = set()
    # path_norm -> list of (task_id, owner, pc, line_no)
    active_path_holders: Dict[str, List[Tuple[str, str, str, int]]] = {}

    for line_no, task_id, status, owner, note in rows:
        if task_id in seen_ids:
            report.add("ERROR", "DUP_TASK_ID", "NEXT_PATCH.md", f"L{line_no}: duplicate task ID '{task_id}'")
        seen_ids.add(task_id)

        if not owner or owner == "-":
            report.add("ERROR", "MISSING_OWNER", "NEXT_PATCH.md", f"L{line_no}: task '{task_id}' has empty owner")
        if status == "IMPLEMENTING" and owner.upper() == "UNASSIGNED":
            report.add("ERROR", "UNASSIGNED_IMPL", "NEXT_PATCH.md", f"L{line_no}: IMPLEMENTING task '{task_id}' is UNASSIGNED")

        # Require complete lock[...] on IMPLEMENTING (AGENTS.md §3); optional on passive TESTING
        if status in ("IMPLEMENTING", "TESTING"):
            matches = list(LOCK_RE.finditer(note))
            if status == "IMPLEMENTING" and not matches:
                report.add(
                    "ERROR",
                    "IMPLEMENTING_MISSING_LOCK",
                    "NEXT_PATCH.md",
                    f"L{line_no}: IMPLEMENTING task '{task_id}' (owner={owner}) has no lock[...] tag; cannot verify shared write-path conflicts",
                )
                continue

            for m in matches:
                body = m.group(1)
                kv = {}
                for part in body.split(","):
                    if "=" in part:
                        k, v = part.split("=", 1)
                        kv[k.strip().lower()] = v.strip()

                raw_paths = kv.get("paths", "")
                norm_paths: List[str] = []
                for token in raw_paths.split(";"):
                    np = _normalize_lock_path(token)
                    if np is not None:
                        norm_paths.append(np)

                if status == "IMPLEMENTING":
                    missing_fields = [f for f in REQUIRED_LOCK_FIELDS if not kv.get(f)]
                    if "paths" not in missing_fields and not norm_paths:
                        missing_fields.append("paths(empty/invalid)")
                    if missing_fields:
                        report.add(
                            "ERROR",
                            "IMPLEMENTING_INCOMPLETE_LOCK",
                            "NEXT_PATCH.md",
                            f"L{line_no}: IMPLEMENTING task '{task_id}' has incomplete lock[...] (missing/empty: {', '.join(missing_fields)})",
                        )
                elif not norm_paths:
                    report.add(
                        "ERROR",
                        "LOCK_EMPTY_PATHS",
                        "NEXT_PATCH.md",
                        f"L{line_no}: lock[...] on '{task_id}' has empty/invalid paths",
                    )

                pc = kv.get("pc", "unknown")
                for rp in sorted(set(norm_paths)):
                    active_path_holders.setdefault(rp, []).append((task_id, owner, pc, line_no))

    for rp, holders in sorted(active_path_holders.items()):
        distinct_owners = {(owner.casefold(), pc.casefold()) for _, owner, pc, _ in holders}
        if len(distinct_owners) > 1:
            desc = ", ".join(f"{tid}({own}@{pc}, L{ln})" for tid, own, pc, ln in holders)
            report.add(
                "ERROR",
                "SHARED_PATH_CONFLICT",
                "NEXT_PATCH.md",
                f"Concurrent write lock conflict on '{rp}': {desc}",
            )


def check_decisions_and_ideas(
    root: Path, report: Report, overrides: Optional[Dict[str, str]] = None
) -> None:
    dec_rel = "Docs/DECISIONS_AND_QUESTIONS.md"
    dec_text = _read_text(root, dec_rel, overrides)
    if dec_text is None:
        report.add("ERROR", "MISSING_CORE", dec_rel, f"{dec_rel} not found")
    else:
        dec_rows = []
        seen_dec = set()
        for line_no, line in enumerate(dec_text.splitlines(), 1):
            if not line.startswith("| `DEC-"):
                continue
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) < 6:
                report.add("ERROR", "DEC_MALFORMED", dec_rel, f"L{line_no}: expected 6 columns, got {len(cols)}")
                continue
            dec_id = cols[0].strip("`")
            status = cols[2].strip("`")
            basis = cols[3]
            link_col = cols[5]
            if dec_id in seen_dec:
                report.add("ERROR", "DUP_DEC_ID", dec_rel, f"L{line_no}: duplicate decision ID '{dec_id}'")
            seen_dec.add(dec_id)
            if status not in VALID_DECISION_STATUSES:
                report.add("ERROR", "BAD_DEC_STATUS", dec_rel, f"L{line_no}: {dec_id} has invalid status '{status}'")
            if status == "ACCEPTED" and not basis:
                report.add("ERROR", "DEC_NO_BASIS", dec_rel, f"L{line_no}: ACCEPTED {dec_id} missing confirmation basis")
            if status == "DEFERRED" and "условие возврата" not in link_col.lower() and "return" not in link_col.lower():
                report.add("ERROR", "DEC_NO_RETURN_COND", dec_rel, f"L{line_no}: DEFERRED {dec_id} missing return condition")
            dec_rows.append((line_no, dec_id, status, link_col))

        for line_no, dec_id, status, link_col in dec_rows:
            if status == "SUPERSEDED":
                refs = [r for r in DEC_REF_RE.findall(link_col) if r != dec_id]
                if not refs:
                    report.add("ERROR", "DEC_NO_REPLACEMENT", dec_rel, f"L{line_no}: SUPERSEDED {dec_id} missing replacement DEC-XXX link")
                else:
                    for ref in refs:
                        if ref not in seen_dec:
                            report.add("ERROR", "DEC_BROKEN_REPLACEMENT", dec_rel, f"L{line_no}: SUPERSEDED {dec_id} references unknown {ref}")

    # Unique IDEA-XXX IDs in IDEAS_BACKLOG.md
    idea_text = _read_text(root, "IDEAS_BACKLOG.md", overrides)
    if idea_text is None:
        report.add("ERROR", "MISSING_CORE", "IDEAS_BACKLOG.md", "IDEAS_BACKLOG.md not found")
    else:
        seen_ideas = set()
        for line_no, line in enumerate(idea_text.splitlines(), 1):
            if line.startswith("| `IDEA-"):
                m = IDEA_ID_RE.search(line.split("|")[1])
                if m:
                    iid = m.group(1)
                    if iid in seen_ideas:
                        report.add("ERROR", "DUP_IDEA_ID", "IDEAS_BACKLOG.md", f"L{line_no}: duplicate idea ID '{iid}'")
                    seen_ideas.add(iid)


def check_fallout_section0_and_handoffs(
    root: Path, report: Report, overrides: Optional[Dict[str, str]] = None
) -> None:
    text = _read_text(root, "Fallout.md", overrides)
    if text is None:
        report.add("ERROR", "MISSING_CORE", "Fallout.md", "Fallout.md not found")
        return

    s0_idx = text.find("## 0.")
    s1_idx = text.find("## 1.")
    if s0_idx == -1 or s1_idx == -1 or s1_idx <= s0_idx:
        report.add("ERROR", "SECTION0_BOUNDARY", "Fallout.md", "Could not locate single §0 boundary ('## 0.' to '## 1.')")
        return

    s0_text = text[s0_idx:s1_idx]
    s0_bytes = len(s0_text.encode("utf-8"))
    report.section0_bytes = s0_bytes
    if s0_bytes > SECTION0_MAX_BYTES:
        report.add(
            "ERROR",
            "SECTION0_TOO_LARGE",
            "Fallout.md",
            f"§0 size is {s0_bytes} B UTF-8 (> {SECTION0_MAX_BYTES} B official limit; rotate older entries verbatim)",
        )
    elif s0_bytes >= SECTION0_WARN_BYTES:
        report.add(
            "WARNING",
            "SECTION0_NEAR_LIMIT",
            "Fallout.md",
            f"§0 size is {s0_bytes} B UTF-8 (approaching {SECTION0_MAX_BYTES} B limit)",
        )

    # Check unresolved TESTING visibility: latest FIX-219b (and top handoff) must appear inside §0
    np_text = _read_text(root, "NEXT_PATCH.md", overrides)
    if np_text:
        for _, task_id, status, _, _ in _parse_next_patch_tasks(np_text):
            if status == "TESTING" and task_id.startswith(("FIX-218", "FIX-219")):
                if task_id not in s0_text:
                    report.add(
                        "ERROR",
                        "TESTING_NOT_IN_S0",
                        "Fallout.md",
                        f"Active TESTING task '{task_id}' from NEXT_PATCH.md is not visible in Fallout.md §0",
                    )


def _iter_active_markdown_files(root: Path) -> List[str]:
    files: List[str] = []
    # Root active .md (exclude huge append-only ledgers for link scanning speed, check core + Docs + standalone_mods)
    for p in sorted(root.glob("*.md")):
        if p.name in ("PATCHES_REGISTRY.md", "MASTER_CHANGELOG.md"):
            continue
        files.append(p.name)

    docs_dir = root / "Docs"
    if docs_dir.is_dir():
        for p in sorted(docs_dir.glob("*.md")):
            files.append(f"Docs/{p.name}")

    sm_dir = root / "standalone_mods"
    if sm_dir.is_dir():
        for p in sorted(sm_dir.glob("*/*.md")):
            files.append(p.relative_to(root).as_posix())

    return files


def check_links_and_coverage(
    root: Path, report: Report, overrides: Optional[Dict[str, str]] = None
) -> None:
    docs_index = _read_text(root, "DOCS_INDEX.md", overrides)
    if docs_index is None:
        report.add("ERROR", "MISSING_CORE", "DOCS_INDEX.md", "DOCS_INDEX.md not found")
        return

    # 1. Check Docs/*.md orphans
    docs_dir = root / "Docs"
    if docs_dir.is_dir():
        for p in sorted(docs_dir.glob("*.md")):
            rel = f"Docs/{p.name}"
            if rel not in docs_index and p.name not in docs_index:
                report.add("ERROR", "UNINDEXED_DOC", "DOCS_INDEX.md", f"Active doc '{rel}' is missing from DOCS_INDEX.md")

    # 2. Check standalone_mods/* README coverage
    sm_dir = root / "standalone_mods"
    if sm_dir.is_dir():
        for d in sorted(sm_dir.iterdir()):
            if not d.is_dir():
                continue
            # integrate_foxx_enrichments packs this ignored sound-only staging tree verbatim.
            if d.name == "armored_speech_staging" and {f.name for f in d.iterdir()} == {"sound"}:
                continue
            readmes = [f for f in d.iterdir() if f.is_file() and f.name.lower().startswith("readme") and f.suffix.lower() == ".md"]
            if not readmes:
                report.add("ERROR", "MISSING_MOD_README", f"standalone_mods/{d.name}", f"No README*.md in standalone_mods/{d.name}")

    # 3. Check relative links vs historical absolute URIs (skipping fenced code blocks)
    # Historical/large audit docs that contain code-like markdown syntax or old external file:/// links
    # still get broken relative links checked, while file:/// URIs are reported as WARNING (not ERROR).
    for rel in _iter_active_markdown_files(root):
        text = _read_text(root, rel, overrides)
        if text is None:
            continue
        in_code = False
        file_dir = (root / rel).parent
        abs_uri_count = 0
        for line_no, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("```"):
                in_code = not in_code
                continue
            if in_code:
                continue
            # Ignore inline code spans so code examples like `[x](f)` are not misparsed as links
            line_no_code = re.sub(r"`[^`]*`", "", line)
            for m in LINK_RE.finditer(line_no_code):
                raw_target = m.group(1).strip()
                if not raw_target or raw_target.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                if raw_target.startswith("file:///"):
                    abs_uri_count += 1
                    continue
                # Separate physical path from #anchor
                phys = raw_target.split("#", 1)[0].split()[0]
                phys = phys.replace("%20", " ").replace("%28", "(").replace("%29", ")")
                if not phys:
                    continue
                # Skip obvious template/code fragments without path separators or extensions
                if "/" not in phys and "\\" not in phys and "." not in phys:
                    continue
                resolved = (file_dir / phys).resolve()
                if not _exists(root, resolved, overrides):
                    report.add(
                        "ERROR",
                        "BROKEN_LINK",
                        rel,
                        f"L{line_no}: broken relative link target '{raw_target}'",
                    )
        if abs_uri_count > 0:
            report.add(
                "WARNING",
                "HISTORICAL_ABS_URI",
                rel,
                f"{abs_uri_count} absolute file:/// link(s) (non-portable across PCs)",
            )


def _read_ini_keys(root: Path, rel: str, section: str, overrides: Optional[Dict[str, str]] = None) -> Optional[Dict[str, str]]:
    text = _read_text(root, rel, overrides)
    if text is None:
        return None
    cp = configparser.ConfigParser(interpolation=None, strict=False)
    cp.optionxform = str  # preserve case
    try:
        cp.read_string(text)
    except Exception:
        return {}
    if not cp.has_section(section):
        return {}
    return {k: v.strip() for k, v in cp.items(section)}


def check_aligned_ini_templates(
    root: Path, report: Report, overrides: Optional[Dict[str, str]] = None
) -> None:
    """Compare only agreed keys across matched templates of the same profile/role (WARNING only)."""
    for label, paths, section, keys in ALIGNED_INI_GROUPS:
        snapshots: Dict[str, Dict[str, str]] = {}
        for rel in paths:
            vals = _read_ini_keys(root, rel, section, overrides)
            if vals is not None:
                snapshots[rel] = vals
        if len(snapshots) < 2:
            continue
        for rel, vals in snapshots.items():
            missing = [k for k in keys if k not in vals]
            if missing:
                report.add(
                    "WARNING",
                    "INI_TEMPLATE_DRIFT",
                    rel,
                    f"{label}: missing agreed keys {missing} (tracked separately from org pass; see DEC-022)",
                )


def run_checks(root: Path = ROOT, overrides: Optional[Dict[str, str]] = None) -> Report:
    report = Report()
    check_board_integration(root, report, overrides)
    check_next_patch_locks_and_ids(root, report, overrides)
    check_decisions_and_ideas(root, report, overrides)
    check_fallout_section0_and_handoffs(root, report, overrides)
    check_links_and_coverage(root, report, overrides)
    check_aligned_ini_templates(root, report, overrides)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any ERROR is found")
    parser.add_argument("--root", default=str(ROOT), help="Repository root path")
    args = parser.parse_args()

    rep = run_checks(Path(args.root))
    print(f"UWE Docs Health Report (root={args.root})")
    if rep.board_summary:
        print(f"  check_patch_board: {rep.board_summary}")
    print(f"  Fallout.md §0 UTF-8 bytes: {rep.section0_bytes} / {SECTION0_MAX_BYTES}")
    print(f"  Summary: ERRORS={len(rep.errors)}, WARNINGS={len(rep.warnings)}")

    if rep.errors:
        print("\n=== ERRORS ===")
        for e in rep.errors:
            print(f"  [ERROR] {e.code} | {e.file} | {e.message}")
    if rep.warnings:
        print("\n=== WARNINGS ===")
        for w in rep.warnings:
            print(f"  [WARN ] {w.code} | {w.file} | {w.message}")

    if args.strict and rep.errors:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
