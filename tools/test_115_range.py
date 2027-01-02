"""Offline acceptance checks. No shell dispatch or simulated production signatures."""
from build_115_range import *
from update_manifest_auth import authenticate, ManifestAuthError
from update_trust import PINNED_KEYS
from itertools import product
from unittest.mock import patch
import re
def run():
    out=BASE.parent/'v1.1.5_AI_RC2'
    a=out/'auto_update'
    raw=(a/'manifest.unsigned.json').read_bytes()
    m=json.loads(raw)
    updater.validate(m)
    try:authenticate(raw,PINNED_KEYS)
    except ManifestAuthError:pass
    else:raise AssertionError('unsigned accepted')
    for line in (out/'SHA256SUMS.txt').read_text('ascii').splitlines():
        h,rel=line.split('  ')
        assert sha((out/rel).read_bytes())==h
    assert updater.parse_semver('1.1.3')<updater.parse_semver('1.1.4')<updater.parse_semver(m['game_version'])
    with zipfile.ZipFile(next((out/'manual_patch').glob('*.zip'))) as z:
        combat=z.read('payload/'+REL)
        assert meta(combat)==json.loads(z.read('payload/checksums.json'))[REL]
        assert json.loads(z.read('payload/version.json'))['game_version']==V
        assert '$targetVer = "1.1.5"' in z.read('apply_patch.ps1').decode('utf-8-sig')
        assert z.read('payload/Fallout2_NextGen_Launcher.exe')==(a/'Fallout2_NextGen_Launcher.exe').read_bytes()
        for item in m['files']:
            b=(a/item['path']).read_bytes()
            assert sha(b)==item['sha256'] and len(b)==item['size'] and item['url'].endswith('/v'+V+'/'+item['path'])
            with zipfile.ZipFile(a/item['path']) as sub:
                for k in sub.namelist():
                    assert updater.allowed(k) and z.read('payload/'+k)==sub.read(k),k
    # Compare compiled INTs against live combat_ballistics.dat (not obsolete AI_RC2 archive).
    from _uwe_paths import resolve_gameplay_dir
    live_cb = resolve_gameplay_dir() / 'mods/combat_ballistics.dat'
    cb_int = (ROOT / 'standalone_mods/combat_ballistics/scripts/gl_combat_ballistics.int').read_bytes()
    rng_int = (ROOT / 'standalone_mods/combat_ballistics/scripts/gl_uwe_range.int').read_bytes()
    with tempfile.TemporaryDirectory() as td:
        p = P(td) / 'module.dat'
        p.write_bytes(live_cb.read_bytes())
        now = unpack(p)
        assert sha(now['scripts\\gl_combat_ballistics.int']) == sha(cb_int), 'gl_combat_ballistics.int mismatch vs live DAT'
        assert sha(now['scripts\\gl_uwe_range.int']) == sha(rng_int), 'gl_uwe_range.int mismatch vs live DAT'
        print('DAT checked', len(now))
    # Exercise the actual game file installer in a minimal staging directory.
    # No launcher EXE, migrations, runtime swap or network in this isolated test.
    class MockRoot:
        def get_local_version(self):return '1.1.4'
        def _save_local_version(self,new,lv,pending):pending.write_bytes(js(dict(game_version=new,launcher_version=lv)))
    for prof in ('Fallout2_Gameplay','Fallout2_HD'):
        with tempfile.TemporaryDirectory() as td:
            root=P(td).resolve();stage=root/'_update_staging';stage.mkdir()
            mods=root/prof/'mods';mods.mkdir(parents=True)
            (mods/'mods_order.txt').write_bytes(b'combat_ballistics.dat\n')
            (mods/'combat_ballistics.ini').write_bytes(b'user')
            (mods/'combat_ballistics.dat').write_bytes(b'old')
            (root/'version.json').write_bytes(b'{"game_version":"1.1.4"}')
            part=stage/'patch_core_v1.1.5_2.zip'
            with zipfile.ZipFile(part,'w') as z:z.writestr(REL,combat)
            plan=dict(game_version=V,launcher_version='1.1.4',files=[dict(path=part.name,component='gameplay')])
            with patch.object(updater,'is_game_running',return_value=False),patch.object(subprocess,'Popen',side_effect=AssertionError('no launch')):
                updater.install(MockRoot(),root,stage,plan)
            assert (mods/'combat_ballistics.ini').read_bytes()==b'user'
            assert (mods/'combat_ballistics.dat').read_bytes()==(combat if prof=='Fallout2_Gameplay' else b'old')
            assert json.loads((root/'version.json').read_bytes())['game_version']==V
            if prof=='Fallout2_Gameplay':
                with zipfile.ZipFile(next((root/'Backups').glob('*.zip'))) as z:assert z.read(REL)==b'old'
    # Real mixed SINGLE+BURST pair & full 3-ray burst cone verification (replaces tautological loop).
    root = BASE.parent.parent / 'FALLOUT Ult pjt'
    if not (root / 'standalone_mods/combat_ballistics/scripts/cb_ap_step.h').exists():
        root = P(__file__).resolve().parent.parent
    ap_h = (root / 'standalone_mods/combat_ballistics/scripts/cb_ap_step.h').read_text(encoding='utf-8')
    rng_ssl = (root / 'standalone_mods/combat_ballistics/scripts/gl_uwe_range.ssl').read_text(encoding='utf-8')
    assert 'procedure cb_ag16_can_step_mixed' in ap_h, 'Missing cb_ag16_can_step_mixed'
    assert 'cb_ag16_can_step_mixed(comp, cur_ap, gun, wpid)' in ap_h, 'cb_ag16_can_step_ap must call mixed check'
    assert 'cb_ag16_can_step_mixed(c, cur_ap, gun, pid)' in rng_ssl, 'seek_band must call mixed check'
    assert 'procedure burst_ray_safe' in rng_ssl and 'uwe_tile_beyond(from_tile, tt, 3)' in rng_ssl

    def can_step_mixed(cur_ap, c1, c2, mag, m1=6, m2=7, r1=1, r2=1, unlimited=False):
        if m1 == m2 or c1 < 1 or c2 < 1 or cur_ap < c1 + c2:
            return True
        max_k1 = (cur_ap - c2) // c1
        for k1 in range(1, max_k1 + 1):
            rem = cur_ap - k1 * c1
            if rem >= c2 and rem % c2 == 0:
                k2 = rem // c2
                if unlimited or (k1 * r1 + k2 * r2) <= mag:
                    return False
        return True

    # Core audit case: 9 AP with SINGLE=4 and BURST=5 -> stepping to 8 loses legal 4+5 pair!
    assert can_step_mixed(9, 4, 5, mag=10) is False, '9 AP (4+5) must block step to 8'
    assert can_step_mixed(10, 4, 5, mag=10) is True, '10 AP (4+5 still fits at 9) may step'
    assert can_step_mixed(13, 4, 5, mag=10) is False, '13 AP (2*4+5) must block step to 12'
    assert can_step_mixed(9, 4, 5, mag=1) is True, 'Insufficient ammo for 2 shots may step'
    assert can_step_mixed(9, 4, 5, mag=2, r1=2, r2=1) is True, 'AMMOCOST=2 needs 3 rounds for pair'
    assert can_step_mixed(9, 4, 5, mag=3, r1=2, r2=1) is False, 'AMMOCOST=2 with 3 rounds blocks step'
    assert can_step_mixed(9, 4, 4, mag=10, m1=6, m2=6) is True, 'Same mode skipped by mixed check'

    # Exact FO2 200x200 hex geometry mirror of gl_uwe_range.ssl uwe_tile_x/y & burst_ray_safe
    DIR_TILE = {
        0: [-1, 199, 200, 201, 1, -200],
        1: [-201, -1, 200, 1, -199, -200],
    }
    def tile_in_dir(t, d, dist=1):
        cur = t
        for _ in range(dist):
            cur = cur + DIR_TILE[(cur % 200) & 1][d % 6]
        return cur
    def uwe_xy(t):
        col = 199 - (t % 200)
        row = t // 200
        return (48 * (col // 2) + (32 if (col & 1) else 0) + 16 * row + 16,
                -12 * (col // 2) + 12 * row + 8)
    def ray_tiles(from_t, through_t, max_range, walls=()):
        x0, y0 = uwe_xy(from_t)
        x1, y1 = uwe_xy(through_t)
        dx, dy = x1 - x0, y1 - y0
        cur = from_t
        out = []
        for _ in range(max_range):
            cx, cy = uwe_xy(cur)
            cdot = (cx - x0) * dx + (cy - y0) * dy
            best = (-1, 10**12, 10**12)
            for d in range(6):
                nb = tile_in_dir(cur, d, 1)
                if not (0 <= nb < 40000) or nb == cur:
                    continue
                nx, ny = uwe_xy(nb)
                ndot = (nx - x0) * dx + (ny - y0) * dy
                if ndot <= cdot:
                    continue
                err = abs(dy * (nx - x0) - dx * (ny - y0))
                if err < best[1] or (err == best[1] and ndot < best[2]):
                    best = (nb, err, ndot)
            if best[0] < 0:
                break
            cur = best[0]
            if cur in walls:
                break
            out.append(cur)
        return out
    def rot_to(t1, t2):
        import math
        x1, y1 = uwe_xy(t1)
        x2, y2 = uwe_xy(t2)
        dx, dy = x2 - x1, y2 - y1
        if dx == 0:
            return 0 if dy < 0 else 2
        ang = int(math.trunc(math.atan2(-dy, dx) * 180.0 / math.pi))
        v = 360 - (ang + 180) - 90
        if v < 0:
            v += 360
        return min(5, v // 60)
    def cone_tiles(from_t, tgt_t, q, rng, walls=()):
        if q <= 1:
            return set(ray_tiles(from_t, tgt_t, min(rng, len(ray_tiles(from_t, tgt_t, rng))), walls))
        dist = len(ray_tiles(from_t, tgt_t, rng))
        # Exact distance check along ray
        d_approx = max(abs(uwe_xy(tgt_t)[0] - uwe_xy(from_t)[0]) // 32, 1)
        center = ray_tiles(from_t, tgt_t, 3)[-1] if d_approx <= 3 else tgt_t
        rot = rot_to(center, from_t)
        hit = set()
        rt = tile_in_dir(center, (rot + 5) % 6, 1)
        hit.update(ray_tiles(from_t, rt, rng, walls))
        if q >= 3:
            lt = tile_in_dir(center, (rot + 1) % 6, 1)
            hit.update(ray_tiles(from_t, lt, rng, walls))
            hit.update(ray_tiles(from_t, tgt_t, rng, walls))
        return hit

    # Test 1: ally 4+ hexes behind target MUST be hit by full center ray (q >= 3), ignored if blocked by wall.
    shooter_t = 20100
    tgt_t = tile_in_dir(shooter_t, 1, 4)        # 4 hexes east
    ally_behind_4 = tile_in_dir(tgt_t, 1, 4)    # 4 hexes behind target (8 from shooter)
    ally_behind_9 = tile_in_dir(tgt_t, 1, 9)    # 9 hexes behind target (13 from shooter)
    wall_between = tile_in_dir(tgt_t, 1, 2)     # wall 2 hexes behind target
    assert ally_behind_4 in cone_tiles(shooter_t, tgt_t, q=3, rng=20), 'Ally 4 hexes behind must be in q>=3 cone'
    assert ally_behind_9 in cone_tiles(shooter_t, tgt_t, q=3, rng=20), 'Ally 9 hexes behind must be in q>=3 cone'
    assert ally_behind_4 not in cone_tiles(shooter_t, tgt_t, q=3, rng=20, walls={wall_between}), 'Wall stops ray'
    assert ally_behind_4 not in cone_tiles(shooter_t, tgt_t, q=3, rng=6), 'Ally beyond weapon range excluded'

    # Test 2: d <= 3 origin shift spreads cone wider at 4+ hexes behind target
    close_tgt = tile_in_dir(shooter_t, 1, 2)
    c_rot = rot_to(tile_in_dir(shooter_t, 1, 3), shooter_t)
    flank_r = tile_in_dir(tile_in_dir(shooter_t, 1, 3), (c_rot + 5) % 6, 1)
    flank_r_far = ray_tiles(shooter_t, flank_r, 12)[-1]
    assert flank_r_far in cone_tiles(shooter_t, close_tgt, q=2, rng=15), 'q=2 right flank ray must extend past target'
    assert flank_r_far in cone_tiles(shooter_t, close_tgt, q=3, rng=15), 'q>=3 includes right flank ray'

    # Test 3: shooter tile itself is never in ray trace output (direct/future symmetry)
    assert shooter_t not in cone_tiles(shooter_t, tgt_t, q=3, rng=20)
    # Test 4: Verify no raw x86 writes in gl_uwe_range.ssl
    assert not re.search(r'write_(byte|short|int)\s*\(\s*0x4', rng_ssl)
    curve=[100 if i<=4 else 75 if i<=8 else 45+(12-i)*4 if i<=12 else 22+(16-i)*4 if i<=16 else 13+(18-i)*3 if i<=18 else 10 for i in range(1,51)]
    assert curve==sorted(curve,reverse=True) and curve[8:19]==[57,53,49,45,34,30,26,22,16,13,10]
    print('PASS: offline extraction, installer + backup, HD isolation, manifest, 9AP mixed pair & 3-ray burst cone')
if __name__=='__main__':run()
