"""Verify every update manifest against release keys embedded in the launcher."""
import base64
import hashlib
import json
from datetime import datetime, timedelta, timezone

DOMAIN = b"Fallout2 Ultimate Wasteland NextGen update manifest v1\x00"
MAX_MANIFEST = 4 * 1024 * 1024
MAX_VALIDITY = timedelta(days=180)
SIGNATURE = "_update_signature"


class ManifestAuthError(ValueError):
    """The launcher cannot authenticate this update."""


def key_id(raw_public_key):
    return hashlib.sha256(raw_public_key).hexdigest()


def _strict_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ManifestAuthError("Duplicate manifest field")
        result[key] = value
    return result


def _invalid_constant(_):
    raise ManifestAuthError("Invalid manifest number")


def strict_json(raw):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= MAX_MANIFEST:
        raise ManifestAuthError("Manifest size is invalid")
    try:
        obj = json.loads(raw.decode("utf-8"), object_pairs_hook=_strict_object,
                         parse_constant=_invalid_constant)
    except (UnicodeError, RecursionError, ValueError) as err:
        raise ManifestAuthError("Invalid manifest JSON") from err
    if not isinstance(obj, dict):
        raise ManifestAuthError("Expected manifest object")
    return obj


def canonical(obj):
    return DOMAIN + json.dumps(obj, sort_keys=True, separators=(",", ":"),
                               ensure_ascii=True, allow_nan=False).encode("ascii")


def utc(value=None):
    if value is None:
        return datetime.now(timezone.utc)
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("An aware UTC time is required")
    return value.astimezone(timezone.utc)


def authenticate(raw, pins, *, now=None):
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError as err:
        raise ManifestAuthError("Ed25519 verification is unavailable. Play offline.") from err
    obj = strict_json(raw)
    header = obj.get(SIGNATURE)
    if (type(header) is not dict or set(header) != {"version", "key_id", "expires_utc", "value"}
            or type(header["version"]) is not int or header["version"] != 1):
        raise ManifestAuthError("Missing or unsupported manifest signature")
    kid = header["key_id"]
    key = pins.get(kid) if isinstance(kid, str) else None
    if not isinstance(key, bytes) or len(key) != 32 or key_id(key) != kid:
        raise ManifestAuthError("Untrusted update signing key")
    try:
        signature = base64.b64decode(header.pop("value"), validate=True)
        if len(signature) != 64:
            raise ValueError("Invalid signature size")
        expiry = datetime.strptime(header["expires_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        Ed25519PublicKey.from_public_bytes(key).verify(signature, canonical(obj))
    except (InvalidSignature, TypeError, ValueError, RecursionError) as err:
        raise ManifestAuthError("Invalid manifest signature") from err
    now = utc(now)
    if not now < expiry <= now + MAX_VALIDITY:
        raise ManifestAuthError("Manifest expired or expiry is outside the configured range")
    obj.pop(SIGNATURE)
    return obj
