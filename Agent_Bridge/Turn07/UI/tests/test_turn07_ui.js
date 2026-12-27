/* node tests/test_turn07_ui.js: no browser or real file writes */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const root = path.join(__dirname, '..', 'launcher_nextgen', 'ui');
const read = f => fs.readFileSync(path.join(root,f), 'utf8');
const source = read('js/app.js');
const html = read('index.html');
const i18n = read('js/i18n.js');
const dom = new Map(), writes = [], alerts=[];
function element(id, value='') {
  const item = {
    id, value, checked:false, handlers:{}, options:[],
    addEventListener(event, callback) { (this.handlers[event] ||= []).push(callback); },
    fire(event) { for(const f of this.handlers[event] || []) f({target:this}); },
    appendChild(o) { this.options.push(o); },
    insertBefore(o) { this.options.unshift(o); }
  };
  dom.set(id,item);
  return item;
}
const stub = {
  document: {
    body:{classList:{toggle(){},contains(){return false;}}},
    getElementById:id=>dom.get(id) || null,
    addEventListener(){}, querySelectorAll:()=>[], querySelector:()=>null,
    createElement:()=>({}),
  },
  window:{pywebview:{api:{save_config: async cfg=>{
    writes.push({...cfg});
    return { status:'success',drs:{status:'verified',fps:Number(cfg.fpsLock)} };
  }}}},
  localStorage:{ getItem(){return null;},setItem(){} },
  alert:msg=>alerts.push(msg), console,
};
const App=vm.runInNewContext(source+'\nLauncherApp',stub);
const app=Object.create(App.prototype);
Object.assign(app,{
  config:{resolution:'1920x1080',scale:'2x',gameLanguage:'russian',autoQuickSave:'3',autoQuickSavePage:'-1',
          medicineStatus:{rest:true,revive:false,healing:true,apCost:true}},
  navItems:[], _configLoaded:true, renderCatalog(){}, switchPipBoyChannel(){}, updateHdEngineUI(){},
});
element('catalog-search');
const skip=element('toggle-hl-skipempty');
const bodies=element('toggle-hl-empty-corp'),boxes=element('toggle-hl-empty-cont');
const q=element('select-quicksave'), custom=element('quicksave-custom');
const res=element('select-res','1920x1080'),scale=element('select-scale','2x');
const med=element('medicine-status'),drs=element('drs-status');
const fps=element('select-fps','0');
scale.options=['1x','2x','4x'].map(value=>({value}));
app.bindEvents();
assert.equal(skip.handlers.change.length,1);
assert.ok(!html.includes('toggle-survival-medicine-revive'));
for(const id of ['medicine-status','drs-status','quicksave-custom']) {
  assert.equal(html.split('id="'+id+'"').length,2);
}
for (const line of html.split('\n')) {
  const m=line.match(/>(Недоступны масштабы[^<]+|Только просмотр[^<]+|F5 перезаписывает[^<]+|Страница [789] · [^<]+|Ротация отключена)</);
  if(m) assert.ok(i18n.includes('"'+m[1]+'":'),m[1]);
}
app.applyConfigToUI();
assert.equal(q.value,'custom');
assert.match(custom.textContent,/3.*-1/);
assert.match(med.textContent,/частичная конфигурация/);
app.config.gameLanguage='english';
app.config.quickSaveMixed=true;
app.renderConfigDetails();
assert.match(custom.textContent,/Different by profile/);
assert.match(med.textContent,/mixed.*Rest: on.*KO: off.*Skills: on.*AP: on/);
for (const [value, allowed] of [['1280x720',1],['1600x900',1],['1920x1080',2],
         ['2560x1440',2],['3840x2160',4],['2560x1920',4],['640x480',1],['639x480',0]]) {
  res.value=value; scale.value='4x';
  assert.equal(app.syncScaleOptions(),allowed>0);
  assert.equal(scale.value,allowed?allowed+'x':'');
  for(const opt of scale.options)assert.equal(opt.disabled,parseInt(opt.value)>allowed);
}
(async()=>{
  assert.equal(await app.saveCurrentSettings(true),false);
  assert.equal(alerts.length,1);
  assert.equal(writes.length,0);
  res.value='1920x1080'; scale.value='2x';
  boxes.checked=bodies.checked=skip.checked=true;
  skip.fire('change');
  await app._saveQueue;
  assert.equal(writes.length,1);
  assert.ok(writes[0].hlSkipEmpty && !writes[0].hlEmptyContainers && !writes[0].hlEmptyCorpses);
  assert.ok(!boxes.checked && !bodies.checked && !writes[0].quickSaveChanged);
  boxes.checked=true; boxes.fire('change');
  await app._saveQueue;
  assert.equal(writes.length,2);
  assert.ok(!writes[1].hlSkipEmpty && writes[1].hlEmptyContainers);
  q.value='8';q.fire('change');
  fps.value='144';fps.fire('change');
  await app._saveQueue;
  assert.equal(writes.length,4);
  assert.ok(writes[2].quickSaveChanged && writes[2].autoQuickSave==='1' && writes[2].autoQuickSavePage==='8');
  assert.ok(!writes[3].quickSaveChanged && writes[3].fpsLock==='144');
  assert.match(drs.textContent,/FRL=144/);
  assert.ok(!writes.some(w=>'survivalMedicineRevive' in w));
  q.value='0';q.fire('change'); await app._saveQueue;
  assert.ok(writes[4].quickSaveChanged && writes[4].autoQuickSave==='0');
  assert.equal(alerts.length,1);
  console.log('PASS: JS mock DOM / scale matrix 8, SkipEmpty one-write, F5 custom+mixed+single+off, FPS, EN/RU H5, FIFO');
})().catch(err=>{console.error(err);process.exitCode=1;});
