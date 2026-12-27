#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[ТЕСТИРУЕТСЯ] NPC Crowd Variety (gl_npc_variety)
Автономный скрипт компиляции и упаковки мода в mods/npc_variety.dat (только Fallout2_Gameplay).
"""

import argparse
import os
import sys
import struct
import zlib
import shutil
import subprocess

MOD_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(os.path.dirname(MOD_DIR))
TOOLS_DIR = os.path.join(PROJECT_ROOT, "tools")
SCRIPTS_DIR = os.path.join(MOD_DIR, "scripts")
DIST_DIR = os.path.join(MOD_DIR, "dist")
OUTPUT_DAT = os.path.join(DIST_DIR, "npc_variety.dat")
CONFIG_INI = os.path.join(MOD_DIR, "npc_variety.ini")

GAME_PROFILES = [
    r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay",
]

def get_short_path(path):
    import ctypes
    buf = ctypes.create_unicode_buffer(500)
    ctypes.windll.kernel32.GetShortPathNameW(path, buf, 500)
    return buf.value if buf.value else path

def compile_scripts():
    short_tools = get_short_path(TOOLS_DIR)
    compiler = os.path.join(short_tools, "compile.exe")
    if not os.path.exists(compiler):
        print(f"[ERROR] compile.exe not found: {compiler}")
        return False

    ssl_files = [f for f in os.listdir(SCRIPTS_DIR) if f.endswith(".ssl")]
    for ssl_name in ssl_files:
        base_name = os.path.splitext(ssl_name)[0]
        int_name = f"{base_name}.int"
        cmd = [compiler, "-p", "-q", "-s", f"-I{short_tools}", "-O2", ssl_name, "-o", int_name]
        print(f"[*] Compiling {ssl_name} -> {int_name}...")
        res = subprocess.run(cmd, cwd=SCRIPTS_DIR, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"[FAIL] {ssl_name} rc={res.returncode}\n{res.stdout}\n{res.stderr}")
            return False
        int_path = os.path.join(SCRIPTS_DIR, int_name)
        print(f"[OK] {int_name} ({os.path.getsize(int_path)} bytes)")
    return True

def pack_to_dat2(files_list, output_dat_path):
    os.makedirs(os.path.dirname(output_dat_path), exist_ok=True)
    # Fallout 2 dfile.cc uses bsearch() on DAT2 directory -> MUST be sorted case-insensitively!
    files_list = sorted(files_list, key=lambda x: x[0].lower())
    file_records = []
    with open(output_dat_path, 'wb') as out_f:
        for rel_path, full_path in files_list:
            with open(full_path, 'rb') as src_f:
                raw_data = src_f.read()
            uncomp_size = len(raw_data)
            comp_data = zlib.compress(raw_data)
            comp_size = len(comp_data)
            offset = out_f.tell()
            out_f.write(comp_data)
            file_records.append((rel_path, uncomp_size, comp_size, offset))

        dir_start_offset = out_f.tell()
        out_f.write(struct.pack('<I', len(file_records)))
        for rel_path, uncomp_size, comp_size, offset in file_records:
            name_bytes = rel_path.encode('ascii')
            out_f.write(struct.pack('<I', len(name_bytes)))
            out_f.write(name_bytes)
            out_f.write(struct.pack('<BIII', 1, uncomp_size, comp_size, offset))
        dir_end_offset = out_f.tell()
        dir_size = dir_end_offset - dir_start_offset
        total_size = dir_end_offset + 8
        out_f.write(struct.pack('<II', dir_size, total_size))
    print(f"[OK] Packed {output_dat_path} ({os.path.getsize(output_dat_path)} bytes, {len(file_records)} files)")

def deploy(profiles):
    for profile in profiles:
        mods_dir = os.path.join(profile, "mods")
        os.makedirs(mods_dir, exist_ok=True)
        shutil.copy2(OUTPUT_DAT, os.path.join(mods_dir, "npc_variety.dat"))
        shutil.copy2(CONFIG_INI, os.path.join(mods_dir, "npc_variety.ini"))
        order_file = os.path.join(mods_dir, "mods_order.txt")
        if os.path.isfile(order_file):
            with open(order_file, "r", encoding="utf-8-sig") as f:
                lines = [l.rstrip("\r\n") for l in f]
            if not any(l.strip().lower() == "npc_variety.dat" for l in lines):
                lines.append("npc_variety.dat")
                with open(order_file, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")
        print(f"[OK] Deployed to {mods_dir}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--profile", action="append", help="Target Gameplay profile directory")
    args = parser.parse_args()
    targets = args.profile if args.profile else GAME_PROFILES
    if not compile_scripts():
        sys.exit(1)
    files_to_pack = [
        (r"scripts\gl_npc_variety.int", os.path.join(SCRIPTS_DIR, "gl_npc_variety.int"))
    ]
    art_critters_dir = os.path.join(MOD_DIR, "art", "critters")
    if os.path.isdir(art_critters_dir):
        for fn in sorted(os.listdir(art_critters_dir)):
            full_p = os.path.join(art_critters_dir, fn)
            if os.path.isfile(full_p):
                files_to_pack.append((rf"art\critters\{fn}", full_p))
    pack_to_dat2(files_to_pack, OUTPUT_DAT)
    deploy(targets)
