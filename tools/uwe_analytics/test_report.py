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
        self.assertIn('<meter',html);self.assertNotIn('<script>',html)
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
        for mark in ('Перехват инициативы','Пропуски хода','Таймеры взрывчатки','Результаты медицины','Перезарядка','Производительность','Потеря ОЗ вне атаки'):
            self.assertIn(mark,html)
if __name__=='__main__': unittest.main()
