"""UWE joint test. Local paths only, no game/launcher or signing. Dry run by default."""
import sys,os,datetime,csv,hashlib,subprocess
from pathlib import Path
here=Path(__file__).resolve().parent
night=here.parents[1]/'V32_Night_Dot'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert digest(night/'deploy_verified.py')=='15ed3fff43a5eee4d3aa5413128c93b2180af546c4ce505fd532d8a2513cb000'
sys.path.insert(0,str(night))
import deploy_verified as dot
from deploy_verified import ROOT,GAME,DATREL,INIREL,SOURCE,MEMBER,ordinary,load,dump,sha,dat,no_game,atomic_replace,write_new_file,verify_old,runcheck,require
dot.BACKUP=dest=ROOT/'Backups/pre_FIX198_JOINT_20261228'
assert here.is_relative_to(ROOT) and not dest.exists() and dest.parent.resolve()==dest.parent
assert not sys.flags.optimize
game=GAME/'Fallout2_Gameplay'
cand=here/'overlay/mods'
config=load(ordinary(here/'compile.json'))
before={};after={}
def read(p,pin=None):
 b=ordinary(p)
 require(pin is None or sha(b)==pin,'Pin mismatch '+str(p))
 return b
def add(p,old,b):
 require(p not in before and old!=b,'Duplicate or empty change '+str(p))
 before[p]=old;after[p]=b
def no_game():
 # Only the previously observed idle launcher processes may remain. No UI actions.
 cp=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',"""$ErrorActionPreference='Stop'; $p=@(Get-Process); if ($p.Count -lt 5){exit 2}; if ($p | Where-Object { $_.ProcessName -match '^(fallout2.*|dustlight|setup_uwe.*|setup_fallout2.*)$' -and -not ($_.ProcessName -eq 'Fallout2_NextGen_Launcher' -and $_.Id -in 13192,15664) }) {exit 1}"""],capture_output=True,timeout=25)
 require(cp.returncode==0,'Active game or setup, or cannot verify processes')
oldpins={'dat':'359e63b29ff2cd0c43a39a4446f8005a1b21031ba572372caecb66d6dbe0e7ab','ini':'6fd292e8a45ceec54652c0b3d75da857d022d554000d370eabbc2c139780609d'}
for row in csv.DictReader((here.parent/'inputs.csv').open(encoding='utf-8-sig')):
 if row['winner']=='Gameplay':read(game/row['path'],row['sha256'])
D=read(cand/'combat_ballistics.dat','eaedfd5fbf8cbf56643114ea4e9c45fd92625466298c8d2b5ce52a725841d5fb')
I=read(cand/'combat_ballistics.ini','9c5aeaeb8617ea16eee3564d8ba6170a23dae5e7fdee9626ce001b44e631d631')
S=read(here/'gl_combat_ballistics.ssl','b35108b1d473f73b8525f4a4a0cf1e3dab3a1f3be4fc7562c8319d1d31118a3d')
oldD=read(GAME/DATREL,oldpins['dat']);oldI=read(GAME/INIREL,oldpins['ini'])
od,nd=dat(oldD),dat(D)
assert list(od)==list(nd) and len(od)==17 and [k for k in od if od[k]!=nd[k]]==[MEMBER]
assert sha(nd[MEMBER][3])==config['candidate'] and sha(od[MEMBER][3])==config['baseline']
assert I.startswith(oldI) and I.count(b'[PlaytestMove]')==1 and I.endswith(b'Enabled=1\r\n')
for ext,pin,new in [('ssl',config['source'],S),('int',config['baseline'],nd[MEMBER][3])]:
 p=ROOT/(SOURCE+ext);add(p,read(p,pin),new)
for p in [ROOT/'mods/combat_ballistics.dat',ROOT/'standalone_mods/combat_ballistics/dist/combat_ballistics.dat',GAME/DATREL]:
 add(p,read(p,sha(oldD)),D)
for p in [ROOT/'mods/combat_ballistics.ini',ROOT/'standalone_mods/combat_ballistics/combat_ballistics.ini',ROOT/'installer/release_defaults'/INIREL,GAME/INIREL]:
 add(p,read(p,sha(oldI)),I)
check=read(GAME/'checksums.json','5d5b700a9c05ab6f7138d408ad61fae10653ef2152e9d22e66da0aa0b94d106e')
u=load(check);assert dump(u)==check
ko={
 'Fallout2_Gameplay/mods/turn07_gameplay_fixes.dat':'d70edb6a216b903b947fdde2247a848cda0c9c9fb21dab814a791e627449438c',
 'Fallout2_Gameplay/mods/rpu_russian_uncensored.dat/scripts/gl_laststand.int':'59d4ad61fa29dfa9bdb44a1ce55a02775e0dc156a5c1c01fabda1fec47a92f71',
 'Fallout2_Gameplay/mods/rpu_russian_uncensored.dat/text/russian/game/combatai.msg':'7fa1b366a36c8b532fd2d7914b3b671c89c4b86143ce9c3293a75e2d65f276bf'}
baseline=load(ordinary(ROOT/'release_baseline.json'))['files']
for k,h in ko.items():
 raw=read(GAME/k,h);old=ordinary(ROOT/'Backups/pre_ko_flee_fix_20261228'/Path(k).name)
 if k in u:
  assert u[k]['sha256'] in (h,sha(old))
  u[k].update(size=len(raw),sha256=h)
 if k.endswith('combatai.msg'):assert raw.count(b'{40177}')==1 and b'{40177}' not in old
 if k.endswith('turn07_gameplay_fixes.dat'):
  assert len(dat(raw))==55 and len(dat(old))==45 and set(dat(old))<=set(dat(raw))
 else:assert sha(old)==baseline[k]['sha256']
for k,b,n in [(DATREL,oldD,D),(INIREL,oldI,I)]:
 assert u[k]=={'size':len(b),'sha256':sha(b)}
 u[k].update(size=len(n),sha256=sha(n))
for p in [ROOT/'launcher_nextgen/checksums.json',GAME/'checksums.json']:add(p,read(p,sha(check)),dump(u))
from datetime import datetime,timezone
stamp=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
base=here.relative_to(ROOT).as_posix()
line=f'{stamp} · Astra · FIX-198-JOINT [TESTING / HOLD] · Gameplay E: совмещены P2, AI-A и PLAYTEST-MOVE. Нормализация ближнего штрафа и света для 13/270 с 14, M79 и MGL. Проверка угрозы и линии перед шагом напарника. Стойка и манёвр [PlaytestMove] Enabled=1. DAT {sha(D)}, INI {sha(I)}, INT {config["candidate"]}, SSL {sha(S)}. Проверены 17 записей, изменена одна. Модели P2 24960 + 7 границ, манёвр 20 последовательностей и 20256 значений, R2 16074, напарники 25 и 8000. Подстановка Gameplay 44/44, 7 прежних предупреждений, статический баланс PASS. Результат после установки в Backups/{dest.name}/transaction_result.json. [План]({base}/PLAYTEST_RU.md). Игровая приёмка открыта. Без запуска, публикации и изменений HD.'
for rel in ['PATCHES_REGISTRY.md','MASTER_CHANGELOG.md','Fallout.md']:
 p=ROOT/rel;b=read(p)
 assert b'FIX-198-JOINT' not in b
 if rel=='Fallout.md':
  idx=b.index(b'\n',b.index(b'(Live Sync Log):'))+1
  val=b[:idx]+('\n- '+line+'\n').encode()+b[idx:]
 else:val=b+('\n\n### '+line+'\n').encode()
 add(p,b,val)
p=ROOT/'Docs/PATCH_INPUTS.json';b=read(p,'30b1cd993eb9a8cc5bfdea59af8246c7a4f2a9ceb45b903eb1c6634d1d17a7e7')
spec=load(b);assert dump(spec)==b and spec['version']=='1.1.3'
for k,owner,path in [(DATREL,'FIX-198-NIGHT',GAME/DATREL),(INIREL,'FIX-198-NIGHT',GAME/INIREL),('checksums.json','DELIVERY',GAME/'checksums.json'),('MASTER_CHANGELOG.md','DELIVERY',ROOT/'MASTER_CHANGELOG.md')]:
 assert spec['inputs'][k]==[owner,{'checksums.json':'821e33565052a6d87a24758849fcbf3084cc4426ea5ea18d59272128b3827456','MASTER_CHANGELOG.md':'33dee4f35538dc099ceda7d65615c0d7809e9abb5fbfaa06bc102918d0d9f587'}.get(k,sha(before[path]))]
 spec['inputs'][k]=['FIX-198-JOINT' if owner!='DELIVERY' else owner,sha(after[path])]
for k,h in ko.items():
 assert spec['inputs'].get(k)==(['FIX-197','67087e9f07ff57350a52a2d35822775ae56f015814894fb4332c915e8f0c2d00'] if k.endswith('turn07_gameplay_fixes.dat') else None)
 spec['inputs'][k]=['FIX-199',h]
add(p,b,dump(spec))
p=ROOT/'NEXT_PATCH.md';b=read(p,'5ce736076ef918951143c8e23bded50342de9cadff7fa324c89864e7170cd4c0')
txt=b.decode();assert 'RELEASE_HOLD: YES' in txt
def row(prefix,val):
 global txt
 orig,=[l for l in txt.splitlines() if l.startswith(prefix)]
 txt=txt.replace(orig,val,1)
row('**Выпуск остановлен.',f'**Выпуск остановлен.** E: Gameplay, FIX-198-JOINT {sha(D)[:12]} на базе NIGHT. Устаревшие stage, EXE, ZIP и установщик не использовать. Сначала игровая приёмка и единая пересборка обоих каналов.')
row('| FIX-198-NIGHT |','| FIX-198-NIGHT | TESTING | GPT-Dots | В составе JOINT. Прежняя база 359e63b29ff2. Нужна проверка света в бою. |')
row('| FIX-198-P2 |','| FIX-198-P2 | TESTING | Astra | В составе JOINT. Antigravity проверяет независимо. В бою проверить ракеты 14 и 37, M79 и MGL. |')
row('| COMPANION-AI |','| COMPANION-AI | TESTING | Astra | В составе JOINT. Проверить Вика, Сулика, мирных, двери, приказы и цену шага. |')
row('| FIX-198-JOINT |',f'| FIX-199 | TESTING | Antigravity | Установлено параллельно. Сохранены три входа. Проверить случайную встречу и реплики Сулика. |\n| PLAYTEST-MOVE | TESTING | Astra | В составе JOINT. Первый выстрел, ОД, шаг после атаки, смена оружия, старый сейв. |\n| FIX-198-JOINT | TESTING | Astra | DAT {sha(D)[:12]} на E:. [План проверки]({base}/PLAYTEST_RU.md). До приёмки не выпускать. |')
i=txt.index('**2026-12-28 13:09');k=txt.index('## 2. ',i)
ko_text=txt[txt.index('**FIX-199 ·'):txt.index('**Новая передача')]
txt=txt[:i]+f"""**{stamp} · Astra · Текущая установка**. [Игровые шаги]({base}/PLAYTEST_RU.md), [хэши]({base}/compile.json), [проверки]({base}/verify.cjs). Игра не запускалась. Выдача 1.1.3 приостановлена.
- База NIGHT {sha(oldD)}, новый DAT {sha(D)}, INI {sha(I)}, checksums {sha(dump(u))}. Карта входов обновлена по четырём фактическим хэшам и трём проверенным входам FIX-199. Скрипт gl_laststand.int обновлён в обеих таблицах checksums, combatai.msg включён в PATCH_INPUTS. Сами файлы FIX-199 не перезаписывались. Не заменять на старые R2, NIGHT, diff Antigravity, AI-A или отдельный movement/overlay. Включение трёх изменений в этот тест согласовано владельцем. Предыдущие записи об изоляции относятся к прошлым опытам.
- P2. Конечный обработчик принимает известные представления исходного шанса с возвращённым AC. Считает ближний штраф EcCo один раз от arg7, затем свет. На входах 114/115/116 у NPC ночью 54/55/56, оба порядка. Обычная бронебойная ракета остаётся на прежней ветке. У игрока свет уже учтён движком. Неизвестные сочетания параметров не перезаписывать.
- [Разбор KD/KO и AI-A]({here.parent.relative_to(ROOT).as_posix()}/RESULTS_RU.md). Сохраняем R2. Добавлены проверки угрозы, дистанции и линии выстрела для общего шага. Автошаг не расходует заработанную скидку. Реальная причина движения Вика проверяется в игре.
- [Расчёт манёвра]({here.parent.relative_to(ROOT).as_posix()}/movement/RESULTS_RU.md). 57 стволов, 798 сочетаний. Тестируется нулевой остаток без сложения с переносом. Поправка после рецензии Neon имеет приоритет над прежним расчётом. На открытом месте до +4 п.п. только после подтверждённого списания ОД по сниженной цене за одиночный выстрел с места. При спорной сумме списания бонус противнику не выдаётся. Манёвр от 2 гексов после последней атаки и от начала хода даёт до −5 п.п. или до −2 за укрытием. Отдельный выключатель, включено для теста владельца. Решение о значении для публичного релиза открыто. Модели и проверки архива не подтверждают списание ОД в игре. Проверить также принудительный сдвиг и загрузку в бою.
- До/после и откат: Backups/{dest.name}/transaction_plan.json, transaction_result.json. Только локально. Автообновление и выпуск в этом проходе не изменялись. [Задание другим чатам](Docs/PLAYTEST_20261228_HANDOFF.md) читать как историю до JOINT.

"""+ko_text+txt[k:]
for section,extra in [('## 5. ','- Gameplay, [NightFairness] Enabled=1 и [PlaytestMove] Enabled=1 в mods/combat_ballistics.ini. При миграции добавить отсутствующие ключи, сохранить явные 0 и прочие настройки. В лаунчере проверить сохранение обеих секций. Один DAT, один INI, без новых записей mods_order. Не переносить в HD.'),('## 6. ','- При стрельбе в упор из гранатомёта учитываются освещение и дистанция. Напарники реже отходят с линии огня без причины. Если закончить ход одиночной стрельбой с места без остатка ОД, можно сэкономить одно очко на следующем выстреле. Если стрелок воспользовался скидкой и остался на месте без укрытия, по нему легче попасть. Манёвр после выстрела помогает уйти из-под огня.')]:
 idx=txt.index('\n',txt.index(section))+1
 txt=txt[:idx]+extra+'\n'+txt[idx:]
add(p,b,txt.encode())
assert before.keys()==after.keys() and len(before)==16

no_game();verify_old(before)
for p,b in after.items():print(str(p),sha(before[p])[:10],sha(b)[:10])
if sys.argv[1:]!=['--apply']:
 print('DRY RUN ONLY');sys.exit(0)
assert dest.parent.resolve()==dest.parent
dest.mkdir()
done=[];plan=[];stored={}
for p,b in before.items():
 key=sha(b)
 if key not in stored:
  target=dest/'originals'/key
  target.parent.mkdir(exist_ok=True)
  write_new_file(target,b)
  stored[key]=target
 assert read(stored[key],key)==b
 plan.append(dict(path=str(p),backup='originals/'+key,before=key,after=sha(after[p])))
write_new_file(dest/'transaction_plan.json',dump(dict(files=plan,utc=stamp,source=base)))
verify_old(before)
try:
 for p,b in before.items():
  if p==next(iter(before)) or p.is_relative_to(GAME):no_game()
  done.append(p)
  atomic_replace(p,b,after[p])
 verify_old(after)
 no_game()
 runcheck('board',['tools/check_patch_board.py'])
 runcheck('engine',['tools/engine_full_audit.py','--profile',str(game)])
 runcheck('balance',['tools/deep_balance_audit.py','--profile',str(game)])
 verify_old(after)
 for k,h in ko.items():read(GAME/k,h)
 assert dat(ordinary(GAME/DATREL))[MEMBER][3]==ordinary(ROOT/(SOURCE+'int'))
 assert sha(ordinary(GAME/DATREL))==config['dat'] and sha(ordinary(GAME/INIREL))==config['ini']
 write_new_file(dest/'transaction_result.json',dump(dict(status='APPLIED_TESTING',runtime='NOT_RUN',published=False,dat=sha(D),ini=sha(I),checksums=sha(dump(u)),board='PASS',engine='PASS',balance='PASS')))
 print('APPLIED_TESTING',dest)
except BaseException as ex:
 errors=[]
 for p in reversed(done):
  try:
   now=ordinary(p)
   if now==before[p]:continue
   require(now==after[p],'Concurrent change: '+str(p))
   atomic_replace(p,now,before[p])
  except BaseException as err: errors.append(str(err))
 write_new_file(dest/'transaction_result.json',dump(dict(status='ROLLBACK_INCOMPLETE' if errors else 'ROLLED_BACK',errors=errors,reason=str(ex))))
 raise