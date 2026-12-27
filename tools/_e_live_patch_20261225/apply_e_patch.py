#!/usr/bin/env python3
"""
Builds and deploys the 6 verified, zero-controversy bugfixes strictly to
E:\\Games\\Fallout2_Ultimate\\Fallout2_Gameplay (after full backup + syncing
combat_ballistics.dat baseline from RC195/D:).

Fixes included:
  - Baseline sync: E: combat_ballistics.dat (17.12) -> RC195/D: (24.12, 5b3062fd8d46)
  - AG-01 (gl_rpg26.ssl): preserve EcCo near_mod contract in HOOK_TOHIT (arg7 = raw + delta)
  - AG-02 (gl_combat_ballistics.ssl): apply 12ga falloff on effective ret0 even after Model A crit, without touching companion_revive KO
  - AG-16 (gl_combat_ballistics.ssl): remove (cur_ap % cost191) == 0 sidestep block (Vic/Cassidy/Robobrain)
  - AG-09 (gl_companion_revive.ssl): enable BleedoutV3 for Marcus and robots (Repair-only revive kept)
  - AG-15 (gl_uwe_travel_recovery.ssl): heal living, non-robot, non-KO companions up to CapPct in travel
  - G03  (gl_party_equip.ssl): check compatible ammo by caliber and AMMOCOST threshold

Does NOT touch D:\\Games\\Fallout2_Ultimate\\Fallout2_Gameplay or RC195 release files.
"""
import hashlib
import os
import pathlib
import shutil
import struct
import subprocess
import zlib

PROJ = pathlib.Path(r"E:\FALLOUT Ult pjt")
TOOLS = PROJ / "tools"
COMPILER = str(TOOLS / "compile.exe")
D_MODS = pathlib.Path(r"D:\Games\Fallout2_Ultimate\Fallout2_Gameplay\mods")
E_GAME = pathlib.Path(r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay")
E_MODS = E_GAME / "mods"

BACKUP_DIR = PROJ / "Backups" / "pre_E_live_patch_20261225"
STAGE_DIR = TOOLS / "_e_live_patch_20261225"


def sha12(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()[:12]


def extract_dat2_all(dat_path, out_dir):
    out_dir = pathlib.Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    with open(dat_path, "rb") as f:
        f.seek(-8, 2)
        dir_size, total_size = struct.unpack("<II", f.read(8))
        f.seek(total_size - 8 - dir_size)
        count = struct.unpack("<I", f.read(4))[0]
        entries = []
        for _ in range(count):
            name_len = struct.unpack("<I", f.read(4))[0]
            name = f.read(name_len).decode("ascii")
            comp_flag, uncomp_sz, comp_sz, offset = struct.unpack("<BIII", f.read(13))
            entries.append((name, comp_flag, uncomp_sz, comp_sz, offset))
        for name, comp_flag, uncomp_sz, comp_sz, offset in entries:
            f.seek(offset)
            raw = f.read(comp_sz if comp_flag else uncomp_sz)
            data = zlib.decompress(raw) if comp_flag else raw
            assert len(data) == uncomp_sz, f"size mismatch {name}"
            dst = out_dir / name.replace("\\", "/")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_bytes(data)
    return len(entries)


def pack_dat2(src_dir, out_dat):
    src_dir = pathlib.Path(src_dir)
    files = []
    for root, _, fnames in os.walk(src_dir):
        for fn in fnames:
            fp = pathlib.Path(root) / fn
            rel = str(fp.relative_to(src_dir)).replace("/", "\\")
            files.append((rel, fp))
    files.sort(key=lambda p: (p[0].lower(), p[0]))
    recs = []
    with open(out_dat, "wb") as out_f:
        for rel, fp in files:
            raw = fp.read_bytes()
            comp = zlib.compress(raw)
            off = out_f.tell()
            out_f.write(comp)
            recs.append((rel, len(raw), len(comp), off))
        dstart = out_f.tell()
        out_f.write(struct.pack("<I", len(recs)))
        for rel, usz, csz, off in recs:
            nb = rel.encode("ascii")
            out_f.write(struct.pack("<I", len(nb)))
            out_f.write(nb)
            out_f.write(struct.pack("<BIII", 1, usz, csz, off))
        dend = out_f.tell()
        out_f.write(struct.pack("<II", dend - dstart, dend + 8))
    return len(recs)


def replace_once(text, old, new, label):
    cnt = text.count(old)
    assert cnt == 1, f"{label}: expected 1 match, got {cnt}"
    return text.replace(old, new, 1)


def compile_ssl(ssl_path, out_int_path, inc_flag=r"-I..\..\headers"):
    ssl_path = pathlib.Path(ssl_path)
    out_int_path = pathlib.Path(out_int_path)
    r = subprocess.run(
        [COMPILER, "-p", "-q", "-s", inc_flag, "-O2", ssl_path.name, "-o", out_int_path.name],
        cwd=str(ssl_path.parent),
        capture_output=True,
        text=True,
    )
    if r.returncode != 0 or not out_int_path.exists():
        raise RuntimeError(f"Compile failed for {ssl_path.name} (rc={r.returncode}):\n{r.stdout}\n{r.stderr}")
    return sha12(out_int_path)


def patch_rpg26(src_dir):
    src = (PROJ / "tools" / "gl_rpg26.ssl").read_text(encoding="cp1251")
    old = """   if (delta != 0 and hit_chance > 0) then begin
      variable base_chance := hit_chance if (hit_chance < 95 and raw_chance != hit_chance) else raw_chance;
      variable updated_raw := base_chance + delta;
      variable min_cap := 5 if updated_raw >= 5 else math_min(hit_chance, 5);
      if (min_cap < 0) then min_cap := 0;
      new_hit := math_clamp(updated_raw, min_cap, 95);
      set_sfall_return(new_hit);
      set_sfall_arg(0, new_hit);
      set_sfall_arg(7, updated_raw);
   end"""
    new = """   if (delta != 0 and hit_chance > 0) then begin
      // AG-01: keep raw_chance free of EcCo near_mod so gl_combat_ballistics contract matches.
      variable base_capped := hit_chance if (hit_chance < 95 and raw_chance != hit_chance) else raw_chance;
      variable updated_hit := base_capped + delta;
      variable updated_raw := raw_chance + delta;
      variable min_cap := 5 if updated_hit >= 5 else math_min(hit_chance, 5);
      if (min_cap < 0) then min_cap := 0;
      new_hit := math_clamp(updated_hit, min_cap, 95);
      set_sfall_return(new_hit);
      set_sfall_arg(0, new_hit);
      set_sfall_arg(7, updated_raw);
   end"""
    src = replace_once(src, old, new, "AG-01 gl_rpg26")
    dst = src_dir / "gl_rpg26.ssl"
    dst.write_text(src, encoding="cp1251")
    return compile_ssl(dst, src_dir / "gl_rpg26.int", r"-I..\..")


def patch_combat_ballistics(src_dir):
    src = (PROJ / "standalone_mods" / "combat_ballistics" / "scripts" / "gl_combat_ballistics.ssl").read_text(encoding="cp1251")
    # AG-02: apply 12ga falloff on effective ret0 even after Model A crit, without touching companion_revive KO
    old_ag02 = """   variable prior_count, effective_t, effective_s;

   if (c189_on) then call c189_damage(ctdSource,ctdTarget,weapon,attackType,bodypart);
   if (f193_aim) then call f193_damage;

   // A previous spec may have committed Medicine KO or another decision in
   // return slots only. Observe its effective flags and never overwrite it.
   prior_count := sfall_func0("get_sfall_return");
   effective_t := flagsTarget;
   effective_s := flagsSource;
   if (prior_count > 2) then effective_t := sfall_func1("get_sfall_return", 2);
   if (prior_count > 3) then effective_s := sfall_func1("get_sfall_return", 3);
   if (cfg_limb_crit_enabled and prior_count >= 4) then call cb_msg_record(ctdTarget, ctdSource, effective_t, effective_s, bodypart, weapon, attackType);
   if (effective_t != flagsTarget or effective_s != flagsSource) then return;
   if (prior_count > 0) then begin
      if (sfall_func1("get_sfall_return", 0) != amountTarget) then return;
   end
   if (prior_count > 1) then begin
      if (sfall_func1("get_sfall_return", 1) != amountSource) then return;
   end
   if (prior_count > 4) then begin
      if (sfall_func1("get_sfall_return", 4) != amountKnockback) then return;
   end
   if (cfg_sg_enabled == 0) then return;
   if (ctdTarget == 0 or ctdSource == 0 or weapon == 0) then return;
   if (not (flagsSource bwand DAM_HIT)) then return;
   if (amountTarget <= 0) then return;
   if (obj_item_subtype(weapon) != item_type_weapon) then return;"""
    new_ag02 = """   variable prior_count, effective_t, effective_s, cur_dmg, cur_src, cur_kb, revive_ko := 0;

   if (c189_on) then call c189_damage(ctdSource,ctdTarget,weapon,attackType,bodypart);
   if (f193_aim) then call f193_damage;

   // AG-02: observe prior returns (Model A aimed crits modify ret0/ret2),
   // never overwrite companion_revive KO interception.
   prior_count := sfall_func0("get_sfall_return");
   cur_dmg := amountTarget;
   cur_src := amountSource;
   effective_t := flagsTarget;
   effective_s := flagsSource;
   cur_kb := amountKnockback;
   if (prior_count > 0) then cur_dmg := sfall_func1("get_sfall_return", 0);
   if (prior_count > 1) then cur_src := sfall_func1("get_sfall_return", 1);
   if (prior_count > 2) then effective_t := sfall_func1("get_sfall_return", 2);
   if (prior_count > 3) then effective_s := sfall_func1("get_sfall_return", 3);
   if (prior_count > 4) then cur_kb := sfall_func1("get_sfall_return", 4);
   if (cfg_limb_crit_enabled and prior_count >= 4) then call cb_msg_record(ctdTarget, ctdSource, effective_t, effective_s, bodypart, weapon, attackType);
   if (prior_count > 2 and (effective_t bwand (DAM_KNOCKED_OUT bwor DAM_KNOCKED_DOWN)) == (DAM_KNOCKED_OUT bwor DAM_KNOCKED_DOWN)
       and not (flagsTarget bwand DAM_KNOCKED_OUT) and not (effective_t bwand DAM_DEAD)) then begin
      if (ctdTarget > 0 and obj_type(ctdTarget) == OBJ_TYPE_CRITTER and sfall_func1("is_party_member", ctdTarget)) then begin
         if (cur_dmg == 0 or cur_dmg == get_critter_stat(ctdTarget, STAT_current_hp) - 1) then revive_ko := 1;
      end
   end
   if (revive_ko) then return;
   if (cfg_sg_enabled == 0) then return;
   if (ctdTarget == 0 or ctdSource == 0 or weapon == 0) then return;
   if (not (effective_s bwand DAM_HIT)) then return;
   if (cur_dmg <= 0) then return;
   if (obj_item_subtype(weapon) != item_type_weapon) then return;"""
    src = replace_once(src, old_ag02, new_ag02, "AG-02 header")

    old_ag02_tail = """   new_dmg := (amountTarget * pct + 50) / 100;
   if (new_dmg < 1) then new_dmg := 1;

   new_kb := amountKnockback;
   if (pct <= 45) then begin
      new_kb := 0;
   end else if (new_kb > 0) then begin
      new_kb := (new_kb * pct + 50) / 100;
   end

   if (cfg_debug) then begin
      debug_msg("gl_combat_ballistics: 12ga ammo=" + ammo_pid + " dist=" + dist + " pct=" + pct + "% dmg " + amountTarget + "->" + new_dmg);
   end

   set_sfall_return(new_dmg);
   set_sfall_return(amountSource);
   set_sfall_return(flagsTarget);
   set_sfall_return(flagsSource);
   set_sfall_return(new_kb);"""
    new_ag02_tail = """   new_dmg := (cur_dmg * pct + 50) / 100;
   if (new_dmg < 1) then new_dmg := 1;

   new_kb := cur_kb;
   if (pct <= 45) then begin
      new_kb := 0;
   end else if (new_kb > 0) then begin
      new_kb := (new_kb * pct + 50) / 100;
   end

   if (cfg_debug) then begin
      debug_msg("gl_combat_ballistics: 12ga ammo=" + ammo_pid + " dist=" + dist + " pct=" + pct + "% dmg " + cur_dmg + "->" + new_dmg);
   end

   set_sfall_return(new_dmg);
   set_sfall_return(cur_src);
   set_sfall_return(effective_t);
   set_sfall_return(effective_s);
   set_sfall_return(new_kb);"""
    src = replace_once(src, old_ag02_tail, new_ag02_tail, "AG-02 tail")

    # AG-16: allow Vic/Cassidy (8 AP, 4-AP gun) and Robobrain (10 AP, 5-AP gun) to sidestep
    old_ag16 = """      if (cost191 < 1 or cur_ap <= cost191) then return;
      if ((cur_ap % cost191) == 0) then return;"""
    new_ag16 = """      // AG-16: allow sidestep if at least 1 shot remains after stepping aside (carry_unspent_ap=2 protects tempo)
      if (cost191 < 1 or cur_ap <= cost191) then return;"""
    src = replace_once(src, old_ag16, new_ag16, "AG-16 sidestep")

    dst = src_dir / "gl_combat_ballistics.ssl"
    dst.write_text(src, encoding="cp1251")
    return compile_ssl(dst, src_dir / "gl_combat_ballistics.int")


def patch_companion_revive(src_dir):
    src = (PROJ / "tools" / "gl_companion_revive.ssl").read_text(encoding="cp1251")
    old = """procedure v3_supported(variable c) begin
   if (not v3_on or not c or is_robot(c)) then return 0;
   // Preserve the existing nonhuman/robot profiles. Marcus is kill type mutant.
   if (critter_kill_type(c) == KILL_TYPE_super_mutant_kills) then return 0;
   return 1;
end"""
    new = """procedure v3_supported(variable c) begin
   // AG-09: include Marcus and robotic companions in BleedoutV3 (rescue_allowed still enforces Repair for robots)
   if (not v3_on or not c) then return 0;
   return 1;
end"""
    src = replace_once(src, old, new, "AG-09 v3_supported")
    dst = src_dir / "gl_companion_revive.ssl"
    dst.write_text(src, encoding="cp1251")
    return compile_ssl(dst, src_dir / "gl_companion_revive.int")


def patch_travel_recovery(src_dir):
    src = (PROJ / "tools" / "gl_uwe_travel_recovery.ssl").read_text(encoding="cp1251")
    old = """procedure start begin
   variable x,y,t,dt,dx,dy,p,maxhp,hp,limit,award,req,v;"""
    new_hdr = """procedure start begin
   variable x,y,t,dt,dx,dy,p,maxhp,hp,limit,award,req,v;
   variable down_map,c,c_max,c_hp,c_lim,c_aw,need_any,still_need,members;"""
    src = replace_once(src, old, new_hdr, "AG-15 hdr")
    old = """   p := dude_obj;
   if (p <= 0 or p != real_dude_obj or obj_type(p) != OBJ_TYPE_CRITTER) then return;
   if (get_object_data(p,OBJ_DATA_DAMAGE_FLAGS) bwand (DAM_DEAD bwor DAM_KNOCKED_OUT)) then begin
      carried := 0;
      return;
   end
   maxhp := get_critter_stat(p,STAT_max_hp);
   hp := get_critter_stat(p,STAT_current_hp);
   limit := (maxhp * cap) / 100;
   if (hp < 1 or hp >= limit) then begin
      carried := 0;
      return;
   end
   carried += dt;
   req := hours * ONE_GAME_HOUR;
   if (carried < req) then return;
   carried -= req;
   award := amount;
   if (limit - hp < award) then award := limit - hp;
   if (hp + award >= limit) then carried := 0;
   if (award > 0) then critter_heal(p,award);
end"""
    new = """   // AG-15: heal dude_obj AND living, non-robot, non-KO companions up to CapPct in travel.
   need_any := 0;
   still_need := 0;
   p := dude_obj;
   if (p <= 0 or p != real_dude_obj or obj_type(p) != OBJ_TYPE_CRITTER) then return;
   if (get_object_data(p,OBJ_DATA_DAMAGE_FLAGS) bwand (DAM_DEAD bwor DAM_KNOCKED_OUT)) then begin
      carried := 0;
      return;
   end
   maxhp := get_critter_stat(p,STAT_max_hp);
   hp := get_critter_stat(p,STAT_current_hp);
   limit := (maxhp * cap) / 100;
   if (hp >= 1 and hp < limit) then need_any := 1;
   down_map := load_array("med4.down.v1");
   members := party_member_list(false);
   if (not need_any and members) then begin
      foreach (c in members) begin
         if (c <= 0 or c == p or obj_type(c) != OBJ_TYPE_CRITTER) then continue;
         if (critter_kill_type(c) == KILL_TYPE_robot_kills or get_proto_data(obj_pid(c), PROTO_CR_BODY_TYPE) == CR_BODY_ROBOTIC) then continue;
         if (get_object_data(c,OBJ_DATA_DAMAGE_FLAGS) bwand (DAM_DEAD bwor DAM_KNOCKED_OUT)) then continue;
         if (down_map and down_map[get_object_data(c, OBJ_DATA_ID)]) then continue;
         c_max := get_critter_stat(c,STAT_max_hp);
         c_hp := get_critter_stat(c,STAT_current_hp);
         c_lim := (c_max * cap) / 100;
         if (c_hp >= 1 and c_hp < c_lim) then begin need_any := 1; break; end
      end
   end
   if (not need_any) then begin
      carried := 0;
      return;
   end
   carried += dt;
   req := hours * ONE_GAME_HOUR;
   if (carried < req) then return;
   carried -= req;
   if (hp >= 1 and hp < limit) then begin
      award := amount;
      if (limit - hp < award) then award := limit - hp;
      if (award > 0) then critter_heal(p,award);
      if (hp + award < limit) then still_need := 1;
   end
   if (members) then begin
      foreach (c in members) begin
         if (c <= 0 or c == p or obj_type(c) != OBJ_TYPE_CRITTER) then continue;
         if (critter_kill_type(c) == KILL_TYPE_robot_kills or get_proto_data(obj_pid(c), PROTO_CR_BODY_TYPE) == CR_BODY_ROBOTIC) then continue;
         if (get_object_data(c,OBJ_DATA_DAMAGE_FLAGS) bwand (DAM_DEAD bwor DAM_KNOCKED_OUT)) then continue;
         if (down_map and down_map[get_object_data(c, OBJ_DATA_ID)]) then continue;
         c_max := get_critter_stat(c,STAT_max_hp);
         c_hp := get_critter_stat(c,STAT_current_hp);
         c_lim := (c_max * cap) / 100;
         if (c_hp >= 1 and c_hp < c_lim) then begin
            c_aw := amount;
            if (c_lim - c_hp < c_aw) then c_aw := c_lim - c_hp;
            if (c_aw > 0) then critter_heal(c,c_aw);
            if (c_hp + c_aw < c_lim) then still_need := 1;
         end
      end
   end
   if (not still_need) then carried := 0;
end"""
    src = replace_once(src, old, new, "AG-15 travel_recovery")
    dst = src_dir / "gl_uwe_travel_recovery.ssl"
    dst.write_text(src, encoding="cp1251")
    return compile_ssl(dst, src_dir / "gl_uwe_travel_recovery.int")


def patch_party_equip(src_dir):
    src = (PROJ / "standalone_mods" / "party_equip" / "scripts" / "gl_party_equip.ssl").read_text(encoding="cp1251")
    old = """procedure weapon_has_ammo_or_melee(variable cr, variable wpn) begin
   variable ammo_pid;
   if (cr == 0 or wpn == 0) then return 0;
   ammo_pid := get_proto_data(obj_pid(wpn), PROTO_WP_AMMO_PID);
   if (ammo_pid <= 0) then return 1;
   if (get_weapon_ammo_count(wpn) > 0) then return 1;
   if (obj_is_carrying_obj_pid(cr, ammo_pid) > 0) then return 1;
   return 0;
end"""
    new = """procedure peq_ammo_rounds_by_pid(variable cr, variable apid) begin
   variable i := 0, it, qty, psz, tail, total := 0;
   if (cr == 0 or apid <= 0) then return 0;
   psz := get_proto_data(apid, PROTO_AM_PACK_SIZE);
   if (psz <= 0) then psz := 1;
   while (true) do begin
      it := inven_ptr(cr, i);
      if (it == 0) then break;
      if (obj_pid(it) == apid) then begin
         qty := obj_is_carrying_obj(cr, it);
         tail := get_weapon_ammo_count(it);
         if (tail < 0) then tail := 0;
         if (tail > psz) then tail := psz;
         if (qty > 0) then total += (qty - 1) * psz + tail;
      end
      i++;
   end
   return total;
end

procedure weapon_has_ammo_or_melee(variable cr, variable wpn) begin
   variable wpid, ammo_pid, wcal, loaded_pid, loaded_cnt, need_cost, i := 0, it, ipid;
   if (cr == 0 or wpn == 0) then return 0;
   wpid := obj_pid(wpn);
   ammo_pid := get_proto_data(wpid, PROTO_WP_AMMO_PID);
   if (ammo_pid <= 0) then return 1;
   // G03: respect AMMOCOST per shot and compatible ammo by caliber (without mixing loaded mag).
   need_cost := get_ini_setting("ecco_config\\combat.ini|AMMOCOST|" + wpid);
   if (need_cost < 1) then need_cost := 1;
   loaded_cnt := get_weapon_ammo_count(wpn);
   if (loaded_cnt >= need_cost) then return 1;
   if (loaded_cnt > 0) then begin
      loaded_pid := get_weapon_ammo_pid(wpn);
      if (loaded_pid > 0 and (loaded_cnt + peq_ammo_rounds_by_pid(cr, loaded_pid)) >= need_cost) then return 1;
      return 0;
   end
   wcal := get_proto_data(wpid, PROTO_WP_CALIBER);
   while (true) do begin
      it := inven_ptr(cr, i);
      if (it == 0) then break;
      if (obj_item_subtype(it) == item_type_ammo) then begin
         ipid := obj_pid(it);
         if (get_proto_data(ipid, PROTO_AM_CALIBER) == wcal) then begin
            if (peq_ammo_rounds_by_pid(cr, ipid) >= need_cost) then return 1;
         end
      end
      i++;
   end
   return 0;
end"""
    src = replace_once(src, old, new, "G03 weapon_has_ammo_or_melee")
    dst = src_dir / "gl_party_equip.ssl"
    dst.write_text(src, encoding="cp1251")
    return compile_ssl(dst, src_dir / "gl_party_equip.int")


def main():
    build_dir = STAGE_DIR / "build"
    if build_dir.exists():
        shutil.rmtree(build_dir)
    build_dir.mkdir(parents=True)
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    dats = [
        "combat_ballistics.dat",
        "ecco_top_compat.dat",
        "qa_medicine_nagor_revive.dat",
        "party_equip.dat",
    ]

    print("=== 1. Backup E: DATs ===")
    for d in dats:
        src = E_MODS / d
        dst = BACKUP_DIR / d
        if not dst.exists():
            shutil.copy2(src, dst)
        print(f"  Backed up {d}: {sha12(src)} -> {dst.name}")

    print("\n=== 2. Compile patched scripts ===")
    h_rpg = patch_rpg26(build_dir)
    print(f"  gl_rpg26.int               compiled OK -> {h_rpg}")
    h_cb = patch_combat_ballistics(build_dir)
    print(f"  gl_combat_ballistics.int   compiled OK -> {h_cb}")
    h_rev = patch_companion_revive(build_dir)
    print(f"  gl_companion_revive.int    compiled OK -> {h_rev}")
    h_trv = patch_travel_recovery(build_dir)
    print(f"  gl_uwe_travel_recovery.int compiled OK -> {h_trv}")
    h_peq = patch_party_equip(build_dir)
    print(f"  gl_party_equip.int         compiled OK -> {h_peq}")

    print("\n=== 3. Repack DATs (sync combat_ballistics baseline from RC195/D:) ===")
    # combat_ballistics.dat: extract from D:/RC195 (24.12 baseline!), inject patched gl_combat_ballistics.int
    cb_tree = build_dir / "dat_cb"
    extract_dat2_all(D_MODS / "combat_ballistics.dat", cb_tree)
    shutil.copy2(build_dir / "gl_combat_ballistics.int", cb_tree / "scripts" / "gl_combat_ballistics.int")
    n_cb = pack_dat2(cb_tree, E_MODS / "combat_ballistics.dat")
    print(f"  combat_ballistics.dat ({n_cb} files) -> E: {sha12(E_MODS / 'combat_ballistics.dat')}")

    # ecco_top_compat.dat: extract from E:, inject patched gl_rpg26.int
    ec_tree = build_dir / "dat_ec"
    extract_dat2_all(BACKUP_DIR / "ecco_top_compat.dat", ec_tree)
    shutil.copy2(build_dir / "gl_rpg26.int", ec_tree / "scripts" / "gl_rpg26.int")
    n_ec = pack_dat2(ec_tree, E_MODS / "ecco_top_compat.dat")
    print(f"  ecco_top_compat.dat ({n_ec} files) -> E: {sha12(E_MODS / 'ecco_top_compat.dat')}")

    # qa_medicine_nagor_revive.dat: extract from E:, inject gl_companion_revive.int + gl_uwe_travel_recovery.int
    med_tree = build_dir / "dat_med"
    extract_dat2_all(BACKUP_DIR / "qa_medicine_nagor_revive.dat", med_tree)
    shutil.copy2(build_dir / "gl_companion_revive.int", med_tree / "scripts" / "gl_companion_revive.int")
    shutil.copy2(build_dir / "gl_uwe_travel_recovery.int", med_tree / "scripts" / "gl_uwe_travel_recovery.int")
    n_med = pack_dat2(med_tree, E_MODS / "qa_medicine_nagor_revive.dat")
    print(f"  qa_medicine_nagor_revive.dat ({n_med} files) -> E: {sha12(E_MODS / 'qa_medicine_nagor_revive.dat')}")

    # party_equip.dat: extract from E:, inject patched gl_party_equip.int
    peq_tree = build_dir / "dat_peq"
    extract_dat2_all(BACKUP_DIR / "party_equip.dat", peq_tree)
    shutil.copy2(build_dir / "gl_party_equip.int", peq_tree / "scripts" / "gl_party_equip.int")
    n_peq = pack_dat2(peq_tree, E_MODS / "party_equip.dat")
    print(f"  party_equip.dat ({n_peq} files) -> E: {sha12(E_MODS / 'party_equip.dat')}")

    # Also verify D: is untouched
    print(f"\n=== 4. Verify D:/RC195 baseline untouched ===")
    print(f"  D: combat_ballistics.dat = {sha12(D_MODS / 'combat_ballistics.dat')} (expected 5b3062fd8d46)")
    print("DONE. All 6 fixes + RC195 sync deployed to E:\\Games\\Fallout2_Ultimate\\Fallout2_Gameplay.")


if __name__ == "__main__":
    main()
