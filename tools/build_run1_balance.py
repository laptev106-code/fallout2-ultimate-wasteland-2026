import os
import re
import sys
import shutil

sys.path.insert(0, r"E:\FALLOUT Ult pjt")
from tools.engine_full_audit import read_dat2_directory, extract_dat2_file
from tools.pack_dat import pack_to_dat2

PROJ = r"E:\FALLOUT Ult pjt"
GAMEPLAY = r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"
BASE_PRESET = os.path.join(PROJ, "balance_presets", "baseline_verified")
REWORK_PRESET = os.path.join(PROJ, "balance_presets", "rework_2026")
STAGING = os.path.join(PROJ, "cache", "staging_ecco_top_run1")

def build():
    if os.path.exists(STAGING):
        shutil.rmtree(STAGING)
    os.makedirs(STAGING, exist_ok=True)

    # 1. Extract all 26 existing files from baseline ecco_top_compat.dat
    base_dat = os.path.join(BASE_PRESET, "mods", "ecco_top_compat.dat")
    assert os.path.isfile(base_dat), f"Missing baseline ecco_top_compat.dat: {base_dat}"
    base_files = read_dat2_directory(base_dat)
    print(f"[*] Extracting {len(base_files)} files from baseline ecco_top_compat.dat...")
    for rel_key, info in base_files.items():
        data = extract_dat2_file(info)
        out_p = os.path.join(STAGING, rel_key)
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
        with open(out_p, "wb") as f:
            f.write(data)

    # 2. Extract and update skill.msg (RU CP1251 & EN ANSI) from rpu_y_ecco.dat
    ecco_dat = os.path.join(GAMEPLAY, "mods", "rpu_y_ecco.dat")
    ecco_files = read_dat2_directory(ecco_dat)

    ru_skill_raw = extract_dat2_file(ecco_files[r"text\russian\game\skill.msg"]).decode("cp1251")
    ru_replacements = {
        305: "+ (4 x ЛВ) + ВС",
        307: "+ ВС + (2 x ИН)",
        314: "+ (6 x ПВ)",
        315: "+ (5 x ПВ) + ИН",
        317: "+ (3 x ВН) + (2 x ИН)",
    }
    for num, val in ru_replacements.items():
        ru_skill_raw = re.sub(
            rf"\{{{num}\}}\{{[^}}]*\}}\{{[^}}]*\}}",
            f"{{{num}}}{{}}{{{val}}}",
            ru_skill_raw,
        )
    ru_skill_out = os.path.join(STAGING, "text", "russian", "game", "skill.msg")
    os.makedirs(os.path.dirname(ru_skill_out), exist_ok=True)
    with open(ru_skill_out, "wb") as f:
        f.write(ru_skill_raw.encode("cp1251"))

    en_skill_raw = extract_dat2_file(ecco_files[r"text\english\game\skill.msg"]).decode("latin1")
    en_replacements = {
        305: "+ (4 x AG) + PE",
        307: "+ PE + (2 x IN)",
        314: "+ (6 x CH)",
        315: "+ (5 x CH) + IN",
        317: "+ (3 x EN) + (2 x IN)",
    }
    for num, val in en_replacements.items():
        en_skill_raw = re.sub(
            rf"\{{{num}\}}\{{[^}}]*\}}\{{[^}}]*\}}",
            f"{{{num}}}{{}}{{{val}}}",
            en_skill_raw,
        )
    en_skill_out = os.path.join(STAGING, "text", "english", "game", "skill.msg")
    os.makedirs(os.path.dirname(en_skill_out), exist_ok=True)
    with open(en_skill_out, "wb") as f:
        f.write(en_skill_raw.encode("latin1"))

    # 3. Write rpg26.msg (RU CP1251 & EN ANSI)
    ru_rpg26 = (
        "# [ТЕСТИРУЕТСЯ] RPG Balance 2026 Messages (CP1251)\r\n"
        "{100}{}{Вы уже усвоили весь полезный материал книг по этому навыку (лимит чтения исчерпан).}\r\n"
        "{101}{}{Ваши знания этого навыка уже слишком высоки - книга не даст новой пользы.}\r\n"
        "{102}{}{Выносливость помогла вам устоять на ногах.}\r\n"
        "{103}{}{Книга изучена (прочитано %d из %d по этому навыку).}\r\n"
    )
    with open(os.path.join(STAGING, "text", "russian", "game", "rpg26.msg"), "wb") as f:
        f.write(ru_rpg26.encode("cp1251"))

    en_rpg26 = (
        "# [TESTING] RPG Balance 2026 Messages (ANSI)\r\n"
        "{100}{}{You have already absorbed all useful material from books on this skill (study limit reached).}\r\n"
        "{101}{}{Your knowledge of this skill is already too high to learn anything new from a book.}\r\n"
        "{102}{}{Your endurance kept you on your feet.}\r\n"
        "{103}{}{Book studied (%d of %d read for this skill).}\r\n"
    )
    with open(os.path.join(STAGING, "text", "english", "game", "rpg26.msg"), "wb") as f:
        f.write(en_rpg26.encode("latin1"))

    # 4. Stage gl_rpg26.int
    int_src = os.path.join(PROJ, "tools", "gl_rpg26.int")
    assert os.path.isfile(int_src), "gl_rpg26.int not compiled!"
    shutil.copy2(int_src, os.path.join(STAGING, "scripts", "gl_rpg26.int"))

    # 5. Pack rework ecco_top_compat.dat
    os.makedirs(os.path.join(REWORK_PRESET, "mods"), exist_ok=True)
    rework_dat = os.path.join(REWORK_PRESET, "mods", "ecco_top_compat.dat")
    pack_to_dat2(STAGING, rework_dat)
    shutil.copy2(rework_dat, os.path.join(GAMEPLAY, "mods", "ecco_top_compat.dat"))

    # Cleanup staging
    shutil.rmtree(STAGING)

    # 6. Sync Gameplay sfall, ecco_config, and rpg_balance_2026.ini (plus rework_2026 & baseline_verified presets)
    for fn in ["perks.ini", "drugs.ini", "elevators.ini"]:
        gp_f = os.path.join(GAMEPLAY, "sfall", fn)
        if os.path.isfile(gp_f):
            shutil.copy2(gp_f, os.path.join(PROJ, "sfall", fn))

    for fn in ["stats.ini", "skills.ini", "books.ini", "perks.ini", "drugs.ini", "elevators.ini"]:
        src_f = os.path.join(PROJ, "sfall", fn)
        if os.path.isfile(src_f):
            shutil.copy2(src_f, os.path.join(GAMEPLAY, "sfall", fn))
            os.makedirs(os.path.join(REWORK_PRESET, "sfall"), exist_ok=True)
            shutil.copy2(src_f, os.path.join(REWORK_PRESET, "sfall", fn))

    # Sync ecco_config
    os.makedirs(os.path.join(REWORK_PRESET, "ecco_config"), exist_ok=True)
    for fn in ["misc.ini", "combat.ini"]:
        src_f = os.path.join(PROJ, "ecco_config", fn)
        if os.path.isfile(src_f):
            shutil.copy2(src_f, os.path.join(GAMEPLAY, "ecco_config", fn))
            shutil.copy2(src_f, os.path.join(REWORK_PRESET, "ecco_config", fn))

    # Sync mods/rpg_balance_2026.ini (Enabled=1 in rework & live, Enabled=0 in baseline)
    rpg_ini_src = os.path.join(PROJ, "mods", "rpg_balance_2026.ini")
    shutil.copy2(rpg_ini_src, os.path.join(GAMEPLAY, "mods", "rpg_balance_2026.ini"))
    shutil.copy2(rpg_ini_src, os.path.join(REWORK_PRESET, "mods", "rpg_balance_2026.ini"))

    with open(rpg_ini_src, "r", encoding="utf-8") as f:
        base_ini_txt = f.read().replace("Enabled=1\n; Show combat", "Enabled=0\n; Show combat")
    with open(os.path.join(BASE_PRESET, "mods", "rpg_balance_2026.ini"), "w", encoding="utf-8") as f:
        f.write(base_ini_txt)

    # Copy remaining baseline preset files into rework_2026 where unchanged so rework_2026 is standalone complete
    shutil.copy2(os.path.join(GAMEPLAY, "ddraw.ini"), os.path.join(REWORK_PRESET, "ddraw.ini"))
    for mod_ini in ["AmmoGlovz.ini", "AmmoYAAM.ini", "dynamic_theft.ini", "fo2tweaks.ini", "gl_laststand.ini", "party_orders.ini"]:
        src_m = os.path.join(GAMEPLAY, "mods", mod_ini)
        if os.path.isfile(src_m):
            shutil.copy2(src_m, os.path.join(REWORK_PRESET, "mods", mod_ini))

    with open(os.path.join(GAMEPLAY, "current_balance_preset.txt"), "w", encoding="utf-8") as f:
        f.write("rework_2026")

    print("[SUCCESS] Run 1 built, packed into ecco_top_compat.dat, deployed to Fallout2_Gameplay & rework_2026 preset!")

if __name__ == "__main__":
    build()
