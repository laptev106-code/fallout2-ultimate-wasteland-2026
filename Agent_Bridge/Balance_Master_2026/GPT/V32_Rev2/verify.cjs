// Static scalar cross-check, not an execution of INT. Run from repository root.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const ssl=fs.readFileSync('standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.ssl','latin1')
const read=n=>fs.readFileSync(path.join(__dirname,n),'utf8')
const rows=read('comparison.csv').trim().split(/\r?\n/).slice(1)
const weapons=JSON.parse(read('cases.json'))
const list=s=>s.split(',').map(Number)
const prof=Object.fromEntries([...ssl.matchAll(/call v32_add_prof\(V32_R_(\w+),\s*\[([^\]]+)\]/g)].map(m=>[m[1].toLowerCase(),list(m[2])]))
const coeff=[...ssl.matchAll(/x0 := (\d+); extra := (\d+); k0 := (\d+); k1 := (\d+); fall := (\d+);/g)].map(m=>m.slice(1).map(Number))
const ax=n=>list(ssl.match(new RegExp(n+' := \\[([^\\]]+)\\]'))[1])
const D=ax('v32_d_anchors'),S=ax('v32_sk_anchors'),G=ax('v32_sk_gains')
assert.equal(coeff.length,5);assert.equal(Object.keys(prof).length,10)
for (const part of ['role != V32_R_SCOPE and d >= 18','1 + 4 * v32_max(0, lim - d)','v32_min(cap_v, head_raw)','and not blind and cap_v > 0','if (v32_on and attacker == dude_obj)','v32_on := cb_clip(val, 0, 1)','if (raw_base != raw_hit) then set_sfall_arg(7, raw_base)','if (legal) then begin','cb_clip(sk - 130, 0, 170)) * fac + 85000) / 170000','(cur - nxt) * (d - start_d) + span / 2) / span']) assert(ssl.includes(part),part)
const {min,max,trunc:q}=Math
function lerp(x,xs,ys){
 for(let j=1;j<xs.length;j++)if(x<=xs[j]){
 const l=xs[j]-xs[j-1];return ys[j-1]+Math.floor(((x-xs[j-1])*(ys[j]-ys[j-1])+l/2)/l)}
 return ys.at(-1)
}
function hit(w,d,sk,p,t,z){
 const {pid,perk,melee,ac,st}=w,r=[352,391].includes(pid)?'long':w.role
 const ko=t==='KO',kd=t==='KD',tor=z==='torso',eye=z==='eyes'
 let far=min(8*p,4*((perk===64?5:perk===58?4:2)*(p-2)-d))
 if(perk===64&&d<=16){let lo=8*max(0,p-7),mid=min(8*p,lo+16);far=min(far,d<=9?lo+2*(d-1):mid+q(((8*p-mid)*(d-9)+3)/7))}
 const Z=({eyes:60,head:40,arms:30,torso:0})[z]/(melee?2:1)
 const armor=max(0,15+ac)
 let raw=sk+(melee?0:far)+(perk===59?20:0)-armor+(kd||ko?40:0)-20*max(0,st-8)-Z
 if(!tor) raw+=ko?q(Z*max(0,11-d)/15):kd?q(Z*max(0,7-d)/24)-24:0
 const [amp,span]=({scope:[tor?16:20,8],long:[12,4],heavy:[26,5],bozar:[30,8]})[pid===283?'long':r]||[0,1]
 const h=ko?0:q(amp*max(0,span+1-d)/span)
 const base=max(0,min(raw,95)-h)
 if(tor)return base
 const g=lerp(sk,S,G),f=melee?100:max(44,min(110,100+(p-8)*(p<8?8:5)))
 let b=q((lerp(d,D,prof[r])*g*f+5000)/10000)
 if(['heavy','long','bozar'].includes(r)&&d>=18)b+=q((min(120,max(0,sk-130))*min(12,q((d-16)/2))+60)/120)
 b=min(82,b)
 const near=({melee:94,hand:92,smg:90,throw:87,buck:90,slug:89,long:87,scope:86,heavy:85,bozar:85})[r]-q(max(0,130-sk)*2/5)+min(4,q(max(0,sk-130)/20))
 const step=min(15,d-1),finish=near-(r==='scope'?q((4*step+1)/3):step*(['long','heavy','bozar'].includes(r)?2:3))-3*max(0,d-16)
 let eyes=ko?max(finish,b+max(5,22-q(d/2))):kd?max(near-31-3*(d-1),b+max(3,12-q(d/3))):b
 if(r==='scope'&&(ko||d>=16)){
 let prev=100,left=16
 for(const [i,[x,a,k,m,l]] of coeff.entries()){
 let u=min(82,q(((x*g*17+10*a*min(170,max(0,sk-130)))*f+85000)/170000))
 let v=min(prev,ko?min(82,u+k+q((m*min(60,max(0,sk-130))+30)/60)):kd?u+l:u)
 let right=[16,24,30,40,50][i]
 if(d<=right){eyes=i?prev-q(((prev-v)*(d-left)+q((right-left)/2))/(right-left)):v;break}
 prev=v;left=right
 }
 if(ko)eyes=max(eyes,finish)
 }
 let lim=({hand:21,smg:21,heavy:32,bozar:40,buck:18})[r]
 if(lim)eyes=min(eyes,1+4*max(0,lim-d)+(ko?5:kd?2:0))
 let other=min(z==='arms'?93:90,(z==='arms'?56:50)+q(b/2))
 if(r==='long'||r==='scope'){
 const goal=85-q(max(0,170-sk)/5)-(r==='long'?3:0)+(z==='arms'?5:0),weight=max(0,min(8,d-4))
 other=q((other*(8-weight)+goal*weight+4)/8)
 }
 const cap=(eye?eyes:max(other+(ko?14:kd?8:0),eyes+4))-q(max(0,armor-15)/3)
 let v=max(0,min(base,cap))
 if(eye&&v<2&&cap>0)v=max(v,min(2,cap,hit(w,d,sk,p,t,'head'),q((hit(w,d,sk,p,t,'torso')+4)/5)))
 return v
}
for(const row of rows){
 const [pid,ammo,d,s,p,t,z,...rest]=row.split(',')
 assert.equal(hit(weapons[pid+'_'+ammo],+d,+s,+p,t,z),+rest.at(-1),row)
}
assert.equal(rows.length,16074)
console.log('PASS scalar vs model',rows.length)
