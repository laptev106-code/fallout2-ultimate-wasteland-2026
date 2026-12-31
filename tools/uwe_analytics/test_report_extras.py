import json, tempfile, unittest
from pathlib import Path
import report


def ev(kind, **kw):
    base = dict(kind=kind, segment=1, battle=1, turn=1, attack=1, source='default', page=1)
    base.update(kw)
    return base


class Extras(unittest.TestCase):
    def test_engine_log(self):
        with tempfile.TemporaryDirectory() as d:
            gp = Path(d)
            (gp / 'UWE_Analytics').mkdir()
            (gp / 'sfall-log.txt').write_bytes((
                'Script Error: scripts\\zimtldor.int: opcode obj_unlock - obj is NULL.\n'
                'Script Error: scripts\\zimtldor.int: opcode obj_unlock - obj is NULL.\n'
                'Heap Warning: Could not allocate block of 9115 bytes.\n'
                '[ERROR] Art file not found: art\\critters\\nfmiriba.frm\n'
                'Something went wrong with a ranged attack sequence!\n').encode('cp1251'))
            h = report.engine_log_section(gp / 'UWE_Analytics')
            self.assertIn('zimtldor.int', h)
            self.assertIn('nfmiriba.frm', h)
            self.assertIn('9115', h)
            self.assertIn('>2<', h.replace('</td>', '<').replace('<td>', '>'))

    def test_engine_log_missing(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(report.engine_log_section(Path(d) / 'UWE_Analytics'), '')

    def test_broken_attacks(self):
        a = ev('A', weapon=242, target_pid=16777663, target=95096, distance=5)
        ok = [ev('A', attack=2, weapon=10, target_pid=1, target=2, distance=3), ev('R', attack=2), ev('F', attack=2)]
        h = report.broken_attacks_section([a] + ok)
        self.assertIn('95096', h)
        self.assertIn('\u043d\u0435\u0442 R+F', h)
        self.assertIn('\u0412\u0441\u0435\u0433\u043e: 1', h)
        self.assertIn('\u0422\u0430\u043a\u0438\u0445 \u0430\u0442\u0430\u043a \u043d\u0435\u0442', report.broken_attacks_section(ok))

    def test_health_json(self):
        with tempfile.TemporaryDirectory() as d:
            gp = Path(d)
            (gp / 'UWE_Analytics').mkdir()
            (gp / 'patch099.dat').write_bytes(b'abc')
            (gp / 'version.json').write_text('{"game_version":"1.1.5"}')
            report.write_health_json(gp / 'UWE_Analytics', [ev('I', revision=51)], {})
            j = json.loads((gp / 'UWE_Analytics' / 'health.json').read_text('utf-8-sig'))
            self.assertEqual(j['revisions'], [51])
            self.assertEqual(j['game_version'], '1.1.5')
            self.assertEqual(j['patch099']['size'], 3)


if __name__ == '__main__':
    unittest.main()
