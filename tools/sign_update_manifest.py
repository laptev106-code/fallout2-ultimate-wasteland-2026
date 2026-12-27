"""Offline release signing only. Never bundle this module with the launcher."""
import base64
from datetime import timedelta
import getpass
import json
from pathlib import Path
import sys
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "launcher_nextgen"))
from update_manifest_auth import (
    MAX_MANIFEST, MAX_VALIDITY, SIGNATURE, ManifestAuthError,
    authenticate, canonical, key_id, strict_json, utc,
)
import update_trust


def _check_signer(key, pins):
    if not isinstance(key, Ed25519PrivateKey):
        raise ManifestAuthError("Expected Ed25519 signing key")
    pub = key.public_key().public_bytes_raw()
    if pins.get(key_id(pub)) != pub:
        raise ManifestAuthError("The signing key does not match the launcher's pinned public keys")
    return key_id(pub)


def load_offline_signer(key_file):
    if not key_file:
        raise ManifestAuthError("Provide the encrypted offline Ed25519 PEM with --signing-key")
    if update_trust.TEST_ONLY or not update_trust.PINNED_KEYS:
        raise ManifestAuthError("No production trust anchor is configured")
    path = Path(key_file).resolve(strict=True)
    if path.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ManifestAuthError("Keep the private signing key outside the project")
    pem = path.read_bytes()
    if not pem.startswith(b"-----BEGIN ENCRYPTED PRIVATE KEY-----"):
        raise ManifestAuthError("An encrypted PKCS#8 private key is required")
    if not sys.stdin.isatty():
        raise ManifestAuthError("An interactive console is required for offline signing")
    key = serialization.load_pem_private_key(
        pem, password=getpass.getpass("Offline signing key passphrase: ").encode("utf-8"))
    _check_signer(key, update_trust.PINNED_KEYS)
    return key


def sign_manifest(raw, key, *, pins, now=None, valid_days=90):
    now = utc(now)
    if type(valid_days) is not int or not 1 <= valid_days <= MAX_VALIDITY.days:
        raise ManifestAuthError("Invalid number of days for update signature")
    payload = strict_json(raw)
    if SIGNATURE in payload:
        raise ManifestAuthError("An unsigned original manifest is required")
    expiry = now + timedelta(days=valid_days)
    header = {"version": 1, "key_id": _check_signer(key, pins),
              "expires_utc": expiry.strftime("%Y-%m-%dT%H:%M:%SZ")}
    payload[SIGNATURE] = header
    header["value"] = base64.b64encode(key.sign(canonical(payload))).decode("ascii")
    result = json.dumps(payload, ensure_ascii=True, indent=2, allow_nan=False).encode("ascii") + b"\n"
    if len(result) > MAX_MANIFEST or authenticate(result, pins, now=now) != strict_json(raw):
        raise ManifestAuthError("Signed manifest failed verification")
    return result
