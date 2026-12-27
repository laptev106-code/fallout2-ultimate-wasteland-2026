import os
import struct

def scan_dat_for_pattern(dat_path, pattern):
    matches = []
    try:
        with open(dat_path, "rb") as f:
            f.seek(-8, os.SEEK_END)
            file_size = f.tell() + 8
            dir_size, data_size = struct.unpack('<II', f.read(8))
            dir_offset = file_size - dir_size - 8
            f.seek(dir_offset)
            num_files = struct.unpack('<I', f.read(4))[0]
            for _ in range(num_files):
                name_len = struct.unpack('<I', f.read(4))[0]
                fname = f.read(name_len).decode('ascii', errors='ignore').replace('\\', '/')
                is_compressed, uncomp_size, comp_size, offset = struct.unpack('<BIII', f.read(13))
                if pattern.lower() in fname.lower():
                    matches.append((fname, uncomp_size, offset, is_compressed, comp_size))
    except Exception as e:
        pass
    return matches

base = r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\mods"
for file in os.listdir(base):
    full = os.path.join(base, file)
    if os.path.isfile(full) and file.lower().endswith(".dat"):
        m = scan_dat_for_pattern(full, "smiley") + scan_dat_for_pattern(full, "trapdr") + scan_dat_for_pattern(full, "tox")
        if m:
            print(f"DAT: {file} matches:")
            for item in m:
                print(f"  {item[0]}")
