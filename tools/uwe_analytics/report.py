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
 'V':'move rapid action_boy sharpshooter'
}
FIELDS={k:v.split() for k,v in FIELDS.items()}
COMMON='segment battle turn attack map time'.split()
ZONES=['Голова','Левая рука','Правая рука','Корпус','Правая нога','Левая нога','Глаза','Пах','Без прицела']
WEAPONS={18:'Пустынный орёл',236:'Боевой нож',629:'9 мм ПП',0:'Без оружия',8:'Пистолет 10 мм',10:'Охотничья винтовка',23:'Штурмовая винтовка',94:'Дробовик',
 143:'Снайперская винтовка',233:'Турбоплазма',242:'Боевой дробовик',350:'Бозар',392:'Гаусс'}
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
        if k in 'ARDF': by[s,b,t,a][k].append(dict(e,_pos=pos))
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
        if r['actual']!=x['target'] or r['prior']!=0:
            issues['Перенаправление или вмешательство']+=1; unresolved.add(key); continue
        x.update({k:r[k] for k in FIELDS['R']})
        x['hit']=int(r['roll']>=2)
        ds=[d for d in group['D'] if d['victim']==x['target']]
        if len(ds)==1 and x['hit']:
            x['damage']=ds[0]['computed']; x['effects']=ds[0]['effects']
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
def describe(events,errors):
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
        rows.append([name,WEAPONS.get(wp,wp),mode,aim,len(v),len(costs),avg(costs),sum(x['hit'] for x in v)])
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
        rows.append([WEAPONS.get(wp,'#'+str(wp)),len(v),sum(x['hit'] for x in v),sum(x['roll']==3 for x in v),avg(damage),damage.count(0),len(damage),sum(x.get('spent',0) for x in v),sum('spent' in x for x in v)])
    html+=table(['Оружие','Атак','Успех','Крит','Ср. урон*','Нулевой*','Замеров*','Убыль магазина','Замеров убыли'],rows)
    html+='<p>* Расчёт по основной цели до завершения анимации. Конечную потерю здоровья могут изменить другие скрипты. Убыль магазина видна только при подтверждённой разнице счётчиков.</p>'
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
            rows.append([str(e['segment'])+'/'+str(e['turn']),actor(dict(e,side=1)),pref,spacing,e['gap'],WEAPONS.get(e['weapon'],e['weapon']),e['mag'],e['reserve'],free,end.get('weapon','?')])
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
    warnings=[]; rows=[]; build=None; cfg=configparser.ConfigParser(interpolation=None)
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
                if str(build)!=actual.replace('.',''): warnings.append('Версия игры отличается от метки сборщика.')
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
            if rev!=4: warnings.append('Новая версия сборщика ещё не записала загрузку.')
            if not counts['A']: warnings.append('В последней загрузке пока нет атак.')
            elif not shots: warnings.append('В последней загрузке нет пригодных для расчёта атак.')
            if counts['A']!=counts['R'] or counts['A']!=counts['F']: warnings.append('Часть атак не имеет полной пары броска и окончания.')
            if counts['B']!=counts['E']: warnings.append('Есть бой без отметки выхода. Возможно, бой ещё идёт.')
            if any(x['kind']=='T' and x['side']==1 for x in v) and not counts['G']:
                warnings.append('Есть ходы спутников без данных об экипировке.')
            if rev==4 and not counts['M']: warnings.append('Нет снимков здоровья.')
    if not groups: warnings.append('Записей пока нет.')
    return ('<h2>Проверка записи</h2>'+''.join('<p style="color:#ffb88a">'+escape(w)+'</p>' for w in warnings)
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
    if not groups: html+=describe([],errors)
    for (diff,classic,stance,build),group in sorted(groups.items(),key=lambda pair:pair[1][-1]['segment'],reverse=True):
        label={0:'UWE',1:'EcCo'}.get(classic,'режим неизвестен')
        html+=f'<hr><h2>Запись {build} · {label} · сложность {diff} · стойка {stance}</h2>'
        html+=describe(group,Counter())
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
