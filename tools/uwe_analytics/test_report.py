from report import *
import unittest

class Recorder(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.rows=[]
    def add(self,k,values,s=1,t=1,a=1,b=1):
        self.rows.append(f'1,{s},{b},{t},{a},15,222,{k},{values},Z')
    def attack(self,r=2,a=1,victim=53):
        self.add('A','0,16777216,20,2,16777300,53,10,363,8,0,2,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14',a=a)
        self.add('R',f'{r},0,54,{victim},0',a=a)
        self.add('F','4,10,7',a=a)
    def turn(self,ev):
        self.add('T',f'{ev},0,16777216,20,10,10,30,40,0,0,10,0',a=0 if ev else 1)
    def write(self):
        path=self.root/'p1.ini'
        path.write_text('[Events]\n'+'\n'.join(f'{i//2+1}='+';'.join(self.rows[i:i+2]) for i in range(0,len(self.rows),2)))
        return path
    def parse(self):
        self.write(); events,errors=read(self.root);self.assertFalse(errors)
        return aggregate(events)
    def test_preview(self):
        self.add('D','53,15,20,0,0,1,45,2')
        self.assertFalse(self.parse()[0])
    def test_miss(self):
        self.turn(1);self.attack(1);self.turn(0)
        x,t,_,_=self.parse()
        self.assertEqual((x[0]['hit'],x[0]['spent'],x[0]['debit'],t[0]['single']),(0,1,6,1))
    def test_armor_and_extra(self):
        self.attack()
        self.add('D','53,15,0,0,0,1,45,2')
        self.add('D','81,15,40,0,0,2,45,2')
        x=self.parse()[0]
        self.assertEqual((len(x),x[0]['damage'],x[0]['hit']),(1,0,1))
    def test_duplicate(self):
        self.turn(1);self.attack();self.add('R','2,0,54,53,0');self.turn(0)
        self.assertEqual(self.parse()[:2],([],[]))
    def test_redirect(self):
        self.attack(victim=70)
        self.assertFalse(self.parse()[0])
    def test_reload(self):
        self.turn(1);self.attack(3)
        self.assertEqual(self.parse()[1],[])
    def test_pages(self):
        self.add('L','2,0,1,113');self.add('S','1,6,40,50,100,2,0,1,0,0,2,0,10,0,0,0,0,10,0')
        self.write();self.rows=[]
        self.add('L','2,1,1,113',s=2);self.add('S','1,6,40,50,500,2,0,1,0,0,2,0,10,0,0,0,0,10,0',s=2)
        (self.root/'p2.ini').write_text('[Events]\n1='+';'.join(self.rows))
        dest,n,err=generate(self.root)
        self.assertEqual((n,len(err)),(4,0));self.assertNotIn('+400',(dest/'index.html').read_text('utf-8'))
        self.assertEqual(generate(self.root,2)[1],2)
    def test_bad(self):
        self.attack()
        p=self.write()
        with p.open('a') as f:f.write('\n3=<script>alert(1)</script>\n4=1,1,1,1,1,1,1,A,0')
        dest,n,err=generate(self.root); self.assertEqual((n,sum(err.values())),(3,2))
        html=(dest/'index.html').read_text('utf-8')
        # P1-08: corrupted segment shots are excluded from main hero bars, and XSS stays escaped.
        self.assertIn('Исключено выстрелов из ненадёжных отрезков',html);self.assertNotIn('<script>',html)
    def test_full(self):
        self.add('L','2,0,1,113');self.add('B','1')
        self.turn(1);self.attack(3);self.add('D','53,15,21,1,0,1,45,2');self.turn(0)
        self.add('P',','.join(['5']*26));self.add('V','1,0,0,0')
        self.add('X','2,15,53');self.add('U','40');self.add('K','6');self.add('E','-2')
        self.write()
        dest,n,err=generate(self.root)
        self.assertEqual((n,len(err)),(len(self.rows),0))
        with (dest/'events.csv').open(encoding='utf-8-sig') as f:self.assertEqual(len(list(csv.DictReader(f))),n)
    def test_load_only(self):
        self.add('L','1,1,1,113')
        self.add('I','2')
        self.add('H','1')
        self.write()
        dest,n,err=generate(self.root)
        self.assertEqual((n,len(err)),(3,0))
        self.assertIn('Нет данных для оценки баланса',(dest/'index.html').read_text('utf-8'))
    def test_gear(self):
        self.add('G','1,50,16777313,75,3,0,0,10,629,12,121,48,5,4,1')
        self.add('T','1,1,16777313,50,10,10,100,45,0,0,629,0')
        self.add('W','50,629,236,10,10,1')
        self.add('Q','50,2,10,1,10,1')
        self.add('G','0,50,16777313,75,3,0,0,10,236,0,-1,0,3,6,1')
        self.write()
        dest,n,err=generate(self.root)
        self.assertEqual((n,len(err)),(5,0))
        text=(dest/'index.html').read_text('utf8')
        for label in ('Сулик','Рядом','Стрельба в приоритете','9 мм ПП','<td>236</td>'): self.assertIn(label,text)
    def test_empty(self):
        dest,n,_=generate(self.root)
        self.assertIn('Пока нет',(dest/'index.html').read_text('utf-8'))
    def test_truncated(self):
        self.turn(1);self.attack();self.rows.pop();self.turn(0)
        self.assertEqual(self.parse()[:2],([],[]))
    def test_reversed(self):
        self.attack();self.rows.reverse()
        self.assertFalse(self.parse()[0])
    def test_late(self):
        self.turn(1);self.turn(0);self.attack()
        self.assertEqual(self.parse()[:2],([],[]))
    def test_seq_gap(self):
        self.add('L','2,0,1,114');self.turn(1);self.attack(a=2);self.turn(0)
        self.write();e,err=read(self.root)
        self.assertTrue(err);self.assertFalse(aggregate(e)[1])
    def test_missing_page_tail(self):
        self.turn(1);self.write();self.rows=[]
        self.turn(0)
        (self.root/'p2.ini').write_text('[Events]\n1='+self.rows[0])
        e,err=read(self.root)
        self.assertTrue(err);self.assertFalse(aggregate(e)[1])
    def test_v4(self):
        self.add('L','2,0,1,114');self.add('I','4');self.add('H','1')
        self.add('M','1,37,2,43,0,-1,10,7')
        self.turn(1);self.attack();self.turn(0)
        self.write()
        (self.root/'local.ini').write_text('[Recorder]\nEnabled=1\nPages=1\nBuild=114')
        html=(generate(self.root)[0]/'index.html').read_text('utf8')
        self.assertIn('10 / 7',html);self.assertNotIn('ffb88a',html)
    def test_v51_j15_j23_c7_and_ret_count(self):
        self.add('L','2,0,1,115');self.add('I','51');self.add('H','1')
        # J23 inventory
        self.add('J','1,'+','.join(['0']*22))
        # Historical J15 -> ZG
        self.add('J','1,99,16777300,10,3,0,0,10,242,9,95,18,5,14,1')
        # Canonical ZG
        self.add('ZG','0,99,16777300,10,3,0,0,10,242,6,95,18,5,14,1')
        # Phase 2 ZT, ZQ, ZA, ZI
        self.add('ZT','50,2,0,0,-1,8,100,629,12,0')
        self.add('ZQ','50,2,1,2,1,0,0')
        self.add('ZA','20,53,16777300,3,10,363,30,39')
        self.add('ZI','20,2,1,50')
        # Short C,7 (9 fields) recovered with prior=0 + miss with HP loss (boundary throw 320 at d=8)
        self.turn(1)
        self.add('A','0,16777216,20,2,16777300,53,320,0,1,0,5,8,45000,0,9,10,7,5,10,30,38,0,50,10,10,35,50,102',a=1)
        self.add('O','59,59,59,0,1,5,30,10,2',a=1)
        self.add('R','1,0,59,53,0',a=1)
        self.add('F','5,320,0',a=1)
        self.add('C','7,53,9,7,0,0,0,1,40',a=1)
        self.add('Y','1,0,20,0,12,10,40,0,0,1',a=1)
        self.turn(0)
        self.write()
        ev,err=read(self.root)
        self.assertFalse(err)
        self.assertEqual(sum(1 for e in ev if e['kind']=='J'),1)
        self.assertEqual(sum(1 for e in ev if e['kind']=='ZG'),2)
        self.assertEqual(sum(1 for e in ev if e.get('recovered_j15')),1)
        self.assertEqual(sum(1 for e in ev if e.get('recovered_c7')),1)
        o_ev=next(e for e in ev if e['kind']=='O')
        self.assertEqual((o_ev['ret'],o_ev['ret_count']),(59,2))
        shots,_,_,issues=aggregate(ev)
        self.assertEqual(shots[0].get('miss_with_hp_loss'),1)
        self.assertEqual(shots[0]['hp_loss'],2)
        self.assertEqual(issues['Промах броска / есть изменение ОЗ'],1)
    def test_multisource_raw_home_work_regression(self):
        home_dir=Path(r'E:\Games\Fallout2_Ultimate\Fallout2_Gameplay\UWE_Analytics')
        work_dir=Path(r'E:\FALLOUT Ult pjt\Agent_Bridge\Work_Sync_20261230\UWE_Analytics')
        if not (home_dir.is_dir() and work_dir.is_dir()):
            self.skipTest('Raw logs absent')
        h_ev,_=read(home_dir,source='home')
        w_ev,_=read(work_dir,source='work')
        self.assertGreaterEqual(len(h_ev),2128)
        self.assertEqual(len(w_ev),1300)
        self.assertEqual(sum(1 for e in w_ev if e.get('recovered_c7')),53)
        self.assertEqual(sum(1 for e in w_ev if e['kind']=='J'),96)
        combined, _ = read_many([('home',home_dir),('work',work_dir)])
        self.assertGreaterEqual(len(combined),3428)
        shots,_,_,_=aggregate(combined)
        boundary=[x for x in shots if x.get('source')=='work' and x.get('miss_with_hp_loss')]
        self.assertEqual(len(boundary),3)
    def test_stale(self):
        self.add('L','2,0,1,113');self.attack();self.write()
        (self.root/'p2.ini').write_text('[Events]\n1=1,2,0,0,0,0,0,L,2,1,1,114,Z')
        (self.root/'local.ini').write_text('[Recorder]\nEnabled=0\nPages=4096\nBuild=114')
        html=(generate(self.root)[0]/'index.html').read_text('utf8')
        for mark in ['последней загрузке пока нет атак','выключена','лимит страниц','расходится','113 · UWE','114 · EcCo']:
            self.assertIn(mark,html)
    def test_same_id_two_loads(self):
        self.attack();self.write()
        (self.root/'p2.ini').write_text((self.root/'p1.ini').read_text().replace('=1,1,','=1,2,').replace(';1,1,',';1,2,'))
        e,r=read(self.root);self.assertFalse(r);self.assertEqual(len(aggregate(e)[0]),2)
    def test_signed(self):
        self.add('I','2147483648');self.write()
        self.assertTrue(read(self.root)[1])
    def test_silent_loss(self):
        self.add('L','2,0,1,114');self.turn(1);self.turn(0)
        self.assertFalse(self.parse()[1])

class RecorderV5(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.rows=[]
    def add(self,k,values,s=1,t=1,a=1,b=1):
        self.rows.append(f'1,{s},{b},{t},{a},15,222,{k},{values},Z')
    def attack(self,r=2,a=1,victim=53,prior=0,target=53,wp=10,mode=2,dist=9):
        self.add('A',f'0,16777216,20,2,16777300,{target},{wp},363,8,0,{mode},{dist},45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14',a=a)
        self.add('R',f'{r},0,54,{victim},{prior}',a=a)
        self.add('F',f'4,{wp},7',a=a)
    def turn(self,ev,prior=0,dt=120,ap=10,hp=40,wnd=0,psn=0):
        self.add('T',f'{ev},0,16777216,20,{ap},10,30,{hp},0,0,10,0',a=0 if ev else 1)
        self.add('Y',f'{ev},0,20,{prior},{dt},{ap},{hp},{wnd},{psn}',a=0 if ev else 1)
    def write(self,batch=4):
        path=self.root/'p1.ini'
        path.write_text('[Events]\n'+'\n'.join(f'{i//batch+1}='+';'.join(self.rows[i:i+batch]) for i in range(0,len(self.rows),batch)),encoding='ascii')
        return path
    def test_v5_health_and_local_dev_build(self):
        self.add('L','2,0,1,115');self.add('I','5');self.add('H','1')
        self.add('M','1,37,2,43,0,-1,10,7')
        self.turn(1);self.attack();self.turn(0)
        self.write()
        (self.root/'local.ini').write_text('[Recorder]\nEnabled=1\nPages=1\nBuild=115',encoding='utf-8')
        # Simulate game version.json = 1.1.4 under folder.parent.parent
        game=self.root/'inst'/'Fallout2_Gameplay'/'UWE_Analytics'
        game.mkdir(parents=True)
        (self.root/'inst'/'version.json').write_text('{"game_version":"1.1.4"}',encoding='utf-8')
        (game/'p1.ini').write_bytes((self.root/'p1.ini').read_bytes())
        (game/'local.ini').write_bytes((self.root/'local.ini').read_bytes())
        html=(generate(game)[0]/'index.html').read_text('utf-8')
        self.assertNotIn('ffb88a',html)
        self.assertIn('Build 115',html)
    def test_prior_nonzero_kept_when_same_target(self):
        self.turn(1);self.attack(r=2,victim=53,prior=3,target=53);self.turn(0)
        self.write()
        events,err=read(self.root)
        self.assertFalse(err)
        shots,turns,_,issues=aggregate(events)
        self.assertEqual(len(shots),1)
        self.assertEqual(shots[0]['intervened'],1)
        self.assertEqual(shots[0]['prior'],3)
        self.assertEqual(len(turns),1)
    def test_multi_target_burst_and_hp_after(self):
        self.turn(1)
        self.add('A','0,16777216,20,2,16777300,53,23,363,24,0,3,6,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14',a=1)
        self.add('O','54,62,48,3,1,2,30,15',a=1)
        self.add('R','2,3,48,53,0',a=1)
        self.add('D','53,15,18,0,3,2,45,2',a=1)
        self.add('D','53,15,12,2,3,1,45,2',a=1)
        self.add('D','81,15,20,0,3,1,40,2',a=1)
        self.add('F','4,23,14',a=1)
        self.add('C','7,53,45,17,0,0,0,0,0,110',a=1)
        self.add('C','7,81,40,20,0,0,0,0,0,110',a=1)
        self.turn(0)
        self.write()
        events,err=read(self.root)
        self.assertFalse(err)
        shots,_,_,_=aggregate(events)
        self.assertEqual(len(shots),1)
        s=shots[0]
        self.assertEqual(s['damage'],30)
        self.assertEqual(s['damage_total'],50)
        self.assertEqual(s['targets_hit'],2)
        self.assertEqual(s['hp_after'],17)
        self.assertEqual(s['hp_loss'],28)
        self.assertEqual(s['hp_loss_total'],48)
        self.assertEqual(s['tohit_capped'],54)
        self.assertEqual(s['tohit_raw'],62)
        self.assertEqual(s['tohit_ret'],48)
        self.assertEqual(s['attack_ms'],15)
    def test_melee_weapons_and_stock_events(self):
        self.turn(1)
        self.attack(r=2,a=1,wp=7,mode=0,dist=2)
        self.attack(r=2,a=2,wp=25,mode=5,dist=6)
        self.attack(r=3,a=3,wp=45,mode=5,dist=5)
        self.attack(r=2,a=4,wp=159,mode=5,dist=4)
        self.turn(0)
        self.add('J','1,2,1,0,1,3,0,2,0,0,1,1,0,0,1,0,0,0,0,0,0,1,0')
        self.add('J','7,1,1,0,0,1,0,1,0,0,0,1,0,0,1,0,0,0,0,0,0,1,0')
        self.write()
        dest,n,err=generate(self.root)
        self.assertFalse(err)
        html=(dest/'index.html').read_text('utf-8')
        for name in ('Копьё','Осколочная граната','Метательный нож','Коктейль Молотова','Холодный бой и метание'):
            self.assertIn(name,html)
    def test_pro_item_msg_loader(self):
        msg_dir=self.root/'mods'/'rpu_russian_uncensored.dat'/'text'/'russian'/'game'
        msg_dir.mkdir(parents=True)
        (msg_dir/'pro_item.msg').write_bytes('{700}{}{Суперкопьё теста}\n{52200}{}{Вакидзаси теста}\n'.encode('cp1251'))
        names=load_weapon_names(self.root/'UWE_Analytics')
        self.assertEqual(names[7],'Суперкопьё теста')
        self.assertEqual(names[522],'Вакидзаси теста')
    def test_turn_skip_bomb_heal_reload_perf_sections(self):
        self.add('L','2,0,1,115');self.add('I','5');self.add('H','1')
        self.add('C','8,1,3,2,1,1,6,1,0,0')
        self.turn(1,prior=1,dt=320)
        self.attack(r=2,wp=236,mode=0,dist=1)
        self.add('C','5,8,4,10,6,3,3,1,0,6')
        self.add('C','6,1,35,32,0,0,4,2,0,600')
        self.add('C','1,6,32,40,0,0,0,0,-1,0')
        self.add('C','4,40,40,48,0,0,0,0,-1,0')
        self.add('N','60,51,12345,0,2,-1,45')
        self.turn(0,prior=0,dt=410)
        self.write(batch=5)
        dest,n,err=generate(self.root)
        self.assertFalse(err)
        self.assertEqual(n,len(self.rows))
        html=(dest/'index.html').read_text('utf-8')
        for mark in ('Перехват инициативы','Override пропуск','Таймеры взрывчатки','Результаты медицины','Перезарядка','Производительность','Потеря ОЗ вне атаки'):
            self.assertIn(mark,html)
    def test_v51_html_sections_shotguns_ai_aborts_and_no_double_count(self):
        self.add('L','2,0,1,115');self.add('I','51');self.add('H','1')
        # 1. Non-party shotgun shooter with weapon switch + distance to target (14) != gap to hero (18)
        self.add('ZG','1,99,16777300,10,3,2,0,10,242,9,95,18,5,18,1')
        self.add('T','1,2,16777300,99,10,10,100,45,0,0,242,0',a=0)
        self.add('ZT','99,2,0,0,-1,9,101,242,9,0',a=0)
        self.add('ZQ','99,2,1,1,1,1,1',a=0)
        self.add('A','2,16777300,99,0,16777216,20,242,95,9,0,7,14,45000,0,45,9,6,6,10,101,115,0,80,10,10,35,20,14',a=1)
        self.add('R','2,3,65,20,0',a=1)
        self.add('D','20,16777216,12,0,3,3,45,0',a=1)
        self.add('F','3,242,6',a=1)
        self.add('C','7,20,45,33,0,0,0,0,0,90',a=1)
        self.add('ZG','0,99,16777300,10,3,2,0,10,236,0,-1,0,3,17,1',a=1)
        self.add('T','0,2,16777300,99,3,10,101,45,0,0,236,0',a=1)
        # 2. Aborted attack with BOTH ZI and missing F -> must be counted ONCE, not twice!
        self.add('A','0,16777216,20,2,16777663,77,10,363,8,0,6,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14',a=2,t=2)
        self.add('ZA','20,77,16777394,3,10,363,30,39',a=2,t=2)
        self.add('ZI','20,1,2,120',a=2,t=2)
        # 3. Redirected attack + Miss with HP loss (C7 after F)
        self.add('A','0,16777216,20,2,16777300,53,10,363,8,0,6,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14',a=3,t=2)
        self.add('R','2,3,50,88,0',a=3,t=2)
        self.add('F','4,10,7',a=3,t=2)
        self.add('A','0,16777216,20,2,16777300,53,320,0,1,0,5,8,45000,0,9,10,7,5,10,30,38,0,50,10,10,35,50,102',a=4,t=2)
        self.add('R','1,0,59,53,0',a=4,t=2)
        self.add('F','5,320,0',a=4,t=2)
        self.add('C','7,53,9,7,0,0,0,0,0,40',a=4,t=2)
        self.write(batch=3)
        dest,n,err=generate(self.root)
        self.assertFalse(err)
        html=(dest/'index.html').read_text('utf-8')
        for mark in (
            'Дробовики вне партии (ZG + A/R/D/F + C7)',
            '13–16',
            '12 кал. картечь (#95)',
            'Решения ИИ (G/ZG, T/Y/ZT, Q/W/ZQ)',
            'фильтр:1',
            'усеч:1',
            'Оборванные атаки и особые исходы (A/ZA/ZI/F/C7)',
            '16777394',
            'учтено 1 раз',
            'Перенаправление цели',
            'Промах с потерей ОЗ',
            'default:p1:',
        ):
            self.assertIn(mark,html)
        # Verify ZI+missing F is counted exactly once in the summary bar
        self.assertIn('Оборванная атака (ZI/без F)</span><meter min="0" max="3" value="1">',html)
    def test_v51_old_log_no_zero_damage_fabrication_and_empty_sections(self):
        # Old hit without D event must stay 'н/д', never turn into 0.0 damage
        self.add('L','2,0,1,113');self.add('I','3');self.add('H','1')
        self.add('A','2,16777300,99,0,16777216,20,242,95,9,0,6,7,45000,0,45,9,6,6,10,101,108,0,80,10,10,35,20,14',a=1)
        self.add('R','2,3,65,20,0',a=1)
        self.add('F','4,242,8',a=1)
        self.write()
        dest,n,err=generate(self.root)
        self.assertFalse(err)
        html=(dest/'index.html').read_text('utf-8')
        self.assertIn('05–08',html)
        # Hit without D -> avg damage per hit and per attempt both 'н/д'
        self.assertIn('<td>1</td><td>1</td><td>100.0%</td><td>н/д</td><td>н/д</td>',html)
    def test_v51_combined_no_pc_mixing_and_duplicate_uid(self):
        pc1=self.root/'pc_home'; pc2=self.root/'pc_work'; out=self.root/'out_comb'
        pc1.mkdir(); pc2.mkdir()
        p_txt=(
            '[Events]\n'
            '1=1,1,0,0,0,15,10,L,2,0,1,115,Z;1,1,0,0,0,15,10,I,51,Z\n'
            '2=1,1,1,1,0,15,11,T,1,0,16777216,20,10,10,30,40,0,0,10,0,Z\n'
            '3=1,1,1,1,1,15,12,A,0,16777216,20,2,16777300,53,10,363,8,0,6,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14,Z;'
            '1,1,1,1,1,15,12,R,2,0,54,53,0,Z;1,1,1,1,1,15,12,F,4,10,7,Z\n'
            '4=1,1,1,1,1,15,13,T,0,0,16777216,20,4,10,30,40,0,0,10,0,Z\n'
        )
        (pc1/'p1.ini').write_text(p_txt,encoding='ascii')
        (pc2/'p1.ini').write_text(p_txt,encoding='ascii')
        dest,n,err=generate_combined([('home',pc1),('work',pc2)],out)
        self.assertEqual((n,len(err)),(14,0))
        html=(dest/'index.html').read_text('utf-8')
        self.assertIn('Источник home · Запись 115 · UWE',html)
        self.assertIn('Источник work · Запись 115 · UWE',html)
        self.assertTrue((dest/'events.csv').is_file())
    def test_p1_06_triple_key_fight_tempo_and_j_stock(self):
        # P1-06a: (source, segment, battle) must produce non-empty average turns per finished fight
        # P1-06b: --combine with same segment from two sources must not mix J stock snapshots
        pc1=self.root/'pc1'; pc2=self.root/'pc2'; out=self.root/'out_p106'
        pc1.mkdir(); pc2.mkdir()
        def mk_p(j1_knife, j2_knife, turns_n):
            rows=[
                '1,1,0,0,0,15,10,L,2,0,1,115,Z',
                '1,1,0,0,0,15,10,I,51,Z',
                f'1,1,0,0,0,15,10,J,1,{j1_knife},' + ','.join(['0']*21) + ',Z',
                '1,1,1,0,0,15,11,B,1,Z',
            ]
            for t in range(1, turns_n+1):
                rows.append(f'1,1,1,{t},{t-1},15,{10+t},T,1,0,16777216,20,10,10,30,40,0,0,10,0,Z')
                rows.append(f'1,1,1,{t},{t-1},15,{10+t},T,0,0,16777216,20,8,10,30,40,0,0,10,0,Z')
            rows.append('1,1,1,1,1,15,20,E,-2,Z')
            rows.append(f'1,1,1,1,1,15,21,J,7,{j2_knife},' + ','.join(['0']*21) + ',Z')
            return '[Events]\n' + '\n'.join(f'{i+1}={r}' for i,r in enumerate(rows))
        (pc1/'p1.ini').write_text(mk_p(1, 3, 2), encoding='ascii')
        (pc2/'p1.ini').write_text(mk_p(5, 4, 1), encoding='ascii')
        dest, _, err = generate_combined([('home', pc1), ('work', pc2)], out)
        self.assertFalse(err)
        html = (dest/'index.html').read_text('utf-8')
        # Home fight has 2 complete turns; work fight has 1 complete turn -> neither is н/д!
        self.assertIn('Среднее число полных ходов героя в завершённых боях: 2. В выборке: 1.', html)
        self.assertIn('Среднее число полных ходов героя в завершённых боях: 1. В выборке: 1.', html)
        # J stock separated per source/segment
        self.assertIn('<td>1</td><td>Нож</td><td>1</td><td>3</td><td>+2</td>', html)
        self.assertIn('<td>1</td><td>Нож</td><td>5</td><td>4</td><td>-1</td>', html)
    def test_p1_07_tohit_delta_gated_on_rev_and_ret_count(self):
        # Segment 1: I=5 (legacy, no ret_count) -> 'неизвестно (счётчик)', delta 'н/д'
        def write_seg(fname, lines):
            (self.root/fname).write_text('[Events]\n' + '\n'.join(f'{i+1}={r}' for i,r in enumerate(lines)), encoding='ascii')
        write_seg('p1.ini', [
            '1,1,0,0,0,15,10,L,2,0,1,115,Z','1,1,0,0,0,15,10,I,5,Z',
            '1,1,1,1,1,15,10,A,0,16777216,20,2,16777300,53,10,363,8,0,2,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14,Z',
            '1,1,1,1,1,15,10,O,54,60,0,0,1,2,30,10,Z',
            '1,1,1,1,1,15,10,R,2,0,54,53,0,Z','1,1,1,1,1,15,10,F,4,10,7,Z',
        ])
        # Segment 2: I=51, ret_count=0 -> 'нет возврата', delta 'н/д'
        write_seg('p2.ini', [
            '1,2,0,0,0,15,20,L,2,0,1,115,Z','1,2,0,0,0,15,20,I,51,Z',
            '1,2,1,1,1,15,20,A,0,16777216,20,2,16777300,53,10,363,8,0,2,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14,Z',
            '1,2,1,1,1,15,20,O,54,60,0,0,1,2,30,10,0,Z',
            '1,2,1,1,1,15,20,R,2,0,54,53,0,Z','1,2,1,1,1,15,20,F,4,10,7,Z',
        ])
        # Segment 3: I=51, ret_count=1, explicit ret=0 -> 0 and delta -54!
        write_seg('p3.ini', [
            '1,3,0,0,0,15,30,L,2,0,1,115,Z','1,3,0,0,0,15,30,I,51,Z',
            '1,3,1,1,1,15,30,A,0,16777216,20,2,16777300,53,10,363,8,0,2,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14,Z',
            '1,3,1,1,1,15,30,O,54,60,0,0,1,2,30,10,1,Z',
            '1,3,1,1,1,15,30,R,2,0,54,53,0,Z','1,3,1,1,1,15,30,F,4,10,7,Z',
        ])
        (self.root/'local.ini').write_text('[Recorder]\nEnabled=1\nPages=3\nBuild=115', encoding='ascii')
        dest, _, err = generate(self.root)
        self.assertFalse(err)
        html = (dest/'index.html').read_text('utf-8')
        self.assertIn('<td>неизвестно (счётчик)</td><td>н/д</td>', html)
        self.assertIn('<td>нет возврата</td><td>н/д</td>', html)
        self.assertIn('<td>0</td><td>-54</td>', html)
    def test_p1_08_unreliable_shots_excluded_from_hero_aggregates(self):
        # Segment 1 clean miss (0/1 = 0.0%)
        (self.root/'p1.ini').write_text('[Events]\n' + '\n'.join(f'{i+1}={r}' for i,r in enumerate([
            '1,1,0,0,0,15,10,L,2,0,1,115,Z','1,1,0,0,0,15,10,I,51,Z',
            '1,1,1,1,1,15,10,A,0,16777216,20,2,16777300,53,10,363,8,0,2,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14,Z',
            '1,1,1,1,1,15,10,R,1,0,54,53,0,Z','1,1,1,1,1,15,10,F,4,10,7,Z',
        ])), encoding='ascii')
        # Segment 2 seq gap -> dirty/unreliable hit must NOT inflate hero hit-%
        (self.root/'p2.ini').write_text('[Events]\n' + '\n'.join(f'{i+1}={r}' for i,r in enumerate([
            '1,2,0,0,0,15,20,L,2,0,1,115,Z','1,2,0,0,0,15,20,I,51,Z',
            '1,2,1,1,2,15,20,A,0,16777216,20,2,16777300,53,10,363,8,0,2,9,45000,0,45,10,3,7,10,30,39,0,103,10,10,35,20,14,Z',
            '1,2,1,1,2,15,20,R,3,0,54,53,0,Z','1,2,1,1,2,15,20,F,4,10,7,Z',
        ])), encoding='ascii')
        (self.root/'local.ini').write_text('[Recorder]\nEnabled=1\nPages=2\nBuild=115', encoding='ascii')
        dest, _, err = generate(self.root)
        self.assertTrue(err)
        html = (dest/'index.html').read_text('utf-8')
        self.assertIn('Атаки героя<strong>1</strong>', html)
        self.assertIn('Успех броска<strong>0.0%</strong>', html)
        self.assertIn('Исключено выстрелов из ненадёжных отрезков (ошибки/разрывы): 1.', html)
    def test_p2_01_p2_02_labels_and_zd_health(self):
        self.add('L','2,0,1,115'); self.add('I','51'); self.add('H','1')
        self.turn(1); self.attack(r=2, prior=1); self.turn(0)
        self.add('Y','1,2,99,1,20,10,40,0,0,0')  # ret_count=0 must NOT count as override!
        self.add('Y','1,2,98,1,20,10,40,0,0,1')  # ret_count=1 counts as override!
        self.add('ZD','3,2,4096')
        self.write(batch=4)
        dest, _, err = generate(self.root)
        self.assertFalse(err)
        html = (dest/'index.html').read_text('utf-8')
        self.assertIn('Был возврат хука', html)
        self.assertNotIn('<th>Вмеш. хука</th>', html)
        self.assertIn('dropped_long &gt; 220 Б): 3', html)
        self.assertIn('d_overflow &gt;= 6): 2', html)
        self.assertIn('4096/4096', html)
        hj = json.loads((self.root/'health.json').read_text('utf-8-sig'))
        self.assertEqual((hj['dropped_long'], hj['d_overflow'], hj['page_limit_reached']), (3, 2, True))
    def test_p1_05_ssl_redirect_identity_guard_contract(self):
        # Verify gl_zzuwestat.ssl guards primary_id stamping and tracks d_overflow
        ssl = (Path(__file__).resolve().parent / 'gl_zzuwestat.ssl').read_text('ascii')
        self.assertIn('procedure target_matches(', ssl)
        self.assertIn('if (UID(tgt) != uid) then return 0;', ssl)
        self.assertIn('if (pid > 0 and obj_pid(tgt) != pid) then return 0;', ssl)
        self.assertIn('if (el >= 0 and elevation(tgt) != el) then return 0;', ssl)
        self.assertIn('d_overflow += 1;', ssl)
        self.assertIn('ZD,', ssl)
if __name__=='__main__': unittest.main()
