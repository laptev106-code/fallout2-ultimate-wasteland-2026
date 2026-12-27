import argparse
import os
import struct

DEFAULT_PROFILE = r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"
SYSTEM_PREFIXES = ("data/", "proto/", "scripts/")
FULL_PREFIXES = SYSTEM_PREFIXES + ("text/", "art/")


def iter_dat_names(path):
    """Yield normalized file names stored in a DAT2 archive."""
    with open(path, "rb") as df:
        df.seek(-8, os.SEEK_END)
        file_size = df.tell() + 8
        dir_size, _ = struct.unpack('<II', df.read(8))
        df.seek(file_size - dir_size - 8)
        num_files = struct.unpack('<I', df.read(4))[0]
        for _ in range(num_files):
            name_len = struct.unpack('<I', df.read(4))[0]
            fname = df.read(name_len).decode('ascii', errors='ignore').replace('\\', '/').lower()
            df.seek(13, os.SEEK_CUR)
            yield fname


def collect(profile, prefixes):
    base = os.path.join(profile, "mods")
    order_file = os.path.join(base, "mods_order.txt")
    if not os.path.isfile(order_file):
        raise SystemExit(f"mods_order.txt not found: {order_file}")
    with open(order_file, "r", encoding="utf-8", errors="ignore") as f:
        order = [line.strip() for line in f if line.strip() and not line.startswith(";")]

    file_locations = {}
    missing = []
    for dat in order:
        full = os.path.join(base, dat)
        if os.path.isdir(full):
            for root_dir, _, files in os.walk(full):
                for fn in files:
                    rel = os.path.relpath(os.path.join(root_dir, fn), full).replace('\\', '/').lower()
                    if rel.startswith(prefixes):
                        file_locations.setdefault(rel, []).append(dat)
            continue
        if not os.path.isfile(full):
            missing.append(dat)
            continue
        for fname in iter_dat_names(full):
            if fname.startswith(prefixes):
                file_locations.setdefault(fname, []).append(dat)
    return order, file_locations, missing


def main():
    ap = argparse.ArgumentParser(description="VFS collision audit for a Fallout 2 profile (mods_order priority).")
    ap.add_argument("--profile", default=DEFAULT_PROFILE, help="Profile directory containing mods/mods_order.txt")
    ap.add_argument("--all", action="store_true", help="Also scan text/ and art/ layers (verbose)")
    args = ap.parse_args()

    prefixes = FULL_PREFIXES if args.all else SYSTEM_PREFIXES
    order, file_locations, missing = collect(os.path.normpath(args.profile), prefixes)

    scope = "data/, proto/, scripts/, text/, art/" if args.all else "data/, proto/, scripts/"
    print(f"=== VFS COLLISION AUDIT [{os.path.basename(os.path.normpath(args.profile))}] ({scope}) ===")
    print(f"Layers loaded: {len(order)}")
    if missing:
        print(f"WARNING: mods_order entries missing on disk: {missing}")
    collisions = {k: v for k, v in file_locations.items() if len(v) > 1}
    for f, dats in sorted(collisions.items()):
        print(f"File: {f} present in {len(dats)} layers: -> OVERRIDDEN BY: {dats[-1]}")
        for d in dats:
            print(f"    - {d}")
    print(f"RESULT: {len(collisions)} overridden files across {len(file_locations)} tracked paths.")


if __name__ == "__main__":
    main()
