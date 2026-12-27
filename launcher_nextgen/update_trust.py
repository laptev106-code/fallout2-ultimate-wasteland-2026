"""Release public keys only: never load trust from a manifest or a remote URL."""
import hashlib

# A production build needs a reviewed offline key's RAW 32-byte public part here.
# An empty table disables network updates but not local play.
TEST_ONLY = False
PUBLIC_KEYS_HEX = (
    "aa048e5c815caf17a14a0a199518ba1752faa1b3c28533fcb1167d9f434411c6",
)
PINNED_KEYS = {
    hashlib.sha256(bytes.fromhex(value)).hexdigest(): bytes.fromhex(value)
    for value in PUBLIC_KEYS_HEX
}
