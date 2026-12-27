# Signed launcher updates

The launcher accepts only an Ed25519-signed release manifest matching a built-in trusted public key. An empty public-key list turns off the network updater. It does not prevent launching the installed game. The existing offline launcher/installer workflow remains separate.

This integration deliberately contains no private keys, test fingerprints, credentials or production pin. Test executables from the QA signing folder must not be used for distribution. A release must be bootstrapped by shipping a launcher through a trusted channel, with the reviewed raw Ed25519 public key embedded at build time. Do not fetch a key from the updated GitHub release or add an unsigned fallback.

The owner keeps the encrypted signing key outside the game, repo, release trees and archives. New manifests signed by an already pinned key do not require replacing the launcher. For planned key rotation, distribute a trusted launcher pinning both old and next keys before switching signatures. Bootstrapping and public delivery require a separate release decision; this source change publishes nothing.

The dependency is cryptography (tested locally in Windows with version 50.0.2) alongside the existing launcher dependencies. A local QA build with no pin is valid for local play only. Do not reuse the completed public build numbers to roll out an unsigned manifest. Source-level integration checks are in tools/test_update_signatures.py and tools/test_updater_resume.py.
