// ============================================================================
// UWE-Bal-V3 DRAFT (RESEARCH ONLY — NOT INSTALLED, NOT COMPILED IN GAME!)
// Synthesized after independent arbitration of FIX-195/196, AG §9 & GPT uwe_aim_math.h
// Fixes identified in GPT's uwe_aim_math.h:
//   1. Handling applied BEFORE 95 clamp (arg7 is uncapped; preserves mastery value).
//   2. Smooth scope_delta starts near 0/+8 at d=1 (not +44 -> avoids +80pp torso jump).
//   3. KO (DAM_KNOCKED_OUT) removes close-range handling penalty (d<=3) and uses a
//      blended motionless execution floor (d=1..6) instead of absurd 10% point-blank KO.
//   4. Preserves bounded AG difference modifier (ag_a - ag_t, -4..+4) on aimed shots.
//   5. Smooth mastery tail from 210% -> 300% (+0..+6% multiplicative, never flat +8).
//   6. Moderate optical peak (SCOPE 48%, BOZAR 42%, LONG 42% -> 6-10pp gap vs 18pp).
//   7. Explicit guard note for f193_weapon (L827) so AimedNormalBonus stays active.
//   8. Separate cb_beast_aimable() draft for MULTIHEX (-10 eyes only, 0 arms/legs).
//
// Caller owns: hook guards (EcCo/AG-01), verified arg7, legality, ray, skill,
//              armcap (75 if arm injured else 95), cover_pen, and cb_ai_choose isolation.
// Do NOT replace global cb_eye_limit() blindly — keep it for NPC AI & legacy #55,
// and gate player's f193_weapon() damage bonus on (uw3_e(role, d) > 0) when V3 is active.
// ============================================================================

#define UW3_MELEE 1
#define UW3_THROW 2
#define UW3_HAND  3
#define UW3_SMG   4
#define UW3_BUCK  5
#define UW3_SLUG  6
#define UW3_LONG  7
#define UW3_SCOPE 8
#define UW3_HEAVY 9
#define UW3_BOZAR 10

procedure uw3_min2(variable a, variable b) begin
   if (a < b) then return a;
   return b;
end

procedure uw3_max2(variable a, variable b) begin
   if (a > b) then return a;
   return b;
end

procedure uw3_lerp(variable x, variable a, variable b, variable l, variable r) begin
   return (l * (b - x) + r * (x - a) + (b - a) / 2) / (b - a);
end

// Anchors: 1, 5, 9, 13, 17, 25, 41
procedure uw3_curve(variable d, variable a, variable b, variable c, variable e, variable f, variable g, variable h) begin
   if (d <= 1)  then return a;
   if (d <= 5)  then return uw3_lerp(d, 1, 5, a, b);
   if (d <= 9)  then return uw3_lerp(d, 5, 9, b, c);
   if (d <= 13) then return uw3_lerp(d, 9, 13, c, e);
   if (d <= 17) then return uw3_lerp(d, 13, 17, e, f);
   if (d <= 25) then return uw3_lerp(d, 17, 25, f, g);
   if (d <= 41) then return uw3_lerp(d, 25, 41, g, h);
   return h;
end

// Base eye-shot ceiling curve E(role, d)
procedure uw3_e(variable role, variable d) begin
   if (role == UW3_MELEE) then return uw3_curve(d, 68, 48, 28, 8,  2,  2,  2);
   if (role == UW3_THROW) then return uw3_curve(d, 40, 30, 15, 6,  2,  2,  2);
   if (role == UW3_HAND)  then return uw3_curve(d, 58, 40, 24, 12, 6,  2,  2);
   if (role == UW3_SMG)   then return uw3_curve(d, 50, 34, 19, 9,  4,  2,  2);
   if (role == UW3_BUCK)  then return uw3_curve(d, 40, 24, 9,  3,  2,  2,  2);
   if (role == UW3_SLUG)  then return uw3_curve(d, 46, 38, 28, 19, 11, 4,  2);
   if (role == UW3_LONG)  then return uw3_curve(d, 28, 40, 42, 37, 29, 14, 3);
   if (role == UW3_SCOPE) then return uw3_curve(d, 14, 28, 42, 48, 48, 36, 10);
   if (role == UW3_HEAVY) then return uw3_curve(d, 18, 28, 33, 29, 21, 10, 2);
   if (role == UW3_BOZAR) then return uw3_curve(d, 10, 22, 34, 42, 42, 28, 6);
   return 0;
end

// Motionless KO (DAM_KNOCKED_OUT) execution eye ceiling at d=1
procedure uw3_ko_exec(variable role) begin
   if (role == UW3_MELEE) then return 82;
   if (role == UW3_THROW) then return 58;
   if (role == UW3_HAND)  then return 76;
   if (role == UW3_SMG)   then return 68;
   if (role == UW3_BUCK)  then return 64;
   if (role == UW3_SLUG)  then return 68;
   if (role == UW3_LONG)  then return 66;
   if (role == UW3_SCOPE) then return 58;
   if (role == UW3_HEAVY) then return 56;
   if (role == UW3_BOZAR) then return 52;
   return 0;
end

// Smooth replacement for vanilla PERK_weapon_scope_range step jump (d=7 -> d=8: -60 -> +64)
// Ramps from 8*max(0, peff-7) at d=1 to 8*peff at d=16 (avoids GPT's +80pp torso jump at d=1)
procedure uw3_scope_delta(variable d, variable peff, variable blind) begin
   variable native_r, base_low, target, ramp, smooth_r;
   if (d < 8) then native_r := -4 * (d + 8);
   else native_r := uw3_min2(8 * peff, 4 * (5 * (peff - 2) - d));
   base_low := 8 * uw3_max2(0, peff - 7);
   target := uw3_min2(8 * peff, 4 * (5 * (peff - 2) - d));
   if (d <= 16) then begin
      ramp := base_low + ((8 * peff - base_low) * (d - 1) + 7) / 15;
      smooth_r := uw3_min2(target, ramp);
   end else begin
      smooth_r := target;
   end
   if (blind) then begin
      if (native_r < 0) then native_r := native_r * 3;
      if (smooth_r < 0) then smooth_r := smooth_r * 3;
   end
   return smooth_r - native_r;
end

// 0 = standing, 1 = KD (DAM_KNOCKED_DOWN), 2 = KO (DAM_KNOCKED_OUT)
// Caller verifies not is_critter_dead(target).
procedure uw3_tier(variable fl) begin
   if (fl bwand DAM_KNOCKED_OUT) then return 2;
   if (fl bwand DAM_KNOCKED_DOWN) then return 1;
   return 0;
end

// Optional beast aimed-shot filter (do NOT widen cb_organic!)
// Returns extra toHit modifier for MULTIHEX targets: -10 Eyes, 0 Head/Arms/Legs/Torso.
// Excludes Horrigan (PID 483) and CFLG_NOLIMBS / CFLG_INVULN.
procedure uw3_multihex_mod(variable target, variable zone) begin
   variable idx := obj_pid(target) bwand 0x00FFFFFF;
   if (idx == 483) then return 0;
   if (get_proto_data(obj_pid(target), PROTO_CR_FLAGS) bwand (CFLG_NOLIMBS bwor CFLG_INVULN)) then return 0;
   if (not (get_flags(target) bwand FLAG_MULTIHEX)) then return 0;
   if (zone == BODY_HIT_EYES) then return -10;
   return 0;
end

// Main player quote function (prototype for isolated QA test).
// raw = verified arg7 + scope_delta (if perk==64) - cb_arm_penalty (once)
// ag_diff = ag_attacker - ag_target (used for aimed shots only)
procedure uw3_quote(variable role, variable d, variable sk, variable pe, variable ag_diff, variable tier, variable zone, variable raw, variable armcap, variable cover_pen) begin
   variable torso, h1 := 0, h, e, q, tail_pct := 0, extra := 0, cap := 95, ko_floor := 0, exec_pt, base, result;
   torso := (zone == BODY_UNCALLED or zone == BODY_HIT_TORSO);

   if (role == UW3_LONG)  then h1 := 4 if torso else 10;
   if (role == UW3_SCOPE) then h1 := 10 if torso else 18;
   if (role == UW3_HEAVY) then h1 := 12 if torso else 22;
   if (role == UW3_BOZAR) then h1 := 14 if torso else 24;

   // KO removes close-range handling clumsiness on motionless target at d<=3
   if (tier == 2 and d <= 3) then h := 0;
   else h := (h1 * cb_clip(5 - d, 0, 4)) / 4;

   if (torso) then begin
      result := cb_clip(raw - h, 0, 95);
      return cv2_chance(result, cover_pen, zone);
   end

   // Aimed shots: keep bounded AG difference, normalize engine +40 for KD down to +16
   raw := raw + cb_clip(ag_diff, -4, 4);
   if (tier == 1) then raw := raw - 24;

   e := uw3_e(role, d);
   q := 50 + ((sk - 90) * 5) / 12;
   if (role != UW3_MELEE) then q := q + 2 * (pe - 8);
   q := cb_clip(q, 40, 100);
   if (sk > 210) then tail_pct := cb_clip((sk - 210) / 15, 0, 6);

   if (tier == 1) then extra := uw3_min2(10, e / 3);
   if (tier == 2) then begin
      extra := uw3_min2(22, (2 * e) / 3);
      exec_pt := uw3_ko_exec(role);
      if (d <= 6) then ko_floor := uw3_lerp(d, 1, 6, exec_pt, uw3_max2(e, exec_pt / 2));
      else ko_floor := uw3_min2(95, e + extra);
   end

   if (zone == BODY_HIT_EYES) then begin
      cap := (e * q) / 100 + extra;
      cap := (cap * (100 + tail_pct)) / 100;
      if (tier == 2 and ko_floor > cap) then begin
         cap := (ko_floor * cb_clip(q + 20, 65, 100)) / 100;
      end
   end else begin
      base := (2 * e) / 3 + extra;
      if (zone == BODY_HIT_HEAD) then cap := uw3_min2(90, 44 + base);
      else if (zone == BODY_HIT_LEFT_ARM or zone == BODY_HIT_RIGHT_ARM) then cap := uw3_min2(93, 52 + base);
      else if (zone == BODY_HIT_LEFT_LEG or zone == BODY_HIT_RIGHT_LEG) then cap := uw3_min2(95, 56 + base);
      else if (zone == BODY_HIT_GROIN) then cap := uw3_min2(88, 40 + base);
      cap := (cap * (100 + tail_pct)) / 100;
      if (tier == 2 and d <= 3) then begin
         if (zone == BODY_HIT_HEAD) then cap := uw3_max2(cap, 80);
         else cap := uw3_max2(cap, 90);
      end
   end

   // Fix GPT ordering: subtract handling BEFORE final 95 clamp
   result := cb_clip(raw - h, 0, uw3_min2(cap, armcap));
   result := cv2_chance(result, cover_pen, zone);
   if (zone == BODY_HIT_EYES and result < 2) then return 2;
   return result;
end
