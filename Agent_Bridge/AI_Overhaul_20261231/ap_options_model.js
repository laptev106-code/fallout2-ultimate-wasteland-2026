// UWE audit pure AP/mode option enumerator - no game I/O, no RNG, synthetic inputs.
// This models a capped magazine, reload transfer, and attacks, not actual TeamX decisions.
const cases=[
  {
    "id": "AP01",
    "ap": 9,
    "ammo": 2,
    "modes": [
      {
        "ap": 4,
        "cost": 1
      },
      {
        "ap": 5,
        "cost": 1
      }
    ],
    "reload": 3,
    "capacity": 8,
    "reserve": 8,
    "desc": "смешанные режимы 4+5"
  },
  {
    "id": "AP02",
    "ap": 10,
    "ammo": 2,
    "modes": [
      {
        "ap": 5,
        "cost": 1
      }
    ],
    "reload": 3,
    "capacity": 8,
    "reserve": 8,
    "desc": "два одиночных 5+5"
  },
  {
    "id": "AP03",
    "ap": 9,
    "ammo": 2,
    "modes": [
      {
        "ap": 5,
        "cost": 1
      }
    ],
    "reload": 3,
    "capacity": 8,
    "reserve": 8,
    "desc": "один одиночный, шаг не отнимает атаку"
  },
  {
    "id": "AP04",
    "ap": 5,
    "ammo": 1,
    "modes": [
      {
        "ap": 3,
        "cost": 2
      }
    ],
    "reload": 2,
    "capacity": 6,
    "reserve": 6,
    "desc": "условный режим с расходом 2, магазин 1"
  },
  {
    "id": "AP05",
    "ap": 6,
    "ammo": 0,
    "modes": [
      {
        "ap": 3,
        "cost": 1
      }
    ],
    "reload": 4,
    "capacity": 6,
    "reserve": 6,
    "desc": "пустой магазин, reload 4 + attack 3 невозможны"
  },
  {
    "id": "AP06",
    "ap": 7,
    "ammo": 0,
    "modes": [
      {
        "ap": 3,
        "cost": 1
      }
    ],
    "reload": 4,
    "capacity": 6,
    "reserve": 6,
    "desc": "граница перезарядки и атаки"
  },
  {
    "id": "AP07",
    "ap": 5,
    "ammo": 1,
    "modes": [
      {
        "ap": 5,
        "cost": 1
      }
    ],
    "reload": 9,
    "capacity": 1,
    "reserve": 0,
    "desc": "бросок последнего доступного предмета: отдельно запрет/ручной приказ"
  },
  {
    "id": "AP08",
    "ap": 6,
    "ammo": 1,
    "modes": [
      {
        "ap": 6,
        "cost": 1
      }
    ],
    "reload": 9,
    "capacity": 1,
    "reserve": 0,
    "desc": "второй режим метания кола; стоимость 6 ОД"
  },
  {
    "id": "AP09",
    "ap": 4,
    "ammo": 1,
    "modes": [
      {
        "ap": 4,
        "cost": 1
      }
    ],
    "reload": 3,
    "capacity": 6,
    "reserve": 6,
    "desc": "остаток после инициативы; шаг отнимает последнюю атаку"
  },
  {
    "id": "AP10",
    "ap": 2,
    "ammo": 0,
    "modes": [
      {
        "ap": 4,
        "cost": 1
      }
    ],
    "reload": 3,
    "capacity": 6,
    "reserve": 6,
    "desc": "2 ОД без легального выстрела, не считать пустой ход автоматически багом"
  },
  {
    "id": "AP11",
    "ap": 9,
    "ammo": 2,
    "modes": [
      {
        "ap": 4,
        "cost": 1
      },
      {
        "ap": 5,
        "cost": 2
      }
    ],
    "reload": 3,
    "capacity": 6,
    "reserve": 6,
    "desc": "смешанная пара недоступна по боезапасу"
  },
  {
    "id": "AP12",
    "ap": 7,
    "ammo": 1,
    "modes": [
      {
        "ap": 4,
        "cost": 3
      }
    ],
    "reload": 3,
    "capacity": 6,
    "reserve": 0,
    "desc": "нет запасных зарядов, низкий остаток не позволяет выстрел"
  }
];
function vectors(c,ap,ammo,reserve,memo=new Map()) {
 const key=[ap,ammo,reserve].join(","); if(memo.has(key)) return memo.get(key);
 let result=new Set([c.modes.map(()=>0).join(",")]);
 for (const [i,m] of c.modes.entries()) if(m.ap>0 && m.ap<=ap && m.cost<=ammo) {
  for(const s of vectors(c,ap-m.ap,ammo-m.cost,reserve,memo)) {
   const v=s.split(",").map(Number); v[i]++;result.add(v.join(","));
  }
 }
 if(c.reload>0&&c.reload<=ap&&reserve>0&&ammo<c.capacity) {
  const fill=Math.min(c.capacity-ammo,reserve);
  for(const s of vectors(c,ap-c.reload,ammo+fill,reserve-fill,memo)) result.add(s);
 }
 memo.set(key,result);return result;
}
function maxAttacks(v){return Math.max(...[...v].map(k=>k.split(",").map(Number).reduce((a,b)=>a+b,0)));}
const rows=cases.map(c=>{const b=vectors(c,c.ap,c.ammo,c.reserve),a=vectors(c,Math.max(0,c.ap-1),c.ammo,c.reserve); const lost=[...b].filter(x=>!a.has(x)); return {id:c.id,before:maxAttacks(b),after:maxAttacks(a),beforeVectors:[...b].sort(),afterVectors:[...a].sort(),lost,allOptionsPreserved:lost.length===0}});
if(rows.length!==12||rows[0].before!==2||rows[0].after!==2||!rows[0].lost.includes("1,1")||rows[5].after!==0) throw new Error("Model sentinel failed");
console.log(JSON.stringify(rows,null,2));
