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
if __name__=='__main__': unittest.main()
