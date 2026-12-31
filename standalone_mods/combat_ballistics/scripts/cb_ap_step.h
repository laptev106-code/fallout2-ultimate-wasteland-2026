#ifndef CB_AP_STEP_H
#define CB_AP_STEP_H

/*
   Shared pure 2-turn AP / reload / ammo / carryover model (AG-16 + UWE 1.1.5).
   Compiled into both gl_combat_ballistics.int and gl_uwe_range.int.
   Zero hook calls, zero RNG, zero object/inventory mutations.
*/

variable ag16_end_mag := 0, ag16_end_pid := 0;

procedure cb_ag16_ammo_rounds(variable cr, variable apid) begin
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

procedure cb_ag16_collect_reserves(variable cr, variable wcal, variable pids_arr, variable cnts_arr) begin
   variable i := 0, j, it, ipid, found, cnt;
   if (cr == 0) then return;
   while (true) do begin
      it := inven_ptr(cr, i);
      if (it == 0) then break;
      if (obj_item_subtype(it) == item_type_ammo) then begin
         ipid := obj_pid(it);
         if (get_proto_data(ipid, PROTO_AM_CALIBER) == wcal) then begin
            found := 0;
            for (j := 0; j < len_array(pids_arr); j++) begin
               if (pids_arr[j] == ipid) then begin found := 1; break; end
            end
            if (not found) then begin
               cnt := cb_ag16_ammo_rounds(cr, ipid);
               if (cnt > 0) then begin
                  resize_array(pids_arr, len_array(pids_arr) + 1);
                  resize_array(cnts_arr, len_array(cnts_arr) + 1);
                  pids_arr[len_array(pids_arr) - 1] := ipid;
                  cnts_arr[len_array(cnts_arr) - 1] := cnt;
               end
            end
         end
      end
      i++;
   end
end

procedure cb_ag16_clone_list(variable src) begin
   variable dst, i, n;
   n := len_array(src);
   dst := create_array_list(n);
   for (i := 0; i < n; i++) dst[i] := src[i];
   return dst;
end

procedure cb_ag16_sim_turn(variable ap_start, variable shot_cost, variable reload_cost, variable mag_cur, variable mag_max, variable ammo_cost, variable min_ammo, variable pids_arr, variable cnts_arr, variable loaded_pid_in, variable unlimited) begin
   variable ap := ap_start, mag := mag_cur, lpid := loaded_pid_in, shots := 0, guard := 0;
   variable idx, j, avail, best_idx, best_avail, new_mag, spent, n, use_ammo;
   n := len_array(pids_arr);
   while (ap > 0 and guard < 24) do begin
      guard += 1;
      if (unlimited or mag >= min_ammo) then begin
         if (ap >= shot_cost) then begin
            ap -= shot_cost;
            if (not unlimited) then begin
               use_ammo := ammo_cost;
               if (use_ammo > mag) then use_ammo := mag;
               mag -= use_ammo;
               if (mag <= 0) then begin mag := 0; lpid := 0; end
            end
            shots += 1;
         end else begin
            break;
         end
      end else if (reload_cost >= 0 and ap >= reload_cost and mag_max >= min_ammo) then begin
         if (mag > 0) then begin
            idx := -1;
            for (j := 0; j < n; j++) begin
               if (pids_arr[j] == lpid) then begin idx := j; break; end
            end
            if (idx < 0) then break;
            avail := cnts_arr[idx];
            new_mag := mag + avail;
            if (new_mag > mag_max) then new_mag := mag_max;
            spent := new_mag - mag;
            if (new_mag >= min_ammo and spent > 0) then begin
               ap -= reload_cost;
               cnts_arr[idx] := avail - spent;
               mag := new_mag;
            end else begin
               break;
            end
         end else begin
            best_idx := -1;
            best_avail := 0;
            for (j := 0; j < n; j++) begin
               avail := cnts_arr[j];
               new_mag := avail;
               if (new_mag > mag_max) then new_mag := mag_max;
               if (new_mag >= min_ammo and avail > best_avail) then begin
                  best_avail := avail;
                  best_idx := j;
               end
            end
            if (best_idx < 0) then break;
            new_mag := best_avail;
            if (new_mag > mag_max) then new_mag := mag_max;
            ap -= reload_cost;
            cnts_arr[best_idx] := best_avail - new_mag;
            mag := new_mag;
            lpid := pids_arr[best_idx];
         end
      end else begin
         break;
      end
   end
   ag16_end_mag := mag;
   ag16_end_pid := lpid;
   return (shots * 65536) + ap;
end

// Slot 1 or 2 (independent mode/AP/ammo model; supports short bursts natively).
procedure cb_ag16_can_step_ap_mode(variable comp, variable cur_ap, variable gun, variable slot) begin
   variable wpid, wcal, mode, shot_cost, base_ap, reload_cost, carry_cap, ammo_pid, ammo_cost, min_ammo, mag_cur, mag_max, lpid, unlimited;
   variable base_pids, base_cnts, stay_cnts, step_cnts;
   variable r1_stay, t1_stay, ap1_stay, c_stay, r2_stay, t2_stay;
   variable r1_step, t1_step, ap1_step, c_step, r2_step, t2_step;
   variable rc_def, rc_ov;
   if (cur_ap < 1 or not gun) then return 0;
   wpid := obj_pid(gun);
   if (slot == 2) then begin
      mode := weapon_attack_mode2(wpid);
      shot_cost := get_proto_data(wpid, PROTO_WP_APCOST_2);
   end else begin
      mode := weapon_attack_mode1(wpid);
      shot_cost := get_proto_data(wpid, PROTO_WP_APCOST_1);
   end
   if (mode != ATTACK_MODE_SINGLE and mode != ATTACK_MODE_BURST and mode != ATTACK_MODE_FLAME) then return 0;
   if (has_trait(TRAIT_TRAIT, comp, TRAIT_fast_shot) and mode == ATTACK_MODE_SINGLE and shot_cost > 1) then shot_cost -= 1;
   if (shot_cost < 1) then return 0;
   base_ap := get_critter_stat(comp, STAT_max_move_points);
   if (base_ap < 1) then base_ap := cur_ap;
   reload_cost := get_ini_setting("ecco_config\\combat.ini|APCOST|reload_cost");
   if (reload_cost < 0) then reload_cost := 2;
   if (get_ini_setting("ecco_config\\combat.ini|RELOAD_COST|Enabled") > 0 and get_ini_setting("mods\\rpg_balance_2026.ini|BalanceMode|ClassicCombat") <= 0) then begin
      rc_def := get_ini_setting("ecco_config\\combat.ini|RELOAD_COST|Default");
      if (rc_def > 0) then reload_cost := rc_def;
      rc_ov := get_ini_setting("ecco_config\\combat.ini|RELOAD_COST|" + wpid);
      if (rc_ov > 0) then reload_cost := rc_ov;
   end
   if (get_proto_data(wpid, PROTO_WP_PERK) == PERK_weapon_fast_reload) then begin
      reload_cost := reload_cost / 2;
      if (reload_cost < 1) then reload_cost := 1;
   end
   carry_cap := get_ini_setting("ecco_config\\combat.ini|APCOST|carry_unspent_ap");
   if (carry_cap < 0) then carry_cap := 0;
   if (carry_cap > 10) then carry_cap := 10;
   ammo_pid := get_proto_data(wpid, PROTO_WP_AMMO_PID);
   unlimited := 1 if ammo_pid <= 0 else 0;
   base_pids := create_array_list(0);
   base_cnts := create_array_list(0);
   if (unlimited) then begin
      ammo_cost := 0;
      min_ammo := 0;
      mag_cur := 0;
      mag_max := 0;
      lpid := 0;
   end else begin
      if (mode == ATTACK_MODE_BURST) then begin
         ammo_cost := get_proto_data(wpid, PROTO_WP_BURST);
         if (ammo_cost < 1) then ammo_cost := 1;
         min_ammo := 1; // combat.cc:3707 allows short bursts when mag >= 1
      end else if (mode == ATTACK_MODE_FLAME) then begin
         ammo_cost := 1;
         min_ammo := 1;
      end else begin
         ammo_cost := get_ini_setting("ecco_config\\combat.ini|AMMOCOST|" + wpid);
         if (ammo_cost < 1) then ammo_cost := 1;
         min_ammo := ammo_cost;
      end
      mag_cur := get_weapon_ammo_count(gun);
      if (mag_cur < 0) then mag_cur := 0;
      mag_max := get_proto_data(wpid, PROTO_WP_MAG_SIZE);
      if (mag_max < 0) then mag_max := 0;
      lpid := get_weapon_ammo_pid(gun) if mag_cur > 0 else 0;
      wcal := get_proto_data(wpid, PROTO_WP_CALIBER);
      call cb_ag16_collect_reserves(comp, wcal, base_pids, base_cnts);
   end
   stay_cnts := cb_ag16_clone_list(base_cnts);
   r1_stay := cb_ag16_sim_turn(cur_ap, shot_cost, reload_cost, mag_cur, mag_max, ammo_cost, min_ammo, base_pids, stay_cnts, lpid, unlimited);
   t1_stay := r1_stay / 65536;
   ap1_stay := r1_stay bwand 0xFFFF;
   c_stay := ap1_stay; if (c_stay > carry_cap) then c_stay := carry_cap;
   r2_stay := cb_ag16_sim_turn(base_ap + c_stay, shot_cost, reload_cost, ag16_end_mag, mag_max, ammo_cost, min_ammo, base_pids, stay_cnts, ag16_end_pid, unlimited);
   t2_stay := r2_stay / 65536;
   free_array(stay_cnts);

   step_cnts := cb_ag16_clone_list(base_cnts);
   r1_step := cb_ag16_sim_turn(cur_ap - 1, shot_cost, reload_cost, mag_cur, mag_max, ammo_cost, min_ammo, base_pids, step_cnts, lpid, unlimited);
   t1_step := r1_step / 65536;
   ap1_step := r1_step bwand 0xFFFF;
   c_step := ap1_step; if (c_step > carry_cap) then c_step := carry_cap;
   r2_step := cb_ag16_sim_turn(base_ap + c_step, shot_cost, reload_cost, ag16_end_mag, mag_max, ammo_cost, min_ammo, base_pids, step_cnts, ag16_end_pid, unlimited);
   t2_step := r2_step / 65536;
   free_array(step_cnts);
   free_array(base_pids);
   free_array(base_cnts);

   if (t1_step < t1_stay) then return 0;
   if ((t1_step + t2_step) < (t1_stay + t2_stay)) then return 0;
   return 1;
end

procedure cb_ag16_slot_viable(variable wpid, variable slot) begin
   variable mode, rng, cost;
   if (slot == 2) then begin
      mode := weapon_attack_mode2(wpid);
      rng := get_proto_data(wpid, PROTO_WP_RANGE_2);
      cost := get_proto_data(wpid, PROTO_WP_APCOST_2);
   end else begin
      mode := weapon_attack_mode1(wpid);
      rng := get_proto_data(wpid, PROTO_WP_RANGE_1);
      cost := get_proto_data(wpid, PROTO_WP_APCOST_1);
   end
   if (mode != ATTACK_MODE_SINGLE and mode != ATTACK_MODE_BURST and mode != ATTACK_MODE_FLAME) then return 0;
   if (rng <= 0 or cost < 1) then return 0;
   return 1;
end

procedure cb_ag16_has_ranged_slot(variable wpid) begin
   return cb_ag16_slot_viable(wpid, 1) or cb_ag16_slot_viable(wpid, 2);
end

// Protect mixed slot-1 + slot-2 turn combinations (e.g., 9 AP with SINGLE=4 and BURST=5).
procedure cb_ag16_can_step_mixed(variable comp, variable cur_ap, variable gun, variable wpid) begin
   variable m1, m2, c1, c2, ammo_pid, unlimited, mag_cur, r1, r2, k1, k2, rem, max_k1;
   if (cur_ap < 1 or not gun) then return 1;
   m1 := weapon_attack_mode1(wpid);
   m2 := weapon_attack_mode2(wpid);
   if (m1 == m2) then return 1;
   c1 := get_proto_data(wpid, PROTO_WP_APCOST_1);
   c2 := get_proto_data(wpid, PROTO_WP_APCOST_2);
   if (has_trait(TRAIT_TRAIT, comp, TRAIT_fast_shot)) then begin
      if (m1 == ATTACK_MODE_SINGLE and c1 > 1) then c1 -= 1;
      if (m2 == ATTACK_MODE_SINGLE and c2 > 1) then c2 -= 1;
   end
   if (c1 < 1 or c2 < 1 or cur_ap < c1 + c2) then return 1;
   ammo_pid := get_proto_data(wpid, PROTO_WP_AMMO_PID);
   unlimited := 1 if ammo_pid <= 0 else 0;
   mag_cur := 0 if unlimited else get_weapon_ammo_count(gun);
   if (mag_cur < 0) then mag_cur := 0;
   if (unlimited) then begin
      r1 := 0;
      r2 := 0;
   end else begin
      r1 := 1;
      r2 := 1;
      if (m1 == ATTACK_MODE_SINGLE) then begin
         r1 := get_ini_setting("ecco_config\\combat.ini|AMMOCOST|" + wpid);
         if (r1 < 1) then r1 := 1;
      end
      if (m2 == ATTACK_MODE_SINGLE) then begin
         r2 := get_ini_setting("ecco_config\\combat.ini|AMMOCOST|" + wpid);
         if (r2 < 1) then r2 := 1;
      end
   end
   max_k1 := (cur_ap - c2) / c1;
   for (k1 := 1; k1 <= max_k1; k1++) begin
      rem := cur_ap - k1 * c1;
      if (rem >= c2 and (rem % c2) == 0) then begin
         k2 := rem / c2;
         if (unlimited or (k1 * r1 + k2 * r2) <= mag_cur) then return 0;
      end
   end
   return 1;
end

// Protect EVERY viable ranged attack slot (1 and/or 2) and mixed mode pairs when specific mode is unknown.
procedure cb_ag16_can_step_ap(variable comp, variable cur_ap, variable gun) begin
   variable wpid, v1, v2;
   if (cur_ap < 1 or not gun) then return 1;
   wpid := obj_pid(gun);
   v1 := cb_ag16_slot_viable(wpid, 1);
   v2 := cb_ag16_slot_viable(wpid, 2);
   if (not v1 and not v2) then return 1;
   if (v1 and not cb_ag16_can_step_ap_mode(comp, cur_ap, gun, 1)) then return 0;
   if (v2 and not cb_ag16_can_step_ap_mode(comp, cur_ap, gun, 2)) then return 0;
   if (v1 and v2 and not cb_ag16_can_step_mixed(comp, cur_ap, gun, wpid)) then return 0;
   return 1;
end

#endif
