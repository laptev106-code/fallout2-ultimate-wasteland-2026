// From project root: node Agent_Bridge/Balance_Master_2026/GPT/Astra_Playtest_20261228/build.cjs
// No writes to game, source, index, launcher or saves.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const hash=b=>crypto.createHash('sha256').update(b).digest('hex')
const name='gl_combat_ballistics.ssl', base='standalone_mods/combat_ballistics/scripts/'+name
const source=fs.readFileSync(base), old=source.toString('latin1')
assert.equal(hash(source),'7c34cac4cba65d2266a12a6c97c653c2fa92f95905fa898be98c92f330b0578c')
const i=old.indexOf('procedure try_companion_sidestep(variable comp) begin'),j=old.indexOf('      blk := obj_blocking_line(dude_obj, tile_num(en)',i)
const k=old.indexOf('      if (en == 0 or en == dude_obj or en == comp)',i)
assert(i>0&&k>i&&j>k)
let patched=old.slice(0,k)+
'      // ASTRA AI-A: conservative gate on existing party sidestep only.\n'+
'      if (en == comp or not lof3_hostile(en)) then continue;\n'+
'      if (elevation(en) != elev or not obj_can_see_obj(dude_obj,en)) then continue;\n'+
'      // A wall or another actor past the companion would still block the shot.\n'+
'      if (obj_blocking_line(comp,tile_num(en),BLOCKING_TYPE_SHOOT) != en) then continue;\n'+
'      // Do not break existing melee contact for a discretionary sidestep.\n'+
'      if (tile_distance_objs(comp,en) <= 1) then continue;\n\n'+old.slice(j)
const mark='         if (cand <= 0 or cand == d_tile) then continue;'
const pos=patched.indexOf(mark,k)
assert(pos>k&&pos<patched.indexOf('         move_to(comp, best_tile',k))
patched=patched.slice(0,pos)+
'         if (cand <= 0 or cand >= 40000 or cand == d_tile or tile_distance(c_tile,cand) != 1) then continue;\n'+
'         if (get_object_ai_data(comp,6) == 0 and tile_distance(d_tile,cand) > 5 and\n'+
'             tile_distance(d_tile,cand) > tile_distance(d_tile,c_tile)) then continue;\n'+
'         if (gun and obj_item_subtype(gun) == item_type_weapon and weapon_attack_mode1(obj_pid(gun)) >= ATTACK_MODE_SINGLE) then begin\n'+
'            if (tile_distance(c_tile,tile_num(en)) <= get_proto_data(obj_pid(gun),PROTO_WP_RANGE_1) and\n'+
'                tile_distance(cand,tile_num(en)) > get_proto_data(obj_pid(gun),PROTO_WP_RANGE_1)) then continue;\n'+
'            if (obj_blocking_line(en,cand,BLOCKING_TYPE_SHOOT)) then continue;\n'+
'         end'+patched.slice(pos+mark.length)
const work=fs.mkdtempSync(path.join(__dirname,'compile_'))
const buffer=Buffer.from(patched,'latin1')
try {
 const build=(bytes)=>{
  fs.writeFileSync(path.join(work,name),bytes)
  cp.execFileSync(path.resolve('tools/compile.exe'),['-p','-q','-s','-O2','-I'+path.relative(work,path.resolve('tools/headers')),name,'-o','test.int'],{cwd:work,windowsHide:true})
  const result=fs.readFileSync(path.join(work,'test.int'))
  fs.unlinkSync(path.join(work,'test.int'))
  return hash(result)
 }
 const baseline=build(source)
 assert.equal(baseline,'ea90c925449f4c4923a8ccdfa0879709ebe563058ac499032bbf2ecf604475b8')
 const candidate=build(buffer)
 assert.notEqual(candidate,baseline)
 let diff=cp.spawnSync('git',['diff','--no-index','--',base,path.relative('.',path.join(work,name)).replaceAll('\\','/')],{encoding:'utf8',windowsHide:true})
 assert.equal(diff.status,1)
 let delta=diff.stdout.replaceAll(path.relative('.',path.join(work,name)).replaceAll('\\','/'),base)
 assert(!delta.includes('\uFFFD')&&!delta.includes('compile_'))
 cp.execFileSync('git',['apply','--check','-'],{input:delta,windowsHide:true})
 fs.writeFileSync(path.join(__dirname,'AI-A.patch'),delta)
 const pins={source:hash(source),baseline,candidate_source:hash(buffer),candidate,patch:hash(Buffer.from(delta))}
 fs.writeFileSync(path.join(__dirname,'compile.json'),JSON.stringify(pins,null,2)+'\n')
 console.log(pins)
} finally {
 for(const entry of fs.readdirSync(work)){
  const file=path.join(work,entry)
  if(fs.lstatSync(file).isFile())fs.unlinkSync(file)
 }
 fs.rmdirSync(work)
}