"""Offline release/rollback tests. Generated trees are disposable; executables are inert text."""
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "launcher_nextgen"), str(ROOT / "tools")]
import updater as app
import update_scope as scope
import release_staging as release
import publish_update as pub

GP, HD = scope.PROFILES


def put(root, rel, raw=b"fixture"):
    path = root / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    return path


def synthetic_release(qa):
    project, game = qa / "project", qa / "fixture-game"
    pins = {}
    checks = {}
    version = {"game_version": "1.0.2", "launcher_version": "1.0.2", "updated_at": "2026-01-01 10:00:00"}
    for profile in scope.PROFILES:
        for name in ("fallout2.exe", "ddraw.dll", "master.dat", "critter.dat", "mods/demo.dat", "mods/mods_order.txt"):
            rel = profile + "/" + name
            f = put(game, rel, b"demo.dat" if name.endswith(".txt") else b"fixture")
            if name == "mods/mods_order.txt" and profile == GP:
                pins[rel] = release.digest(put(project, "installer/release_defaults/" + rel, b"demo.dat"))
                put(game, rel, b"CUSTOM ORDER LOCAL")
            else:
                pins[rel] = release.digest(f)
            if name == "mods/demo.dat":
                checks[rel] = {"size": f.stat().st_size, "sha256": pins[rel]}
        for name, val in {
            "ddraw.ini": b"LimitFPS=0\nGraphicsWidth=1280\nGraphicsHeight=720\nAutoQuickSave=0",
            "f2_res.ini": b"SCR_WIDTH=1280\nSCR_HEIGHT=720\nREFRESH_RATE=0",
            "fallout2.cfg": b"master_dat=master.dat", "mods/fo2tweaks.ini": b"autodoors=1",
        }.items():
            rel = profile + "/" + name
            pins[rel] = release.digest(put(project, "installer/release_defaults/" + rel, val))
            put(game, rel, b"LOCAL SETTINGS ONLY")
    for rel, val in {
        "checksums.json": release.encode(checks), "version.json": release.encode(version),
        "CHANGELOG_2026.txt": b"QA", release.EXE: b"not an executable",
        "launcher_nextgen/ui/index.html": b"<html>fixture</html>",
        "launcher_nextgen/presets/reshade/d3d9.dll": b"not a library",
    }.items():
        name = rel
        if rel in ("checksums.json", "version.json"):
            name = "launcher_nextgen/" + rel
        if rel == release.EXE:
            name = "dist/" + rel
        pins[rel] = release.digest(put(project, name, val))
        put(game, rel, val)
    # These are inert fixtures below the temporary root, never real saves.
    for name in ("DATA/MAPS/test.sav", "DATA/MAPS/AUTOMAP.DB", "DATA/proto/items/00000455.pro",
                 "mods/unlisted_test.dat", "DATA/SAVEGAME/fixture.txt", "DATA/worldmap.dat"):
        put(game, GP + "/" + name, b"STAY PRIVATE")
    release.atomic(project / release.LOCK, release.encode({"schema": 1, "files": pins}))
    release.prepare(project, game)
    return project, game


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.stage = self.root / "_update_staging"
        self.stage.mkdir()
        self.client = app.GameUpdater(str(self.root))

    def test_strict_filter(self):
        for suffix in ("DATA/SAVEGAME/SLOT01/FALLOUT2.SAV", "DATA/MAPS/Automap.DB",
                       "DATA/MAPS/x.sAv", "DATA/proto/critters/item.sav", "DATA/proto/items/00000455.pro",
                       "DATA/worldmap.dat", "DATA/ПЕЧАТЬ.TXT", "mods/cache/part.dat",
                       "mods/private.key", "mods/test.ini.bak448", "mods/test.tmp", "sfall-log.txt",
                       "debug.log", "res.dmp", "mods/a.dat.old", "launcher_config.json",
                       "mods/NewQuest.pro", "DATA/scripts/test.int", "DATA/text/foo.msg",
                       "ReShadePreset.ini", "d3d9.dll", "d3d9.dll.off", "reshade-shaders/Textures/lut.png"):
            rel = GP + "/" + suffix
            with self.subTest(rel=rel):
                self.assertFalse(release.approved_path(rel))
                self.assertTrue(pub.should_skip(rel))
                self.assertFalse(app.allowed(rel))
        for rel in (GP+"/mods/companion_revive.ini", GP+"/mods/gl_laststand.ini",
                    GP+"/mods/survival_rest.ini", HD+"/ddraw.ini", GP+"/f2_res.ini", HD+"/fallout2.cfg"):
            self.assertTrue(scope.personalized(rel))
            self.assertTrue(pub.should_skip(rel))
            self.assertFalse(app.allowed(rel))
        for profile in (GP, HD):
            for i in range(550, 554):
                self.assertTrue(app.allowed(f"{profile}/mods/rpu_russian_uncensored.dat/proto/critters/{i:08}.pro"))
        self.assertFalse(app.allowed(HD+"/mods/ecco_top_compat.dat"))
        self.assertFalse(app.allowed(HD+"/sfall/drugs.ini"))

    def test_staging_reproducibility_and_publisher(self):
        project, game = synthetic_release(self.root)
        stage = project / release.STAGE
        snapshot = (stage / "files.iss").read_bytes()
        sources, files, ver = release.prepare(project, game, verify=True)
        self.assertEqual(len(files), snapshot.count(b'Hash: "'))
        self.assertNotIn(b"*", snapshot)
        self.assertNotIn(b"recursesubdirs", snapshot)
        self.assertEqual(9, snapshot.count(b"onlyifdoesntexist"))
        self.assertNotIn(GP+"/mods/unlisted_test.dat", files)
        self.assertNotIn(GP+"/DATA/MAPS/AUTOMAP.DB", files)
        self.assertTrue(sources[GP+"/ddraw.ini"].is_relative_to(project))
        self.assertNotIn(b"LOCAL SETTINGS", sources[GP+"/ddraw.ini"].read_bytes())
        self.assertEqual("1.0.2", release.baseline(files, ver)["baseline_version"])
        self.assertEqual(encode_again(project, game), snapshot)
        with patch.object(pub, "PROJECT_ROOT", str(project)):
            _, delta, _, _ = pub.scan_game_tree(game)
            self.assertNotIn(GP+"/ddraw.ini", delta)
            self.assertNotIn(HD+"/mods/fo2tweaks.ini", delta)
            self.assertNotIn(GP+"/mods/unlisted_test.dat", delta)
            self.assertIn(GP+"/mods/demo.dat", delta)
            put(stage, "files.iss", b"stale")
            with self.assertRaises(ValueError):
                pub.scan_game_tree(game)

    def test_hash_changes_require_explicit_review(self):
        project, game = synthetic_release(self.root)
        put(game, GP+"/mods/demo.dat", b"drift")
        with self.assertRaises(ValueError):
            release.prepare(project, game)
        _, _, lock, changes = release.inspect(project, game)
        self.assertEqual({GP+"/mods/demo.dat"}, set(changes))
        # Approval cannot bypass the actual integrity manifest.
        with self.assertRaisesRegex(ValueError, "Integrity mismatch"):
            release.prepare(project, game, hashlib.sha256(lock).hexdigest())
        with self.assertRaises(RuntimeError):
            pub._write_asset(game/GP/"mods/demo.dat", io.BytesIO(), {"size": 1, "sha256": "0"*64})

    def test_profile_detection_and_mixed_legacy_zip(self):
        for n, profiles in enumerate(((GP,), (HD,), (GP, HD), ())):
            root = self.root / str(n)
            stage = root / "_update_staging"
            stage.mkdir(parents=True)
            for name in (GP, HD):
                put(root, name + "/DATA/SAVEGAME/fixture.txt", b"untouched")
                if name in profiles:
                    put(root, name + "/master.dat")
                put(root, name + "/mods/obsolete.dat", b"old")
            self.assertEqual(profiles, app.installed_profiles(root))
            with zipfile.ZipFile(stage/"mixed.zip", "w") as z:
                for name in (GP, HD):
                    z.writestr(name+"/mods/new.dat", b"new")
                    z.writestr(name+"/DATA/MAPS/AUTOMAP.DB", b"ignore")
                    z.writestr(name+"/ddraw.ini", b"ignore")
            manifest = {"game_version":"1.0.2", "files":[{"path":"mixed.zip"}],
                        "deleted":[{"path":name+"/mods/obsolete.dat",
                                    "sha256": hashlib.sha256(b"old").hexdigest()} for name in (GP, HD)]}
            with patch.object(app, "is_game_running", return_value=False):
                app.install(app.GameUpdater(str(root)), root, stage, manifest)
            for name in (GP, HD):
                self.assertEqual((root/name/"mods/new.dat").exists(), name in profiles)
                self.assertEqual((root/name/"mods/obsolete.dat").exists(), name not in profiles)
                self.assertFalse((root/name/"DATA/MAPS/AUTOMAP.DB").exists())
                self.assertFalse((root/name/"ddraw.ini").exists())
                self.assertEqual((root/name/"DATA/SAVEGAME/fixture.txt").read_bytes(), b"untouched")

    def test_large_asset_and_scope(self):
        put(self.root, GP+"/fallout2.exe")
        put(self.stage, "sample.bin", b"target")
        chunks = [{"path":"sample.bin", "target_path":name+"/mods/demo.dat",
                   "target_sha256":hashlib.sha256(b"target").hexdigest()} for name in (GP, HD)]
        with patch.object(app, "is_game_running", return_value=False):
            app.install(self.client, self.root, self.stage, {"game_version":"1.0.2", "files":chunks})
        self.assertEqual((self.root/GP/"mods/demo.dat").read_bytes(), b"target")
        self.assertFalse((self.root/HD).exists())

    def seed_config(self):
        put(self.root, GP+"/fallout2.exe")
        put(self.root, "launcher_nextgen/presets/reshade/reshade-shaders/Shaders/new.fx", b"bundle")
        put(self.root, "launcher_nextgen/presets/reshade/reshade-shaders/Textures/lut.png", b"bundle")
        self.initial = {GP+"/d3d9.dll.off":b"disabled", GP+"/ReShadePreset.ini":b"previous",
                        GP+"/reshade-shaders/Textures/lut.png":b"old LUT", "launcher_config.json":b"{}",
                        GP+"/ddraw.ini":b"AutoQuickSave=3"}
        for name, raw in self.initial.items():
            put(self.root, name, raw)
        mock = patch.object(app, "__file__", str(self.root / "source/updater.py"))
        mock.start()
        self.addCleanup(mock.stop)
        self.targets = app.config_targets(self.root)
        self.assertIn(GP+"/reshade-shaders/Shaders/new.fx", self.targets)
        self.assertIn(GP+"/d3d9.dll", self.targets)
        self.assertIn(GP+"/ReShade.ini", self.targets)
        self.assertFalse(any(name.startswith(HD + "/") for name in self.targets))

    def mutate(self):
        for name in self.targets:
            put(self.root, name, b"changed")
        (self.root/GP/"d3d9.dll.off").unlink()

    def check_restored(self):
        for name in self.targets:
            if name in self.initial:
                self.assertEqual((self.root/name).read_bytes(), self.initial[name])
            else:
                self.assertFalse((self.root/name).exists(), name)
        self.assertFalse((self.stage/"transaction.json").exists())
        self.assertFalse((self.root/HD).exists())

    def test_rollback_all_side_effects(self):
        self.seed_config()
        def fail(*args, **kwargs):
            self.mutate()
            raise RuntimeError("synthetic WebView2 failure")
        fake = put(self.root, "fixture.txt")
        with patch.object(app, "is_game_running", return_value=False), \
             patch.object(app.sys, "executable", str(fake)), \
             patch.object(app.subprocess, "Popen", side_effect=fail):
            with self.assertRaisesRegex(RuntimeError, "synthetic WebView2"):
                app.install(self.client, self.root, self.stage,
                            {"game_version":"1.0.2", "files":[], "launcher_exe":{"size":1}})
        self.check_restored()

    def legacy_zip(self):
        backup = self.root / "Backups/pre_update_v1.0.0_to_v1.0.2.zip"
        backup.parent.mkdir()
        tx = {"backup":backup.relative_to(self.root).as_posix(), "old":{}, "added":[]}
        with zipfile.ZipFile(backup, "w") as z:
            app._snapshot(self.root, tx, {GP+"/ddraw.ini"}, z)
        app.write_json(self.stage/"transaction.json", tx)
        return backup

    def test_merge_rc_ini(self):
        old = b"\xef\xbb\xbf[general]\r\n; \xff\r\nenabled = 0\r\n[Other]\r\nEnabled=9"
        merged = app.merge_ini(old, b"[General]\nEnabled=1\nHotkey=18\n[Extra]\nEnabled=1\n")
        self.assertIn(b"; \xff\r\nenabled = 0", merged)
        self.assertIn(b"[Other]\r\nEnabled=9", merged)
        self.assertIn(b"[Extra]\r\nEnabled=1", merged)
        self.assertEqual(merged.count(b"Hotkey=18"), 1)
        self.assertEqual(app.merge_ini(merged, merged), merged)
        with self.assertRaises(ValueError):
            app.merge_ini(b"X\x00", b"[General]\nA=1")

    def test_migrate_rc_and_rollback(self):
        put(self.root, HD+"/fallout2.exe")
        app.migrate_gameplay(self.root)
        self.assertFalse((self.root/GP).exists())
        put(self.root, GP+"/fallout2.exe")
        for pack in set(app.GAMEPLAY_DEFAULTS.values()):
            put(self.root, GP+"/mods/"+pack)
        old = b"[General]\nEnabled=0\n[BleedoutV3]\nCombatWindowPct=125"
        patient = put(self.root, GP+"/mods/companion_revive.ini", old)
        self.legacy_zip()
        app.enlist_config(self.root)
        app.migrate_gameplay(self.root)
        self.assertIn(b"CombatWindowPct=125", patient.read_bytes())
        self.assertNotIn(b"CombatWindowPct=150", patient.read_bytes())
        self.assertIn(b"FollowupApply=1", patient.read_bytes())
        folder = patient.parent
        self.assertIn(b"HoursPerTick=6", (folder/"survival_rest.ini").read_bytes())
        self.assertIn(b"UseTileLight=1", (folder/"dynamic_theft.ini").read_bytes())
        self.assertIn(b"HeadPct=30", (folder/"combat_ballistics.ini").read_bytes())
        self.assertFalse((self.root/HD/"mods").exists())
        with patch.object(app.os, "replace", side_effect=AssertionError("not idempotent")):
            app.migrate_gameplay(self.root)
        app.rollback(self.root)
        self.assertEqual(patient.read_bytes(), old)
        self.assertEqual(list(folder.glob("*.ini")), [patient])

    def test_rc_atomic_failure(self):
        put(self.root, GP+"/fallout2.exe")
        for pack in set(app.GAMEPLAY_DEFAULTS.values()):
            put(self.root, GP+"/mods/"+pack)
        folder = self.root/GP/"mods"
        original = app.os.replace

        def fail_second(src, dest):
            if Path(dest).name == "party_equip.ini":
                raise OSError("no space")
            original(src, dest)

        with patch.object(app.os, "replace", fail_second), self.assertRaises(OSError):
            app.migrate_gameplay(self.root)
        self.assertFalse(list(folder.glob("*.ini")))
        self.assertFalse(list(folder.glob("*.tmp")))

    def test_legacy_enlist_and_rollback(self):
        self.seed_config()
        self.legacy_zip()
        put(self.root, GP+"/ddraw.ini", b"intermediate")
        app.enlist_config(self.root)
        app.enlist_config(self.root)
        self.mutate()
        app.rollback(self.root)
        self.check_restored()

    def test_enlist_abort_keeps_original_transaction(self):
        self.seed_config()
        old_zip = self.legacy_zip()
        old_tx = (self.stage/"transaction.json").read_bytes()
        with patch.object(app, "write_json", side_effect=OSError("fixture disk full")):
            with self.assertRaises(OSError):
                app.enlist_config(self.root)
        self.assertEqual(old_tx, (self.stage/"transaction.json").read_bytes())
        self.assertEqual([old_zip], list(old_zip.parent.glob("*.zip")))
        app.rollback(self.root)
        self.check_restored()


def encode_again(project, game):
    release.prepare(project, game)
    return (project / release.STAGE / "files.iss").read_bytes()


if __name__ == "__main__":
    unittest.main(verbosity=2)
