// FIX-198-P2. Last (spec) TOHIT handler. Both regular handlers leave
// arg7 at the AC-restored raw chance. NEVER infer order from arg0=95.
// Accept only the two known projections; rebuild EcCo near exactly once.
procedure joint_launcher(variable a, variable t, variable w, variable mode, variable zone, variable capped, variable raw, variable npen) begin
   variable pid, near, total, result;
   if (not night_on or not night_grn_on or not w or w == -1 or a == t or is_loading_game) then return 0;
   if (zone < 0 or zone > BODY_UNCALLED or mode < 0 or mode > ATKTYPE_RWEP2 or elevation(a) != elevation(t)) then return 0;
   if (tile_distance_objs(a,t) > 1 or not night_grenade_override(w)) then return 0;
   pid := obj_pid(w);
   if (pid != 630 and pid != 634 and not ((pid == 13 or pid == 270) and get_weapon_ammo_pid(w) == 14)) then return 0;
   if (not is_in_array(get_proto_data(pid,PROTO_WP_ANIM),cb_pb_anims) or is_in_array(pid,cb_pb_exclude)) then return 0;
   near := cb_pb_npc;
   if (a == dude_obj) then near := cb_pb_hero;
   if (not near) then return 0;
   if (not night_contract(capped,raw,near) and not night_contract(capped,raw,0)) then return 1;
   total := raw + near - npen;
   result := cb_clip(total,-100,95);
   set_sfall_return(result);
   set_sfall_arg(0,result);
   set_sfall_arg(7,total);
   return 1;
end

