// Narrow translation of local move.inc for deterministic callback tests.
// This is NOT a Fallout VM. Tests execute the decision bodies with mock engine calls.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict')
const text=fs.readFileSync(path.join(__dirname,'move.inc'),'utf8')
const js=text.replace(/\/\/[^\n]*/g,'')
 .replace(/procedure (\w+)(\([^)]*\))? begin/g,(_,n,a)=>'function '+n+(a||'()').replaceAll('variable ','')+' {')
 .replace(/\bvariable\b/g,'let').replaceAll(':=','=')
 .replace(/\bthen\b/g,'').replace(/\bbegin\b/g,'{').replace(/\bend\b/g,'}')
 .replace(/\band\b/g,'&&').replace(/\bor\b/g,'||').replace(/\bnot\b/g,'!')
 .replace(/\bcall (\w+);/g,'$1();')
 .replace('2 if cover > 0 else 5','cover > 0 ? 2 : 5')
let arg=[],prior=0,ret=null,load=false
const actor=11, unit={},cb_clip=(x,a,b)=>Math.max(a,Math.min(x,b))
const engine={
 CB_C_SHORT:2, CB_C_HEAVY:6,ATKTYPE_RWEP2:3,OBJ_DATA_ID:0,cb_clip,
 get_sfall_arg_at:i=>arg[i],sfall_func0:()=>prior,set_sfall_return:x=>ret=x,
 get is_loading_game(){return load},clear_array:o=>{for(const k in o)delete o[k]},
 tile_distance:(a,b)=>Math.abs(a-b),tile_num:i=>unit[i].pos,elevation:i=>unit[i].z,
 cb_organic:i=>unit[i].human,is_critter_dead:i=>unit[i].dead,is_critter_prone:i=>unit[i].down,
 get_critter_current_ap:i=>unit[i].ap,get_object_data:i=>unit[i].id,cb_class:g=>g,cb_hand:()=>4
}
const x=Function('engine','with(engine){'+js+'\nmt_states={};mt_ids={};mt_tiles={};mt_on=1;return {mt_turn,mt_move,mt_attack,mt_price,mt_hit,mt_prior}}')(engine)
const u=()=>unit[actor],turn=(event,loaded=0)=>x.mt_turn(event,actor,loaded)
function reset(){
 prior=0;turn(-2)
 unit[actor]={pos:100,z:0,ap:10,id:19,human:true,dead:false,down:false}
 turn(1)
}
function step(n){while(n){arg=[actor,1,1];x.mt_move();u().pos+=Math.sign(n);n-=Math.sign(n);u().ap--}}
function fire(g=4){for(const i of [0,1]){arg=[i,actor,22,g,3,2];x.mt_attack()}}
function price(base=5,g=4,mode=2){ret=null;arg=[actor,mode,0,base,g];x.mt_price();return ret??base}
function end(ap=0){u().ap=ap;turn(0);return x.mt_prior(actor)}
const hit=(h=60,c=0,k=95,cls=4)=>x.mt_hit(actor,cls,h,c,k)
const cases=[
 ['',0],['F',2],['FF',2],['F+',0],['F++',3],['++F',0],['++',3],
 ['+',0],['+-',0],['F+-',0],['F++F',0],['F++F++',3],['++F--',0],
 ['+F++',3],['F+F+',0],['B',0],['BF',2],['++B',0],['B++',3],['F++--',0]]
for(const [seq,tag] of cases){
 reset()
 for(const c of seq)if(c=='F'||c=='B')fire(c=='F'?4:0);else step(c=='+'?1:-1)
 assert.equal(end(),tag,seq)
}
reset();fire();assert.equal(end(1),0);assert.equal(hit(),60);assert.equal(hit(60,15),60)
u().ap=10;turn(1);assert.equal(price(),5)
reset();fire();assert.equal(end(),2);u().ap=10;turn(1)
assert.equal(price(3),3);assert.equal(price(5,4,5),5);assert.equal(price(5,3),5)
prior=1;assert.equal(price(),5);prior=0
for(let i=0;i<100;i++)assert.equal(price(),4)
fire();assert.equal(price(),4);u().ap-=4;assert.equal(price(),5)
arg=[0,actor,22,4,3,2];x.mt_attack();assert.equal(price(),5)
arg[0]=1;x.mt_attack();assert.equal(end(),1)
reset();fire();end();turn(1);step(1);assert.equal(price(),5)
reset();fire();end();turn(1,1);assert.equal(price(),5);assert.equal(hit(),60)
reset();fire();step(2);end();assert.equal(hit(),55);assert.equal(hit(60,15),58)
for(const [k,v] of [['id',20],['pos',103],['z',1],['human',false],['down',true],['dead',true]]){
 let old=u()[k];u()[k]=v;assert.equal(hit(),60);u()[k]=old
}
reset();fire();u().pos+=2;assert.equal(end(),0)
reset();step(1);step(-1);fire();assert.equal(end(),0)
reset();fire();end();turn(-1);assert.equal(hit(),60)
function paid(cost=4,after=false,quote=true) {
 reset();fire();assert.equal(end(),2);assert.equal(hit(),60)
 u().ap=10;turn(1);assert.equal(price(),4)
 arg=[0,actor,22,4,3,2];x.mt_attack()
 if(quote)assert.equal(price(),4)
 if(!after)u().ap-=cost
 arg=[1,actor,22,4,3,2];x.mt_attack()
 if(after)u().ap-=cost
}
for(const late of [false,true]){
 for(const debit of [0,3,4,5]){
  paid(debit,late);end(u().ap);assert.equal(hit(),debit===4?64:60)
 }
 paid(4,late,false);end(u().ap);assert.equal(hit(),60)
 paid(4,late);step(2);end(u().ap);assert.equal(hit(),55)
}
let count=0
for(const tag of [0,1,2,3]){
 reset();if(tag==1)paid();if(tag==2)fire();if(tag==3)step(2);assert.equal(end(tag==1?6:0),tag)
 for(const cover of [0,12,15])for(const cap of [2,35,75,95])for(let cls=0;cls<=7;cls++){
  let last=-1
  for(let h=0;h<=cap;h++){
   let out=hit(h,cover,cap,cls)
   let eligible=h>2&&cls>=2&&cls<=6
   let expected=!eligible?h:tag==3?Math.max(2,h-(cover?2:5)):tag==1&&!cover?Math.min(cap,h+4):h
   assert.equal(out,expected);assert(out>=last&&out<=cap);last=out;count++
  }
 }
}
console.log('PASS',cases.length,'action sequences;',count,'chance inputs; quote, AP debit, forced shift, loading, incapacity, reset')
