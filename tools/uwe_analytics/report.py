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
 'J':'why knife spear sharp_spear pole throw_knife rock frag plasma pulse molotov flare brass spiked fist mega sledge crowbar wakizashi antidote radaway dynamite plastic',
 'ZG':'start uid pid packet preference spacing targeting minimum weapon mag ammo reserve price gap state',
 'ZT':'uid phase loaded override round ap tile weapon ammo flags',
 'ZQ':'uid target_calls weapon_calls selection_written weapon_written filtered truncated',
 'ZA':'owner_uid target_uid target_fid direction weapon_pid ammo_pid source_tile target_tile',
 'ZI':'uid reason open_seq elapsed_ms',
 'ZD':'dropped_long d_overflow page_no',
}
FIELDS={k:v.split() for k,v in FIELDS.items()}
TRACK_KINDS={'A','O','R','D','F'}
RET_COUNT_EXT={'Y','O','N'}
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
SHOTGUN_PIDS={94,242,268,354,385}
SHOTGUN_AMMO_PIDS={95,614,641}
AMMO_NAMES={95:'12 кал. картечь (#95)',614:'12 кал. пуля (#614)',641:'12 кал. магнум (#641)'}
ZI_REASONS={1:'Смена хода/выход без F',2:'Следующая атака без F',3:'Конец боя/карты без F'}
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
def read(folder, source='default'):
    events=[]; errors=Counter(); stats=Counter()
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
                    if len(f)<9 or f[0]!='1' or f[-1]!='Z': raise ValueError
                    k=f[7]; pay=f[8:-1]; np=len(pay)
                    recovered_c7=0; recovered_j15=0; ret_count=None
                    if k=='J' and np==15:
                        # Historical home v5 shotgun snapshot collided on tag 'J' -> map to ZG in memory.
                        k='ZG'; names=FIELDS['ZG']; recovered_j15=1
                        vals=list(map(int,f[1:7]+pay))
                        if vals[6] not in (0,1): raise ValueError
                        stats['recovered_j15']+=1
                    elif k=='C' and np==9 and pay[0]=='7':
                        # Historical work v5 short C,7 omitted reserved prior=0 before dt_ms.
                        names=FIELDS['C']; recovered_c7=1
                        vals=list(map(int,f[1:7]+pay[:8]+['0',pay[8]]))
                        stats['recovered_c7']+=1
                    elif k=='C' and pay and pay[0] in ('1','2','3','4') and np==len(FIELDS['C'])+1:
                        names=FIELDS['C']; ret_count=int(pay[-1])
                        vals=list(map(int,f[1:7]+pay[:-1]))
                    elif k in RET_COUNT_EXT and np==len(FIELDS[k])+1:
                        names=FIELDS[k]; ret_count=int(pay[-1])
                        vals=list(map(int,f[1:7]+pay[:-1]))
                    else:
                        names=FIELDS[k]
                        if np!=len(names): raise ValueError
                        vals=list(map(int,f[1:7]+pay))
                    if not 1<=vals[0]<=num or any(not -2147483648<=x<=2147483647 for x in vals): raise ValueError
                    e=dict(zip(COMMON+names,vals),kind=k,page=num,row=prev,source=source)
                    if recovered_c7: e['recovered_c7']=1
                    if recovered_j15: e['recovered_j15']=1
                    if ret_count is not None: e['ret_count']=ret_count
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
    # Two-pass per-segment schema resolution (I may arrive after L or other lines in older logs).
    seg_rev={}
    for e in events:
        if e['kind']=='I': seg_rev[e['segment']]=e['revision']
    for e in events:
        e['collector_rev']=seg_rev.get(e['segment'],0)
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

def read_many(sources):
    all_ev=[]; all_err=Counter()
    for label,folder in sources:
        ev,err=read(folder,source=label)
        all_ev.extend(ev)
        all_err.update(err)
    return all_ev,all_err

def aggregate(events):
    by=defaultdict(lambda:defaultdict(list)); turns=defaultdict(list); issues=Counter()
    shots=[]; complete=[]; unresolved=set(); fights=set()
    for pos,e in enumerate(events):
        src=e.get('source','default')
        s,b,t,a=(e[k] for k in COMMON[:4])
        k=e['kind']
        if e.get('unreliable'): unresolved.add((src,s,b,t))
        if k in TRACK_KINDS: by[src,s,b,t,a][k].append(dict(e,_pos=pos))
        if k=='C' and e['ctype']==7: by[src,s,b,t,a]['C'].append(dict(e,_pos=pos))
        if k=='T': turns[src,s,b,t].append(dict(e,_pos=pos))
        if k=='B': fights.add((src,s,b))
    for (src,s,b,t,a),group in by.items():
        key=src,s,b,t
        if len(group['A'])!=1 or len(group['R'])!=1:
            issues['Без однозначного броска']+=1; unresolved.add(key); continue
        x=group['A'][0].copy(); r=group['R'][0]
        if len(group['F'])!=1 or [k for k in group if k in {'A','R','F'}]!=['A','R','F']:
            issues['Нет последовательности начала, броска и конца']+=1; unresolved.add(key); continue
        pair=turns.get(key,[])
        if len(pair)==2 and not pair[0]['_pos']<x['_pos']<group['F'][0]['_pos']<pair[1]['_pos']:
            issues['Атака вне границ хода']+=1; unresolved.add(key); continue
        if r['actual']!=x['target']:
            issues['Перенаправление цели']+=1; unresolved.add(key); continue
        x.update({k:r[k] for k in FIELDS['R']})
        # P2-01: R.prior!=0 means at least one hook return existed, not necessarily an outcome change.
        x['intervened']=int(r['prior']!=0)
        x['ret_present']=int(r['prior']!=0)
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
            if 'ret_count' in o: x['tohit_ret_count']=o['ret_count']
        if group['C']:
            prim=[c for c in group['C'] if c['ref']==x['target']]
            if prim:
                p=prim[-1]
                x['hp_after']=p['after_a']
                x['hp_loss']=max(0,p['before_a']-p['after_a'])
                if 'attack_ms' not in x and p['extra']>=0: x['attack_ms']=p['extra']
                if not x['hit'] and x['hp_loss']>0:
                    x['miss_with_hp_loss']=1
                    issues['Промах броска / есть изменение ОЗ']+=1
            x['hp_loss_total']=sum(max(0,c['before_a']-c['after_a']) for c in group['C'])
            x['post_targets']=len({c['ref'] for c in group['C']})
        f=group['F'][0]
        if f['gun_after']==x['weapon'] and 0<=f['mag_after']<x['mag']:
            x['spent']=x['mag']-f['mag_after']
        if 0<=f['ap_after']<x['ap']: x['debit']=x['ap']-f['ap_after']
        if x.get('unreliable'):
            issues['Выстрелы из ненадёжных отрезков']+=1
        shots.append(x)
    grouped=defaultdict(list)
    for x in shots: grouped[x.get('source','default'),x['segment'],x['battle'],x['turn'],x['uid']].append(x)
    logged={(e.get('source','default'),e['segment']) for e in events if e['kind']=='L'}
    for key,pair in turns.items():
        if (len(pair)!=2 or [e['start'] for e in pair]!=[1,0] or any(e['loaded'] for e in pair)
            or pair[0]['uid']!=pair[1]['uid'] or key in unresolved):
            issues['Ходы вне выборки']+=1; continue
        h,j=pair; xs=grouped[key+(h['uid'],)]
        if (key[0],h['segment']) in logged and j['attack']-h['attack']!=len(xs):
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
    # P1-08: exclude shots belonging to unreliable segments from primary hero hit-% and bars.
    all_hero=[x for x in shots if x['side']==0]
    unrel_hero=[x for x in all_hero if x.get('unreliable')]
    hero=[x for x in all_hero if not x.get('unreliable')]
    own=[x for x in turns if x['side']==0]
    hits=sum(x['hit'] for x in hero); miss=sum(x['single'] for x in own)
    if events and not any(e['kind'] in ('A','R','T','S') for e in events):
        return '<h2>Нет данных для оценки баланса</h2><p>Записаны только служебные события. Проверьте сборщик после первого боя.</p>'
    html=''.join(f'<article>{k}<strong>{v}</strong></article>' for k,v in
        [('Начато боёв',len(fights)),('Атаки героя',len(hero)),('Успех броска',pct(hits,len(hero))),('Ходы с одним промахом',pct(miss,len(own))),('Смерти героя',sum(e['kind']=='X' and e['side']==0 for e in events))])
    if unrel_hero:
        html+=f'<p style="color:#ffb88a">Исключено выстрелов из ненадёжных отрезков (ошибки/разрывы): {len(unrel_hero)}.</p>'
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
    # P1-06: use triple keys (source, segment, battle) matching fights set.
    grouped=defaultdict(int)
    for x in own: grouped[x.get('source','default'),x['segment'],x['battle']]+=1
    ended={(e.get('source','default'),e['segment'],e['battle']) for e in events if e['kind']=='E' and e['reason']==-2}
    rejected={(x.get('source','default'),x['segment'],x['battle']) for x in events if x['kind']=='T' and not x['side'] and x['loaded']}
    starts=Counter((x.get('source','default'),x['segment'],x['battle']) for x in events if x['kind']=='T' and not x['side'] and x['start'])
    counts=[grouped[k] for k in ended & fights - rejected if grouped[k]>0 and grouped[k]==starts[k]]
    html+='<p>Среднее число полных ходов героя в завершённых боях: '+str(avg(counts))+'. В выборке: '+str(len(counts))+'.</p>'
    html+='<h2>Оружие героя</h2>'
    rows=[]
    for wp,v in buckets(hero,lambda x:x['weapon']):
        damage=[x['damage'] for x in v if 'damage' in x]
        losses=[x['hp_loss'] for x in v if 'hp_loss' in x]
        totals=[x['damage_total'] for x in v if 'damage_total' in x]
        rows.append([wmap.get(wp,'#'+str(wp)),len(v),sum(x['hit'] for x in v),sum(x['roll']==3 for x in v),avg(damage),avg(losses),sum(totals) if totals else 'н/д',damage.count(0),sum(x.get('ret_present',x.get('intervened',0)) for x in v),sum(x.get('spent',0) for x in v),sum('spent' in x for x in v)])
    html+=table(['Оружие','Атак','Успех','Крит','Ср. урон*','Ср. потеря ОЗ','Сумм. урон (все цели)','Нулевой*','Был возврат хука','Убыль магазина','Замеров убыли'],rows)
    html+='<p>* Расчёт из HOOK_COMBATDAMAGE (для очередей и взрывов суммируются все попадания). Реальная потеря ОЗ берётся после анимации (событие C/7). Колонка «Был возврат хука» отражает наличие возврата (ret_count &gt; 0 / R.prior != 0), а не гарантированное изменение исхода.</p>'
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
        # P1-06: group J inventory snapshots by (source, segment) so --combine never merges PCs.
        j_multi_src=len({e.get('source','default') for e in js})>1
        for (src,sid),v in buckets(js,lambda x:(x.get('source','default'),x['segment'])):
            if len(v)>1:
                seg_lbl=f'{src}:{sid}' if j_multi_src else sid
                for k,label in RES_EXT.items():
                    a,b=v[0][k],v[-1][k]
                    if a!=b: jstock.append([seg_lbl,label,a,b,f'{b-a:+}'])
        if jstock:
            html+=table(['Отрезок','Предмет','Начало','Конец','Разница'],jstock[-100:])
    ys=[e for e in events if e['kind']=='Y']
    if ys:
        html+='<h2>Перехват инициативы и пропуски хода</h2>'
        yrows=[]
        for side_id,v in buckets(ys,lambda x:x['side']):
            starts=[x for x in v if x['start']==1]
            ends=[x for x in v if x['start']==0]
            # P2-01: separate confirmed override values (ret_count > 0) from legacy records without ret_count.
            skips=sum(x['prior']==1 for x in starts if x.get('ret_count',0)>0)
            forced_end=sum(x['prior']==-1 for x in ends if x.get('ret_count',0)>0)
            legacy_cnt=sum('ret_count' not in x and x['prior']!=0 for x in v)
            ret_cnt=sum(x.get('ret_count',0)>0 for x in v)
            yrows.append([{0:'Герой',1:'Спутник',2:'Враг/NPC'}.get(side_id,'?'),len(starts),skips,forced_end,ret_cnt,legacy_cnt])
        html+=table(['Сторона','Начал ходов','Override пропуск (ret_count>0)','Override конец боя (ret_count>0)','С возвратом хука','Старых non-zero (без ret_count)'],yrows)
    os_hits=[x for x in hero if 'tohit_capped' in x]
    if os_hits:
        html+='<h2>Укрытия и расчёт шанса (HOOK_TOHIT)</h2>'
        # P1-07: show tohit_ret and delta ONLY when collector_rev >= 51 and tohit_ret_count > 0.
        orows=[]
        for x in os_hits[-60:]:
            rev=x.get('collector_rev',0)
            rc=x.get('tohit_ret_count')
            if rev>=51 and rc is not None:
                if rc>0:
                    ret_cell=x['tohit_ret']; delta_cell=x['tohit_ret']-x['tohit_capped']
                else:
                    ret_cell='нет возврата'; delta_cell='н/д'
            else:
                ret_cell='неизвестно (счётчик)'; delta_cell='н/д'
            orows.append([wmap.get(x['weapon'],'#'+str(x['weapon'])),x['distance'],x['tohit_capped'],x['tohit_raw'],ret_cell,delta_cell,x['tohit_dist_flag'],x['hit']])
        html+=table(['Оружие','Дист.','База (cap)','Raw','Итог хуков','Дельта','Учёт дист.','Попал'],orows)
        html+='<p>Примечание: gl_combat_ballistics.ssl может заранее перезаписывать arg0 через set_sfall_arg(0, new_hit), поэтому для оценки общего сдвига (укрытие/ночь/потолок) сравнивайте Raw и Итог хуков. Для старых логов (I &lt;= 5) или при ret_count == 0 дельта не вычисляется.</p>'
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
    return html+'<p>Запрос не равен успешному лечению.</p>'+describe_v51_sections(events,shots,wmap)+'<h2>Качество записей</h2>'+table(['Проверка','Случаев'],sorted((issues+errors).items()) or [('Замечаний по структуре нет',0)])

def _src_loc(e):
    return f"{e.get('source','default')}:p{e.get('page','?')}:{e.get('row','?')}"

def _sg_band(d):
    if d is None or d<0 or d>=40000: return 'н/д'
    for top,lbl in [(4,'01–04'),(8,'05–08'),(12,'09–12'),(16,'13–16'),(18,'17–18'),(99999,'19+')]:
        if d<=top: return lbl
    return '19+'

def describe_v51_sections(events,shots,wmap):
    parts=[]
    # 1. Дробовики вне партии (ZG + A/R/D/F + C7)
    zgs=[e for e in events if e['kind']=='ZG']
    sg_shots=[x for x in shots if x['side']==2 and (x['weapon'] in SHOTGUN_PIDS or x['ammo'] in SHOTGUN_AMMO_PIDS)]
    parts.append('<h2>Дробовики вне партии (ZG + A/R/D/F + C7)</h2>')
    if not zgs and not sg_shots:
        parts.append('<p>Наблюдений по дробовикам вне партии (ZG или выстрелы калибра 12) в этой выборке пока нет. Для появления данных нужен бой с вооружёнными дробовиками NPC в сборщике v5.1 (I=51) или исторические записи J15.</p>')
    else:
        parts.append('<p>Показаны стрелки вне партии (side=2); без подтверждённой атаки или боя они не считаются врагами автоматически. Расстояние до жертвы (A) и дистанция до героя (ZG) разделены. Урон за попытку и за попадание считаются отдельно; старые записи без D не подменяются нулём.</p>')
        zg_by_turn=defaultdict(list)
        for z in zgs:
            zg_by_turn[z.get('source','default'),z['segment'],z['battle'],z['turn'],z['uid']].append(z)
        if sg_shots:
            parts.append(bars('Дробовики вне партии · успех по дистанции до жертвы (A)',[
                (lbl,sum(x['hit'] for x in v),len(v))
                for lbl,v in buckets(sg_shots,lambda x:_sg_band(x['distance']))
            ]))
            srows=[]
            for (ammo,mode,band),v in buckets(sg_shots,lambda x:(x['ammo'],x['mode'],_sg_band(x['distance']))):
                dmg_hits=[x['damage'] for x in v if x['hit'] and 'damage' in x]
                dmg_att=[(x['damage'] if x['hit'] else 0) for x in v if (not x['hit']) or ('damage' in x)]
                losses=[x['hp_loss'] for x in v if 'hp_loss' in x]
                spent=[x['spent'] for x in v if 'spent' in x]
                srows.append([
                    AMMO_NAMES.get(ammo,'#'+str(ammo)),
                    {2:'Одиночный',3:'Очередь',6:'Одиночный',7:'Очередь'}.get(mode,str(mode)),
                    band,len(v),sum(x['hit'] for x in v),pct(sum(x['hit'] for x in v),len(v)),
                    avg(dmg_att),avg(dmg_hits),avg(losses),sum(spent) if spent else 'н/д',len(spent)
                ])
            parts.append(table(['Патрон','Режим','Дист. до цели','Попыток','Попаданий','Успех','Урон/попытку','Урон/попадание','Ср. потеря ОЗ (C7)','Расход (F)','Замеров F'],srows))
        drows=[]
        for x in sg_shots[-80:]:
            zt=zg_by_turn.get((x.get('source','default'),x['segment'],x['battle'],x['turn'],x['uid']),[])
            z0=next((z for z in zt if z['start']==1),zt[0] if zt else None)
            z1=next((z for z in zt if z['start']==0),None)
            switched='Да' if (z0 and z1 and z0['weapon']!=z1['weapon']) else ('Нет' if (z0 and z1) else 'н/д')
            drows.append([
                _src_loc(x),f"{x['uid']}/{x['pid']}",wmap.get(x['weapon'],'#'+str(x['weapon'])),
                AMMO_NAMES.get(x['ammo'],'#'+str(x['ammo'])),x['mode'],x['distance'],
                z0['gap'] if z0 else 'н/д',
                f"{z0['mag']}->{z1['mag']}" if (z0 and z1) else (z0['mag'] if z0 else x['mag']),
                z0['reserve'] if z0 else 'н/д',switched,
                x.get('spent','н/д'),x.get('damage','н/д'),x.get('hp_loss','н/д')
            ])
        # Also include ZG turns with no recorded shotgun shot so ammo/weapon switches stay visible.
        seen_sg={(x.get('source','default'),x['segment'],x['battle'],x['turn'],x['uid']) for x in sg_shots}
        for key,zt in sorted(zg_by_turn.items())[-80:]:
            if key in seen_sg: continue
            z0=next((z for z in zt if z['start']==1),zt[0])
            z1=next((z for z in zt if z['start']==0),None)
            switched='Да' if (z1 and z0['weapon']!=z1['weapon']) else ('Нет' if z1 else 'н/д')
            drows.append([
                _src_loc(z0),f"{z0['uid']}/{z0['pid']}",wmap.get(z0['weapon'],'#'+str(z0['weapon'])),
                AMMO_NAMES.get(z0['ammo'],'#'+str(z0['ammo'])),'без выстр.','н/д',z0['gap'],
                f"{z0['mag']}->{z1['mag']}" if z1 else z0['mag'],z0['reserve'],switched,'н/д','н/д','н/д'
            ])
        parts.append(table(['Источник/стр/строка','UID/PID','Оружие','Патрон','Режим','До цели (A)','До героя (ZG)','Магазин','Запас','Смена','Расход (F)','Урон (D)','Потеря ОЗ (C7)'],drows[-80:]))

    # 2. Решения ИИ (G/ZG, T/Y/ZT, Q/W/ZQ)
    ai_kinds={'G','ZG','T','Y','ZT','Q','W','ZQ'}
    ai_buckets=defaultdict(list)
    for e in events:
        if e['kind'] in ai_kinds and (e['kind'] not in ('T','Y') or e.get('side',1)!=0):
            ai_buckets[e.get('source','default'),e['segment'],e['battle'],e['turn'],e['uid']].append(e)
    shots_by_actor=defaultdict(list)
    for x in shots:
        shots_by_actor[x.get('source','default'),x['segment'],x['battle'],x['turn'],x['uid']].append(x)
    parts.append('<h2>Решения ИИ (G/ZG, T/Y/ZT, Q/W/ZQ)</h2>')
    if not ai_buckets:
        parts.append('<p>Детальных записей решений ИИ (G/ZG, T/Y/ZT, Q/W/ZQ) в этой выборке пока нет. Для полного разбора фазы 2 и перехватов нужны логи сборщика v5.1 (I=51).</p>')
    else:
        parts.append('<p>Сводка по ходам ИИ (спутники и прочие NPC). Смещение между начальной и конечной клеткой не равно длине пройденного пути. Отсутствие атаки не означает ошибку ИИ без подтверждённых цели, видимости и стоимости действия.</p>')
        pref_map={0:'Любое',1:'Ближний',2:'Ближний+',3:'Стрельба+',4:'Стрельба'}
        sp_map={0:'Рядом',1:'Сближ.',2:'Дист.',3:'Сам',4:'Стоять'}
        ai_rows=[]; c_total=0; c_switch=0; c_filtered=0; c_trunc=0; c_nocall=0; c_intercept=0; c_incomp=0
        for key,evs in sorted(ai_buckets.items()):
            src,seg,bat,trn,uid=key
            c_total+=1
            ts=[e for e in evs if e['kind']=='T']
            ys=[e for e in evs if e['kind']=='Y']
            zts=[e for e in evs if e['kind']=='ZT']
            gs=[e for e in evs if e['kind'] in ('G','ZG')]
            qs=[e for e in evs if e['kind']=='Q']
            ws=[e for e in evs if e['kind']=='W']
            zqs=[e for e in evs if e['kind']=='ZQ']
            t0=next((e for e in ts if e['start']==1),None)
            t1=next((e for e in ts if e['start']==0),None)
            g0=next((e for e in gs if e['start']==1),gs[0] if gs else None)
            g1=next((e for e in gs if e['start']==0),None)
            zt=zts[-1] if zts else None
            zq=zqs[-1] if zqs else None
            first=evs[0]
            pid=(t0 or g0 or {}).get('pid','?')
            order=f"{pref_map.get(g0['preference'],g0['preference'])} / {sp_map.get(g0['spacing'],g0['spacing'])}" if g0 else 'н/д'
            tile_s=t0['tile'] if t0 else (zt['tile'] if zt else None)
            tile_e=t1['tile'] if t1 else None
            pos_str=f"{tile_s}->{tile_e}" if (tile_s is not None and tile_e is not None) else (str(tile_s) if tile_s is not None else 'н/д')
            if tile_s is not None and tile_e is not None and tile_s!=tile_e: pos_str+=' (смещ.)'
            ap_s=t0['ap'] if t0 else (zt['ap'] if zt else None)
            ap_e=t1['ap'] if t1 else None
            ap_str=f"{ap_s}->{ap_e}" if (ap_s is not None and ap_e is not None) else (str(ap_s) if ap_s is not None else 'н/д')
            w_s=g0['weapon'] if g0 else (t0['right'] if t0 else (zt['weapon'] if zt else None))
            w_e=g1['weapon'] if g1 else (t1['right'] if t1 else None)
            w_switched=(w_s is not None and w_e is not None and w_s!=w_e)
            if w_switched: c_switch+=1
            w_str=f"{wmap.get(w_s,w_s)}->{wmap.get(w_e,w_e)}" if w_switched else (wmap.get(w_s,'#'+str(w_s)) if w_s is not None else 'н/д')
            if zq:
                if zq['target_calls']==0 and zq['weapon_calls']==0:
                    hook_st='нет вызовов'; c_nocall+=1
                else:
                    tags=[]
                    if zq['filtered']>0: tags.append(f"фильтр:{zq['filtered']}"); c_filtered+=1
                    if zq['truncated']>0: tags.append(f"усеч:{zq['truncated']}"); c_trunc+=1
                    tags.append(f"цель:{zq['target_calls']}/{zq['selection_written']}")
                    tags.append(f"ор:{zq['weapon_calls']}/{zq['weapon_written']}")
                    hook_st=', '.join(tags)
            elif qs or ws:
                hook_st=f"Q:{len(qs)} W:{len(ws)}"
            else:
                hook_st='нет Q/W/ZQ'; c_nocall+=1
            # P2-01: separate Y hook return presence (ret_count > 0) from ZT override value.
            y_has_ret=any((e.get('ret_count',0)>0 if 'ret_count' in e else e['prior']!=0) for e in ys)
            zt_has_ov=any(e['override']!=0 for e in zts)
            inter=y_has_ret or zt_has_ov
            if inter: c_intercept+=1
            incomp=not (t0 and t1)
            if incomp: c_incomp+=1
            flags=[]
            if zt: flags.append(f"ф2(ov={zt['override']})")
            if any(e.get('ret_count',0)>0 for e in ys): flags.append('возврат Y (ret_count>0)')
            elif any('ret_count' not in e and e['prior']!=0 for e in ys): flags.append('legacy Y.prior!=0')
            if incomp: flags.append('неполн.')
            n_atk=len(shots_by_actor.get(key,[]))
            ai_rows.append([_src_loc(first),f"{uid}/{pid}",order,pos_str,ap_str,w_str,hook_st,n_atk,', '.join(flags) or 'штатно'])
        parts.append(bars('Решения ИИ · структура ходов',[
            ('Смена оружия',c_switch,c_total),
            ('Фильтрация целей (ZQ)',c_filtered,c_total),
            ('Усечение списка (ZQ)',c_trunc,c_total),
            ('Без вызовов Q/W/ZQ',c_nocall,c_total),
            ('Был возврат хука Y / ov ZT',c_intercept,c_total),
            ('Неполные записи хода',c_incomp,c_total),
        ]))
        parts.append(table(['Источник/стр/строка','UID/PID','Приказ','Позиция (смещ.)','ОД','Оружие','Выбор цели/оружия','Атак','Статус'],ai_rows[-100:]))

    # 3. Оборванные атаки и особые исходы (A/ZA/ZI/F/C7, без двойного счёта ZI и отсутствующего F)
    atk_groups=defaultdict(lambda:defaultdict(list))
    zis=[]
    for e in events:
        src=e.get('source','default')
        k=e['kind']
        if k in ('A','R','F','ZA'):
            atk_groups[src,e['segment'],e['battle'],e['turn'],e['attack']][k].append(e)
        elif k=='C' and e['ctype']==7:
            atk_groups[src,e['segment'],e['battle'],e['turn'],e['attack']]['C'].append(e)
        elif k=='ZI':
            zis.append(e)
    zi_by_atk={}
    orphan_zis=[]
    for z in zis:
        src=z.get('source','default')
        seq=z['open_seq'] if z['open_seq']>0 else z['attack']
        k_match=(src,z['segment'],z['battle'],z['turn'],seq)
        if k_match in atk_groups:
            zi_by_atk[k_match]=z
        else:
            # Also try matching by attack number in same turn if open_seq differed
            k_alt=(src,z['segment'],z['battle'],z['turn'],z['attack'])
            if k_alt in atk_groups:
                zi_by_atk[k_alt]=z
            else:
                orphan_zis.append(z)
    anomalies=[]
    for key,grp in sorted(atk_groups.items()):
        a_list=grp['A']; r_list=grp['R']; f_list=grp['F']; za_list=grp['ZA']; c_list=grp['C']
        zi=zi_by_atk.get(key)
        if not a_list and not zi: continue
        a0=a_list[0] if a_list else None
        za0=za_list[0] if za_list else None
        r0=r_list[0] if r_list else None
        mp=a0['map'] if a0 else (zi['map'] if zi else '?')
        fid=za0['target_fid'] if za0 else 'н/д'
        tpid=a0['target_pid'] if a0 else 'н/д'
        wpid=a0['weapon'] if a0 else (za0['weapon_pid'] if za0 else None)
        wlabel=wmap.get(wpid,'#'+str(wpid)) if wpid is not None else 'н/д'
        loc=_src_loc(a0 or zi)
        # Classify uniquely (zero double-counting of ZI and missing F)
        if a0 and len(a_list)==1 and len(r_list)==1 and len(f_list)==1:
            if r0['actual']!=a0['target']:
                anomalies.append(('Перенаправление цели',mp,fid,tpid,wlabel,f"target={a0['target']}->actual={r0['actual']}",loc))
            else:
                prim=[c for c in c_list if c['ref']==a0['target']]
                hp_loss=max(0,prim[-1]['before_a']-prim[-1]['after_a']) if prim else 0
                if r0['roll']<2 and hp_loss>0:
                    anomalies.append(('Промах с потерей ОЗ',mp,fid,tpid,wlabel,f"roll={r0['roll']}, d={a0['distance']}, -ОЗ={hp_loss}",loc))
        elif zi is not None or (a0 and not f_list):
            rsn=ZI_REASONS.get(zi['reason'],f"ZI#{zi['reason']}") if zi else 'Нет события F'
            det=f"ZI({rsn})" if zi else 'Нет F'
            if zi and not f_list: det+=' + нет F (учтено 1 раз)'
            if zi: det+=f", {zi['elapsed_ms']}мс"
            anomalies.append(('Оборванная атака (ZI/без F)',mp,fid,tpid,wlabel,det,loc))
        elif a0 and (not r_list or len(r_list)!=1 or len(f_list)!=1):
            anomalies.append(('Неизвестный исход',mp,fid,tpid,wlabel,f"A={len(a_list)}, R={len(r_list)}, F={len(f_list)}",loc))
    for z in orphan_zis:
        anomalies.append(('Оборванная атака (ZI/без F)',z['map'],'н/д','н/д','н/д',f"ZI#{z['reason']} open_seq={z['open_seq']} (без A)",_src_loc(z)))
    parts.append('<h2>Оборванные атаки и особые исходы (A/ZA/ZI/F/C7)</h2>')
    if not anomalies:
        parts.append('<p>Оборванных атак, перенаправлений и промахов с потерей ОЗ в этой выборке не зафиксировано. Примечание: событие C7 может приходить после F и привязано по номеру атаки.</p>')
    else:
        parts.append('<p>ZI и отсутствие F для одной атаки объединены без двойного счёта. Промахи с изменением ОЗ, перенаправления и неизвестные исходы показаны отдельно. C7 может следовать после F.</p>')
        by_cat=Counter(x[0] for x in anomalies)
        parts.append(bars('Особые исходы · распределение',[
            (cat,cnt,len(anomalies)) for cat,cnt in sorted(by_cat.items())
        ]))
        g_cnt=Counter((x[1],x[2],x[3],x[4],x[0]) for x in anomalies)
        parts.append(table(['Карта','FID цели','PID цели','Оружие','Категория','Случаев'],[
            [mp,fid,tpid,wl,cat,cnt] for (mp,fid,tpid,wl,cat),cnt in sorted(g_cnt.items(),key=lambda kv:(-kv[1],tuple(str(z) for z in kv[0])))
        ]))
        parts.append(table(['Источник/стр/строка','Карта','FID цели','PID цели','Оружие','Категория','Детали'],[
            [x[6],x[1],x[2],x[3],x[4],x[0],x[5]] for x in anomalies[-80:]
        ]))
    return ''.join(parts)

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
def _diag_totals(events):
    by_seg_drop=defaultdict(int); by_seg_ovf=defaultdict(int); max_page=0
    for e in events:
        if e.get('page',0)>max_page: max_page=e['page']
        if e['kind']=='ZD':
            sk=(e.get('source','default'),e['segment'])
            by_seg_drop[sk]=max(by_seg_drop[sk],e.get('dropped_long',0))
            by_seg_ovf[sk]=max(by_seg_ovf[sk],e.get('d_overflow',0))
            max_page=max(max_page,e.get('page_no',0))
    return sum(by_seg_drop.values()),sum(by_seg_ovf.values()),max_page

def health(folder,events,errors,segment=None):
    warnings=[]; info=[]; rows=[]; build=None; cfg=configparser.ConfigParser(interpolation=None)
    dropped_long,d_overflow,diag_max_page=_diag_totals(events)
    pages_val=None
    if segment is None:
        try:
            cfg.read_string((folder/'local.ini').read_text('utf-8-sig'))
            if cfg.getint('Recorder','Enabled')!=1: warnings.append('Запись выключена.')
            pages=cfg.getint('Recorder','Pages')
            pages_val=pages
            if pages>=4096: warnings.append('Достигнут лимит страниц (4096/4096). Запись остановится.')
            elif pages>=3900: warnings.append(f'Мало свободных страниц ({pages}/4096).')
            else: info.append(f'Лимит страниц: {pages}/4096.')
            if pages!=max((e['page'] for e in events),default=0): warnings.append('Счётчик страниц расходится с журналом.')
            build=cfg.getint('Recorder','Build')
            ver=folder.parent.parent/'version.json'
            revs=sorted({e['revision'] for e in events if e['kind']=='I'})
            rev_str=', '.join(map(str,revs)) if revs else 'нет I'
            if ver.exists():
                actual=json.loads(ver.read_text('utf-8-sig'))['game_version']
                info.append(f'Версия игры (version.json): {actual} · метка сборщика (local.ini Build): {build} · подтверждённая ревизия (I): {rev_str}.')
                digits=actual.replace('.','')
                if str(build)!=digits:
                    if digits.isdecimal() and build>int(digits):
                        info.append(f'Локальная сборка Build {build} поверх базы {actual} (предрелизные правки).')
                    else:
                        warnings.append('Версия игры отличается от метки сборщика.')
            else:
                info.append(f'Метка сборщика (local.ini Build): {build} · подтверждённая ревизия (I): {rev_str}.')
        except (ValueError,OSError,configparser.Error,KeyError,AttributeError):
            warnings.append('Не удалось проверить настройки записи или версию игры.')
    if pages_val is None and diag_max_page>=4096:
        warnings.append(f'Достигнут лимит страниц ({diag_max_page}/4096). Запись остановится.')
    if dropped_long>0:
        warnings.append(f'Отброшено длинных записей (dropped_long > 220 Б): {dropped_long}.')
    else:
        info.append('Потери длинных записей (dropped_long): 0.')
    if d_overflow>0:
        warnings.append(f'Переполнение слотов целей C,7 (d_overflow >= 6): {d_overflow}.')
    else:
        info.append('Переполнение слотов целей (d_overflow): 0.')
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
            if rev not in (4,5,51): warnings.append('Новая версия сборщика ещё не записала загрузку.')
            if not counts['A']: warnings.append('В последней загрузке пока нет атак.')
            elif not shots: warnings.append('В последней загрузке нет пригодных для расчёта атак.')
            if counts['A']!=counts['R'] or counts['A']!=counts['F']: warnings.append('Часть атак не имеет полной пары броска и окончания.')
            if counts['B']!=counts['E']: warnings.append('Есть бой без отметки выхода. Возможно, бой ещё идёт.')
            if any(x['kind']=='T' and x['side']==1 for x in v) and not counts['G']:
                warnings.append('Есть ходы спутников без данных об экипировке.')
            if rev in (4,5,51) and not counts['M']: warnings.append('Нет снимков здоровья.')
    if not groups: warnings.append('Записей пока нет.')
    return ('<h2>Проверка записи</h2>'
        +''.join('<p style="color:#ffb88a">'+escape(w)+'</p>' for w in warnings)
        +''.join('<p style="color:#87dbc2">'+escape(n)+'</p>' for n in info)
        +'<p>Это история записей. Она не доказывает, что сборщик активен сейчас. Повторные загрузки считаются отдельными попытками. Прерывание не означает победу или поражение.</p>'
        +table(['Загрузка','Версия','Сборщик','Отклик','Бои','Штатный выход','Прерывание или выход по состоянию','Атаки','Броски','Концы атак','В расчёте','Снимки ОЗ','Экипировка','Выбор цели','Выбор оружия'],rows[-30:])
        +(table(['Ошибки чтения','Число'],sorted(errors.items())) if errors else ''))

def engine_log_section(folder,limit=15):
    log=Path(folder).parent/'sfall-log.txt'
    if not log.is_file(): return ''
    try: lines=log.read_bytes().decode('cp1251','replace').splitlines()
    except OSError: return ''
    script=Counter(); heap=[]; art=Counter(); seq=0
    rx=re.compile(r'Script Error:\s*(\S+?):\s*(.*)')
    for n,ln in enumerate(lines,1):
        m=rx.search(ln)
        if m: script[(m.group(1),m.group(2).strip()[:70])]+=1; continue
        m=re.search(r'Heap Warning: Could not allocate block of (\d+) bytes',ln)
        if m: heap.append(int(m.group(1))); continue
        m=re.search(r'Art file not found:\s*(\S+)',ln)
        if m: art[m.group(1)]+=1; continue
        if 'Something went wrong with a ranged attack sequence' in ln: seq+=1
    h='<h2>Ошибки движка (sfall-log.txt)</h2>'
    if not (script or heap or art or seq):
        return h+'<p style="color:#87dbc2">Ошибок скриптов, кучи и анимаций в логе нет.</p>'
    h+='<p>Это журнал движка, а не анализатора. Он показывает причины обрывов атак.</p>'
    if art: h+=table(['Нет файла анимации','Раз'],[[k,v] for k,v in art.most_common(limit)])
    if seq: h+=f'<p style="color:#ffb88a">Оборванных атак по записи движка: {seq}.</p>'
    if script: h+=table(['Скрипт','Ошибка','Раз'],[[k[0],k[1],v] for k,v in script.most_common(limit)])
    if heap: h+=f'<p>Heap Warning: {len(heap)} раз, размеры блоков {sorted(set(heap))} байт.</p>'
    return h
def broken_attacks_section(events,wmap=None,limit=25):
    wmap=wmap or WEAPONS
    by=defaultdict(lambda:defaultdict(list))
    for e in events:
        if e['kind'] in ('A','R','F','ZI') and e.get('battle') is not None:
            by[(e.get('source','default'),e['segment'],e['battle'],e['turn'],e['attack'])][e['kind']].append(e)
    rows=[]
    for key,g in by.items():
        if not g['A'] or (g['F'] and g['R']): continue
        a=g['A'][0]; miss=[k for k in ('R','F') if not g[k]]
        zi=ZI_REASONS.get(g['ZI'][0].get('reason')) if g['ZI'] else ''
        rows.append([key[1],key[2],key[3],wmap.get(a['weapon'],f"#{a['weapon']}"),a['target_pid'],a['target'],a.get('distance','?'),'нет '+'+'.join(miss),zi or ''])
    h='<h2>Оборванные атаки (есть начало, нет броска или конца)</h2>'
    if not rows: return h+'<p style="color:#87dbc2">Таких атак нет.</p>'
    by_t=Counter((r[4],r[5]) for r in rows).most_common(3)
    h+=f'<p style="color:#ffb88a">Всего: {len(rows)}. Чаще всего цель (PID, объект): '+escape(', '.join(f'{p}/{o} ×{n}' for (p,o),n in by_t))+'. Сверяй с секцией ошибок движка выше.</p>'
    return h+table(['Загрузка','Бой','Ход','Оружие','PID цели','Объект цели','Дистанция','Чего нет','Причина ZI'],rows[:limit])
def write_health_json(folder,events,errors):
    folder=Path(folder); gp=folder.parent
    dropped_long,d_overflow,diag_max_page=_diag_totals(events)
    pages=max((e['page'] for e in events),default=0)
    info={'generated':datetime.now().isoformat(timespec='seconds'),'events':len(events),'read_errors':sum(errors.values()),'pages':pages,'page_limit':4096,'page_limit_reached':max(pages,diag_max_page)>=4096,'dropped_long':dropped_long,'d_overflow':d_overflow}
    info['revisions']=sorted({e['revision'] for e in events if e['kind']=='I'})
    info['kinds']=dict(Counter(e['kind'] for e in events))
    p=gp/'patch099.dat'
    if p.is_file():
        import hashlib; info['patch099']={'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
    v=gp/'version.json'
    if v.is_file():
        try: info['game_version']=json.loads(v.read_text('utf-8-sig')).get('game_version')
        except (OSError,ValueError): pass
    try: publish(folder/'health.json',lambda f:f.write(json.dumps(info,ensure_ascii=False,indent=1)))
    except OSError: pass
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
    if segment is None: html+=engine_log_section(folder)
    html+=broken_attacks_section(events,weapons)
    if segment is None: write_health_json(folder,events,errors)
    if not groups: html+=describe([],errors,weapons)
    for (diff,classic,stance,build),group in sorted(groups.items(),key=lambda pair:pair[1][-1]['segment'],reverse=True):
        label={0:'UWE',1:'EcCo'}.get(classic,'режим неизвестен')
        html+=f'<hr><h2>Запись {build} · {label} · сложность {diff} · стойка {stance}</h2>'
        html+=describe(group,Counter(),weapons)
    def export(f):
        names=['source','page','row','kind','unreliable','recovered_c7','recovered_j15','ret_count']+COMMON+list(dict.fromkeys(i for fields in FIELDS.values() for i in fields))
        w=csv.DictWriter(f,fieldnames=names,extrasaction='ignore');w.writeheader();w.writerows(events)
    publish(dest/'events.csv',export)
    publish(dest/'index.html',lambda f:f.write(html+'<p><a href="events.csv">Все события · CSV</a></p></body></html>'))
    return dest,len(events),errors
def generate_combined(sources,out_dir):
    events,errors=read_many(sources)
    dest=Path(out_dir)
    dest.mkdir(parents=True,exist_ok=True)
    src_labels=', '.join(lbl for lbl,_ in sources)
    html='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>UWE · Объединённая статистика</title><style>'+STYLE+'</style><body><small>FALLOUT 2   /   UWE   ·   '+datetime.now().strftime('%d.%m.%Y %H:%M')+'</small><h1>Объединённая статистика · '+escape(src_labels)+'</h1>'
    html+='<p>Источники (ПК), режимы, версии и загрузки не смешиваются между собой. Каждая когорта ниже относится к одному ПК и одной конфигурации.</p>'
    for lbl,folder in sources:
        sub_ev=[e for e in events if e.get('source')==lbl]
        _,sub_err=read(folder,source=lbl)
        html+=f'<h2>Источник: {escape(lbl)} ({escape(str(folder))}) · событий: {len(sub_ev)}</h2>'
        html+=health(folder,sub_ev,sub_err,segment=None)
    def cohort(group):
        m=next((x for x in group if x['kind']=='L'),{})
        return (group[0].get('source','default'),)+tuple(m.get(k,'?') for k in FIELDS['L'])
    groups=defaultdict(list)
    for _,group in buckets(events,lambda e:(e.get('source','default'),e['segment'])):
        groups[cohort(group)].extend(group)
    weapons=load_weapon_names(sources[0][1] if sources else None)
    if not groups: html+=describe([],errors,weapons)
    for (src,diff,classic,stance,build),group in sorted(groups.items(),key=lambda pair:(pair[0][0],-pair[1][-1]['segment'])):
        label={0:'UWE',1:'EcCo'}.get(classic,'режим неизвестен')
        html+=f'<hr><h2>Источник {escape(src)} · Запись {build} · {label} · сложность {diff} · стойка {stance}</h2>'
        html+=describe(group,Counter(),weapons)
    def export(f):
        names=['source','page','row','kind','unreliable','recovered_c7','recovered_j15','ret_count']+COMMON+list(dict.fromkeys(i for fields in FIELDS.values() for i in fields))
        w=csv.DictWriter(f,fieldnames=names,extrasaction='ignore');w.writeheader();w.writerows(events)
    publish(dest/'events.csv',export)
    publish(dest/'index.html',lambda f:f.write(html+'<p><a href="events.csv">Все события · CSV</a></p></body></html>'))
    return dest,len(events),errors

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--segment',type=int)
    cli.add_argument('--folder',type=Path,default=HOME)
    cli.add_argument('--combine',action='append',metavar='LABEL=PATH',help='Объединить несколько источников без смешивания когорт (повторяемый параметр)')
    cli.add_argument('--out',type=Path,help='Папка вывода для --combine (по умолчанию <folder>/report_combined)')
    args=cli.parse_args()
    if args.combine:
        srcs=[]
        for item in args.combine:
            if '=' not in item: raise SystemExit('Формат --combine: LABEL=PATH')
            lbl,pth=item.split('=',1)
            srcs.append((lbl.strip(),Path(pth.strip())))
        out_dir=args.out or (args.folder/'report_combined')
        print(generate_combined(srcs,out_dir))
    else:
        print(generate(args.folder,args.segment))
