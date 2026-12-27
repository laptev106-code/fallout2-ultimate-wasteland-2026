"""Offline acceptance checks. No process, production profile or remote service is touched."""
import base64
import hashlib
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "launcher_nextgen"), str(ROOT / "tools")]
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import update_manifest_auth as auth
import update_trust as trust
import updater as app
import sign_update_manifest as signing
import publish_update as publisher
from test_release_stage import synthetic_release, put


class Response(io.BytesIO):
    status = 200
    headers = {}


class SignedUpdateQA(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.client = app.GameUpdater(str(self.root))
        self.private = Ed25519PrivateKey.generate()
        pub = self.private.public_key().public_bytes_raw()
        self.pins = {auth.key_id(pub): pub}
        pinmock = patch.object(trust, "PINNED_KEYS", self.pins)
        pinmock.start()
        self.addCleanup(pinmock.stop)
        self.payload = {
            "game_version": "1.0.2", "launcher_version": "1.0.2",
            "changelog": "Обновление \u2603",
            "files": [{"path": "fixture.zip", "url": "https://example.invalid/fixture.zip",
                       "size": 8, "sha256": hashlib.sha256(b"abcdefgh").hexdigest()}],
        }
        self.raw = self.sign()
        self.network = patch.object(app.urllib.request, "urlopen", side_effect=AssertionError("network not allowed"))
        self.network.start()
        self.addCleanup(self.network.stop)

    def sign(self, **kw):
        return signing.sign_manifest(json.dumps(self.payload).encode("utf-8"), self.private, pins=self.pins, **kw)

    def check(self, *raw):
        with patch.object(app.urllib.request, "urlopen", side_effect=[Response(b) for b in raw]):
            return self.client.check_for_updates()

    def test_empty_trust_stops_before_network_without_changing_client(self):
        with patch.object(trust, "PINNED_KEYS", {}), patch.object(app.urllib.request, "urlopen") as net:
            status = self.client.check_for_updates()
            self.assertEqual(status["phase"], "error")
            self.assertIn("Ключ обновлений не настроен", status["error"])
            self.assertFalse(status["offline"])
            self.assertEqual(self.client.get_local_version(), "1.0.0")
            self.assertFalse(self.client.busy())
            self.assertFalse(any(self.root.iterdir()))
            net.assert_not_called()

    def test_key_rotation_and_signer_separation(self):
        other = Ed25519PrivateKey.generate()
        raw_public = other.public_key().public_bytes_raw()
        next_kid = auth.key_id(raw_public)
        multiple = {**self.pins, next_kid: raw_public}
        rotated = signing.sign_manifest(json.dumps(self.payload).encode(), other, pins=multiple)
        self.assertEqual(auth.authenticate(rotated, multiple), self.payload)
        self.assertEqual(auth.authenticate(self.raw, multiple), self.payload)
        with self.assertRaises(auth.ManifestAuthError):
            auth.authenticate(rotated, self.pins)
        for suffix in ("pem","pfx","p12","key","pkcs8","priv"):
            self.assertTrue(publisher.should_skip("Fallout2_Gameplay/mods/cert."+suffix))
        with patch.object(publisher, "GAME_ROOT", str(self.root)), \
             patch.object(publisher, "preflight") as preflight:
            with self.assertRaises(auth.ManifestAuthError):
                publisher.build_and_publish("1.0.2", "QA", signing_key=self.root/"private.pem")
            preflight.assert_not_called()

    def test_signed_accepted_and_unsigned_rejected(self):
        self.assertEqual(self.check(self.raw)["phase"], "available")
        self.assertEqual(self.client._manifest, self.payload)
        self.assertEqual(self.check(json.dumps(self.payload).encode())["phase"], "error")
        self.assertIsNone(self.client._manifest)
        self.assertIsNone(self.client._signed_raw)
        self.assertEqual(self.client.start_update()["phase"], "error")

    def test_signature_is_independent_of_json_whitespace(self):
        raw = json.dumps(json.loads(self.raw), ensure_ascii=False, sort_keys=True).encode("utf-8")
        self.assertEqual(auth.authenticate(raw, self.pins), self.payload)

    def test_signed_header_is_bound(self):
        obj = json.loads(self.raw)
        obj[auth.SIGNATURE]["expires_utc"] = (auth.utc()+timedelta(days=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.assertEqual(self.check(json.dumps(obj).encode())["phase"], "error")

    def test_signing_requires_matching_key(self):
        with self.assertRaises(auth.ManifestAuthError):
            signing.sign_manifest(b"{}", Ed25519PrivateKey.generate(), pins=self.pins)
        with self.assertRaises(auth.ManifestAuthError):
            signing.sign_manifest(self.raw, self.private, pins=self.pins)

    def test_requires_matching_pinned_key(self):
        with patch.object(trust, "PINNED_KEYS", {}):
            status = self.check(self.raw)
            self.assertEqual(status["phase"], "error")
            self.assertFalse(status["offline"])

    def test_mirror_fallback_still_requires_signature(self):
        with patch.object(app, "MANIFEST_URLS", ["https://example.invalid/1", "https://example.invalid/2"]):
            self.assertEqual(self.check(b"{}", self.raw)["phase"], "available")
            self.assertEqual(self.check(b"{}", b"{}")["phase"], "error")

    def test_expired_on_arrival_and_at_resume(self):
        raw = self.sign(now=auth.utc()-timedelta(days=2), valid_days=1)
        self.assertEqual(self.check(raw)["phase"], "error")
        self.assertEqual(self.check(self.raw)["phase"], "available")
        with patch.object(auth, "utc", return_value=auth.utc()+timedelta(days=100)):
            self.assertEqual(self.client.start_update()["phase"], "error")
            self.assertIsNone(self.client._worker)

    def test_lifetime_boundaries(self):
        now = datetime(2026, 12, 14, tzinfo=timezone.utc)
        signed = self.sign(now=now, valid_days=180)
        self.assertEqual(auth.authenticate(signed, self.pins, now=now), self.payload)
        for t in (now-timedelta(seconds=1), now+timedelta(days=180)):
            with self.assertRaises(auth.ManifestAuthError):
                auth.authenticate(signed, self.pins, now=t)
        for days in (0, 181, True):
            with self.assertRaises(auth.ManifestAuthError):
                self.sign(now=now, valid_days=days)

    def test_strict_json_and_size_bound(self):
        for raw in [b"", b"[]", b'{"a":1,"a":2}', b'{"a":NaN}', b" "*(auth.MAX_MANIFEST+1)]:
            with self.subTest(length=len(raw)):
                self.assertEqual(self.check(raw)["phase"], "error")

    def test_signed_content_mismatch_rejected(self):
        obj = json.loads(self.raw)
        obj["files"][0]["size"] += 1
        self.assertEqual(self.check(json.dumps(obj).encode())["phase"], "error")

    def test_signed_schema_still_checked(self):
        self.payload["game_version"] = "invalid"
        self.assertNotEqual(self.check(self.sign())["phase"], "available")
        self.assertIsNone(self.client._manifest)

    def test_signed_older_release_is_not_an_update(self):
        self.payload["game_version"] = "0.9.9"
        self.assertEqual(self.check(self.sign())["phase"], "up_to_date")
        self.assertIsNone(self.client._manifest)

    def test_signed_dedup_plan_revalidated(self):
        put(self.root, "Fallout2_Gameplay/fallout2.exe")
        rel = "Fallout2_Gameplay/mods/demo.dat"
        dest = self.root / rel
        dest.parent.mkdir(parents=True)
        dest.write_bytes(b"abcdefgh")
        self.payload["files"][0].update(target_path=rel, target_sha256=self.payload["files"][0]["sha256"])
        self.assertEqual(self.check(self.sign())["phase"], "available")
        self.assertEqual(self.client._manifest["files"], [])
        self.client._recheck()
        dest.write_bytes(b"new test fixture")
        self.assertEqual(self.client.start_update()["phase"], "error")

    def test_worker_rechecks_before_install(self):
        self.assertEqual(self.check(self.raw)["phase"], "available")
        def fake_download(*a):
            p = self.root / "_update_staging" / "fixture.zip"
            p.write_bytes(b"abcdefgh")
            return str(p)
        with patch.object(app, "is_game_running", return_value=False), \
             patch.object(app, "install") as installer, \
             patch.object(self.client, "_download_with_resume", side_effect=fake_download), \
             patch.object(auth, "utc", return_value=auth.utc()+timedelta(days=100)):
            self.client._run_update_worker()
            installer.assert_not_called()
            self.assertEqual(self.client.state["phase"], "error")

    def test_synthetic_zip_end_to_end(self):
        put(self.root, "Fallout2_Gameplay/fallout2.exe")
        archive = io.BytesIO()
        rel = "Fallout2_Gameplay/mods/test-only.msg"
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr(rel, b"{1}{}{Fixture}")
        body = archive.getvalue()
        self.payload["files"][0].update(size=len(body), sha256=hashlib.sha256(body).hexdigest())
        self.assertEqual(self.check(self.sign())["phase"], "available")
        with patch.object(app, "is_game_running", return_value=False), \
             patch.object(self.client, "_head_probe", return_value=("",len(body),False)), \
             patch.object(app.urllib.request,"urlopen",return_value=Response(body)):
            self.client._run_update_worker()
        self.assertEqual(self.client.state["phase"], "done")
        self.assertEqual((self.root/rel).read_bytes(), b"{1}{}{Fixture}")
        self.assertEqual(self.client.get_local_version(), "1.0.2")

    def test_bad_base64_and_unknown_header_version(self):
        for field, value in [("value", "not-base64"), ("version", 2), ("version", True)]:
            obj = json.loads(self.raw)
            obj[auth.SIGNATURE][field] = value
            self.assertEqual(self.check(json.dumps(obj).encode())["phase"], "error")

    def test_release_tool_signs_synthetic_delta_for_legacy_schema(self):
        from contextlib import redirect_stdout
        from cryptography.hazmat.primitives import serialization
        qa = self.root
        project, client = synthetic_release(qa)
        for name in app.scope.PROFILES:
            put(self.root, name + "/fallout2.exe")
        baseline = qa/"synthetic-baseline.json"
        baseline.write_text(json.dumps({"baseline_version":"1.0.0", "files":{}}),encoding="utf-8")
        out = qa/"output"
        # Test-only encrypted bytes exist only for this temporary synthetic project.
        secret = "synthetic-test-" + hashlib.sha256(self.private.public_key().public_bytes_raw()).hexdigest()
        pem = self.private.private_bytes(
            serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
            serialization.BestAvailableEncryption(secret.encode()))
        keyfile = qa/"testonly.pem"
        keyfile.write_bytes(pem)
        try:
            # A personalized INI must be verified against its stock template,
            # even though its bytes are not sent in the update ZIP.
            rel_ini = "Fallout2_Gameplay/mods/fo2tweaks.ini"
            stock = project / "installer/release_defaults" / rel_ini
            checked = {rel_ini: {"sha256": publisher.sha256_file(stock)}}
            with patch.object(publisher, "preflight", return_value=checked), \
                 patch.object(publisher, "BASELINE_FILE", str(baseline)), \
                 patch.object(publisher, "GAME_ROOT", str(client)), \
                 patch.object(publisher, "PROJECT_ROOT", str(project)), \
                 patch.object(publisher, "UPDATES_OUT_ROOT", str(out)), \
                 patch.object(trust, "TEST_ONLY", False), \
                 patch.object(signing.sys.stdin, "isatty", return_value=True), \
                 patch.object(signing.getpass, "getpass", return_value=secret), \
                 patch.object(publisher.subprocess, "run", side_effect=AssertionError("no publish")), \
                 patch.object(publisher.webbrowser, "open", side_effect=AssertionError("no browser")), \
                 redirect_stdout(io.StringIO()):
                publisher.build_and_publish("1.0.2", "Synthetic QA", signing_key=keyfile)
        finally:
            keyfile.unlink(missing_ok=True)
        raw = (out/"v1.0.2"/"manifest.json").read_bytes()
        manifest = auth.authenticate(raw, self.pins)
        self.assertIn(auth.SIGNATURE, json.loads(raw))
        app.validate(json.loads(raw))
        self.assertEqual(self.check(raw)["phase"], "available")
        self.assertEqual(self.client._manifest, manifest)
        self.assertEqual(len(manifest["files"]),3)
        self.assertEqual({"gameplay", "hd", "launcher"}, {f["component"] for f in manifest["files"]})
        for item in manifest["files"]:
            with zipfile.ZipFile(out/"v1.0.2"/item["path"]) as z:
                self.assertTrue(z.namelist())
                for rel in z.namelist():
                    self.assertEqual(app.scope.lane(rel), item["component"])
                    self.assertTrue(app.allowed(rel))
                    self.assertNotIn(b"STAY PRIVATE", z.read(rel))
                    self.assertNotIn(b"LOCAL SETTINGS ONLY", z.read(rel))
        self.assertEqual(
            manifest["launcher_exe"]["sha256"], hashlib.sha256((client/publisher.EXE).read_bytes()).hexdigest())
        self.assertFalse(any(f.suffix.lower() == ".pem" for f in out.rglob("*")))

    def test_signed_component_selection_and_recheck(self):
        put(self.root, "Fallout2_Gameplay/master.dat")
        original = self.payload["files"][0]
        self.payload["files"] = [dict(original, component=lane, path=lane+".zip")
                                 for lane in ("launcher", "gameplay", "hd")]
        absent = "Fallout2_HD/mods/uninstalled.dat"
        self.payload["files"].append(dict(original, path="asset.zip", target_path=absent,
                                           target_sha256=original["sha256"]))
        self.payload["deleted"] = [{"path":absent, "sha256":original["sha256"]}]
        raw = self.sign()
        self.assertEqual(self.check(raw)["phase"], "available")
        self.assertEqual([x["component"] for x in self.client._manifest["files"]], ["launcher", "gameplay"])
        self.assertEqual(self.client._manifest["deleted"], [])
        self.client._recheck()
        put(self.root, "Fallout2_HD/CRITTER.DAT")
        with self.assertRaises(auth.ManifestAuthError):
            self.client._recheck()
        modified = json.loads(raw)
        modified["files"][2]["component"] = "gameplay"
        self.assertEqual(self.check(json.dumps(modified).encode())["phase"], "error")

    def test_release_cli_refuses_qa_trust(self):
        with patch.object(trust, "TEST_ONLY", True):
            with self.assertRaises(auth.ManifestAuthError):
                signing.load_offline_signer("not-used-for-QA")
        with patch.object(publisher, "preflight", return_value={}), \
             patch.object(trust, "TEST_ONLY", True), \
             patch.object(publisher, "scan_game_tree") as scan:
            with self.assertRaises(auth.ManifestAuthError):
                publisher.build_and_publish("1.0.2", "QA", publish=False)
            scan.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)
