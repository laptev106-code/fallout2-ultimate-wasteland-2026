#!/usr/bin/env python3
"""Unit tests for tools/check_docs_health.py including in-memory conflict injection."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_docs_health as cdh

ROOT = Path(__file__).resolve().parents[1]


class TestCheckDocsHealth(unittest.TestCase):
    def test_live_repo_has_zero_errors(self):
        rep = cdh.run_checks(ROOT)
        self.assertEqual(
            rep.errors,
            [],
            "Expected 0 errors in live repo, got:\n"
            + "\n".join(f"{e.code}: {e.file}: {e.message}" for e in rep.errors),
        )
        self.assertLessEqual(rep.section0_bytes, cdh.SECTION0_MAX_BYTES)

    def test_detects_in_memory_shared_path_lock_conflict(self):
        np_text = (ROOT / "NEXT_PATCH.md").read_text(encoding="utf-8")
        injected = (
            np_text
            + "\n| TEST-A | IMPLEMENTING | Antigravity | lock[PC=Work, base=3f6eae8, paths=mods/qa_phase4_input.dat;gl_quick_pickup.ssl, utc=2026-12-31 12:00] |\n"
            + "| TEST-B | IMPLEMENTING | Codex | lock[PC=Home, base=3f6eae8, paths=mods/qa_phase4_input.dat;gl_highlighting.ssl, utc=2026-12-31 12:05] |\n"
        )
        rep = cdh.run_checks(ROOT, overrides={"NEXT_PATCH.md": injected})
        codes = {e.code for e in rep.errors}
        self.assertIn("SHARED_PATH_CONFLICT", codes)

    def test_detects_in_memory_equivalent_normalized_paths_conflict(self):
        np_text = (ROOT / "NEXT_PATCH.md").read_text(encoding="utf-8")
        injected = (
            np_text
            + "\n| TEST-N1 | IMPLEMENTING | Antigravity | lock[PC=Work, base=3f6eae8, paths=./mods/test.dat, utc=2026-12-31 12:00] |\n"
            + "| TEST-N2 | IMPLEMENTING | Codex | lock[PC=Home, base=3f6eae8, paths=mods\\sub\\..\\TEST.DAT, utc=2026-12-31 12:05] |\n"
        )
        rep = cdh.run_checks(ROOT, overrides={"NEXT_PATCH.md": injected})
        codes = {e.code for e in rep.errors}
        self.assertIn("SHARED_PATH_CONFLICT", codes)
        self.assertNotIn("IMPLEMENTING_MISSING_LOCK", codes)
        self.assertNotIn("IMPLEMENTING_INCOMPLETE_LOCK", codes)

    def test_detects_in_memory_implementing_without_lock(self):
        np_text = (ROOT / "NEXT_PATCH.md").read_text(encoding="utf-8")
        injected = (
            np_text
            + "\n| TEST-NOLOCK | IMPLEMENTING | Antigravity | Plain note without lock tag |\n"
            + "| TEST-LOCKED | IMPLEMENTING | Codex | lock[PC=Work, base=3f6eae8, paths=mods/test.dat, utc=2026-12-31 12:05] |\n"
        )
        rep = cdh.run_checks(ROOT, overrides={"NEXT_PATCH.md": injected})
        codes = {e.code for e in rep.errors}
        self.assertIn("IMPLEMENTING_MISSING_LOCK", codes)
        self.assertNotIn("SHARED_PATH_CONFLICT", codes)

    def test_detects_in_memory_implementing_empty_paths_and_incomplete_lock(self):
        np_text = (ROOT / "NEXT_PATCH.md").read_text(encoding="utf-8")
        injected = (
            np_text
            + "\n| TEST-EMPTY | IMPLEMENTING | Antigravity | lock[PC=Work, base=3f6eae8, paths=, utc=2026-12-31 12:00] |\n"
            + "| TEST-DOT | IMPLEMENTING | Codex | lock[PC=Home, base=3f6eae8, paths=., utc=2026-12-31 12:01] |\n"
            + "| TEST-NOUTC | IMPLEMENTING | Dot | lock[PC=Work, base=3f6eae8, paths=mods/a.dat] |\n"
        )
        rep = cdh.run_checks(ROOT, overrides={"NEXT_PATCH.md": injected})
        incomplete = [e for e in rep.errors if e.code == "IMPLEMENTING_INCOMPLETE_LOCK"]
        self.assertEqual(len(incomplete), 3, incomplete)

    def test_passive_testing_without_lock_is_allowed(self):
        np_text = (ROOT / "NEXT_PATCH.md").read_text(encoding="utf-8")
        injected = np_text + "\n| TEST-PASSIVE | TESTING | Codex | Passive testing note without write lock |\n"
        rep = cdh.run_checks(ROOT, overrides={"NEXT_PATCH.md": injected})
        self.assertEqual(rep.errors, [], rep.errors)

    def test_detects_in_memory_duplicate_decision_and_broken_superseded(self):
        dec_text = (ROOT / "Docs/DECISIONS_AND_QUESTIONS.md").read_text(encoding="utf-8")
        injected = (
            dec_text
            + "\n| `DEC-001` | Dup test | `ACCEPTED` | test | scope | ref |\n"
            + "| `DEC-900` | Old rule | `SUPERSEDED` | test | scope | `-> DEC-999` |\n"
            + "| `DEC-901` | Deferred without condition | `DEFERRED` | test | scope | later |\n"
        )
        rep = cdh.run_checks(ROOT, overrides={"Docs/DECISIONS_AND_QUESTIONS.md": injected})
        codes = {e.code for e in rep.errors}
        self.assertIn("DUP_DEC_ID", codes)
        self.assertIn("DEC_BROKEN_REPLACEMENT", codes)
        self.assertIn("DEC_NO_RETURN_COND", codes)

    def test_detects_in_memory_broken_active_link(self):
        idx_text = (ROOT / "DOCS_INDEX.md").read_text(encoding="utf-8")
        injected = idx_text + "\n- [Missing](Docs/DOES_NOT_EXIST_TEST.md)\n"
        rep = cdh.run_checks(ROOT, overrides={"DOCS_INDEX.md": injected})
        codes = {e.code for e in rep.errors}
        self.assertIn("BROKEN_LINK", codes)

    def test_detects_in_memory_section0_overflow(self):
        f_text = (ROOT / "Fallout.md").read_text(encoding="utf-8")
        marker = "### Журнал обмена статусами (Live Sync Log):\n"
        injected = f_text.replace(marker, marker + ("- " + ("X" * 105_000) + "\n"), 1)
        rep = cdh.run_checks(ROOT, overrides={"Fallout.md": injected})
        codes = {e.code for e in rep.errors}
        self.assertIn("SECTION0_TOO_LARGE", codes)

    def test_detects_in_memory_missing_testing_task_in_section0(self):
        f_text = (ROOT / "Fallout.md").read_text(encoding="utf-8")
        s0_end = f_text.index("## 1.")
        stripped_s0 = f_text[:s0_end].replace("FIX-219b", "FIX-OLD") + f_text[s0_end:]
        rep = cdh.run_checks(ROOT, overrides={"Fallout.md": stripped_s0})
        codes = {e.code for e in rep.errors}
        self.assertIn("TESTING_NOT_IN_S0", codes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
