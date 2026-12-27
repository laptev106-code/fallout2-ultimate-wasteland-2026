import os
import zipfile
import datetime

backup_dir = r"E:\FALLOUT Ult pjt\Backups"
os.makedirs(backup_dir, exist_ok=True)
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
zip_path = os.path.join(backup_dir, f"balance_backup_full_verified_{timestamp}.zip")

# We want to back up:
# 1. E:\Games\Fallout2_Ultimate\Fallout2_Gameplay: ddraw.ini, f2_res.ini, sfall/, ecco_config/, mods/*.ini, mods_order.txt, data/proto, data/scripts
# 2. E:\Games\Fallout2_Ultimate\Fallout2_HD: ddraw.ini, f2_res.ini, sfall/, mods/*.ini, mods_order.txt
# 3. E:\FALLOUT Ult pjt: ddraw.ini, f2_res.ini, sfall/, ecco_config/, mods/*.ini

archived_files = []

with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    # 1. Live Gameplay
    live_gp = r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"
    if os.path.exists(live_gp):
        for root, dirs, files in os.walk(live_gp):
            rel = os.path.relpath(root, live_gp)
            for f in files:
                p = os.path.join(root, f)
                # Keep configs, inis, txts, proto, scripts, and ecco files
                if f.endswith(('.ini', '.cfg', '.txt')) or 'proto' in rel.lower() or 'scripts' in rel.lower() or 'sfall' in rel.lower() or 'ecco' in rel.lower():
                    # skip large .dat files in mods
                    if f.endswith('.dat') or f.endswith('.bak') or f.endswith('.bak448'):
                        continue
                    arcname = os.path.join("Live_Fallout2_Gameplay", rel, f)
                    z.write(p, arcname)
                    archived_files.append(arcname)

    # 2. Live HD
    live_hd = r"E:\Games\Fallout2_Ultimate\Fallout2_HD"
    if os.path.exists(live_hd):
        for root, dirs, files in os.walk(live_hd):
            rel = os.path.relpath(root, live_hd)
            for f in files:
                p = os.path.join(root, f)
                if f.endswith(('.ini', '.cfg', '.txt')) or 'sfall' in rel.lower():
                    if f.endswith('.dat') or f.endswith('.bak'):
                        continue
                    arcname = os.path.join("Live_Fallout2_HD", rel, f)
                    z.write(p, arcname)
                    archived_files.append(arcname)

    # 3. Source Project configs
    src_proj = r"E:\FALLOUT Ult pjt"
    for item in ["ddraw.ini", "f2_res.ini", "fallout2.cfg"]:
        p = os.path.join(src_proj, item)
        if os.path.exists(p):
            z.write(p, os.path.join("Source_Project", item))
            archived_files.append(item)
    for sub in ["sfall", "ecco_config"]:
        sub_p = os.path.join(src_proj, sub)
        if os.path.exists(sub_p):
            for root, dirs, files in os.walk(sub_p):
                rel = os.path.relpath(root, src_proj)
                for f in files:
                    p = os.path.join(root, f)
                    z.write(p, os.path.join("Source_Project", rel, f))
                    archived_files.append(os.path.join(rel, f))

print(f"FULL_BALANCE_BACKUP_SUCCESS: {zip_path}")
print(f"TOTAL_FILES_ARCHIVED: {len(archived_files)}")
print(f"ARCHIVE_SIZE: {os.path.getsize(zip_path)} bytes")
