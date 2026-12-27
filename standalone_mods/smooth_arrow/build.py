#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
[ТЕСТИРУЕТСЯ] Smooth Arrow Move (gl_smooth_arrow)
Компиляция и упаковка мода в mods/smooth_arrow.dat (Fallout2_Gameplay).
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
OUTPUT_DAT = os.path.join(DIST_DIR, "smooth_arrow.dat")
CONFIG_INI = os.path.join(MOD_DIR, "smooth_arrow.ini")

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
    short_headers = os.path.join(short_tools, "headers")
    compiler = os.path.join(short_tools, "compile.exe")
    if not os.path.exists(compiler):
        print(f"[ERROR] compile.exe not found: {compiler}")
        return False

    ssl_files = [f for f in os.listdir(SCRIPTS_DIR) if f.endswith(".ssl")]
    for ssl_name in ssl_files:
        base_name = os.path.splitext(ssl_name)[0]
        int_name = f"{base_name}.int"
        cmd = [compiler, "-p", "-q", "-s", f"-I{short_headers}", "-O2", ssl_name, "-o", int_name]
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
    file_records = []
    with open(output_dat_path, 'wb') as out_f:
        for rel_path, full_path in files_list:
            with open(full_path, 'rb') as src_f:
                raw_data = src_f.read()
            real_size = len(raw_data)
            comp_data = zlib.compress(raw_data, 9)
            if len(comp_data) < real_size:
                is_comp = 1
                write_data = comp_data
            else:
                is_comp = 0
                write_data = raw_data
            packed_size = len(write_data)
            offset = out_f.tell()
            out_f.write(write_data)
            file_records.append((rel_path.replace("/", "\\"), is_comp, real_size, packed_size, offset))

        tree_start = out_f.tell()
        out_f.write(struct.pack("<I", len(file_records)))
        for name_win, is_comp, real_sz, pack_sz, off in file_records:
            name_bytes = name_win.encode("ascii")
            out_f.write(struct.pack("<I", len(name_bytes)))
            out_f.write(name_bytes)
            out_f.write(struct.pack("<BIII", is_comp, real_sz, pack_sz, off))
        tree_size = out_f.tell() - tree_start
        out_f.write(struct.pack("<II", tree_size, out_f.tell() + 8))

    print(f"[OK] Packed {len(file_records)} files -> {output_dat_path} ({os.path.getsize(output_dat_path)} bytes)")


def deploy_to_profiles():
    for profile in GAME_PROFILES:
        mods_dir = os.path.join(profile, "mods")
        if not os.path.exists(mods_dir):
            print(f"[SKIP] {mods_dir} not found")
            continue
        dst_dat = os.path.join(mods_dir, "smooth_arrow.dat")
        dst_ini = os.path.join(mods_dir, "smooth_arrow.ini")
        shutil.copy2(OUTPUT_DAT, dst_dat)
        if not os.path.exists(dst_ini):
            shutil.copy2(CONFIG_INI, dst_ini)
        order_path = os.path.join(mods_dir, "mods_order.txt")
        if os.path.exists(order_path):
            with open(order_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = [l.rstrip("\r\n") for l in f]
            if "smooth_arrow.dat" not in lines:
                lines.append("smooth_arrow.dat")
                with open(order_path, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")
                print(f"[OK] Added smooth_arrow.dat to {order_path}")
        print(f"[OK] Deployed to {mods_dir}")


if __name__ == "__main__":
    if not compile_scripts():
        sys.exit(1)
    int_path = os.path.join(SCRIPTS_DIR, "gl_smooth_arrow.int")
    pack_to_dat2([("scripts\\gl_smooth_arrow.int", int_path)], OUTPUT_DAT)
    if "--deploy" in sys.argv:
        deploy_to_profiles()
