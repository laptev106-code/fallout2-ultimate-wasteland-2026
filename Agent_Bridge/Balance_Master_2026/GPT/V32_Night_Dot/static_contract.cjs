'use strict';
const fs=require('fs'),crypto=require('crypto'),path=require('path'),assert=require('assert');
const root='E:/FALLOUT Ult pjt',live='E:/Games/Fallout2_Ultimate/Fallout2_Gameplay',out=__dirname,cand=path.join(out,'candidate');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex'),read=f=>fs.readFileSync(f),txt=f=>read(f).toString('latin1').replace(/\r\n/g,'\n');
const old=txt(root+'/standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl'),neo=txt(path.join(cand,'gl_combat_ballistics.ssl')),pins=JSON.parse(read(path.join(out,'candidate_pins.json')));
for(const [k,f] of Object.entries({ssl:'gl_combat_ballistics.ssl',int:'gl_combat_ballistics.int',dat:'combat_ballistics.dat',ini:'combat_ballistics.ini'})){assert.strictEqual(sha(read(path.join(cand,f))),pins[k]);}
const section=(s,start,end)=>{let a=s.indexOf(start),b=s.indexOf(end,a+start.length);assert(a>=0&&b>a);return s.slice(a,b).trimEnd();};
assert.strictEqual(section(old,'procedure v32_light_penalty(variable target','procedure v32_scope_delta'),section(neo,'procedure v32_light_penalty(variable target','// FIX-198-NIGHT'));
assert.strictEqual(section(old,'procedure v32_scope_delta(variable d','procedure tohit_cover_handler begin'),section(neo,'procedure v32_scope_delta(variable d','procedure tohit_cover_handler begin'));
assert(neo.includes('uncapped := raw_hit + near_mod - arm_mod - night_pen;'));
assert(neo.includes('call v32_compute_tohit(attacker, target, src_tile, t_tile, d, w, pid, cls, zone, atk_type, ranged_mode, arm_mod, cover_pen, raw_hit, capped_hit, near_mod, anatomy);'));
assert(neo.includes('night_quote_pen == night_penalty(actor,victim,w,hitmode)'));
assert(neo.includes('night_base := raw_hit - night_pen - cover_pen;'));
assert(neo.includes('cb_clip(night_base,-100,95) if night_n else v32_min(night_base,95)'));
assert(neo.includes('sid := get_object_data(who, OBJ_DATA_SCRIPT_INDEX)'));
assert.strictEqual(pins.members.length,17);assert.strictEqual(pins.members.filter(m=>m.changed).length,1);assert(pins.members.find(m=>m.changed).name.toLowerCase().endsWith('gl_combat_ballistics.int'));
const oldIni=read(live+'/mods/combat_ballistics.ini'),newIni=read(path.join(cand,'combat_ballistics.ini'));assert(newIni.subarray(0,oldIni.length).equals(oldIni));assert(newIni.toString('latin1').endsWith('Enabled=1\r\n'));
const exe=read(live+'/fallout2.exe'),e=exe.readUInt32LE(0x3c),base=exe.readUInt32LE(e+52),n=exe.readUInt16LE(e+6),oh=exe.readUInt16LE(e+20);
function fromVA(addr){for(let i=0;i<n;i++){let h=e+24+oh+i*40,va=exe.readUInt32LE(h+12),size=exe.readUInt32LE(h+16),rp=exe.readUInt32LE(h+20),rva=addr-base;if(va<=rva&&rva<va+size)return exe.readUInt32LE(rp+rva-va);}throw Error('not in image');}
for(const [a,s] of [[0x47A9C4,0x1F7CC085],[0x47A9CF,0xFA81167C],[0x47A9DF,0x9490848B]])assert.strictEqual(fromVA(a),s);
console.log('PASS candidate hash + 17-member pin, identical V32 light/aimed maths and hero dispatch, original INI prefix, exact executable signature, corrected unclassified/AI quote contract.');
