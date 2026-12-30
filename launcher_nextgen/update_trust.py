"""Release public keys only: never load trust from a manifest or a remote URL."""
import hashlib

# A production build needs a reviewed offline key's RAW 32-byte public part here.
# An empty table disables network updates but not local play.
TEST_ONLY = False
PUBLIC_KEYS_HEX = (
    "e85e53e133b46a47cf524407f13728e00a21bccbee709bb17368e9f77d91dbf7",
)
PINNED_KEYS = {
    hashlib.sha256(bytes.fromhex(value)).hexdigest(): bytes.fromhex(value)
    for value in PUBLIC_KEYS_HEX
}
