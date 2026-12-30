// Static checks plus focused JS emulation of pure decisions; no engine.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto')
const read=(n)=>fs.readFileSync(path.resolve(__dirname,n),'latin1').replace(/\r\n/g,'\n')
const hash=b=>crypto.createHash('sha256').update(b).digest('hex')
const pins=JSON.parse(read('compile.json'))
const ssl=fs.existsSync(path.join(__dirname,'gl_combat_ballistics.ssl'))?read('gl_combat_ballistics.ssl'):fs.readFileSync('standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl','latin1')
assert.equal(hash(Buffer.from(ssl,'latin1')),pins.candidate_source)
const prev=read('../../V32_Night_Dot/candidate/gl_combat_ballistics.ssl')
const section=(s,l,r)=>s.slice(s.indexOf(l),s.indexOf(r,s.indexOf(l)))
const move=read('move.inc').replace('Local only.', 'Gameplay test.')
assert(ssl.includes(move))
assert(ssl.includes('if (mt_on and mt_actor == comp and mt_credit) then return;'))
assert(ssl.includes('if (en == comp or not lof3_hostile(en)) then continue;'))
assert(ssl.includes('if (not mt_actor or who != mt_actor or not mt_credit or mt_moved or base < 4) then return;'))
assert.equal(ssl.split('call mt_turn(').length,2)
assert.equal(ssl.split('register_hook_proc_spec(HOOK_CALCAPCOST,mt_price)').length,2)
assert.equal(ssl.split('register_hook_proc_spec(HOOK_TOHIT,').length,2)
assert.equal(ssl.split('new_hit := mt_hit(').length,4)
function procs(s){return Object.fromEntries([...s.matchAll(/^procedure ((?:v32_|r2_)\w+)(?:\([^\n]*?\))? begin\n.*?^end *$/gms)].map(m=>[m[1],m[0]]))}
const a=procs(prev),b=procs(ssl.replace(/^ +if \(mt_on\) then new_hit := mt_hit\([^\n]+\n/gm,''))
assert.deepEqual(Object.keys(b),Object.keys(a));for(const k in a) assert.equal(a[k]===b[k],true,k)
console.log('R2 unchanged except motion calls',Object.keys(a).length)
assert(ssl.includes(read('launcher.inc')))
function body(n){const l='procedure '+n+'('; const pos=ssl.indexOf(l);assert(pos>0);return ssl.slice(pos,ssl.indexOf('\nend',pos)+4)}
const text=['night_contract','night_grenade_override','joint_launcher'].map(body).join('\n')
const js=text.replace(/\/\/[^\n]*/g,'').replace(/procedure (\w+)(\([^)]*\)) begin/g,(_,n,x)=>'function '+n+x.replaceAll('variable ','')+' {').replace(/\bvariable\b/g,'let').replaceAll(':=','=').replace(/\bthen\b/g,'').replace(/\bbegin\b/g,'{').replace(/\bend\b/g,'}').replace(/\band\b/g,'&&').replace(/\bor\b/g,'||').replace(/\bnot\b/g,'!')
let ammo=14,dist=1,prior=0,ret=null,rawout=null
const clip=(v,l,h)=>Math.max(l,Math.min(v,h))
const env={night_on:1,night_grn_on:1,dude_obj:1,BODY_UNCALLED:8,ATKTYPE_RWEP2:3,is_loading_game:0,
 elevation:()=>0,tile_distance_objs:()=>dist,obj_pid:x=>x,get_weapon_ammo_pid:()=>ammo,
 obj_type:()=>0,OBJ_TYPE_ITEM:0,item_type_weapon:3,obj_item_subtype:()=>3,
 get_proto_data:w=>w==630?7:w==634?8:10,PROTO_WP_ANIM:57,cb_pb_anims:[7,8,9,10,13],cb_pb_exclude:[385,11,400],
 night_grn_wpns:[25,26,27,79,159,205,421,613,630,634],night_grn_ammo:[14],is_in_array:(v,a)=>a.includes(v),
 cb_pb_hero:-30,cb_pb_npc:-20,cb_clip:clip,v32_min:Math.min,sfall_func0:()=>1,sfall_func1:()=>prior,
 set_sfall_return:x=>ret=x,set_sfall_arg:(i,v)=>{if(!i)assert.equal(v,ret);else {assert.equal(i,7);rawout=v}}}
const calc=Function('env','with(env){'+js+';return joint_launcher}')(env)
let n=0
for(const [pid,round] of [[13,14],[270,14],[630,631],[630,632],[634,631],[634,632]]){
 ammo=round
 for(const actor of [1,2])for(const night of (actor==1?[0]:[0,10,25,40])){
  const near=actor==1?-30:-20
  let last=-100
  for(let raw=-155;raw<=260;raw++){
   const want=clip(raw+near-night,-100,95)
   for(const capped of [Math.min(95,raw),clip(raw+near,-100,95)]){
    prior=capped;ret=rawout=null
    assert.equal(calc(actor,3,pid,2,8,capped,raw,night),1)
    assert.equal(ret,want);assert.equal(rawout,raw+near-night)
    assert(ret>=last);last=ret;n++
   }
  }
 }
}
for(const [w,r,d,on,near,raw,g,prev] of [[13,37,1,1,-20,115,95,95],[13,14,2,1,-20,115,95,95],[13,14,1,0,-20,115,95,95],[630,631,1,1,0,110,95,95],[25,0,1,1,-20,90,90,90],[13,14,1,1,-20,120,95,91],[13,14,1,1,-20,120,88,88]]){
 ammo=r;dist=d;env.night_grn_on=on;env.cb_pb_npc=near;prior=prev;ret=rawout=null
 calc(2,3,w,2,8,g,raw,40);assert.equal(ret,null);assert.equal(rawout,null)
}
console.log('P2 PASS',n,'+7 guard cases; raw 114/115/116 => NPC 54/55/56, daylight 94/95/95')
require('./events.cjs')
assert.equal(hash(fs.readFileSync('standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl')),pins.candidate_source)
require('../../V32_Rev2/verify.cjs')
