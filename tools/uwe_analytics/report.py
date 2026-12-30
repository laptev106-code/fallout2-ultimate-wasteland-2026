"""Read only local UWE event pages. Offline, Python 3.10+, no third-party packages."""
import json, configparser, argparse, csv, re, statistics, os, tempfile
from pathlib import Path
from collections import defaultdict, Counter
from html import escape
from datetime import datetime

HOME = Path('E:/Games/Fallout2_Ultimate/Fallout2_Gameplay/UWE_Analytics')
FIELDS = {
 'M':'boundary hp wounds poison right rmag left lmag',
 'G':'start uid pid packet preference spacing targeting minimum weapon mag ammo reserve price gap state',
 'Q':'uid candidates nearest clear ap prior','W':'uid weapon selected distance ap prior',
 'I':'revision','H':'heartbeat','L':'difficulty classic stance build', 'B':'start', 'E':'reason',
 'T':'start side pid uid ap base tile hp flags loaded right left',
 'A':'side pid uid target_side target_pid target weapon ammo mag aimed mode distance light flags hp ap st pe ac tile dest attacker_flags small big energy unarmed melee throwing',
 'R':'roll zone chance actual prior', 'F':'ap_after gun_after mag_after',
 'D':'victim victim_pid computed effects zone bullets hp_before victim_side',
 'X':'side pid uid','K':'skill','U':'item',
 'S':'reason level hp maxhp money stim super powder kit bag jhp a34 a363 buck slug ec armor right left',
 'P':'level st pe en ch iq ag lk '+' '.join('skill'+str(i) for i in range(18)),
 'V':'move rapid action_boy sharpshooter',
 'Y':'start side uid prior dt_ms ap hp wnd psn',
 'O':'capped raw ret bodypart dist_flag atk_type src_tile attack_ms',
 'N':'ticks pid tile elev res prior dt_ms',
 'C':'ctype ref before_a after_a before_b after_b before_c after_c prior extra',
 'J':'why knife spear sharp_spear pole throw_knife rock frag plasma pulse molotov flare brass spiked fist mega sledge crowbar wakizashi antidote radaway dynamite plastic'
}
FIELDS={k:v.split() for k,v in FIELDS.items()}
COMMON='segment battle turn attack map time'.split()
ZONES=['Голова','Левая рука','Правая рука','Корпус','Правая нога','Левая нога','Глаза','Пах','Без прицела']
WEAPONS={
 0:'Без оружия',4:'Нож',5:'Дубинка',6:'Кувалда',7:'Копьё',8:'Пистолет 10 мм',9:'10 мм ПП',
 10:'Охотничья винтовка',13:'Ракетница',18:'Пустынный орёл',19:'Камень',20:'Монтировка',
 21:'Кастет',23:'Штурмовая винтовка',25:'Осколочная граната',26:'Плазменная граната',
 27:'Импульсная граната',45:'Метательный нож',51:'Динамит',79:'Фальшфейер',85:'Пластид',
 94:'Дробовик',115:'Суперкувалда',116:'Потрошитель',143:'Снайперская винтовка',
 159:'Коктейль Молотова',160:'Электрокнут',206:'Активный динамит',209:'Активный пластид',
 233:'Турбоплазма',234:'Шипастый кастет',235:'Силовой кастет',236:'Боевой нож',
 242:'Боевой дробовик',280:'Заточенное копьё',319:'Выкидной нож',320:'Заострённая палка',
 350:'Бозар',383:'Заточка',384:'Гаечный ключ',386:'Бейсбольная бита',392:'Гаусс',
 407:'Мегасиловой кастет',522:'Вакидзаси',629:'9 мм ПП'
}
MELEE_THROW_PIDS={0,4,5,6,7,19,20,21,25,26,27,45,79,115,116,159,160,234,235,236,280,319,320,383,384,386,407,522}
RES_EXT={
 'knife':'Нож','spear':'Копьё','sharp_spear':'Заточенное копьё','pole':'Заострённая палка',
 'throw_knife':'Метательный нож','rock':'Камень','frag':'Осколочная граната',
 'plasma':'Плазменная граната','pulse':'Импульсная граната','molotov':'Коктейль Молотова',
 'flare':'Фальшфейер','brass':'Кастет','spiked':'Шипастый кастет','fist':'Силовой кастет',
 'mega':'Мегасиловой кастет','sledge':'Кувалда','crowbar':'Монтировка','wakizashi':'Вакидзаси',
 'antidote':'Антидот','radaway':'Антирадин','dynamite':'Динамит','plastic':'Пластид'
}
ITEM_NAMES={
 40:'Стимулятор',144:'Суперстимулятор',273:'Порошок',47:'Аптечка',91:'Сумка врача',
 48:'Антирадин',49:'Антидот',109:'Рад-X',53:'Ментаты',87:'Баффут',110:'Психо',259:'Винт',
 408:'Полевая аптечка',409:'Сумка парамедика',51:'Динамит',85:'Пластид',79:'Фальшфейер',
 206:'Активный динамит',209:'Активный пластид'
}
SKILL_NAMES={0:'Лёгкое оружие',1:'Тяжёлое оружие',2:'Энергооружие',3:'Без оружия',4:'Холодное оружие',
 5:'Метание',6:'Первая помощь',7:'Доктор',8:'Скрытность',9:'Взлом',10:'Кража',11:'Ловушки',
 12:'Наука',13:'Ремонт',14:'Красноречие',15:'Торговля',16:'Азартные игры',17:'Натуралист'}
def load_weapon_names(folder):
    names=dict(WEAPONS)
    if folder is None: return names
    candidates=[
        folder.parent/'mods'/'rpu_russian_uncensored.dat'/'text'/'russian'/'game'/'pro_item.msg',
        folder.parent/'text'/'russian'/'game'/'pro_item.msg',
        folder.parent/'data'/'text'/'russian'/'game'/'pro_item.msg',
    ]
    pat=re.compile(r'\{(\d+)\}\{\}\{([^}]*)\}')
    for path in candidates:
        if not path.is_file(): continue
        try:
            text=path.read_bytes().decode('cp1251','replace')
            for m in pat.finditer(text):
                mid=int(m.group(1))
                if mid%100==0 and mid>=100:
                    label=m.group(2).strip()
                    if label: names[mid//100]=label
            break
        except OSError:
            continue
    return names
RES={'money':'Деньги','stim':'Стимуляторы','super':'Суперстимуляторы','powder':'Порошок','kit':'Аптечки','bag':'Сумки врача','jhp':'10 мм #29','a34':'Патрон #34','a363':'Патрон #363','buck':'Дробь #95','slug':'Пуля #614','ec':'2 мм #358'}
def read(folder):
    events=[]; errors=Counter()
    pages=sorted((int(p.stem[1:]),p) for p in folder.glob('p*.ini') if re.fullmatch(r'p[1-9]\d{0,3}',p.stem))
    last=0; tail=None; dirty=set()
    for num,path in pages:
        before=len(events); previous=sum(errors.values())
        if num!=last+1: errors['Пропущенные страницы']+=num-last-1
        last=num; prev=0
        if path.is_symlink() or path.stat().st_size>100000:
            errors['Нечитаемые страницы']+=1; continue
        try: lines=path.read_bytes().decode('ascii','replace').splitlines()
        except OSError:
            errors['Ошибка чтения']+=1; continue
        for line in lines:
            if line.strip() in ('','[Events]'): continue
            key,_,body=line.partition('=')
            if not key.isdecimal() or len(key)>2 or not prev<int(key)<=96:
                errors['Повторные или неверные строки']+=1; continue
            if int(key)!=prev+1: errors['Пропуски строк']+=1
            prev=int(key)
            for raw in body.split(';'):
                f=raw.split(',')
                try:
                    k=f[7]; names=FIELDS[k]
                    if f[0]!='1' or f[-1]!='Z' or len(f)!=9+len(names): raise ValueError
                    vals=list(map(int,f[1:7]+f[8:-1]))
                    if not 1<=vals[0]<=num or any(not -2147483648<=x<=2147483647 for x in vals): raise ValueError
                    e=dict(zip(COMMON+names,vals),kind=k,page=num,row=prev)
                    if k=='R' and e['roll'] not in range(4): raise ValueError
                    events.append(e)
                except (ValueError,KeyError,IndexError):
                    errors['Повреждённые записи']+=1
        if len(events)==before: errors['Пустая страница']+=1
        else:
            first=events[before]
            if tail and first['segment']==tail['segment'] and (tail['row']!=96 or num!=tail['page']+1):
                errors['Разрыв внутри загрузки']+=1
            if sum(errors.values())!=previous:
                dirty.update(x['segment'] for x in events[max(0,before-1):])
            tail=events[-1]
    last_seq={}
    for e in events:
        seg=e['segment']
        if e['kind']=='L': last_seq[seg]=0
        if e['kind']=='A':
            if seg in last_seq and e['attack']!=last_seq[seg]+1:
                errors['Разрыв нумерации атак']+=1
                dirty.add(seg)
            last_seq[seg]=e['attack']
    for e in events:
        if e['segment'] in dirty: e['unreliable']=1
    return events,errors

def aggregate(events):
    by=defaultdict(lambda:defaultdict(list)); turns=defaultdict(list); issues=Counter()
    shots=[]; complete=[]; unresolved=set(); fights=set()
    for pos,e in enumerate(events):
        s,b,t,a=(e[k] for k in COMMON[:4])
        k=e['kind']
        if e.get('unreliable'): unresolved.add((s,b,t))
        if k in 'AORDF': by[s,b,t,a][k].append(dict(e,_pos=pos))
        if k=='C' and e['ctype']==7: by[s,b,t,a]['C'].append(dict(e,_pos=pos))
        if k=='T': turns[s,b,t].append(dict(e,_pos=pos))
        if k=='B': fights.add((s,b))
    for (s,b,t,a),group in by.items():
        key=s,b,t
        if len(group['A'])!=1 or len(group['R'])!=1:
            issues['Без однозначного броска']+=1; unresolved.add(key); continue
        x=group['A'][0].copy(); r=group['R'][0]
        if len(group['F'])!=1 or list(k for k in group if k in 'ARF')!=['A','R','F']:
            issues['Нет последовательности начала, броска и конца']+=1; unresolved.add(key); continue
        pair=turns.get(key,[])
        if len(pair)==2 and not pair[0]['_pos']<x['_pos']<group['F'][0]['_pos']<pair[1]['_pos']:
            issues['Атака вне границ хода']+=1; unresolved.add(key); continue
        if r['actual']!=x['target']:
            issues['Перенаправление цели']+=1; unresolved.add(key); continue
        x.update({k:r[k] for k in FIELDS['R']})
        x['intervened']=int(r['prior']!=0)
        x['hit']=int(r['roll']>=2)
        all_d=group['D']
        ds=[d for d in all_d if d['victim']==x['target']]
        if ds and x['hit']:
            x['damage']=sum(d['computed'] for d in ds)
            eff=0
            for d in ds: eff|=d['effects']
            x['effects']=eff
        if all_d:
            x['damage_total']=sum(d['computed'] for d in all_d)
            x['targets_hit']=len({d['victim'] for d in all_d})
            x['damage_hits']=len(all_d)
        if group['O']:
            o=group['O'][-1]
            x['tohit_capped']=o['capped']; x['tohit_raw']=o['raw']; x['tohit_ret']=o['ret']
            x['tohit_dist_flag']=o['dist_flag']; x['attack_ms']=o['attack_ms']
        if group['C']:
            prim=[c for c in group['C'] if c['ref']==x['target']]
            if prim:
                p=prim[-1]
                x['hp_after']=p['after_a']
                x['hp_loss']=max(0,p['before_a']-p['after_a'])
                if 'attack_ms' not in x and p['extra']>=0: x['attack_ms']=p['extra']
            x['hp_loss_total']=sum(max(0,c['before_a']-c['after_a']) for c in group['C'])
            x['post_targets']=len({c['ref'] for c in group['C']})
        f=group['F'][0]
        if f['gun_after']==x['weapon'] and 0<=f['mag_after']<x['mag']:
            x['spent']=x['mag']-f['mag_after']
        if 0<=f['ap_after']<x['ap']: x['debit']=x['ap']-f['ap_after']
        shots.append(x)
    grouped=defaultdict(list)
    for x in shots: grouped[x['segment'],x['battle'],x['turn'],x['uid']].append(x)
    logged={e['segment'] for e in events if e['kind']=='L'}
    for key,pair in turns.items():
        if (len(pair)!=2 or [e['start'] for e in pair]!=[1,0] or any(e['loaded'] for e in pair)
            or pair[0]['uid']!=pair[1]['uid'] or key in unresolved):
            issues['Ходы вне выборки']+=1; continue
        h,j=pair; xs=grouped[key+(h['uid'],)]
        if h['segment'] in logged and j['attack']-h['attack']!=len(xs):
            issues['Счётчик атак не совпал с ходом']+=1; continue
        complete.append(dict(h,n=len(xs),single=int(len(xs)==1 and not xs[0]['hit']),end=j['ap'],
            moved=int(h['tile']!=j['tile']),hp_end=j['hp']))
    return shots,complete,fights,issues

def avg(v): return round(statistics.mean(v),1) if v else 'н/д'
def pct(n,m): return f'{100*n/m:.1f}%' if m else 'н/д'
def table(headers,rows):
    def tr(items,tag): return '<tr>'+''.join(f'<{tag}>{escape(str(c))}</{tag}>' for c in items)+'</tr>'
    body=''.join(tr(row,'td') for row in rows)
    return '<div class="scroll"><table>'+tr(headers,'th')+body+'</table></div>' if body else '<p>Нет наблюдений</p>'
def bars(title,rows):
    html='<section><h2>'+title+'</h2>'
    for name,value,total in rows:
        if total: html+=f'<div class="bar"><span>{escape(str(name))}</span><meter min="0" max="{total}" value="{value}"></meter><b>{pct(value,total)}</b><small>{value} / {total}</small></div>'
    return html+'</section>'
def buckets(rows,fn):
    d=defaultdict(list)
    for x in rows: d[fn(x)].append(x)
    return sorted(d.items())
def actor(x):
    if not x['side']: return 'Герой'
    if x['side']!=1: return 'Прочие NPC'
    p=x['pid']
    for name,pid,start,end in [('Вик',16777278,589,594),('Сулик',16777313,526,531),('Ленни',16777323,532,534),('Горис',16777368,535,540),('Майрон',16777376,541,544),('Маркус',16777377,545,549),('Кэссиди',16777305,554,557)]:
        if p==pid or start<=p-16777000<=end: return name
    return 'Спутник #'+str(p)
def describe(events,errors,weapons=None):
    wmap=weapons if weapons is not None else WEAPONS
    shots,turns,fights,issues=aggregate(events)
    hero=[x for x in shots if x['side']==0]; own=[x for x in turns if x['side']==0]
    hits=sum(x['hit'] for x in hero); miss=sum(x['single'] for x in own)
    if events and not any(e['kind'] in ('A','R','T','S') for e in events):
        return '<h2>Нет данных для оценки баланса</h2><p>Записаны только служебные события. Проверьте сборщик после первого боя.</p>'
    html=''.join(f'<article>{k}<strong>{v}</strong></article>' for k,v in
        [('Начато боёв',len(fights)),('Атаки героя',len(hero)),('Успех броска',pct(hits,len(hero))),('Ходы с одним промахом',pct(miss,len(own))),('Смерти героя',sum(e['kind']=='X' and e['side']==0 for e in events))])
    if errors: html+='<p>Есть неполные записи. Пропуски и ошибки: '+str(sum(errors.values()))+'</p>'
    if not events: return html+'<h2>Пока нет игровых данных</h2><p>После игры запустите обновление отчёта. Если страниц нет, проверьте загрузку сборщика.</p>'
    if not shots: html+='<h2>Нет подтверждённых атак. Не использовать для оценки баланса.</h2>'
    html+='<p>В расчёт входят однозначные броски по исходной цели. Одна очередь считается одной атакой. Успех броска не гарантирует урон. Малые выборки показаны со счётчиками.</p>'
    def rates(group): return [(k,sum(x['hit'] for x in v),len(v)) for k,v in group]
    html+=bars('Куда попадает герой · по зоне броска',rates(buckets(hero,lambda x: ZONES[x['zone']] if 0<=x['zone']<9 else '?')))
    html+=bars('Меткость героя · гексы',rates(buckets([x for x in hero if 0<=x['distance']<40000],lambda x:next(label for top,label in [(3,'01..03'),(8,'04..08'),(16,'09..16'),(24,'17..24'),(35,'25..35'),(99999,'36+') ] if x['distance']<=top))))
    html+=bars('Сколько атак за ход',[(str(i) if i<3 else '3 и более',sum(min(3,x['n'])==i for x in own),len(own)) for i in range(4)])
    html+=bars('Освещение цели · успех героя',rates(buckets([x for x in hero if x['light']>=0],lambda x:'1. Темно' if x['light']<=26214 else '2. Полумрак' if x['light']<=39321 else '3. Сумерки' if x['light']<=52428 else '4. Светло')))
    html+=bars('Состояние цели · успех героя',rates(buckets(hero,lambda x:'Без сознания' if x['flags']&1 else 'Сбита с ног' if x['flags']&2 else 'Без падения')))
    html+='<h2>ОД и последствия атак</h2>'
    rows=[]
    for base,v in buckets(own,lambda x:x['base']):
        rows.append([base,len(v),avg([x['ap'] for x in v]),avg([x['end'] for x in v]),avg([x['n'] for x in v]),sum(x['single'] for x in v)])
    html+=table(['База ОД','Ходов','В начале','В конце','Атак за ход','Только промах'],rows)
    html+='<p>Начальные ОД включают действующие бонусы. Учитываются полные ходы без отметки загрузки. Короткие бои и прерванные ходы могут не попасть в выборку.</p>'
    rows=[]
    for name,v in buckets([x for x in shots if 'effects' in x],actor):
        rows.append([name,len(v),sum(bool(x['effects']&1) for x in v),sum(bool(x['effects']&2) for x in v),sum(bool(x['effects']&60) for x in v)])
    html+=table(['Атакующий','Расчётов урона','Нокаут*','Падение*','Травма конечностей*'],rows)
    html+='<h2>Фактический расход ОД между началом и концом атаки</h2>'
    rows=[]
    for (name,wp,mode,aim),v in buckets(shots,lambda x:(actor(x),x['weapon'],x['mode'],x['aimed'])):
        costs=[x['debit'] for x in v if 'debit' in x]
        rows.append([name,wmap.get(wp,wp),mode,aim,len(v),len(costs),avg(costs),sum(x['hit'] for x in v)])
    html+=table(['Кто','Оружие','Режим №','Прицел №','Атак','Замеров ОД','Средняя убыль ОД','Успех'],rows)
    samples=[e for e in events if e['kind']=='M']
    if samples:
        html+='<h2>Здоровье и магазины героя</h2><p>Последние 80 снимков. Раны могут быть на паузе в классическом режиме. −1 означает отсутствие оружия. Снимки не определяют причину потери здоровья.</p>'
        html+=table(['Загрузка','Бой','Ход','Момент','ОЗ','Ран','Яд','Правая / заряд','Левая / заряд'],[
            [x['segment'],x['battle'],x['turn'],{1:'Начало',0:'Конец',2:'Вне боя'}.get(x['boundary'],'?'),x['hp'],x['wounds'],x['poison'],str(x['right'])+' / '+str(x['rmag']),str(x['left'])+' / '+str(x['lmag'])] for x in samples[-80:]])
    html+='<h2>Проверка заявленного шанса</h2>'
    rows=[]
    for band,v in buckets([x for x in hero if 0<=x['chance']<=100],lambda x:min(4,x['chance']//20)):
        rows.append([str(band*20)+'..'+str(100 if band==4 else band*20+19)+'%',len(v),str(avg([x['chance'] for x in v]))+'%',pct(sum(x['hit'] for x in v),len(v))])
    html+=table(['Шанс','Атак','Средний прогноз','Успех'],rows)
    html+='<h2>Темп боёв</h2>'
    grouped=defaultdict(int)
    for x in own: grouped[x['segment'],x['battle']]+=1
    ended={(e['segment'],e['battle']) for e in events if e['kind']=='E' and e['reason']==-2}
    rejected={(x['segment'],x['battle']) for x in events if x['kind']=='T' and not x['side'] and x['loaded']}
    starts=Counter((x['segment'],x['battle']) for x in events if x['kind']=='T' and not x['side'] and x['start'])
    counts=[grouped[k] for k in ended & fights - rejected if grouped[k]>0 and grouped[k]==starts[k]]
    html+='<p>Среднее число полных ходов героя в завершённых боях: '+str(avg(counts))+'. В выборке: '+str(len(counts))+'.</p>'
    html+='<h2>Оружие героя</h2>'
    rows=[]
    for wp,v in buckets(hero,lambda x:x['weapon']):
        damage=[x['damage'] for x in v if 'damage' in x]
        losses=[x['hp_loss'] for x in v if 'hp_loss' in x]
        totals=[x['damage_total'] for x in v if 'damage_total' in x]
        rows.append([wmap.get(wp,'#'+str(wp)),len(v),sum(x['hit'] for x in v),sum(x['roll']==3 for x in v),avg(damage),avg(losses),sum(totals) if totals else 'н/д',damage.count(0),sum(x.get('intervened',0) for x in v),sum(x.get('spent',0) for x in v),sum('spent' in x for x in v)])
    html+=table(['Оружие','Атак','Успех','Крит','Ср. урон*','Ср. потеря ОЗ','Сумм. урон (все цели)','Нулевой*','Вмеш. хука','Убыль магазина','Замеров убыли'],rows)
    html+='<p>* Расчёт из HOOK_COMBATDAMAGE (для очередей и взрывов суммируются все попадания). Реальная потеря ОЗ берётся после анимации (событие C/7). Убыль магазина видна только при подтверждённой разнице счётчиков.</p>'
    mt=[x for x in hero if x['weapon'] in MELEE_THROW_PIDS or x['mode'] in (0,1,4,5)]
    js=[e for e in events if e['kind']=='J']
    if mt or js:
        html+='<h2>Холодный бой и метание</h2>'
        mrows=[]
        for wp,v in buckets(mt,lambda x:x['weapon']):
            losses=[x['hp_loss'] for x in v if 'hp_loss' in x]
            dists=[x['distance'] for x in v if 0<=x['distance']<40000]
            mrows.append([wmap.get(wp,'#'+str(wp)),len(v),pct(sum(x['hit'] for x in v),len(v)),avg(dists),avg(losses),sum(x.get('targets_hit',0)>1 for x in v)])
        html+=table(['Оружие','Атак','Успех','Ср. дист.','Ср. потеря ОЗ','Мультицель'],mrows)
        jstock=[]
        for sid,v in buckets(js,lambda x:x['segment']):
            if len(v)>1:
                for k,label in RES_EXT.items():
                    a,b=v[0][k],v[-1][k]
                    if a!=b: jstock.append([sid,label,a,b,f'{b-a:+}'])
        if jstock:
            html+=table(['Отрезок','Предмет','Начало','Конец','Разница'],jstock[-100:])
    ys=[e for e in events if e['kind']=='Y']
    if ys:
        html+='<h2>Перехват инициативы и пропуски хода</h2>'
        yrows=[]
        for side_id,v in buckets(ys,lambda x:x['side']):
            starts=[x for x in v if x['start']==1]
            ends=[x for x in v if x['start']==0]
            skips=sum(x['prior']==1 for x in starts)
            forced_end=sum(x['prior']==-1 for x in ends)
            yrows.append([{0:'Герой',1:'Спутник',2:'Враг/NPC'}.get(side_id,'?'),len(starts),skips,forced_end])
        html+=table(['Сторона','Начал ходов','Пропуски хода','Принуд. конец боя'],yrows)
    os_hits=[x for x in hero if 'tohit_capped' in x]
    if os_hits:
        html+='<h2>Укрытия и расчёт шанса (HOOK_TOHIT)</h2>'
        orows=[[wmap.get(x['weapon'],'#'+str(x['weapon'])),x['distance'],x['tohit_capped'],x['tohit_raw'],x['tohit_ret'],x['tohit_ret']-x['tohit_capped'],x['tohit_dist_flag'],x['hit']] for x in os_hits[-60:]]
        html+=table(['Оружие','Дист.','База (cap)','Raw','Итог хуков','Дельта','Учёт дист.','Попал'],orows)
        html+='<p>Примечание: gl_combat_ballistics.ssl может заранее перезаписывать arg0 через set_sfall_arg(0, new_hit), поэтому для оценки общего сдвига (укрытие/ночь/потолок) сравнивайте Raw и Итог хуков.</p>'
    ns=[e for e in events if e['kind']=='N']
    if ns:
        html+='<h2>Таймеры взрывчатки (HOOK_EXPLOSIVETIMER)</h2>'
        nrows=[[x['segment'],wmap.get(x['pid'],ITEM_NAMES.get(x['pid'],'#'+str(x['pid']))),x['ticks'],x['tile'],x['elev'],{1:'Провал',2:'Успех'}.get(x['res'],str(x['res'])),x['prior']] for x in ns[-60:]]
        html+=table(['Отрезок','Взрывчатка','Тики','Клетка','Этаж','Результат','Override'],nrows)
    cs_all=[e for e in events if e['kind']=='C']
    med=[e for e in cs_all if e['ctype'] in (1,2,3,4)]
    if med:
        html+='<h2>Результаты медицины и навыков (до -> после)</h2>'
        mrows=[]
        for (ct,ref),v in buckets(med,lambda x:(x['ctype'],x['ref'])):
            lbl={1:'Навык на цель (K): '+SKILL_NAMES.get(ref,'#'+str(ref)),2:'Предмет на цель (U): '+ITEM_NAMES.get(ref,'#'+str(ref)),3:'Навык (hook 21): '+SKILL_NAMES.get(ref,'#'+str(ref)),4:'Предмет (hook 18): '+ITEM_NAMES.get(ref,'#'+str(ref))}[ct]
            dhp=[x['after_a']-x['before_a'] for x in v]
            dwnd=[x['after_b']-x['before_b'] for x in v]
            dpsn=[x['after_c']-x['before_c'] for x in v]
            mrows.append([lbl,len(v),sum(d>0 for d in dhp),avg(dhp),sum(dwnd),sum(dpsn),sum(x['prior']>=0 for x in v)])
        html+=table(['Действие','Попыток','С ростом ОЗ','Ср. dОЗ','dРан','dЯд','Перехватов хуком'],mrows)
    reloads=[e for e in cs_all if e['ctype']==5]
    cfgs=[e for e in cs_all if e['ctype']==8]
    if reloads or cfgs:
        html+='<h2>Перезарядка в бою</h2>'
        if cfgs:
            c=cfgs[-1]
            html+=f'<p>Конфиг: RELOAD_COST={c["ref"]} (база {c["before_a"]} ОД), R1 штраф={c["after_a"]} ОД, IgnoreCreatures={c["before_b"]}, SneakOrRange={c["after_b"]}, MinDist={c["before_c"]}, Cover={c["after_c"]}, PlaytestMove={c["extra"]}.</p>'
        if reloads:
            html+=table(['Отрезок','Бой','Ход','Оружие','Магазин','ОД до -> после','Цена ОД','Рука'],[
                [x['segment'],x['battle'],x['turn'],wmap.get(x['ref'],'#'+str(x['ref'])),f'{x["before_a"]} -> {x["after_a"]}',f'{x["before_b"]} -> {x["after_b"]}',x['before_c'],{1:'Правая',2:'Левая'}.get(x['after_c'],'?')] for x in reloads[-60:]])
    non_atk=[e for e in cs_all if e['ctype']==6]
    if non_atk:
        html+='<h2>Потеря ОЗ вне атаки</h2>'
        causes={0:'Другое/скрипт',1:'Яд',2:'Раны/кровотечение',3:'Яд + раны'}
        html+=table(['Отрезок','Причина','ОЗ до -> после','dОЗ','Ран до -> после','Яд до -> после','dВремя'],[
            [x['segment'],causes.get(x['ref'],str(x['ref'])),f'{x["before_a"]} -> {x["after_a"]}',f'{x["after_a"]-x["before_a"]:+}',f'{x["before_b"]} -> {x["after_b"]}',f'{x["before_c"]} -> {x["after_c"]}',x['extra']] for x in non_atk[-60:]])
    y_ms=[e['dt_ms'] for e in ys if e['dt_ms']>=0]
    o_ms=[x['attack_ms'] for x in shots if 'attack_ms' in x and x['attack_ms']>=0]
    if y_ms or o_ms:
        html+='<h2>Производительность (get_uptime, мс)</h2>'
        prows=[]
        if y_ms: prows.append(['Ход / промежуток (Y)',len(y_ms),avg(y_ms),max(y_ms),sum(v>=250 for v in y_ms)])
        if o_ms: prows.append(['Атака A..R/F',len(o_ms),avg(o_ms),max(o_ms),sum(v>=250 for v in o_ms)])
        html+=table(['Метрика','Замеров','Среднее, мс','Макс, мс','Скачков >=250 мс'],prows)
    html+='<h2>Участники боя</h2>'
    rows=[]
    for name in sorted(set(map(actor,shots+turns))):
        ts=[x for x in turns if actor(x)==name]; xs=[x for x in shots if actor(x)==name]
        rows.append([name,len(ts),len(xs),pct(sum(x['hit'] for x in xs),len(xs)),sum(not x['n'] for x in ts),sum(not x['n'] and x['moved'] for x in ts),avg([x['end'] for x in ts])])
    html+=table(['Участник','Полных ходов','Атак','Успех','Без атак','Из них со сменой позиции','Остаток ОД'],rows)
    html+='<p>Прочие NPC включают нейтральных. Пропущенный ход не доказывает ошибку ИИ. Смена позиции определяется по начальной и конечной клетке.</p>'
    gear=[e for e in events if e['kind']=='G' and e['start']==1]
    if gear:
        traces=defaultdict(list)
        for e in events:
            if e['kind'] in ('Q','W','G'):
                traces[e['segment'],e['battle'],e['turn'],e['uid']].append(e)
        rows=[]
        for e in gear[-100:]:
            trace=traces[e['segment'],e['battle'],e['turn'],e['uid']]
            end=next((x for x in trace if x['kind']=='G' and not x['start']),{})
            free=max((x['clear'] for x in trace if x['kind']=='Q'),default='?')
            pref={3:'Стрельба в приоритете',4:'Стрельба',0:'Любое',1:'Ближний бой',2:'Ближний в приоритете'}.get(e['preference'],str(e['preference']))
            spacing={0:'Рядом',1:'Сближение',2:'Дистанция',3:'Самостоятельно',4:'Стоять'}.get(e['spacing'],'?')
            rows.append([str(e['segment'])+'/'+str(e['turn']),actor(dict(e,side=1)),pref,spacing,e['gap'],wmap.get(e['weapon'],e['weapon']),e['mag'],e['reserve'],free,end.get('weapon','?')])
        html+='<h2>Приказы и оружие спутников</h2>'+table(['Загрузка / ход','Кто','Приоритет','Приказ','До героя','В начале','Магазин','Запас','Чистых линий','В конце, №'],rows)
        html+='<p>Запас по калибру, до 128 позиций. Чистая линия в пределах дальности не гарантирует выстрела. Знак вопроса означает отсутствие замера. Последние 100 ходов.</p>'
    html+='<h2>Сравнение режимов для героя</h2>'
    meta_by={e['segment']:e for e in events if e['kind']=='L'}
    def mode(x):
        m=meta_by.get(x['segment'],{})
        return (m.get('build',-1),m.get('classic',-1),m.get('difficulty',-1))
    rows=[]
    for (build,c,d),xs in buckets(hero,mode):
        ts=[x for x in own if mode(x)==(build,c,d)]
        rows.append([build,{0:'UWE',1:'EcCo'}.get(c,'?'),d,len(xs),pct(sum(x['hit'] for x in xs),len(xs)),len(ts),pct(sum(x['single'] for x in ts),len(ts))])
    html+=table(['Метка','Режим','Сложность','Атак','Успех','Ходов','Только промах'],rows)
    html+='<h2>После каждой загрузки</h2>'
    rows=[]; stock=[]
    for sid,v in buckets(events,lambda x:x['segment']):
        meta=next((x for x in v if x['kind']=='L'),{})
        sv=[x for x in v if x['kind']=='S']
        rows.append([sid,meta.get('build','?'),meta.get('difficulty','?'),meta.get('classic','?'),meta.get('stance','?'),sv[-1]['level'] if sv else '?',len({x['battle'] for x in v if x['kind']=='B'}),len(sv)])
        if len(sv)>1:
            for k,name in RES.items():
                a,b=sv[0][k],sv[-1][k]
                if a!=b: stock.append([sid,name,a,b,f'{b-a:+}'])
    html+=table(['Отрезок','Метка сборки','Сложность','EcCo','Стойка','Уровень','Боёв','Снимков'],rows)
    html+='<p>Метка сборки задаётся локально. Флаги прочитаны из настроек, −1 означает отсутствие ключа. Общие графики объединяют все выбранные попытки, включая повторы.</p>'
    if len(stock)>100: html+='<p>Показаны 100 последних изменений. Полная выборка в CSV.</p>'; stock=stock[-100:]
    html+='<h2>Изменения запасов героя</h2>'+table(['Отрезок','Ресурс','Начало','Конец','Разница'],stock)
    html+='<p>Снимки инвентаря не складываются между загрузками. Для патронов здесь число предметов или пачек, без магазина. Разница включает торговлю, передачу и добычу.</p>'
    html+='<h2>Развитие героя</h2>'+table(['Отрезок','Уровень','Сила','Восприятие','Ловкость','Лёгкое','Тяжёлое','Энергооружие','Первая помощь','Доктор'],[[e[k] for k in ('segment','level','st','pe','ag','skill0','skill1','skill2','skill6','skill7')] for e in events if e['kind']=='P'][-60:])
    html+='<h2>Медицина и навыки</h2>'+table(['Запрос на действие','Количество'],[(label,sum(e['kind']==k and e[field]==i for e in events)) for label,k,field,i in [('Первая помощь','K','skill',6),('Доктор','K','skill',7),('Стимулятор','U','item',40),('Суперстимулятор','U','item',144),('Порошок','U','item',273)]])
    return html+'<p>Запрос не равен успешному лечению.</p><h2>Качество записей</h2>'+table(['Проверка','Случаев'],sorted((issues+errors).items()) or [('Замечаний по структуре нет',0)])

STYLE="""body{background:#121c20;color:#e5eee8;font:16px/1.5 system-ui;max-width:1080px;margin:32px auto;padding:0 16px}
h1,h2{color:#efc586;line-height:1.2}h2{font-size:20px;margin-top:30px}small,p{color:#b0c2c3}article{display:inline-block;background:#223237;border-radius:8px;margin:4px;padding:12px}
strong{display:block;color:#81e7bd;font-size:26px}.bar{display:grid;grid-template-columns:24% 39% 13% auto;gap:2%;align-items:center;margin:8px 0}
meter{width:100%;height:24px}meter::-webkit-meter-optimum-value{background:#64cfa8}meter::-webkit-meter-bar{background:#2a4145;border:none}
.scroll{overflow:auto}table{width:100%;border-collapse:collapse;text-align:right}td,th{border-bottom:1px solid #374849;padding:8px}td:first-child,th:first-child{text-align:left}
th{color:#87dbc2}a{color:#82d8c8}@media(max-width:600px){.bar{font-size:12px;grid-template-columns:28% 28% 15% auto}}"""
def publish(path,write):
    with tempfile.NamedTemporaryFile('w',dir=path.parent,encoding='utf-8-sig',newline='',delete=False) as f:
        try: write(f)
        except BaseException:
            f.close(); Path(f.name).unlink(missing_ok=True); raise
    try: os.replace(f.name,path)
    finally: Path(f.name).unlink(missing_ok=True)
def health(folder,events,errors,segment=None):
    warnings=[]; info=[]; rows=[]; build=None; cfg=configparser.ConfigParser(interpolation=None)
    if segment is None:
        try:
            cfg.read_string((folder/'local.ini').read_text('utf-8-sig'))
            if cfg.getint('Recorder','Enabled')!=1: warnings.append('Запись выключена.')
            pages=cfg.getint('Recorder','Pages')
            if pages>=4096: warnings.append('Достигнут лимит страниц. Запись остановится.')
            elif pages>=3900: warnings.append('Мало свободных страниц.')
            if pages!=max((e['page'] for e in events),default=0): warnings.append('Счётчик страниц расходится с журналом.')
            build=cfg.getint('Recorder','Build')
            ver=folder.parent.parent/'version.json'
            if ver.exists():
                actual=json.loads(ver.read_text('utf-8-sig'))['game_version']
                digits=actual.replace('.','')
                if str(build)!=digits:
                    if digits.isdecimal() and build>int(digits):
                        info.append(f'Локальная сборка Build {build} поверх базы {actual} (предрелизные правки).')
                    else:
                        warnings.append('Версия игры отличается от метки сборщика.')
        except (ValueError,OSError,configparser.Error,KeyError,AttributeError):
            warnings.append('Не удалось проверить настройки записи или версию игры.')
    if errors: warnings.append('Ошибки структуры журнала. Не использовать повреждённые отрезки для баланса.')
    groups=buckets(events,lambda e:e['segment'])
    for num,v in groups:
        counts=Counter(x['kind'] for x in v)
        label=next((x['build'] for x in v if x['kind']=='L'),'?')
        rev=next((x['revision'] for x in v if x['kind']=='I'),'?')
        ends=Counter(x['reason'] for x in v if x['kind']=='E')
        shots,_,_,issues=aggregate(v)
        rows.append([num,label,rev,counts['H'],counts['B'],ends[-2],ends[-1]+ends[-3],counts['A'],counts['R'],counts['F'],len(shots),counts['M'],counts['G'],counts['Q'],counts['W']])
        if num==groups[-1][0]:
            if counts['L']!=1 or not counts['H']: warnings.append('Нет подтверждения полного запуска последнего отрезка.')
            if build is not None and label!=build: warnings.append('Последняя запись относится к другой сборке.')
            if rev not in (4,5): warnings.append('Новая версия сборщика ещё не записала загрузку.')
            if not counts['A']: warnings.append('В последней загрузке пока нет атак.')
            elif not shots: warnings.append('В последней загрузке нет пригодных для расчёта атак.')
            if counts['A']!=counts['R'] or counts['A']!=counts['F']: warnings.append('Часть атак не имеет полной пары броска и окончания.')
            if counts['B']!=counts['E']: warnings.append('Есть бой без отметки выхода. Возможно, бой ещё идёт.')
            if any(x['kind']=='T' and x['side']==1 for x in v) and not counts['G']:
                warnings.append('Есть ходы спутников без данных об экипировке.')
            if rev in (4,5) and not counts['M']: warnings.append('Нет снимков здоровья.')
    if not groups: warnings.append('Записей пока нет.')
    return ('<h2>Проверка записи</h2>'
        +''.join('<p style="color:#ffb88a">'+escape(w)+'</p>' for w in warnings)
        +''.join('<p style="color:#87dbc2">'+escape(n)+'</p>' for n in info)
        +'<p>Это история записей. Она не доказывает, что сборщик активен сейчас. Повторные загрузки считаются отдельными попытками. Прерывание не означает победу или поражение.</p>'
        +table(['Загрузка','Версия','Сборщик','Отклик','Бои','Штатный выход','Прерывание или выход по состоянию','Атаки','Броски','Концы атак','В расчёте','Снимки ОЗ','Экипировка','Выбор цели','Выбор оружия'],rows[-30:])
        +(table(['Ошибки чтения','Число'],sorted(errors.items())) if errors else ''))

def generate(folder,segment=None):
    events,errors=read(folder)
    if segment is not None: events=[x for x in events if x['segment']==segment]
    dest=folder/('report' if segment is None else f'report_{segment}')
    dest.mkdir(exist_ok=True)
    head='Все попытки' if segment is None else 'Отрезок '+str(segment)
    html='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UWE · Статистика</title><style>'+STYLE+'</style><body><small>FALLOUT 2   /   UWE   ·   '+datetime.now().strftime('%d.%m.%Y %H:%M')+'</small><h1>Статистика игры · '+head+'</h1>'
    html+=health(folder,events,errors,segment)
    def cohort(group):
        m=next((x for x in group if x['kind']=='L'),{})
        return tuple(m.get(k,'?') for k in FIELDS['L'])
    groups=defaultdict(list)
    for _,group in buckets(events,lambda e:e['segment']):
        groups[cohort(group)].extend(group)
    weapons=load_weapon_names(folder)
    if not groups: html+=describe([],errors,weapons)
    for (diff,classic,stance,build),group in sorted(groups.items(),key=lambda pair:pair[1][-1]['segment'],reverse=True):
        label={0:'UWE',1:'EcCo'}.get(classic,'режим неизвестен')
        html+=f'<hr><h2>Запись {build} · {label} · сложность {diff} · стойка {stance}</h2>'
        html+=describe(group,Counter(),weapons)
    def export(f):
        names=['page','row','kind','unreliable']+COMMON+list(dict.fromkeys(i for fields in FIELDS.values() for i in fields))
        w=csv.DictWriter(f,fieldnames=names);w.writeheader();w.writerows(events)
    publish(dest/'events.csv',export)
    publish(dest/'index.html',lambda f:f.write(html+'<p><a href="events.csv">Все события · CSV</a></p></body></html>'))
    return dest,len(events),errors
if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--segment',type=int)
    cli.add_argument('--folder',type=Path,default=HOME)
    args=cli.parse_args()
    print(generate(args.folder,args.segment))
