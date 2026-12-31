#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Comprehensive offline tests for the A+ Gameplay combat balance switcher."""
import hashlib
import json
import msvcrt
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "launcher_nextgen"))
sys.path.insert(0, str(ROOT / "tools"))

import update_scope as scope
import updater
import main as launcher_main
from _uwe_paths import resolve_game_root
from engine_full_audit import build_profile_vfs, extract_dat2_file, read_dat2_directory
from deep_balance_audit import _procedures

CANON_ORDER = ROOT / "installer/release_defaults/Fallout2_Gameplay/mods/mods_order.txt"
CANON_INI = ROOT / "installer/release_defaults/Fallout2_Gameplay/mods/rpg_balance_2026.ini"
CHECKSUMS_PATH = ROOT / "launcher_nextgen/checksums.json"
LIVE_ROOT = resolve_game_root()
LIVE_GP = LIVE_ROOT / "Fallout2_Gameplay"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class TestOrderRendererAndMerge(unittest.TestCase):
    def setUp(self):
        self.canon = CANON_ORDER.read_bytes()
        self.checksums = json.loads(CHECKSUMS_PATH.read_text(encoding="utf-8"))

    def test_gameplay_2x2_roundtrip_and_checksum_variants(self):
        entry = self.checksums["Fallout2_Gameplay/mods/mods_order.txt"]
        variants = {(v["mode"], v["voice"]): v for v in entry["order_variants"]}
        self.assertEqual(
            set(variants),
            {("uwe", "russian"), ("uwe", "english"), ("classic_ecco", "russian"), ("classic_ecco", "english")},
        )
        for balance in ("uwe", "classic_ecco"):
            for voice in ("russian", "english"):
                rendered = scope.render_mods_order(self.canon, voice=voice, balance=balance)
                self.assertNotIn(b"\r\r\n", rendered)
                st = scope.detect_order_state(rendered)
                self.assertTrue(st["valid"], st)
                self.assertEqual(st["balance"], balance)
                self.assertEqual(st["voice"], voice)
                # Idempotent roundtrip
                self.assertEqual(rendered, scope.render_mods_order(rendered, voice=voice, balance=balance))
                # Matches checksums.json order_variants
                digest = _sha(rendered)
                size = len(rendered)
                v = variants[(balance, voice)]
                self.assertEqual(digest, v["sha256"], (balance, voice))
                self.assertEqual(size, v["size"], (balance, voice))
                self.assertTrue(scope.matching_order_variant(entry, digest, size))
                # Back to canonical uwe/russian byte-for-byte
                back = scope.render_mods_order(rendered, voice="russian", balance="uwe")
                self.assertEqual(back, self.canon)

    def test_hd_voice_switch_untouched_and_no_ballistics(self):
        hd_order = (LIVE_ROOT / "Fallout2_HD/mods/mods_order.txt").read_bytes()
        en = scope.render_mods_order(hd_order, voice="english", balance=None)
        ru = scope.render_mods_order(en, voice="russian", balance=None)
        self.assertNotIn(b"combat_ballistics.dat", en.lower())
        self.assertNotIn(b"combat_ballistics.dat", ru.lower())
        self.assertEqual(ru, hd_order)

    def test_bom_lf_no_trailing_nl_and_hash_comment(self):
        raw_bom_lf = b"\xef\xbb\xbfupu_russian_sound.dat\n; en_Voice.dat\n# combat_ballistics.dat"
        st = scope.detect_order_state(raw_bom_lf)
        self.assertEqual(st["balance"], "classic_ecco")
        self.assertEqual(st["voice"], "russian")
        kept_classic = scope.render_mods_order(raw_bom_lf, voice="russian", balance="classic_ecco")
        self.assertTrue(kept_classic.startswith(b"\xef\xbb\xbf"))
        self.assertNotIn(b"\r", kept_classic)
        self.assertFalse(kept_classic.endswith(b"\n"))
        self.assertIn(b"; combat_ballistics.dat", kept_classic)
        self.assertNotIn(b"# combat_ballistics.dat", kept_classic)
        back_uwe = scope.render_mods_order(kept_classic, voice="english", balance="uwe")
        self.assertTrue(back_uwe.endswith(b"\ncombat_ballistics.dat"))

    def test_fail_closed_invalid_orders(self):
        for bad in (
            b"",
            b"a.dat\x00b.dat\n",
            b"a.dat\r\r\nb.dat\n",
            b"; comment only\n",
            b"combat_ballistics.dat\ncombat_ballistics.dat\n",
            b"combat_ballistics.dat\n; combat_ballistics.dat\n",
        ):
            with self.assertRaises(ValueError):
                scope.render_mods_order(bad, balance="classic_ecco")
        with self.assertRaises(ValueError):
            scope.render_mods_order(b"rpu_y_ecco.dat\n", balance="uwe")
        with self.assertRaises(ValueError):
            scope.render_mods_order(self.canon, balance="uwe", available_files={"rpu_y_ecco.dat"})

    def test_three_way_merge_preserves_classic_voice_and_custom(self):
        old_canon = b"a.dat\r\nold_removed.dat\r\nupu_russian_sound.dat\r\n; en_Voice.dat\r\nb.dat\r\ncombat_ballistics.dat\r\n"
        live = b"a.dat\r\nold_removed.dat\r\n; upu_russian_sound.dat\r\nen_Voice.dat\r\nuser_custom.dat\r\nb.dat\r\n; combat_ballistics.dat\r\n"
        new_canon = b"a.dat\r\nupu_russian_sound.dat\r\n; en_Voice.dat\r\nb.dat\r\nnew_layer.dat\r\ncombat_ballistics.dat\r\n"
        merged, info = scope.merge_mods_order(old_canon, live, new_canon)
        self.assertEqual(info["balance"], "classic_ecco")
        self.assertEqual(info["voice"], "english")
        self.assertEqual(info["added"], ["new_layer.dat"])
        self.assertEqual(info["removed"], ["old_removed.dat"])
        text = merged.decode("utf-8")
        self.assertIn("user_custom.dat", text)
        self.assertNotIn("old_removed.dat", text)
        self.assertIn("\r\nnew_layer.dat\r\n; combat_ballistics.dat\r\n", text)
        self.assertIn("\r\nen_Voice.dat\r\n", text)
        self.assertIn("\r\n; upu_russian_sound.dat\r\n", text)

        with self.assertRaises(ValueError):
            scope.merge_mods_order(old_canon, live + b"b.dat\r\n", new_canon)

    def test_ini_key_patch_preserves_formatting(self):
        raw = CANON_INI.read_bytes()
        self.assertEqual(scope.read_ini_key_bytes(raw, "BalanceMode", "ClassicCombat"), "0")
        on = scope.patch_ini_key_bytes(raw, "BalanceMode", "ClassicCombat", "1")
        self.assertEqual(scope.read_ini_key_bytes(on, "BalanceMode", "ClassicCombat"), "1")
        self.assertEqual(scope.read_ini_key_bytes(on, "BooksLimit", "MaxBooksPerSkill"), "5")
        off = scope.patch_ini_key_bytes(on, "BalanceMode", "ClassicCombat", "0")
        self.assertEqual(off, raw)
        # Missing section creation
        minimal = b"[General]\r\nEnabled=1\r\n"
        added = scope.patch_ini_key_bytes(minimal, "BalanceMode", "ClassicCombat", "1")
        self.assertEqual(scope.read_ini_key_bytes(added, "BalanceMode", "ClassicCombat"), "1")
        self.assertEqual(scope.read_ini_key_bytes(added, "General", "Enabled"), "1")


class TestLauncherBalanceBridge(unittest.TestCase):
    def _make_root(self, tmp: Path, include_gp=True):
        if include_gp:
            gp = tmp / "Fallout2_Gameplay"
            mods = gp / "mods"
            mods.mkdir(parents=True)
            (gp / "fallout2.exe").write_bytes(b"MZ")
            (gp / "ddraw.ini").write_text("[Misc]\r\n", encoding="ascii")
            for req in ("rpu.dat", "combat_ballistics.dat", "rpu_y_ecco.dat", "ecco_top_compat.dat",
                        "qa_medicine_nagor_revive.dat",
                        "upu_russian_sound.dat", "cassidy_voice_joey_bracken_hq.dat",
                        "en_Voice.dat", "en_Cassidy_Voice.dat"):
                (mods / req).write_bytes(b"DAT")
            (mods / "mods_order.txt").write_bytes(CANON_ORDER.read_bytes())
            (mods / "rpg_balance_2026.ini").write_bytes(CANON_INI.read_bytes())
        hd = tmp / "Fallout2_HD"
        (hd / "mods").mkdir(parents=True)
        (hd / "fallout2.exe").write_bytes(b"MZ")
        (hd / "mods/mods_order.txt").write_bytes(b"rpu.dat\r\n")
        (tmp / "launcher_config.json").write_text(json.dumps({"voiceLanguage": "russian"}), encoding="utf-8")
        # Minimal checksums for verify_integrity
        cs = json.loads(CHECKSUMS_PATH.read_text(encoding="utf-8"))
        subset = {}
        if include_gp:
            subset["Fallout2_Gameplay/mods/mods_order.txt"] = cs["Fallout2_Gameplay/mods/mods_order.txt"]
        subset["Fallout2_HD/mods/mods_order.txt"] = {"size": len(b"rpu.dat\r\n"), "sha256": _sha(b"rpu.dat\r\n")}
        (tmp / "checksums.json").write_text(json.dumps(subset), encoding="utf-8")

    def _make_bridge(self, tmp: Path):
        with mock.patch.object(updater, "migrate_gameplay", return_value=None), \
             mock.patch.object(updater, "migrate_gameplay_order", return_value={"status": "skipped"}), \
             mock.patch.object(launcher_main.LauncherBridge, "_enforce_canon_isolation", return_value=None):
            return launcher_main.LauncherBridge(root_dir=str(tmp))

    def test_switch_roundtrip_voice_sync_and_save_config_preserve(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            bridge = self._make_bridge(root)

            with mock.patch.object(updater, "is_game_running", return_value=False):
                st0 = bridge.get_gameplay_balance()
                self.assertTrue(st0["available"])
                self.assertEqual(st0["effectiveMode"], "uwe")
                self.assertEqual(st0["mode"], "uwe")

                r1 = bridge.set_gameplay_balance("classic_ecco")
                self.assertEqual(r1["status"], "success", r1)
                self.assertEqual(r1["effectiveMode"], "classic_ecco")
                prefs = json.loads((root / "launcher_config.json").read_text(encoding="utf-8"))
                self.assertEqual(prefs["gameplayBalance"], "classic_ecco")
                self.assertEqual(scope.read_ini_key_bytes((root / "Fallout2_Gameplay/mods/rpg_balance_2026.ini").read_bytes(), "BalanceMode", "ClassicCombat"), "1")
                self.assertTrue((root / "Backups/balance_switch_last/mods_order.txt").is_file())

                # Voice switch preserves classic_ecco
                bridge._sync_language_voice_mods(str(root / "Fallout2_Gameplay"), "english")
                st_en = bridge.get_gameplay_balance()
                self.assertEqual(st_en["effectiveMode"], "classic_ecco")
                self.assertEqual(st_en["voice"], "english")
                # verify_integrity accepts classic_ecco + english variant
                vi = bridge.verify_integrity()
                self.assertEqual(vi["overall"], "ok", vi)

                # _apply_config preserves gameplayBalance without reverting to uwe
                cfg = bridge.read_config()
                self.assertEqual(cfg["gameplayBalance"], "classic_ecco")
                self.assertEqual(cfg["gameplayBalanceState"]["mode"], "classic_ecco")

                # Switch back to uwe
                r2 = bridge.set_gameplay_balance("uwe")
                self.assertEqual(r2["status"], "success", r2)
                self.assertEqual(r2["effectiveMode"], "uwe")
                self.assertEqual(r2["voice"], "english")
                self.assertEqual(scope.read_ini_key_bytes((root / "Fallout2_Gameplay/mods/rpg_balance_2026.ini").read_bytes(), "BalanceMode", "ClassicCombat"), "0")

    def test_verify_integrity_custom_vs_corrupted(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            bridge = self._make_bridge(root)
            order_p = root / "Fallout2_Gameplay/mods/mods_order.txt"
            order_p.write_bytes(CANON_ORDER.read_bytes() + b"user_extra.dat\r\n")
            vi_custom = bridge.verify_integrity()
            self.assertEqual(vi_custom["custom"], 1, vi_custom)
            self.assertEqual(vi_custom["failed"], 0, vi_custom)
            self.assertEqual(vi_custom["overall"], "warning", vi_custom)

            order_p.write_bytes(b"combat_ballistics.dat\r\ncombat_ballistics.dat\r\n")
            vi_bad = bridge.verify_integrity()
            self.assertEqual(vi_bad["failed"], 1, vi_bad)
            self.assertEqual(vi_bad["overall"], "error", vi_bad)

    def test_blocks_running_game_conflicts_and_lock_contention(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            bridge = self._make_bridge(root)

            with mock.patch.object(updater, "is_game_running", return_value=True):
                res = bridge.set_gameplay_balance("classic_ecco")
                self.assertEqual(res["status"], "error")
                self.assertIn("запущена", res["message"].lower())

            # Lock contention via real Windows msvcrt lock
            lock_p = root / ".balance_switch.lock"
            with open(lock_p, "a+b") as lf:
                lf.seek(0)
                msvcrt.locking(lf.fileno(), msvcrt.LK_NBLCK, 1)
                try:
                    with mock.patch.object(updater, "is_game_running", return_value=False):
                        res_lock = bridge.set_gameplay_balance("classic_ecco")
                    self.assertEqual(res_lock["status"], "error")
                    self.assertIn("другом окне", res_lock["message"].lower())
                finally:
                    lf.seek(0)
                    msvcrt.locking(lf.fileno(), msvcrt.LK_UNLCK, 1)

            # Competing mods_order.ini
            ini_comp = root / "Fallout2_Gameplay/mods/mods_order.ini"
            ini_comp.write_text("[Order]\n", encoding="ascii")
            self.assertFalse(bridge.get_gameplay_balance()["available"])
            ini_comp.unlink()

            # PatchFile conflict in ddraw.ini
            ddraw_p = root / "Fallout2_Gameplay/ddraw.ini"
            ddraw_p.write_text("[ExtraPatches]\r\nPatchFile0=mods\\combat_ballistics.dat\r\n", encoding="ascii")
            self.assertFalse(bridge.get_gameplay_balance()["available"])
            ddraw_p.write_text("[Misc]\r\n", encoding="ascii")

            # Mismatch between mods_order.txt and rpg_balance_2026.ini reports custom but allows resync
            ini_p = root / "Fallout2_Gameplay/mods/rpg_balance_2026.ini"
            ini_p.write_bytes(scope.patch_ini_key_bytes(ini_p.read_bytes(), "BalanceMode", "ClassicCombat", "1"))
            st_mis = bridge.get_gameplay_balance()
            self.assertTrue(st_mis["available"])
            self.assertEqual(st_mis["mode"], "custom")

    def test_rollback_on_write_failure(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            bridge = self._make_bridge(root)
            order_p = root / "Fallout2_Gameplay/mods/mods_order.txt"
            ini_p = root / "Fallout2_Gameplay/mods/rpg_balance_2026.ini"
            orig_order = order_p.read_bytes()
            orig_ini = ini_p.read_bytes()

            real_replace = os.replace
            calls = {"n": 0}

            def flaky_replace(src, dst):
                # Allow 3 backups, allow ini commit (4), fail order commit (5)
                calls["n"] += 1
                if str(dst).endswith("mods_order.txt") and "balance_switch_last" not in str(dst):
                    raise OSError("Simulated disk error")
                return real_replace(src, dst)

            with mock.patch.object(updater, "is_game_running", return_value=False), \
                 mock.patch.object(os, "replace", side_effect=flaky_replace):
                res = bridge.set_gameplay_balance("classic_ecco")
            self.assertEqual(res["status"], "error")
            self.assertIn("откат", res["message"].lower())
            self.assertEqual(order_p.read_bytes(), orig_order)
            self.assertEqual(ini_p.read_bytes(), orig_ini)

    def test_hd_only_unavailable(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root, include_gp=False)
            bridge = self._make_bridge(root)
            st = bridge.get_gameplay_balance()
            self.assertFalse(st["available"])
            self.assertEqual(st["reason"], "hd_only")
            self.assertEqual(bridge.set_gameplay_balance("classic_ecco")["status"], "error")

    def test_migrate_gameplay_order_preserves_classic_and_english(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            mods = root / "Fallout2_Gameplay/mods"
            en_classic = scope.render_mods_order(CANON_ORDER.read_bytes(), voice="english", balance="classic_ecco")
            (mods / "mods_order.txt").write_bytes(en_classic)
            # Simulate mismatched ini before migration
            ini_p = mods / "rpg_balance_2026.ini"
            ini_p.write_bytes(scope.patch_ini_key_bytes(ini_p.read_bytes(), "BalanceMode", "ClassicCombat", "0"))
            res = updater.migrate_gameplay_order(root)
            self.assertEqual(res["status"], "ok", res)
            self.assertEqual(res["balance"], "classic_ecco")
            self.assertEqual(res["voice"], "english")
            self.assertEqual(scope.read_ini_key_bytes(ini_p.read_bytes(), "BalanceMode", "ClassicCombat"), "1")

    def test_migrate_gameplay_order_rolls_back_on_second_write_failure(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            mods = root / "Fallout2_Gameplay/mods"
            order_p = mods / "mods_order.txt"
            ini_p = mods / "rpg_balance_2026.ini"
            # Remove one entry so migration rewrites mods_order.txt first, then tries to align INI=0->1
            en_classic = scope.render_mods_order(CANON_ORDER.read_bytes(), voice="english", balance="classic_ecco")
            stale_order = en_classic.replace(b"party_equip.dat\r\n", b"")
            self.assertNotEqual(stale_order, en_classic)
            order_p.write_bytes(stale_order)
            orig_ini = scope.patch_ini_key_bytes(ini_p.read_bytes(), "BalanceMode", "ClassicCombat", "0")
            ini_p.write_bytes(orig_ini)

            real_replace = os.replace

            def fail_ini(src, dst):
                if str(dst).endswith("rpg_balance_2026.ini"):
                    raise OSError("Simulated INI write error")
                return real_replace(src, dst)

            with mock.patch.object(os, "replace", side_effect=fail_ini):
                res = updater.migrate_gameplay_order(root)
            self.assertEqual(res["status"], "blocked", res)
            self.assertTrue(res["rolled_back"], res)
            self.assertEqual(res["rollback_failed"], [])
            self.assertEqual(order_p.read_bytes(), stale_order)
            self.assertEqual(ini_p.read_bytes(), orig_ini)
            self.assertIsNone(updater.read_balance_recovery_marker(root))

    def test_blocked_startup_migration_refuses_ready_and_launch(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            stage = root / "_update_staging"
            stage.mkdir(parents=True)
            (stage / "transaction.json").write_text("{}", encoding="utf-8")
            with mock.patch.object(updater, "is_game_running", return_value=False), \
                 mock.patch.object(updater, "enlist_config", return_value=None), \
                 mock.patch.object(updater, "migrate_gameplay", return_value=None), \
                 mock.patch.object(updater, "migrate_gameplay_order", return_value={"status": "blocked", "reason": "competing_mods_order_ini"}), \
                 mock.patch.object(launcher_main.LauncherBridge, "_enforce_canon_isolation", return_value=None), \
                 mock.patch.object(launcher_main.LauncherBridge, "_sync_saved_drs", return_value=None), \
                 mock.patch.object(sys, "argv", ["launcher", "--updated"]):
                bridge = launcher_main.LauncherBridge(root_dir=str(root))

            self.assertFalse(bridge.confirm_ui_ready())
            self.assertFalse((stage / "ready").exists())
            st = bridge.get_gameplay_balance()
            self.assertFalse(st["available"])
            self.assertEqual(st["mode"], "blocked")
            with mock.patch.object(updater, "is_game_running", return_value=False):
                launch_res = bridge._launch_profile("gameplay")
            self.assertEqual(launch_res["status"], "error")
            self.assertIn("заблокирован", launch_res["message"].lower())

    def test_commented_required_layers_reported_unavailable(self):
        for layer in ("rpu_y_ecco.dat", "qa_medicine_nagor_revive.dat"):
            with self.subTest(layer=layer), tempfile.TemporaryDirectory() as td:
                root = Path(td)
                self._make_root(root)
                mods = root / "Fallout2_Gameplay/mods"
                self.assertTrue((mods / layer).is_file())
                order_p = mods / "mods_order.txt"
                raw = order_p.read_bytes()
                patched = raw.replace(layer.encode("ascii"), f"; {layer}".encode("ascii"), 1)
                self.assertNotEqual(patched, raw)
                order_p.write_bytes(patched)
                bridge = self._make_bridge(root)
                st = bridge.get_gameplay_balance()
                self.assertFalse(st["available"], st)
                self.assertNotEqual(st["mode"], "uwe")
                self.assertIn(layer, st["reason"])
                with mock.patch.object(updater, "is_game_running", return_value=False):
                    launch_res = bridge._launch_profile("gameplay")
                self.assertEqual(launch_res["status"], "error")

    def test_invalid_classic_combat_value_flagged_consistently(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            ini_p = root / "Fallout2_Gameplay/mods/rpg_balance_2026.ini"
            bad_ini = scope.patch_ini_key_bytes(ini_p.read_bytes(), "BalanceMode", "ClassicCombat", "2")
            ini_p.write_bytes(bad_ini)
            bridge = self._make_bridge(root)
            st = bridge.get_gameplay_balance()
            self.assertFalse(st["available"], st)
            self.assertEqual(st["mode"], "blocked")
            self.assertEqual(st["iniMode"], "invalid")
            self.assertIn("ClassicCombat", st["reason"])
            mig = updater.migrate_gameplay_order(root)
            self.assertEqual(mig["status"], "blocked", mig)
            self.assertIn("invalid_classic_combat_value", mig["reason"])
            self.assertEqual(ini_p.read_bytes(), bad_ini)

    def test_final_verification_failure_triggers_full_rollback(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            bridge = self._make_bridge(root)
            order_p = root / "Fallout2_Gameplay/mods/mods_order.txt"
            ini_p = root / "Fallout2_Gameplay/mods/rpg_balance_2026.ini"
            prefs_p = root / "launcher_config.json"
            orig_order = order_p.read_bytes()
            orig_ini = ini_p.read_bytes()
            orig_prefs = prefs_p.read_bytes()

            real_state = bridge._gameplay_balance_state
            calls = {"n": 0}

            def flaky_state():
                calls["n"] += 1
                if calls["n"] == 2:
                    return {"available": False, "mode": "custom", "effectiveMode": "custom", "reason": "Simulated post-check failure"}
                return real_state()

            with mock.patch.object(updater, "is_game_running", return_value=False), \
                 mock.patch.object(bridge, "_gameplay_balance_state", side_effect=flaky_state):
                res = bridge.set_gameplay_balance("classic_ecco")
            self.assertEqual(res["status"], "error", res)
            self.assertTrue(res.get("rolledBack"), res)
            self.assertIn("выполнен откат", res["message"].lower())
            self.assertEqual(order_p.read_bytes(), orig_order)
            self.assertEqual(ini_p.read_bytes(), orig_ini)
            self.assertEqual(prefs_p.read_bytes(), orig_prefs)
            self.assertIsNone(updater.read_balance_recovery_marker(root))

    def test_double_failure_reports_honest_rollback_failure_and_persists_marker(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            self._make_root(root)
            bridge = self._make_bridge(root)
            order_p = root / "Fallout2_Gameplay/mods/mods_order.txt"
            ini_p = root / "Fallout2_Gameplay/mods/rpg_balance_2026.ini"
            real_replace = os.replace
            ini_writes = {"n": 0}

            def fail_order_and_ini_rollback(src, dst):
                dst_s = str(dst)
                if "balance_switch_last" in dst_s or "balance_switch_recovery.json" in dst_s:
                    return real_replace(src, dst)
                if dst_s.endswith("mods_order.txt"):
                    raise OSError("Simulated order write error")
                if dst_s.endswith("rpg_balance_2026.ini"):
                    ini_writes["n"] += 1
                    if ini_writes["n"] >= 2:
                        raise OSError("Simulated INI rollback error")
                return real_replace(src, dst)

            with mock.patch.object(updater, "is_game_running", return_value=False), \
                 mock.patch.object(os, "replace", side_effect=fail_order_and_ini_rollback):
                res = bridge.set_gameplay_balance("classic_ecco")
            self.assertEqual(res["status"], "error", res)
            self.assertFalse(res.get("rolledBack", True), res)
            self.assertNotIn("выполнен откат", res["message"].lower())
            self.assertTrue(any("rpg_balance_2026.ini" in x for x in res.get("rollbackFailed", [])), res)
            # Inconsistent state genuinely persisted on disk + recovery marker written
            self.assertEqual(scope.read_ini_key_bytes(ini_p.read_bytes(), "BalanceMode", "ClassicCombat"), "1")
            self.assertEqual(scope.detect_order_state(order_p.read_bytes())["balance"], "uwe")
            marker = updater.read_balance_recovery_marker(root)
            self.assertIsNotNone(marker)
            self.assertTrue(any("rpg_balance_2026.ini" in x for x in marker["rollback_failed"]))

            # Fresh LauncherBridge notices durable recovery marker and blocks switch/launch/ready
            fresh = self._make_bridge(root)
            st = fresh.get_gameplay_balance()
            self.assertFalse(st["available"], st)
            self.assertEqual(st["mode"], "blocked")
            self.assertTrue(st.get("recoveryRequired"))
            self.assertFalse(fresh.confirm_ui_ready())
            with mock.patch.object(updater, "is_game_running", return_value=False):
                self.assertEqual(fresh.set_gameplay_balance("uwe")["status"], "error")
                self.assertEqual(fresh._launch_profile("gameplay")["status"], "error")
            self.assertEqual(updater.migrate_gameplay_order(root)["reason"], "unresolved_balance_recovery_marker")


class TestLiveArtifactsAndUISanity(unittest.TestCase):
    def test_shared_msg_vfs_parity_uwe_vs_classic(self):
        live_order = (LIVE_GP / "mods/mods_order.txt").read_bytes()
        with tempfile.TemporaryDirectory() as td_uwe, tempfile.TemporaryDirectory() as td_cls:
            ov_uwe = Path(td_uwe) / "mods"
            ov_uwe.mkdir()
            uwe_order = scope.render_mods_order(live_order, balance="uwe")
            (ov_uwe / "mods_order.txt").write_bytes(uwe_order)
            vfs_uwe, _, order_uwe, _ = build_profile_vfs(str(LIVE_GP), overlay=Path(td_uwe))
            self.assertTrue(any(x.lower() == "combat_ballistics.dat" for x in order_uwe))

            ov_cls = Path(td_cls) / "mods"
            ov_cls.mkdir()
            classic_order = scope.render_mods_order(live_order, balance="classic_ecco")
            (ov_cls / "mods_order.txt").write_bytes(classic_order)
            vfs_cls, _, order_cls, _ = build_profile_vfs(str(LIVE_GP), overlay=Path(td_cls))
            self.assertFalse(any(x.lower() == "combat_ballistics.dat" for x in order_cls))

            def _read(vfs, key):
                info = vfs[key]
                return Path(info["disk_path"]).read_bytes() if info.get("is_disk") else extract_dat2_file(info)

            for key in (
                r"text\english\game\pro_item.msg",
                r"text\russian\game\pro_item.msg",
                r"text\russian\game\combat.msg",
            ):
                b_uwe = _read(vfs_uwe, key)
                b_cls = _read(vfs_cls, key)
                self.assertEqual(b_uwe, b_cls, f"VFS parity mismatch for {key}")

            cb_idx = read_dat2_directory(str(LIVE_GP / "mods/combat_ballistics.dat"))
            self.assertEqual(len(cb_idx), 22)
            self.assertIn(r"scripts\gl_uwe_range.int", cb_idx)
            for pro_key in (
                r"proto\items\00000012.pro",
                r"proto\items\00000013.pro",
                r"proto\items\00000236.pro",
                r"proto\items\00000280.pro",
                r"proto\items\00000319.pro",
                r"proto\items\00000320.pro",
                r"proto\items\00000383.pro",
            ):
                self.assertIn(pro_key, cb_idx)
            for removed in (r"text\english\game\pro_item.msg", r"text\russian\game\pro_item.msg", r"text\russian\game\combat.msg"):
                self.assertNotIn(removed, cb_idx)

    def test_gl_rpg26_int_matches_source_and_contains_switch(self):
        compiled = (ROOT / "tools/gl_rpg26.int").read_bytes()
        ecco_idx = read_dat2_directory(str(LIVE_GP / "mods/ecco_top_compat.dat"))
        self.assertEqual(len(ecco_idx), 45)
        self.assertIn(r"scripts\zimtldor.int", ecco_idx)
        self.assertIn(r"scripts\gl_throwing_bonus.int", ecco_idx)
        packed = extract_dat2_file(ecco_idx[r"scripts\gl_rpg26.int"])
        self.assertEqual(packed, compiled)
        procs = _procedures(packed)
        for p in ("start", "load_config", "tohit_handler", "combatdamage_handler", "useobj_handler"):
            self.assertIn(p, procs)
        for token in (b"BalanceMode", b"ClassicCombat", b"RPG_BK_A", b"RPG_BK_B"):
            self.assertIn(token, packed)

    def test_ui_ids_and_no_em_en_dashes_in_balance_copy(self):
        html = (ROOT / "launcher_nextgen/ui/index.html").read_text(encoding="utf-8")
        i18n = (ROOT / "launcher_nextgen/ui/js/i18n.js").read_text(encoding="utf-8")
        app = (ROOT / "launcher_nextgen/ui/js/app.js").read_text(encoding="utf-8")
        for elem_id in (
            "gameplay-balance-box",
            "gameplay-balance-label",
            "gameplay-balance-opt-uwe",
            "gameplay-balance-opt-classic",
            "gameplay-balance-note",
            "gameplay-balance-confirm",
            "gameplay-balance-confirm-text",
            "gameplay-balance-confirm-yes",
            "gameplay-balance-confirm-no",
            "gameplay-balance-status",
        ):
            self.assertIn(f'id="{elem_id}"', html)
            self.assertIn(elem_id, app)
        m = re.search(r"window\.GAMEPLAY_BALANCE_I18N\s*=\s*\{.*?\n  \};", i18n, re.S)
        self.assertIsNotNone(m)
        block = m.group(0)
        self.assertNotIn("—", block)
        self.assertNotIn("–", block)


if __name__ == "__main__":
    unittest.main(verbosity=2)
