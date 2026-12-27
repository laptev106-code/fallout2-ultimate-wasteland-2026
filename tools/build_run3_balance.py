#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Run 3 Balance Builder (FIX-88 [ТЕСТИРУЕТСЯ]):
1. Applies DYN_BLK HOOK_STEAL coordination between dynamic_theft and gl_pbs_steal.
2. Rebuilds standalone dynamic_theft.dat and deploys to Gameplay & HD.
3. Rebuilds rework_2026 ecco_top_compat.dat preserving all baseline + Run 1 + Run 3 layers
   (skill.msg, rpg26.msg, gl_rpg26.int, perk.msg RU/EN, gl_pbs_steal.int).
4. Syncs sfall/*.ini and ecco_config/*.ini into Fallout2_Gameplay & AG mirror (HD untouched).
"""

# LEGACY: former deployment wrote directly into both profiles. No CLI deployment.
if __name__ == "__main__":
    raise SystemExit("Disabled legacy deployment. Use a staged, profile-specific build; live profiles were not modified.")

import os
import re
import sys
import shutil
import subprocess

PROJ = r"E:\FALLOUT Ult pjt"
GAMEPLAY = r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"
HD = r"E:\Games\Fallout2_Ultimate\Fallout2_HD"
AG_MIRROR = r"D:\AG games mods\fallout2-ultimate-wasteland-2026"

BASE_PRESET = os.path.join(PROJ, "balance_presets", "baseline_verified")
REWORK_PRESET = os.path.join(PROJ, "balance_presets", "rework_2026")
ECCO_SRC_SCRATCH = r"C:\Users\Геннадий\.gemini\antigravity\brain\538d3bd0-f7e4-4e37-839e-057e3a9e010e\scratch\ecco_src"

if __package__:
    from .engine_full_audit import read_dat2_directory, extract_dat2_file
    from .pack_dat import pack_to_dat2
else:
    from engine_full_audit import read_dat2_directory, extract_dat2_file
    from pack_dat import pack_to_dat2


def patch_and_build_dynamic_theft():
    dt_dir = os.path.join(PROJ, "standalone_mods", "dynamic_theft")
    ssl_path = os.path.join(dt_dir, "scripts", "gl_dynamic_theft.ssl")
    txt = open(ssl_path, "rb").read().decode("cp1251")
    eol = "\r\n" if "\r\n" in txt else "\n"

    if "DYN_BLK" not in txt:
        old_map = f"   fix_array(witness_map);{eol}end"
        new_map = f'   fix_array(witness_map);{eol}   set_sfall_global("DYN_BLK", 0);{eol}end'
        assert old_map in txt, "gl_dynamic_theft.ssl: map_enter_p_proc anchor missing"
        txt = txt.replace(old_map, new_map, 1)

        old_start = "   if (combat_is_initialized) then return;"
        new_start = f'   set_sfall_global("DYN_BLK", 0);{eol}{eol}   if (combat_is_initialized) then return;'
        assert old_start in txt, "gl_dynamic_theft.ssl: steal_proc_handler start missing"
        txt = txt.replace(old_start, new_start, 1)

        old_ret = "   if (phase == 3) then begin"
        new_ret = f'   set_sfall_global("DYN_BLK", 1);{eol}{eol}   if (phase == 3) then begin'
        assert old_ret in txt, "gl_dynamic_theft.ssl: steal_proc_handler return missing"
        txt = txt.replace(old_ret, new_ret, 1)

        with open(ssl_path, "wb") as f:
            f.write(txt.encode("cp1251"))
        print("[*] Patched gl_dynamic_theft.ssl with DYN_BLK coordination.")

    res = subprocess.run([sys.executable, os.path.join(dt_dir, "build.py")], cwd=dt_dir, check=True)
    assert res.returncode == 0
    built_dat = os.path.join(dt_dir, "dist", "dynamic_theft.dat")
    assert os.path.isfile(built_dat)
    for prof in (GAMEPLAY, PROJ):
        if os.path.isdir(prof):
            shutil.copy2(built_dat, os.path.join(prof, "mods", "dynamic_theft.dat"))
            print(f"[+] Deployed dynamic_theft.dat -> {prof}\\mods\\")


def build_gl_pbs_steal():
    dst_ssl = os.path.join(PROJ, "tools", "gl_pbs_steal.ssl")
    assert os.path.isfile(dst_ssl), f"Missing authoritative source: {dst_ssl}"

    wrk = os.path.join(PROJ, "cache", "steal_build")
    if os.path.exists(wrk):
        shutil.rmtree(wrk)
    os.makedirs(os.path.join(wrk, "_pbs_main"), exist_ok=True)
    shutil.copytree(os.path.join(ECCO_SRC_SCRATCH, "_pbs_headers"), os.path.join(wrk, "_pbs_headers"))
    shutil.copytree(os.path.join(PROJ, "tools", "sfall"), os.path.join(wrk, "sfall"))
    shutil.copytree(os.path.join(PROJ, "tools", "headers"), os.path.join(wrk, "headers"))
    for extra in ("lib.math.h", "lib.obj.h", "lib.strings.h", "lib.arrays.h", "lib.misc.h", "lib.inven.h", "define_extra.h", "define_lite.h", "command_lite.h", "sfall.h"):
        p = os.path.join(wrk, "sfall", extra)
        if not os.path.exists(p):
            alt = os.path.join(wrk, "headers", extra)
            alt2 = os.path.join(wrk, "headers", "sfall", extra)
            if os.path.exists(alt):
                shutil.copy2(alt, p)
            elif os.path.exists(alt2):
                shutil.copy2(alt2, p)

    shutil.copy2(dst_ssl, os.path.join(wrk, "_pbs_main", "gl_pbs_steal.ssl"))
    comp = os.path.join(PROJ, "tools", "compile.exe")
    r = subprocess.run(
        [comp, "-p", "-q", "-s", "-O2", "gl_pbs_steal.ssl", "-o", "gl_pbs_steal.int"],
        cwd=os.path.join(wrk, "_pbs_main"),
        capture_output=True,
        text=True,
        timeout=20,
    )
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr)
        raise RuntimeError(f"gl_pbs_steal compile failed: {r.returncode}")

    built_int = os.path.join(wrk, "_pbs_main", "gl_pbs_steal.int")
    dst_int = os.path.join(PROJ, "tools", "gl_pbs_steal.int")
    shutil.copy2(built_int, dst_int)
    shutil.rmtree(wrk)
    print(f"[+] Compiled gl_pbs_steal.int ({os.path.getsize(dst_int)} bytes).")
    return dst_int


def rebalance_worldmap_txt(raw_text):
    """FIX-127: Rebalance [Data] encounter frequency tiers & [Encounter Table ...] skirmish/quest weights."""
    data_overrides = {
        "Frequent": "8%",
        "Common": "5%",
        "Uncommon": "3%",
        "Rare": "2%",
    }
    in_data = False
    in_enc_table = False
    out_lines = []
    changed_data = 0
    changed_rows = 0

    for line in raw_text.splitlines(keepends=True):
        stripped = line.split(";")[0].strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            sec = stripped[1:-1]
            in_data = (sec == "Data")
            in_enc_table = sec.startswith("Encounter Table")
            out_lines.append(line)
            continue

        if in_data and "=" in stripped:
            k, v = stripped.split("=", 1)
            k_clean = k.strip()
            if k_clean in data_overrides:
                new_line = re.sub(
                    rf"^(\s*{re.escape(k_clean)}\s*=\s*)\S+",
                    rf"\g<1>{data_overrides[k_clean]}",
                    line,
                    count=1,
                )
                if new_line != line:
                    changed_data += 1
                out_lines.append(new_line)
                continue

        if in_enc_table and re.match(r"^enc_\d+\s*=", stripped, re.I):
            m = re.search(r"Chance:(\d+)%", line, re.I)
            if m:
                ch = int(m.group(1))
                low = stripped.lower()
                new_ch = ch
                if "special" in low and "kaga" not in low:
                    if ch <= 1:
                        new_ch = 3
                    elif ch == 2:
                        new_ch = 5
                    elif ch == 3:
                        new_ch = 7
                    else:
                        new_ch = min(20, ch * 2)
                elif "kaga" in low:
                    new_ch = 100
                elif "morton_brother" in low:
                    new_ch = 25
                elif "nav_enclave_patrol" in low and ch < 50:
                    new_ch = 6
                elif ("vpat_patrol" in low or "ncr_rangers" in low or "brok_unity_patrol" in low) and "fighting" not in low:
                    new_ch = max(ch, int(round(ch * 1.5)))
                elif "fighting" in low:
                    if any(x in low for x in [
                        "caravan", "slaver", "robber", "highway", "raider",
                        "trapper", "farmer", "homeless", "bootlegger", "homesteader",
                        "mobster", "yakuza", "gang", "patrol", "rangers",
                        "slave_run", "mercenar", "press_gang", "elronologist",
                        "moonshiner", "marauder",
                    ]):
                        new_ch = max(1, round(ch / 3.0))
                    else:
                        new_ch = max(1, round(ch / 2.0))

                if new_ch != ch:
                    line = re.sub(r"Chance:\d+%", f"Chance:{new_ch}%", line, count=1, flags=re.I)
                    changed_rows += 1

        out_lines.append(line)

    return "".join(out_lines), changed_data, changed_rows


def build_ecco_top_compat_run3(steal_int_path):
    staging = os.path.join(PROJ, "cache", "staging_ecco_top_run3")
    if os.path.exists(staging):
        shutil.rmtree(staging)
    os.makedirs(staging, exist_ok=True)

    # 1. Baseline 26 files
    base_dat = os.path.join(BASE_PRESET, "mods", "ecco_top_compat.dat")
    base_files = read_dat2_directory(base_dat)
    for rel_key, info in base_files.items():
        data = extract_dat2_file(info)
        out_p = os.path.join(staging, rel_key)
        os.makedirs(os.path.dirname(out_p), exist_ok=True)
        with open(out_p, "wb") as f:
            f.write(data)

    # 2. Run 1 skill.msg, rpg26.msg, gl_rpg26.int
    ecco_dat = os.path.join(GAMEPLAY, "mods", "rpu_y_ecco.dat")
    ecco_files = read_dat2_directory(ecco_dat)

    ru_skill_raw = extract_dat2_file(ecco_files[r"text\russian\game\skill.msg"]).decode("cp1251")
    for num, val in {
        305: "+ (4 x ЛВ) + ВС",
        307: "+ ВС + (2 x ИН)",
        314: "+ (6 x ПВ)",
        315: "+ (5 x ПВ) + ИН",
        317: "+ (3 x ВН) + (2 x ИН)",
    }.items():
        ru_skill_raw = re.sub(rf"\{{{num}\}}\{{[^}}]*\}}\{{[^}}]*\}}", f"{{{num}}}{{}}{{{val}}}", ru_skill_raw)
    os.makedirs(os.path.join(staging, "text", "russian", "game"), exist_ok=True)
    with open(os.path.join(staging, "text", "russian", "game", "skill.msg"), "wb") as f:
        f.write(ru_skill_raw.encode("cp1251"))

    en_skill_raw = extract_dat2_file(ecco_files[r"text\english\game\skill.msg"]).decode("latin1")
    for num, val in {
        305: "+ (4 x AG) + PE",
        307: "+ PE + (2 x IN)",
        314: "+ (6 x CH)",
        315: "+ (5 x CH) + IN",
        317: "+ (3 x EN) + (2 x IN)",
    }.items():
        en_skill_raw = re.sub(rf"\{{{num}\}}\{{[^}}]*\}}\{{[^}}]*\}}", f"{{{num}}}{{}}{{{val}}}", en_skill_raw)
    os.makedirs(os.path.join(staging, "text", "english", "game"), exist_ok=True)
    with open(os.path.join(staging, "text", "english", "game", "skill.msg"), "wb") as f:
        f.write(en_skill_raw.encode("latin1"))

    ru_rpg26 = (
        "# [ТЕСТИРУЕТСЯ] RPG Balance 2026 Messages (CP1251)\r\n"
        "{100}{}{Вы уже усвоили весь полезный материал книг по этому навыку (лимит чтения исчерпан).}\r\n"
        "{101}{}{Ваши знания этого навыка уже слишком высоки - книга не даст новой пользы.}\r\n"
        "{102}{}{Выносливость помогла вам устоять на ногах.}\r\n"
        "{103}{}{Книга изучена (прочитано %d из %d по этому навыку).}\r\n"
        "{104}{}{Вы не можете незаметно вытащить столь громоздкий предмет у бодрствующего человека.}\r\n"
        "{105}{}{Навык Кражи слишком низок (%d%%, нужно %d%%), чтобы незаметно украсть такой крупный предмет.}\r\n"
    )
    with open(os.path.join(staging, "text", "russian", "game", "rpg26.msg"), "wb") as f:
        f.write(ru_rpg26.encode("cp1251"))

    en_rpg26 = (
        "# [TESTING] RPG Balance 2026 Messages (ANSI)\r\n"
        "{100}{}{You have already absorbed all useful material from books on this skill (study limit reached).}\r\n"
        "{101}{}{Your knowledge of this skill is already too high to learn anything new from a book.}\r\n"
        "{102}{}{Your endurance kept you on your feet.}\r\n"
        "{103}{}{Book studied (%d of %d read for this skill).}\r\n"
        "{104}{}{You cannot silently lift such a bulky item from an awake person.}\r\n"
        "{105}{}{Your Steal skill is too low (%d%%, need %d%%) to steal such a large item.}\r\n"
    )
    with open(os.path.join(staging, "text", "english", "game", "rpg26.msg"), "wb") as f:
        f.write(en_rpg26.encode("latin1"))

    rpg_int = os.path.join(PROJ, "tools", "gl_rpg26.int")
    assert os.path.isfile(rpg_int), "gl_rpg26.int missing!"
    shutil.copy2(rpg_int, os.path.join(staging, "scripts", "gl_rpg26.int"))

    # 3. Run 3: perk.msg (RU CP1251 from uncensored + EN ANSI from EcCo) & gl_pbs_steal.int
    ru_perk_path = os.path.join(GAMEPLAY, "mods", "rpu_russian_uncensored.dat", "text", "russian", "game", "perk.msg")
    ru_perk_raw = open(ru_perk_path, "rb").read().decode("cp1251")
    ru_perk_updates = {
        1101: "Наблюдательность дает вам возможность получать подробную информацию о любом существе, на которое вы смотрите. Вы определяете точное количество его ОЗ, информацию об оружии и броне, а с зажатой клавишей Ctrl видите точные пороги защиты (DT/DR) и КБ.",
        1118: "Вы освоили высшее искусство торговли на пустошах. Эта способность дает скидку 25% при покупке товаров в магазине и позволяет продавать свои вещи на 15% выгоднее.",
        1120: "Эта способность очень поможет вам в лечении. Каждый ее уровень добавляет от 6 до 12 дополнительных очков здоровья при исцелении с использованием навыков Доктора или Первой помощи.",
        1134: "Мастер Воровства искусно крадет, взламывает замки и умеет действовать в толпе, не привлекая лишних глаз. Вы получаете +25 к Краже и Взлому. Отнять у богатых и раздать бедным - то есть вам.",
        1138: "Вы знаете о краже куда больше обычного жулика. Штрафы за размер вещи и положение жертвы при обыске карманов не мешают, требования к навыку для крупных предметов снижены на 25%, а у лежащего без сознания бойца можно забрать даже оружие из рук.",
        1149: "Вы научились как следует паковать свои вещи. Открытие инвентаря в бою бесплатно, а каждое действие со снаряжением во время боя стоит всего 1 ОД вместо 2.",
        1182: "При чтении вы уделяете большее внимание деталям. Вы получаете на 50% больше очков навыков от книг и можете изучить до 7 книг на каждый навык вместо 5.",
        1192: "Ваше невинное поведение облегчает воровство и отводит от вас подозрения случайных прохожих. Вы получаете +30% к навыку Кражи.",
        1200: "Вы очень искусно ведете переговоры. Вам не только в торговле нет равных - вы любого можете уговорить или отговорить от чего угодно. Эта способность дает вам +15% к Бартеру и Красноречию.",
        1202: "Вы наносите +10 к урону любым огненным и зажигательным оружием, а ваши противники всегда умирают в самой ужасной жгучей агонии.",
        1206: "В ваших венах течет воровская кровь. Способность дает +10% к Скрытности, Взлому, Краже и Ловушкам, а еще вы реже попадаетесь на глаза свидетелям. Хорошо образованный вор - живой вор.",
    }
    for num, val in ru_perk_updates.items():
        ru_perk_raw = re.sub(rf"\{{{num}\}}\{{[^}}]*\}}\{{[^}}]*\}}", f"{{{num}}}{{}}{{{val}}}", ru_perk_raw)
    with open(os.path.join(staging, "text", "russian", "game", "perk.msg"), "wb") as f:
        f.write(ru_perk_raw.encode("cp1251"))

    en_perk_raw = extract_dat2_file(ecco_files[r"text\english\game\perk.msg"]).decode("latin1")
    en_perk_updates = {
        1101: "With Awareness, you are given detailed information about any critter you examine. You see their exact hit points, weapon and armor info, and holding Ctrl reveals exact DT/DR armor thresholds and AC.",
        1118: "You have mastered bartering in the wastes. With this Perk, you get a 25% discount when purchasing goods from a trader and sell your own items for 15% more.",
        1120: "The healing of bodies comes easier to you with this Perk. Each level of this Perk heals 6-12 additional hit points when using the First Aid or Doctor skills.",
        1134: "A Master Thief is proficient at stealing, picking locks, and blending into a crowd without drawing attention. You gain +25 to Stealing and Lockpicking. Steal from the rich, and give to you.",
        1138: "You are far more adept at pickpocketing than the common crook. Size and facing penalties in pockets are ignored, skill requirements for bulky items drop by 25%, and an unconscious fighter can even be disarmed straight from their hands.",
        1149: "You have learned to pack your equipment better. Opening your inventory in combat is free (0 AP), and every action in your inventory costs only 1 Action Point instead of 2.",
        1182: "You pay much closer attention to the smaller details when reading. You gain 50% more skill points from books and can study up to 7 books per skill instead of 5.",
        1192: "Your innocent demeanor makes stealing easier and deflects suspicion from casual onlookers. You gain +30% to your Steal skill.",
        1200: "You are a very skilled negotiator. Not only can you barter with the best of them, but you can talk your way into or out of almost anything. With this Perk you gain +15% to both Barter and Speech.",
        1202: "You inflict +10 extra damage with fire-based and incendiary weapons, and enemies always seem to die in the most painful fiery fashion.",
        1206: "The blood of a thief runs through your veins. You get a one-time +10% bonus to Sneak, Lockpick, Steal, and Traps, and draw less notice from witnesses. A well rounded thief is a live thief.",
    }
    for num, val in en_perk_updates.items():
        en_perk_raw = re.sub(rf"\{{{num}\}}\{{[^}}]*\}}\{{[^}}]*\}}", f"{{{num}}}{{}}{{{val}}}", en_perk_raw)
    with open(os.path.join(staging, "text", "english", "game", "perk.msg"), "wb") as f:
        f.write(en_perk_raw.encode("latin1"))

    # Canon Bozar naming (FIX-103): restore "Бозар" / "Bozar" in pro_item.msg {35000}
    ru_pro_path = os.path.join(GAMEPLAY, "mods", "rpu_russian_uncensored.dat", "text", "russian", "game", "pro_item.msg")
    ru_pro_raw = open(ru_pro_path, "rb").read().decode("cp1251")
    ru_pro_raw = re.sub(r"\{35000\}\{[^}]*\}\{[^}]*\}", "{35000}{}{Бозар}", ru_pro_raw)
    with open(os.path.join(staging, "text", "russian", "game", "pro_item.msg"), "wb") as f:
        f.write(ru_pro_raw.encode("cp1251"))

    en_pro_raw = extract_dat2_file(ecco_files[r"text\english\game\pro_item.msg"]).decode("latin1")
    en_pro_raw = re.sub(r"\{35000\}\{[^}]*\}\{[^}]*\}", "{35000}{}{Bozar}", en_pro_raw)
    with open(os.path.join(staging, "text", "english", "game", "pro_item.msg"), "wb") as f:
        f.write(en_pro_raw.encode("latin1"))

    shutil.copy2(steal_int_path, os.path.join(staging, "scripts", "gl_pbs_steal.int"))

    # L-1: remove redundant data/quests.txt identical to rpu_y_ecco.dat
    dup_quests = os.path.join(staging, "data", "quests.txt")
    if os.path.isfile(dup_quests):
        os.remove(dup_quests)

    # C-1: preserve 100% EcCo data/ai.txt while restoring Enhanced Miria (103..107) AI packets
    ecco_ai_raw = extract_dat2_file(ecco_files[r"data\ai.txt"]).decode("cp1251")
    miria_dat = os.path.join(GAMEPLAY, "mods", "DB_Enchanced_Miria.dat")
    miria_files = read_dat2_directory(miria_dat)
    miria_ai_raw = extract_dat2_file(miria_files[r"data\ai.txt"]).decode("cp1251")

    start_tag = "[PARTY MARIA AGGRESSIVE]"
    end_tag = "[PARTY MYRON AGGRESSIVE]"
    assert start_tag in ecco_ai_raw and end_tag in ecco_ai_raw, "EcCo ai.txt Maria tags missing"
    assert start_tag in miria_ai_raw and end_tag in miria_ai_raw, "Miria ai.txt Maria tags missing"
    e_s, e_e = ecco_ai_raw.index(start_tag), ecco_ai_raw.index(end_tag)
    m_s, m_e = miria_ai_raw.index(start_tag), miria_ai_raw.index(end_tag)
    merged_ai = ecco_ai_raw[:e_s] + miria_ai_raw[m_s:m_e] + ecco_ai_raw[e_e:]
    os.makedirs(os.path.join(staging, "data"), exist_ok=True)
    with open(os.path.join(staging, "data", "ai.txt"), "wb") as f:
        f.write(merged_ai.encode("cp1251"))

    # FIX-127: Rebalanced data/worldmap.txt (EcCo base -> ecco_top_compat.dat; RPU base -> HD)
    ecco_wm_raw = extract_dat2_file(ecco_files[r"data\worldmap.txt"]).decode("latin1")
    ecco_wm_bal, d_cnt, r_cnt = rebalance_worldmap_txt(ecco_wm_raw)
    with open(os.path.join(staging, "data", "worldmap.txt"), "wb") as f:
        f.write(ecco_wm_bal.encode("latin1"))
    print(f"[+] Rebalanced EcCo data/worldmap.txt (data_tiers={d_cnt}, enc_rows={r_cnt}) -> ecco_top_compat.dat")

    rpu_dat = os.path.join(HD, "mods", "rpu.dat")
    if os.path.isfile(rpu_dat):
        rpu_files = read_dat2_directory(rpu_dat)
        rpu_wm_raw = extract_dat2_file(rpu_files[r"data\worldmap.txt"]).decode("latin1")
        rpu_wm_bal, hd_d, hd_r = rebalance_worldmap_txt(rpu_wm_raw)
        hd_wm_out = os.path.join(HD, "mods", "rpu_russian_uncensored.dat", "data", "worldmap.txt")
        os.makedirs(os.path.dirname(hd_wm_out), exist_ok=True)
        with open(hd_wm_out, "wb") as f:
            f.write(rpu_wm_bal.encode("latin1"))
        print(f"[+] Rebalanced HD data/worldmap.txt (data_tiers={hd_d}, enc_rows={hd_r}) -> {hd_wm_out}")

    rework_dat = os.path.join(REWORK_PRESET, "mods", "ecco_top_compat.dat")
    os.makedirs(os.path.dirname(rework_dat), exist_ok=True)
    pack_to_dat2(staging, rework_dat)
    shutil.copy2(rework_dat, os.path.join(GAMEPLAY, "mods", "ecco_top_compat.dat"))
    shutil.copy2(rework_dat, os.path.join(PROJ, "mods", "ecco_top_compat.dat"))
    shutil.rmtree(staging)
    print(f"[+] Rebuilt rework_2026 ecco_top_compat.dat ({os.path.getsize(rework_dat)} bytes) -> Gameplay & PROJ/mods")


def sync_inis_and_mirror():
    # Copy Gameplay non-modified sfall INIs if missing, and deploy all INIs to Gameplay & rework_2026
    for fn in ["stats.ini", "skills.ini", "books.ini", "perks.ini", "drugs.ini", "elevators.ini"]:
        src = os.path.join(PROJ, "sfall", fn)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(GAMEPLAY, "sfall", fn))
            os.makedirs(os.path.join(REWORK_PRESET, "sfall"), exist_ok=True)
            shutil.copy2(src, os.path.join(REWORK_PRESET, "sfall", fn))

    for fn in ["combat.ini", "barter.ini", "loot.ini", "misc.ini"]:
        src = os.path.join(PROJ, "ecco_config", fn)
        if os.path.isfile(src):
            os.makedirs(os.path.join(GAMEPLAY, "ecco_config"), exist_ok=True)
            shutil.copy2(src, os.path.join(GAMEPLAY, "ecco_config", fn))
            os.makedirs(os.path.join(REWORK_PRESET, "ecco_config"), exist_ok=True)
            shutil.copy2(src, os.path.join(REWORK_PRESET, "ecco_config", fn))

    rpg_src = os.path.join(PROJ, "mods", "rpg_balance_2026.ini")
    if os.path.isfile(rpg_src):
        shutil.copy2(rpg_src, os.path.join(GAMEPLAY, "mods", "rpg_balance_2026.ini"))
        os.makedirs(os.path.join(REWORK_PRESET, "mods"), exist_ok=True)
        shutil.copy2(rpg_src, os.path.join(REWORK_PRESET, "mods", "rpg_balance_2026.ini"))

    # Also ensure standalone dynamic_theft files match in AG_MIRROR if it exists
    if os.path.isdir(AG_MIRROR):
        for rel in [
            os.path.join("sfall", "perks.ini"),
            os.path.join("sfall", "drugs.ini"),
            os.path.join("ecco_config", "barter.ini"),
            os.path.join("ecco_config", "loot.ini"),
            os.path.join("ecco_config", "combat.ini"),
            os.path.join("ecco_config", "misc.ini"),
            os.path.join("mods", "rpg_balance_2026.ini"),
            os.path.join("mods", "ecco_top_compat.dat"),
            os.path.join("balance_presets", "rework_2026", "mods", "ecco_top_compat.dat"),
            os.path.join("balance_presets", "rework_2026", "mods", "rpg_balance_2026.ini"),
            os.path.join("balance_presets", "rework_2026", "ecco_config", "barter.ini"),
            os.path.join("balance_presets", "rework_2026", "ecco_config", "combat.ini"),
            os.path.join("balance_presets", "rework_2026", "ecco_config", "loot.ini"),
            os.path.join("balance_presets", "rework_2026", "ecco_config", "misc.ini"),
            os.path.join("tools", "gl_pbs_steal.ssl"),
            os.path.join("tools", "gl_pbs_steal.int"),
            os.path.join("tools", "build_run3_balance.py"),
        ]:
            s = os.path.join(PROJ, rel)
            d = os.path.join(AG_MIRROR, rel)
            if os.path.isfile(s):
                os.makedirs(os.path.dirname(d), exist_ok=True)
                shutil.copy2(s, d)

        dt_dst = os.path.join(AG_MIRROR, "standalone_mods", "dynamic_theft")
        if os.path.isdir(dt_dst):
            shutil.copy2(
                os.path.join(PROJ, "standalone_mods", "dynamic_theft", "scripts", "gl_dynamic_theft.ssl"),
                os.path.join(dt_dst, "scripts", "gl_dynamic_theft.ssl"),
            )
            shutil.copy2(
                os.path.join(PROJ, "standalone_mods", "dynamic_theft", "scripts", "gl_dynamic_theft.int"),
                os.path.join(dt_dst, "scripts", "gl_dynamic_theft.int"),
            )
            shutil.copy2(
                os.path.join(PROJ, "standalone_mods", "dynamic_theft", "dist", "dynamic_theft.dat"),
                os.path.join(dt_dst, "dist", "dynamic_theft.dat"),
            )


def _legacy_build_disabled():
    patch_and_build_dynamic_theft()
    steal_int = build_gl_pbs_steal()
    build_ecco_top_compat_run3(steal_int)
    sync_inis_and_mirror()
    print("[SUCCESS] Run 3 artifacts built & synced!")

