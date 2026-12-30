'use strict';
const fs=require('fs'), path=require('path'), crypto=require('crypto'), zlib=require('zlib'), cp=require('child_process'), assert=require('assert');
const root='E:/FALLOUT Ult pjt', live='E:/Games/Fallout2_Ultimate/Fallout2_Gameplay', out=__dirname, cand=path.join(out,'candidate'), overlay=path.join(out,'overlay','mods');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const read=f=>fs.readFileSync(f);
const input={ssl:sha(read(root+'/standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl')),dat:sha(read(live+'/mods/combat_ballistics.dat')),ini:sha(read(live+'/mods/combat_ballistics.ini')),exe:sha(read(live+'/fallout2.exe')),ddraw:sha(read(live+'/ddraw.dll'))};
assert.strictEqual(input.ssl,'b67eddb7f74d29f39926fac650c1396be95b40e8410851f43f3edc316545fb6d');
assert.strictEqual(input.dat,'9a226f3fbd790f9d1dd920598ad1fc8372da92fe9940bc279564636b507ef416');
assert.strictEqual(input.ini,'4b9a016f39cfa7370a270e0f38dd41453fa81f32419af227f7f211e35548aec0');
assert.strictEqual(input.exe,'b3b100fd6fe447bd187604ebb516edfbde767340c3695d22327227d33cac80ae');
assert.strictEqual(input.ddraw,'6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22');
fs.mkdirSync(cand,{recursive:true});fs.mkdirSync(overlay,{recursive:true});
let source=read(root+'/standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl').toString('latin1');
const newline=source.includes('\r\n')?'\r\n':'\n';
source=source.replace(/\r\n/g,'\n'); // source is ASCII/Latin1; preserve original line style
function rep(a,b){assert.strictEqual(source.split(a).length,2,'nonunique/missing edit '+a.slice(0,200));source=source.replace(a,()=>b);}
rep('variable cfg_debug := 0;', 'variable cfg_debug := 0;\nvariable night_on := 0, night_quote_pen := 0;\nprocedure night_penalty(variable attacker, variable target, variable w, variable atk_type);');
rep('procedure v32_scope_delta(variable d, variable w_perk, variable melee_mode, variable p, variable blind) begin',
// No x86 code patch. The three signatures are pinned against the local 1998 executable.
'// FIX-198-NIGHT: add only the missing NPC light component; never alter hero R2.\n'+
'procedure night_init begin\n'+
'   night_on := 0;\n'+
'   if (cb_ini("NightFairness|Enabled") != 1) then return;\n'+
'   if (read_int(0x47A9C4) != 0x1F7CC085 or read_int(0x47A9CF) != 0xFA81167C or read_int(0x47A9DF) != 0x9490848B) then begin\n'+
'      if (cfg_debug) then debug_msg("FIX-198-NIGHT: unknown executable, disabled");\n'+
'      return;\n'+
'   end\n'+
'   night_on := 1;\n'+
'end\n\n'+
'procedure night_exempt(variable who) begin\n'+
'   variable kt := critter_kill_type(who), sid;\n'+
'   if (kt == KILL_TYPE_robot_kills or get_proto_data(obj_pid(who), PROTO_CR_BODY_TYPE) == CR_BODY_ROBOTIC) then return 1;\n'+
'   // Narrow design allowlist: natural low-light specialists, not all nonhumans.\n'+
'   if (kt == KILL_TYPE_rat_kills or kt == KILL_TYPE_dog_kills or kt == KILL_TYPE_radscorpion_kills or kt == KILL_TYPE_deathclaw_kills) then return 1;\n'+
'   if (kt == KILL_TYPE_men_kills or kt == KILL_TYPE_women_kills or kt == KILL_TYPE_children_kills) then begin\n'+
'      sid := get_object_data(who, OBJ_DATA_SCRIPT_INDEX); // raw zero-based scripts.lst index, not object script-instance ID\n'+
'      return (sid == 106 or sid == 108 or sid == 584 or sid == 586 or sid == 817 or sid == 818);\n'+
'   end\n'+
'   return 0;\n'+
'end\n\n'+
'procedure night_penalty(variable attacker, variable target, variable w, variable atk_type) begin\n'+
'   variable elev, t_tile, amb, lit, rank, wp;\n'+
'   if (not night_on or is_loading_game or attacker == dude_obj or dude_obj != real_dude_obj) then return 0;\n'+
'   if (attacker <= 0 or target <= 0 or attacker == target) then return 0;\n'+
'   if (obj_type(attacker) != OBJ_TYPE_CRITTER or obj_type(target) != OBJ_TYPE_CRITTER) then return 0;\n'+
'   if (is_critter_dead(attacker) or is_critter_dead(target) or elevation(attacker) != elevation(target)) then return 0;\n'+
'   if (atk_type < 0 or atk_type > ATKTYPE_PIERCINGKICK or atk_type == ATKTYPE_LWEP_RELOAD or atk_type == ATKTYPE_RWEP_RELOAD) then return 0;\n'+
'   elev := elevation(target); t_tile := tile_num(target);\n'+
'   if (elev < 0 or elev > 2 or t_tile < 0 or t_tile >= 40000) then return 0;\n'+
'   if (w > 0 and obj_type(w) == OBJ_TYPE_ITEM and obj_item_subtype(w) == item_type_weapon) then begin\n'+
'      wp := get_proto_data(obj_pid(w), PROTO_WP_PERK);\n'+
'      if (wp == PERK_weapon_night_sight) then return 0;\n'+
'   end\n'+
'   if (night_exempt(attacker)) then return 0;\n'+
'   // Engine ambient already includes the hero perk. At saturation with rank 1\n'+
'   // the physical ambient >= 52429, so unassisted shooters have no light penalty.\n'+
'   amb := cb_clip(get_light_level, 16384, 65536);\n'+
'   rank := cb_clip(has_trait(TRAIT_PERK, dude_obj, PERK_night_vision), 0, 1);\n'+
'   amb := cb_clip(amb - 13107 * rank, 16384, 65536);\n'+
'   if (lof3_party(attacker)) then begin\n'+
'      rank := cb_clip(has_trait(TRAIT_PERK, attacker, PERK_night_vision), 0, 1);\n'+
'      amb := cb_clip(amb + 13107 * rank, 16384, 65536);\n'+
'   end\n'+
'   // True tile before clipping; native visible light subtracts hero self-light\n'+
'   // only at the hero target, preserving independent lights on that tile.\n'+
'   if (target == dude_obj) then begin\n'+
'      lit := read_int(0x59E994 + (elev * 40000 + t_tile) * 4);\n'+
'      lit := lit - get_object_data(dude_obj, OBJ_DATA_LIGHT_INTENSITY);\n'+
'   end else lit := sfall_func2("tile_light", elev, t_tile);\n'+
'   lit := cb_clip(v32_max(amb, lit), 0, 65536);\n'+
'   if (lit <= 26214) then return 40;\n'+
'   if (lit <= 39321) then return 25;\n'+
'   if (lit <= 52428) then return 10;\n'+
'   return 0;\n'+
'end\n\n'+
'// Contract with the only recognized near-range EcCo modifier. Never invent a delta.\n'+
'procedure night_near(variable attacker, variable target, variable w) begin\n'+
'   variable pid;\n'+
'   if (w <= 0 or obj_type(w) != OBJ_TYPE_ITEM or obj_item_subtype(w) != item_type_weapon) then return 0;\n'+
'   if (tile_distance_objs(attacker, target) > 1) then return 0;\n'+
'   pid := obj_pid(w);\n'+
'   if (is_in_array(get_proto_data(pid, PROTO_WP_ANIM), cb_pb_anims) and not is_in_array(pid, cb_pb_exclude)) then return cb_pb_npc;\n'+
'   return 0;\n'+
'end\n\n'+
'procedure night_contract(variable arg0, variable raw, variable near) begin\n'+
'   variable prior := sfall_func0("get_sfall_return"), expected;\n'+
'   if (prior > 0 and sfall_func1("get_sfall_return",0) != arg0) then return 0;\n'+
'   expected := v32_min(raw,95);\n'+
'   if (near) then expected := cb_clip(raw+near,-100,95);\n'+
'   return (arg0 == expected);\n'+
'end\n\n'+
'procedure v32_scope_delta(variable d, variable w_perk, variable melee_mode, variable p, variable blind) begin');
rep('variable t_tile, centers, d, w, pid := 0, cls, ranged_mode := 0, cover_pen, near_mod := 0;',
'variable t_tile, centers, d, w, pid := 0, cls, ranged_mode := 0, cover_pen, near_mod := 0;\n   variable night_pen := 0, night_n := 0, night_base := 0;');
rep('   if (not use_dist or not attacker or not target or attacker == -1 or target == -1 or src_tile < 0 or src_tile >= 40000) then return;',
'   // AI no-range probes need the same missing component, but no geometry/cover.\n'+
'   if (not use_dist) then begin\n'+
'      if (night_on and attacker > 0 and target > 0 and attacker != dude_obj and attacker != target and bodypart >= 0 and bodypart <= BODY_UNCALLED and src_tile >= 0 and src_tile < 40000 and obj_type(attacker) == OBJ_TYPE_CRITTER and obj_type(target) == OBJ_TYPE_CRITTER) then begin\n'+
'         if (night_contract(capped_hit, raw_hit, 0)) then begin\n'+
'            night_pen := night_penalty(attacker,target,cb_hand(attacker,atk_type),atk_type);\n'+
'            if (night_pen > 0) then begin\n'+
'               night_base := raw_hit - night_pen;\n'+
'               new_hit := v32_min(night_base,95); // negative raw never becomes a positive quote\n'+
'               set_sfall_return(new_hit); set_sfall_arg(0,new_hit); set_sfall_arg(7,night_base);\n'+
'            end\n'+
'         end\n'+
'      end\n'+
'      return;\n'+
'   end\n'+
'   if (not attacker or not target or attacker == -1 or target == -1 or src_tile < 0 or src_tile >= 40000) then return;');
rep('    cls := cb_class(w, atk_type);\n     cover_pen :=',
'    cls := cb_class(w, atk_type);\n    if (bodypart >= 0 and bodypart <= BODY_UNCALLED) then night_pen := night_penalty(attacker,target,w,atk_type);\n     cover_pen :=');
rep('new_hit := f193_hit(attacker,cb_clip(raw_hit,0,95),cq,cd);\n       if (new_hit != capped_hit) then begin set_sfall_return(new_hit); set_sfall_arg(0,new_hit); end',
'new_hit := f193_hit(attacker,cb_clip(raw_hit-night_pen,0,95),cq,cd);\n       if (new_hit != capped_hit or night_pen > 0) then begin\n          set_sfall_return(new_hit); set_sfall_arg(0,new_hit);\n          if (night_pen > 0) then set_sfall_arg(7,raw_hit-night_pen);\n       end');
rep('      // Unclassified/area/spray: preserve the old FIX-185 calculation exactly,',
'      // Unclassified/area/spray: a known native/EcCo raw pair admits the missing\n'+
'      // light component without new aimed curves. Unknown upstream falls through.\n'+
'      if (night_pen > 0 and bodypart >= 0 and bodypart <= BODY_UNCALLED and attacker != target) then begin\n'+
'         night_n := night_near(attacker,target,w);\n'+
'         if (night_contract(capped_hit,raw_hit,night_n)) then begin\n'+
'            night_base := raw_hit + night_n - night_pen;\n'+
'            new_hit := cb_clip(night_base,-100,95) if night_n else v32_min(night_base,95);\n'+
'            if (cover_pen > 0) then begin\n'+
'               if (cv2_algo == 2) then begin\n'+
'                  // Keep the original CoverV2 eligibility, even when near differs.\n'+
'                  if (capped_hit > 0 and capped_hit == cb_clip(raw_hit,0,95) and new_hit > 0) then begin\n'+
'                     new_hit := cv2_chance(new_hit,cover_pen,bodypart);\n'+
'                     call cv2_log(src_tile,t_tile, v32_min(night_base,95),new_hit,bodypart);\n'+
'                  end\n'+
'               end else begin\n'+
'                  // Legacy FIX-185 is exactly clamp(raw-cover), without EcCo near.\n'+
'                  night_base := raw_hit - night_pen - cover_pen;\n'+
'                  new_hit := cb_clip(night_base,0,95);\n'+
'               end\n'+
'            end\n'+
'            set_sfall_return(new_hit); set_sfall_arg(0,new_hit); set_sfall_arg(7,night_base);\n'+
'            return;\n'+
'         end\n'+
'      end\n'+
'      // Unclassified/area/spray: preserve the old FIX-185 calculation exactly,');
rep('   uncapped := raw_hit + near_mod - arm_mod;', '   uncapped := raw_hit + near_mod - arm_mod - night_pen;');
rep('variable d, variable base, variable cover, variable maxhit) begin\n   if (not cb_called', 'variable d, variable base, variable cover, variable maxhit, variable npen) begin\n   if (not cb_called');
rep('   cb_quote_base := base;\n   cb_quote_cover', '   cb_quote_base := base;\n   night_quote_pen := npen;\n   cb_quote_cover');
rep('       cover == cb_quote_cover and maxhit == cb_quote_cap and cb_quote_ap == get_critter_current_ap(actor) and', '       cover == cb_quote_cover and maxhit == cb_quote_cap and cb_quote_ap == get_critter_current_ap(actor) and\n       night_quote_pen == night_penalty(actor,victim,w,hitmode) and');
rep('uncapped - cb_body_mod(bodypart, ranged_mode), cover_pen, cap);','uncapped - cb_body_mod(bodypart, ranged_mode), cover_pen, cap, night_pen);');
rep('      f196_active := (f196_bonus != 0 or f196_floor > 0);','      if (night_pen > 0) then f196_floor := v32_max(0, f196_floor - night_pen);\n      f196_active := (f196_bonus != 0 or f196_floor > 0);');
rep('       if (active_aim or arm_mod or f196_active) then begin','       if (active_aim or arm_mod or f196_active or night_pen > 0) then begin');
rep('        if (new_hit == capped_hit and (not (active_aim or arm_mod or f196_active) or uncapped == raw_hit)) then return;','        if (night_pen == 0 and new_hit == capped_hit and (not (active_aim or arm_mod or f196_active) or uncapped == raw_hit)) then return;');
rep('       if ((active_aim or arm_mod or f196_active) and uncapped != raw_hit) then set_sfall_arg(7, uncapped);','       if ((active_aim or arm_mod or f196_active or night_pen > 0) and uncapped != raw_hit) then set_sfall_arg(7, uncapped);');
rep('   if (not active_aim and not arm_mod and not f196_active and cover_pen <= 0) then return;','   if (not active_aim and not arm_mod and not f196_active and cover_pen <= 0 and night_pen == 0) then return;');
rep('      if (val >= 0) then cfg_debug := val;\n','      if (val >= 0) then cfg_debug := val;\n      call night_init;\n');
rep('or f193_cqb or f196_on or v32_on) then begin','or f193_cqb or f196_on or v32_on or night_on) then begin');
const ssl=path.join(cand,'gl_combat_ballistics.ssl'), int=path.join(cand,'gl_combat_ballistics.int');
fs.writeFileSync(ssl,Buffer.from(source.replace(/\n/g,newline),'latin1'));
// The compiler runs with the established include directory and emits only the absolute candidate INT.
const result=cp.spawnSync(root+'/tools/compile.exe',['-p','-q','-s','-I'+root+'/tools/headers','-O2',path.basename(ssl)],{cwd:cand,encoding:'utf8', windowsHide:true});
fs.writeFileSync(path.join(out,'compile.log'),String(result.stdout||'')+String(result.stderr||'')+'\nexit='+result.status+'\n');
if(result.error)throw result.error; assert.strictEqual(result.status,0,'compile failed; see compile.log');
assert(fs.existsSync(int));const compiled=read(int); assert(compiled.length>0);
function parseDat(b){
 const total=b.readUInt32LE(b.length-4),tree=b.readUInt32LE(b.length-8);assert.strictEqual(total,b.length);let q=b.length-8-tree;const count=b.readUInt32LE(q);q+=4;let records=[];
 for(let i=0;i<count;i++){let len=b.readUInt32LE(q);q+=4;let name=b.subarray(q,q+len);q+=len;let flag=b[q++],size=b.readUInt32LE(q),packed=b.readUInt32LE(q+4),start=b.readUInt32LE(q+8);q+=12;let bytes=b.subarray(start,start+packed);let plain=flag?zlib.inflateSync(bytes):bytes;assert.strictEqual(plain.length,size);records.push({name,flag,plain,bytes});}
 assert.strictEqual(q,b.length-8);return records;
}
function u32(x){const b=Buffer.alloc(4);b.writeUInt32LE(x);return b;}
function packDat(recs){let chunks=[],directory=[u32(recs.length)],off=0;for(const r of recs){chunks.push(r.bytes);directory.push(u32(r.name.length),r.name,Buffer.from([r.flag]),u32(r.plain.length),u32(r.bytes.length),u32(off));off+=r.bytes.length;}const dir=Buffer.concat(directory);return Buffer.concat([...chunks,dir,u32(dir.length),u32(off+dir.length+8)]);}
const before=parseDat(read(live+'/mods/combat_ballistics.dat'));assert.strictEqual(before.length,17);
const recs=before.map(r=>r.name.toString('latin1').toLowerCase().replace(/\\/g,'/')==='scripts/gl_combat_ballistics.int'?{...r,plain:compiled,bytes:r.flag?zlib.deflateSync(compiled):compiled}:r);
assert.strictEqual(recs.filter((r,i)=>r!==before[i]).length,1);const dat=packDat(recs);const after=parseDat(dat);
for(let i=0;i<before.length;i++){assert(after[i].name.equals(before[i].name)); if(recs[i]===before[i]){assert(after[i].plain.equals(before[i].plain));assert(after[i].bytes.equals(before[i].bytes));}else assert(after[i].plain.equals(compiled));}
const ini=Buffer.concat([read(live+'/mods/combat_ballistics.ini'),Buffer.from('\r\n[NightFairness]\r\n; NPC low-light parity; hero native and V3.2 R2 remain unchanged.\r\nEnabled=1\r\n','ascii')]);
for(const dir of [cand,overlay]){fs.writeFileSync(path.join(dir,'combat_ballistics.dat'),dat);fs.writeFileSync(path.join(dir,'combat_ballistics.ini'),ini);}
const pins={input,ssl:sha(read(ssl)),int:sha(compiled),dat:sha(dat),ini:sha(ini),members:after.map((r,i)=>({name:r.name.toString('latin1'),changed:recs[i]!==before[i],plain:sha(r.plain),packed:sha(r.bytes)}))};
fs.writeFileSync(path.join(out,'candidate_pins.json'),JSON.stringify(pins,null,2)+'\n');
console.log(JSON.stringify({input,ssl:pins.ssl,int:pins.int,dat:pins.dat,ini:pins.ini,members:after.length},null,2));
