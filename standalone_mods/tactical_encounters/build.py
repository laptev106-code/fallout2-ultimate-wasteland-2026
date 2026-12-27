#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[ТЕСТИРУЕТСЯ] Tactical Random Encounters (gl_tactical_encounters)
Компиляция, упаковка в mods/tactical_encounters.dat и деплой в Fallout2_Gameplay.
"""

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
OUTPUT_DAT = os.path.join(DIST_DIR, "tactical_encounters.dat")
CONFIG_INI = os.path.join(MOD_DIR, "tactical_encounters.ini")

GAME_PROFILES = [
    r"E:\Fallout2_Ultimate\Fallout2_Gameplay",
]

def get_short_path(path):
    import ctypes
    buf = ctypes.create_unicode_buffer(500)
    ctypes.windll.kernel32.GetShortPathNameW(path, buf, 500)
    return buf.value if buf.value else path

def compile_scripts():
    short_tools = get_short_path(TOOLS_DIR)
    compiler = os.path.join(short_tools, "compile.exe")
    ssl_name = "gl_tactical_encounters.ssl"
    int_name = "gl_tactical_encounters.int"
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

def deploy():
    for profile in GAME_PROFILES:
        mods_dir = os.path.join(profile, "mods")
        os.makedirs(mods_dir, exist_ok=True)
        shutil.copy2(OUTPUT_DAT, os.path.join(mods_dir, "tactical_encounters.dat"))
        shutil.copy2(CONFIG_INI, os.path.join(mods_dir, "tactical_encounters.ini"))
        order_file = os.path.join(mods_dir, "mods_order.txt")
        if os.path.isfile(order_file):
            with open(order_file, "r", encoding="utf-8-sig") as f:
                lines = [l.rstrip("\r\n") for l in f]
            if not any(l.strip().lower() == "tactical_encounters.dat" for l in lines):
                lines.append("tactical_encounters.dat")
                with open(order_file, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")
        print(f"[OK] Deployed to {mods_dir}")

if __name__ == "__main__":
    if not compile_scripts():
        sys.exit(1)
    files_to_pack = [
        (r"scripts\gl_tactical_encounters.int", os.path.join(SCRIPTS_DIR, "gl_tactical_encounters.int")),
        (r"text\russian\game\tactical_encounters.msg", os.path.join(MOD_DIR, "text", "russian", "game", "tactical_encounters.msg")),
        (r"text\english\game\tactical_encounters.msg", os.path.join(MOD_DIR, "text", "english", "game", "tactical_encounters.msg")),
    ]
    pack_to_dat2(files_to_pack, OUTPUT_DAT)
    deploy()
