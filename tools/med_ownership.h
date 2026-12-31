/*
   Shared companion-down ownership contract for gl_companion_revive.ssl and
   _pbs_fork/gl_pbs_healing_skills.ssl. Include AFTER sfall.h and define_extra.h.
*/
#ifndef MED_OWNERSHIP_H
#define MED_OWNERSHIP_H

#ifndef MED_SCRIPT_ACNAGOR
#define MED_SCRIPT_ACNAGOR (221)
#endif
#ifndef MED_SCRIPT_ACDOG
#define MED_SCRIPT_ACDOG (222)
#endif
#ifndef MED_KO_BITS
#define MED_KO_BITS (DAM_KNOCKED_OUT bwor DAM_KNOCKED_DOWN)
#endif

procedure med_ini_range(variable key, variable def, variable lo, variable hi) begin
   variable parsed := get_ini_setting("mods\\companion_revive.ini|" + key);
   if (parsed < lo or parsed > hi) then return def;
   return parsed;
end

procedure med_v3_enabled begin
   variable on, light, serious, fmin, fmax;
   on := med_ini_range("BleedoutV3|Enabled", 0, 0, 1);
   if (not on) then return 0;
   light := med_ini_range("BleedoutV3|LightMaxDepth", 15, 1, 49);
   serious := med_ini_range("BleedoutV3|SeriousMaxDepth", 50, 16, 89);
   fmin := med_ini_range("BleedoutV3|FatalDepthMin", 90, 90, 120);
   fmax := med_ini_range("BleedoutV3|FatalDepthMax", 120, 90, 120);
   if (serious <= light or fmax < fmin) then return 0;
   return 1;
end

procedure med_is_robot(variable c) begin
   return critter_kill_type(c) == KILL_TYPE_robot_kills or
      get_proto_data(obj_pid(c), PROTO_CR_BODY_TYPE) == CR_BODY_ROBOTIC;
end

procedure med_v3_supported(variable c, variable v3_on_flag) begin
   if (not v3_on_flag or not c or med_is_robot(c)) then return 0;
   if (critter_kill_type(c) == KILL_TYPE_super_mutant_kills) then return 0;
   return 1;
end

procedure med_is_party_companion(variable c) begin
   variable idx;
   if (not c or c == dude_obj) then return 0;
   if (obj_type(c) != OBJ_TYPE_CRITTER) then return 0;
   idx := get_object_data(c, OBJ_DATA_SCRIPT_INDEX) + 1;
   if (idx == MED_SCRIPT_ACNAGOR or idx == MED_SCRIPT_ACDOG) then return 0;
   if (not sfall_func1("is_party_member", c)) then return 0;
   return is_in_array(c, party_member_list(false));
end

procedure med_owns_down_record(variable c, variable v3_on_flag, variable downed_arr, variable bind_pid_arr, variable depths_arr, variable window_ms_arr, variable eligible_arr) begin
   variable id, stored_pid, hp, flags, has_dep, has_ms, has_el;
   if (not c or not downed_arr or obj_type(c) != OBJ_TYPE_CRITTER or not med_is_party_companion(c)) then return 0;
   id := get_object_data(c, OBJ_DATA_ID);
   if (not downed_arr[id]) then return 0;
   stored_pid := bind_pid_arr[id] if bind_pid_arr else 0;
   if (stored_pid > 0) then return stored_pid == obj_pid(c);
   has_dep := (depths_arr[id] > 0) if depths_arr else 0;
   if (not med_v3_supported(c, v3_on_flag)) then begin
      has_ms := (window_ms_arr[id] > 0) if window_ms_arr else 0;
      has_el := (eligible_arr[id] > 0) if eligible_arr else 0;
      return (has_dep or has_ms or has_el);
   end
   hp := get_critter_stat(c, STAT_current_hp);
   flags := get_object_data(c, OBJ_DATA_DAMAGE_FLAGS);
   return (has_dep and hp <= 1 and (flags bwand MED_KO_BITS) != 0);
end

#endif
