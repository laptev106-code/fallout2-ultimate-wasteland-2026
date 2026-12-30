// Run from project root. Compile in a private, disposable directory.
const fs=require('node:fs'),path=require('node:path'),cp=require('node:child_process'),crypto=require('node:crypto'),assert=require('node:assert/strict')
const hash=b=>crypto.createHash('sha256').update(b).digest('hex')
const name='gl_combat_ballistics.ssl', base='standalone_mods/combat_ballistics/scripts/'+name
const source=fs.readFileSync(base), old=source.toString('latin1')
assert.equal(hash(source),'7c34cac4cba65d2266a12a6c97c653c2fa92f95905fa898be98c92f330b0578c')
let patched=old
function replace(needle,insert) {
 assert.equal(patched.split(needle).length,2,needle)
 patched=patched.replace(needle,()=>insert)
}
function before(needle,insert){replace(needle,insert+needle)}

// Import the two reviewed context diffs, failing on any hunk mismatch.
function diffmerge(rel,pin) {
 const b=fs.readFileSync(path.resolve(__dirname,rel))
 assert.equal(hash(b),pin)
 const chunks=b.toString('utf8').replace(/\r\n/g,'\n').split(/^@@ .*@@.*\n/m).slice(1)
 assert.equal(chunks.length,rel.includes('AI-A')?2:7)
 for(const h of chunks){
   const lines=h.replace(/\n$/,'').split('\n')
   const side=sign=>lines.filter(l=>l[0]===sign||l[0]===' ').map(l=>l.slice(1)).join('\n')
   const a=side('-'),b=side('+')
   replace(a,b)
 }
}
diffmerge('../AI-A.patch','5e3d29e68aba0807176ede8bd351fad69c457cb2f3e80a56f4aadfcead07ec96')
const ag=fs.readFileSync(path.resolve(__dirname,'../../V32_Night_Dot/candidate_antigravity_p2/gl_combat_ballistics.ssl'))
assert.equal(hash(ag),'5fd4986c6186842eb42e214b059fae5f5aba06062144a163356bf1377e498908')
const ags=ag.toString('latin1').replace(/\r\n/g,'\n')
replace('variable night_on := 0, night_quote_pen := 0;',ags.match(/^variable night_on := .*;$/m)[0])
const span=(t,l,r)=>t.slice(t.indexOf(l),t.indexOf(r,t.indexOf(l)))
replace(span(old,'procedure night_init begin','procedure night_exempt('),span(ags,'procedure night_ini_ints(','procedure night_exempt('))
before('procedure v32_scope_delta(variable d, variable w_perk, variable melee_mode, variable p, variable blind) begin',fs.readFileSync(path.join(__dirname,'launcher.inc'),'ascii'))
before('    if (f193_cqb and f193_apply and bodypart', '    if (not cls and joint_launcher(attacker,target,w,atk_type,bodypart,capped_hit,raw_hit,night_pen)) then return;\n')
diffmerge('../movement/motion.patch','c1d2685799ef902bce13c5550300d205b6291b39c3d2edc6c358dabd7b10e293')
replace('register_hook_proc(HOOK_CALCAPCOST,mt_price);','register_hook_proc_spec(HOOK_CALCAPCOST,mt_price);')
before('   if (not lof3_can_step(comp)) then return;', '   // Do not discard an earned first-shot discount for an optional sidestep.\n   if (mt_on and mt_actor == comp and mt_credit) then return;\n')
replace('// PLAYTEST-MOVE. Local only.', '// PLAYTEST-MOVE. Gameplay test.')
replace(span(patched,'// PLAYTEST-MOVE. Gameplay test.', 'procedure cb_attack_phase begin'),fs.readFileSync(path.join(__dirname,'move.inc'),'ascii'))
const work=fs.mkdtempSync(path.join(__dirname,'compile_'))
const buffer=Buffer.from(patched,'latin1')
try {
 let compiled
 const build=(bytes)=>{
  fs.writeFileSync(path.join(work,name),bytes)
  cp.execFileSync(path.resolve('tools/compile.exe'),['-p','-q','-s','-O2','-I'+path.relative(work,path.resolve('tools/headers')),name,'-o','test.int'],{cwd:work,windowsHide:true})
  const result=fs.readFileSync(path.join(work,'test.int'))
  fs.unlinkSync(path.join(work,'test.int'))
  compiled=result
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
 fs.writeFileSync(path.join(__dirname,'joint.patch'),delta)
 const pins={source:hash(source),baseline,candidate_source:hash(buffer),candidate,patch:hash(Buffer.from(delta))}

 const zlib=require('node:zlib'),live='E:/Games/Fallout2_Ultimate/Fallout2_Gameplay',read=fs.readFileSync
 const overlay=path.join(__dirname,'overlay','mods')
 const original=read(live+'/mods/combat_ballistics.dat'),settings=read(live+'/mods/combat_ballistics.ini')
 assert.equal(hash(original),'359e63b29ff2cd0c43a39a4446f8005a1b21031ba572372caecb66d6dbe0e7ab')
 assert.equal(hash(settings),'6fd292e8a45ceec54652c0b3d75da857d022d554000d370eabbc2c139780609d')
function parseDat(b){
 const total=b.readUInt32LE(b.length-4),tree=b.readUInt32LE(b.length-8);assert.strictEqual(total,b.length);let q=b.length-8-tree;const count=b.readUInt32LE(q);q+=4;let records=[];
 for(let i=0;i<count;i++){let len=b.readUInt32LE(q);q+=4;let name=b.subarray(q,q+len);q+=len;let flag=b[q++],size=b.readUInt32LE(q),packed=b.readUInt32LE(q+4),start=b.readUInt32LE(q+8);q+=12;let bytes=b.subarray(start,start+packed);let plain=flag?zlib.inflateSync(bytes):bytes;assert.strictEqual(plain.length,size);records.push({name,flag,plain,bytes});}
 assert.strictEqual(q,b.length-8);return records;
}
function u32(x){const b=Buffer.alloc(4);b.writeUInt32LE(x);return b;}
function packDat(recs){let chunks=[],directory=[u32(recs.length)],off=0;for(const r of recs){chunks.push(r.bytes);directory.push(u32(r.name.length),r.name,Buffer.from([r.flag]),u32(r.plain.length),u32(r.bytes.length),u32(off));off+=r.bytes.length;}const dir=Buffer.concat(directory);return Buffer.concat([...chunks,dir,u32(dir.length),u32(off+dir.length+8)]);}
const before=parseDat(original);assert.strictEqual(before.length,17);
const recs=before.map(r=>r.name.toString('latin1').toLowerCase().replace(/\\/g,'/')==='scripts/gl_combat_ballistics.int'?{...r,plain:compiled,bytes:r.flag?zlib.deflateSync(compiled):compiled}:r);
assert.strictEqual(recs.filter((r,i)=>r!==before[i]).length,1);const dat=packDat(recs);const after=parseDat(dat);
for(let i=0;i<before.length;i++){assert(after[i].name.equals(before[i].name)); if(recs[i]===before[i]){assert(after[i].plain.equals(before[i].plain));assert(after[i].bytes.equals(before[i].bytes));}else assert(after[i].plain.equals(compiled));}

 assert.equal(hash(before[recs.findIndex((r,i)=>r!==before[i])].plain),baseline)
 const ini=Buffer.concat([settings,Buffer.from('\r\n[PlaytestMove]\r\n; UWE 1.1.3 gameplay test. Set 0 to disable shot credit and movement effects.\r\nEnabled=1\r\n')])
 fs.mkdirSync(overlay,{recursive:true})
 fs.writeFileSync(path.join(overlay,'combat_ballistics.dat'),dat)
 fs.writeFileSync(path.join(overlay,'combat_ballistics.ini'),ini)
 pins.dat=hash(dat);pins.ini=hash(ini)
 fs.writeFileSync(path.join(__dirname,'compile.json'),JSON.stringify(pins,null,2)+'\n')
 fs.writeFileSync(path.join(__dirname,name),buffer)
 console.log(pins)
} finally {
 for(const entry of fs.readdirSync(work)){
  const file=path.join(work,entry)
  if(fs.lstatSync(file).isFile())fs.unlinkSync(file)
 }
 fs.rmdirSync(work)
}