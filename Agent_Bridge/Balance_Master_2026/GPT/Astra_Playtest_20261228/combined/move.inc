// PLAYTEST-MOVE. Gameplay test. No save keys, no direct AP writes.
// Previous turn: 1=verified discounted shot, 2=earned credit, no exposure, 3=maneuver.
variable mt_paid := 0, mt_charge := 0, mt_mode := -1, mt_gun := 0;
variable mt_on := 0, mt_states := 0, mt_tiles := 0, mt_ids := 0;
variable mt_actor := 0, mt_start := -1, mt_anchor := -1, mt_elev := -1;
variable mt_moved := 0, mt_shot := 0, mt_quote := 0, mt_credit := 0;
variable mt_committed := 0, mt_debit_ap := -1, mt_pre := -1, mt_walk := 0, mt_inflight := 0;

procedure mt_clear begin
   mt_actor := 0;
   if (mt_states) then begin
      clear_array(mt_states);
      clear_array(mt_tiles);
      clear_array(mt_ids);
   end
end

procedure mt_ok(variable who) begin
   if (not who or who == -1 or not cb_organic(who)) then return 0;
   if (is_critter_dead(who) or is_critter_prone(who)) then return 0;
   return 1;
end

procedure mt_prior(variable who) begin
   if (not mt_states or not mt_states[who]) then return 0;
   if (mt_ids[who] != get_object_data(who,OBJ_DATA_ID)) then return 0;
   if (mt_tiles[who] != tile_num(who)+40000*elevation(who)) then return 0;
   if (not mt_ok(who)) then return 0;
   return mt_states[who];
end

// A price preview is never a payment. Require phase 1 AND the AP debit.
// Some engines debit after phase 1: sample again before next attack/end.
// An ambiguous delta (e.g. another spend) grants NO exposure.
procedure mt_receipt begin
   if (mt_actor and mt_committed and mt_charge > 0 and
       mt_debit_ap - get_critter_current_ap(mt_actor) == mt_charge) then mt_paid := 1;
end

procedure mt_turn(variable ev, variable who, variable loaded) begin
   variable here, tag := 0;
   if (not mt_on) then return;
   if (ev < 0 or loaded or is_loading_game) then begin
      call mt_clear;
      return;
   end
   if (ev == 1) then begin
      mt_actor := 0;
      if (not who or who == -1) then return;
      if (mt_ok(who) and not sfall_func0("get_sfall_return")) then begin
         mt_actor := who;
         mt_start := tile_num(who);
         mt_anchor := mt_start;
         mt_elev := elevation(who);
         mt_credit := (mt_prior(who) == 2);
         mt_moved := 0;
         mt_walk := 0;
         mt_shot := 0;
         mt_committed := 0;
         mt_quote := 0;
         mt_inflight := 0;
         mt_pre := -1;
         mt_charge := 0;
         mt_paid := 0;
         mt_gun := 0;
         mt_mode := -1;
      end
      mt_states[who] := 0;
      return;
   end
   if (ev != 0 or not mt_actor or who != mt_actor) then return;
   call mt_receipt;
   mt_actor := 0;
   if (not mt_ok(who) or elevation(who) != mt_elev) then return;
   here := tile_num(who);
   if (mt_walk and tile_distance(mt_anchor,here) >= 2 and tile_distance(mt_start,here) >= 2) then tag := 3;
   else if (mt_shot and not mt_moved and here == mt_start) then begin
      if (mt_paid) then tag := 1;
      if (not mt_committed and get_critter_current_ap(who) == 0) then tag := 2;
   end
   mt_states[who] := tag;
   mt_tiles[who] := here + 40000*mt_elev;
   mt_ids[who] := get_object_data(who,OBJ_DATA_ID);
end

// MOVECOST can be a quote. Never count a quote as a step or as AP spent.
procedure mt_move begin
   if (not mt_actor or get_sfall_arg_at(0) != mt_actor or get_sfall_arg_at(1) != 1) then return;
   mt_walk := 1;
   if (tile_num(mt_actor) != mt_start) then mt_moved := 1;
end

procedure mt_price begin
   variable who := get_sfall_arg_at(0), mode := get_sfall_arg_at(1), base := get_sfall_arg_at(3);
   variable gun := get_sfall_arg_at(4), cls;
   if (not mt_actor or who != mt_actor or not mt_credit or mt_moved or base < 4) then return;
   if (mt_shot and (not mt_committed or get_critter_current_ap(who) != mt_debit_ap)) then return;
   if (mode < 0 or mode > ATKTYPE_RWEP2 or sfall_func0("get_sfall_return")) then return;
   if (tile_num(who) != mt_start or elevation(who) != mt_elev or not mt_ok(who)) then return;
   if (not gun) then gun := cb_hand(who,mode);
   if (not gun or gun != cb_hand(who,mode)) then return;
   cls := cb_class(gun,mode);
   if (cls < CB_C_SHORT or cls > CB_C_HEAVY) then return;
   if ((mt_inflight or mt_committed) and mode == mt_mode and gun == mt_gun) then mt_charge := base - 1;
   set_sfall_return(base - 1);
end

procedure mt_attack begin
   variable phase := get_sfall_arg_at(0), who := get_sfall_arg_at(1), cls;
   if (not mt_actor or who != mt_actor) then return;
   if (phase == 0) then begin
      call mt_receipt;
      mt_charge := 0;
      mt_mode := get_sfall_arg_at(5);
      mt_gun := get_sfall_arg_at(3);
      if (mt_shot) then mt_credit := 0;
      mt_inflight := 1;
      mt_pre := get_critter_current_ap(who);
      if (tile_num(who) != mt_start) then mt_moved := 1;
      cls := cb_class(get_sfall_arg_at(3),get_sfall_arg_at(5));
      mt_quote := (cls >= CB_C_SHORT and cls <= CB_C_HEAVY);
   end else if (phase == 1 and mt_inflight) then begin
      mt_inflight := 0;
      mt_anchor := tile_num(who);
      mt_walk := 0;
      if (mt_shot or not mt_quote) then mt_credit := 0;
      if (mt_quote) then begin
         if (mt_credit and not mt_moved) then begin
            mt_committed := 1;
            mt_debit_ap := mt_pre;
            call mt_receipt;
         end
         mt_shot := 1;
      end
   end
end

// Apply once, after legal/cover/light/zone calculations. No changes to raw/arg7.
procedure mt_hit(variable who, variable cls, variable hit, variable cover, variable ceiling) begin
   variable tag;
   if (not mt_on or cls < CB_C_SHORT or cls > CB_C_HEAVY or hit <= 2) then return hit;
   tag := mt_prior(who);
   if (tag == 3) then return cb_clip(hit - (2 if cover > 0 else 5),2,hit);
   if (tag == 1 and cover <= 0 and hit < ceiling) then return cb_clip(hit+4,hit,ceiling);
   return hit;
end

