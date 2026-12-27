import os

import shutil

import struct

import zlib

from pack_dat import pack_to_dat2
from medicine_v2_messages import survival_rest_v2



QA_ROOT = r"E:\Games\Fallout2_QA_Artifacts_20261216\MedicineV2_Runtime"

TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))

from pathlib import Path

import argparse, tempfile, subprocess, re, hashlib

PACKAGE = 'qa_medicine_nagor_revive.dat'



def read_from_dat2(dat_path, target_rel):

    target_norm = target_rel.replace("/", "\\").lower()

    if os.path.isdir(dat_path):

        direct = os.path.join(dat_path, target_rel)

        if os.path.isfile(direct):

            with open(direct, "rb") as f:

                return f.read()

        return None

    if not os.path.isfile(dat_path):

        return None

    with open(dat_path, "rb") as f:

        f.seek(-8, os.SEEK_END)

        dir_size, total_size = struct.unpack("<II", f.read(8))

        dir_start = total_size - 8 - dir_size

        f.seek(dir_start)

        count = struct.unpack("<I", f.read(4))[0]

        for _ in range(count):

            name_len = struct.unpack("<I", f.read(4))[0]

            name = f.read(name_len).decode("ascii", errors="replace")

            comp_flag, uncomp_sz, comp_sz, offset = struct.unpack("<BIII", f.read(13))

            if name.replace("/", "\\").lower() == target_norm:

                f.seek(offset)

                raw = f.read(comp_sz if comp_flag else uncomp_sz)

                return zlib.decompress(raw) if comp_flag else raw

    return None







# Keep the exact heads edition. These INTs differ from the published RPU SSL even in

# procedure count. Never replace them with a plain RPU rebuild. Only pinned binaries.

HOTELS = {

    'kcardin':'723f8c6b39d60dd42cfaf05aa0ef8f35d36f122998cb7f1e3af13e2375464c04',

    'kcsajag':'6e4c843947c67edf8ac97b53117ab8de1e6bd4a0511e44ea319c8cc916f87a28',

    'kctorr':'7b037a9966f3547f7bf3a404215cccf22e049c224f0f65bd31c7ba921a43ebd9',

    'rclou':'da561a2d0ed74315f8631154e7c68dfe88e6739d107bfe0549984ae6f6e55d00',

}

hx = bytes.fromhex

def push(n):

    return struct.pack('>HI',0xc001,n)

def jump(addr):

    return push(addr)+hx('8004')

def require(ok, msg):

    if not ok:

        raise ValueError(msg)



def int_string_index(blob, text):
    """Return native literal operand for the pinned INT's existing string pool."""
    proc_count = struct.unpack_from('>I', blob, 42)[0]
    identifiers = 46 + 24 * proc_count
    string_header = identifiers + struct.unpack_from('>I', blob, identifiers)[0] + 4
    require(blob[string_header:string_header+4] == hx('ffffffff'), 'INT identifier sentinel')
    ptr = string_header + 8
    end = ptr + struct.unpack_from('>I', blob, ptr - 4)[0]
    require(blob[end:end+4] == hx('ffffffff'), 'INT string sentinel')
    while ptr < end:
        size = struct.unpack_from('>H', blob, ptr)[0]
        require(0 < size <= end - ptr - 2, 'INT string length')
        if blob[ptr+2:ptr+2+size].split(b'\0', 1)[0] == text:
            return ptr + 2 - string_header - 4
        ptr += 2 + size
    raise ValueError('Missing pinned INT string: ' + repr(text))


def paid_sleep_marker(original, resume):
    # Appended after the actual paid eight-hour stay and existing health restoration.
    # Re-use an existing literal to avoid moving the original procedures or string table.
    # if (!(get_game_mode bwand WORLDMAP)) set_sfall_global(": " + 410169, game_time);
    prefix = struct.pack('>HI', 0x9001, int_string_index(original, b': '))
    guard = push(resume) + hx('81af') + push(1) + hx('80408045802f')
    write = prefix + push(410169) + hx('803980ea819d')
    return guard + write


def torr_node910(blob):
    """Read the real INT procedure table, not a byte-string presence check."""
    count = struct.unpack_from('>I', blob, 42)[0]
    require(count == 49, 'Torr: unexpected procedure count')
    base = 46 + 24 * count
    names_end = base + 4 + struct.unpack_from('>I', blob, base)[0]
    procedures = {}
    for i in range(count):
        off, _, _, _, addr, _ = struct.unpack_from('>6I', blob, 46 + 24*i)
        require(base + 4 <= base + off < names_end, 'Torr: invalid identifier')
        name = blob[base+off:blob.index(b'\0', base+off, names_end)].decode('ascii')
        require(name not in procedures, 'Torr: duplicate procedure')
        procedures[name] = addr
    for name in ('Node910', 'combat_p_proc', 'NodeBeatDuntons', 'NodeBeatDuntonsLow'):
        require(names_end < procedures.get(name, 0) < len(blob), 'Torr: missing ' + name)
    return procedures['Node910']


def night(name, original):

    require(hashlib.sha256(original).hexdigest()==HOTELS[name], 'Unexpected heads input: '+name)

    dst = bytearray(original)

    # Jump over complete original critter_heal expressions. No stack leftovers.

    for slot in ([1,0] if name=='rclou' else [None]):

        if slot is None:

            healing = hx('80bf80bfc0010000000e80cac00100000004803b80e8801a')

            advance = hx('c0010000708080f280fc')

        else:

            healing = hx('c0010000000480bfc0010000000e80ca803b')+push(slot)+hx('803180bf')+push(slot)+hx('803280e8801a')

            advance = hx('c0010004650080fc')

        require(original.count(healing)==1, 'Unexpected heal sites')

        start = original.index(healing)

        end = start+len(healing)

        dst[start:start+8] = jump(end)

        if name=='kctorr':
            # FIX-30: suppress only Node910's extra heal. Preserve story time,
            # the Dunton choices/combat and the absence of a paid-sleep marker.
            require(start == torr_node910(original) + 2, 'Torr: wrong heal site')
            require(bytes(dst) == original[:start] + jump(end) + original[start+8:],
                    'Torr: unexpected change outside the heal')
            continue

        if slot==1:

            # Lou's 49-cap option rolls 50..70. Clamp the agreed price before both transfers.

            debit = hx('80bfc00100000000803280468139801a')

            at = original.rindex(debit,0,start)

            test = hx('c00100000000803280bf81388038802f')

            cap = hx('80bf8138c001000000008031')

            dst[at:at+8] = jump(len(dst))

            dst.extend(push(len(dst)+6+len(test)+len(cap))+test+cap+debit+jump(at+len(debit)))

        at = original.index(advance,end,end+110)

        resume = at+len(advance)

        dst[at:at+8] = jump(len(dst))

        # Compiler instruction sequences. Leave deadline below the balanced time advance.

        # if (game_time + 288000 <= time_after && current_hp > 0 && !(state & DEAD))

        #     critter_heal(dude_obj, max_hp);  // engine clamps at max

        dst.extend(push(resume)+hx('80ea')+push(288000)+hx('8039')+advance+hx('80ea8035802f'))

        dst.extend(push(resume)+hx('80bfc0010000002380cac001000000008038802f'))

        dst.extend(push(resume)+hx('80bf80fbc0010000000180408045802f'))

        dst.extend(hx('80bf80bfc0010000000780ca80e8801a')+paid_sleep_marker(original,resume)+jump(resume))

    return bytes(dst)



def base_msg(root, rel):

    for name in reversed(order(root)[:-1]):

        value = read_from_dat2(str(root/'mods'/name),rel)

        if value is not None:

            return value

    raise ValueError('No base '+rel)



def order(root):

    lines = (root/'mods/mods_order.txt').read_text('utf-8-sig').splitlines()

    names = [s.strip() for s in lines if s.strip() and not s.strip().startswith(';')]

    require(names[-1]==PACKAGE and names.count(PACKAGE)==1,'QA package must be unique and last')

    return names



def compile_stage(stage):

    tools = Path(TOOLS_DIR)

    for name in ['gl_survival_rest','gl_companion_revive','_pbs_fork/gl_pbs_healing_skills',

                 '_pbs_fork/gl_pbs_barter','_rpu_fork/acnagor','_rpu_fork/argarden','_rpu_fork/acdog']:

        f = tools/(name+'.ssl')

        out = stage/'scripts'/(f.stem+'.int')

        cp = subprocess.run([str(tools/'compile.exe'),'-p','-q','-s','-Iheaders','-O2',f.name,'-o',str(out)],

                            cwd=f.parent,capture_output=True)

        if cp.returncode or not out.is_file():

            raise RuntimeError((cp.stdout+cp.stderr).decode('latin1')[-1500:])

        if f.stem in ['acnagor','argarden']:

            blob=out.read_bytes()

            require(hx('c001000000448278') in blob and hx('c001000000648278') not in blob,'Wrong damage field')



def build(root, stage):

    order(root)

    STAGE_DIR = str(stage)

    for sub in ['scripts']+[f'text/{lang}/{area}' for lang in ['english','russian'] for area in ['game','dialog','dialog_female']]:

        (stage/sub).mkdir(parents=True,exist_ok=True)

    compile_stage(stage)

    for name in HOTELS:

        rel = 'scripts/'+name+'.int'

        if name == 'kctorr':
            # Resolve the current lower VFS winner, including directory layers.
            # night() pins its SHA and verifies the FIX-30 procedure table.
            (stage/rel).write_bytes(night(name, base_msg(root, rel)))
            continue
        base = read_from_dat2(str(root/'mods/talking_heads_that_rpu_map_update_patch.dat'),rel)

        with tempfile.TemporaryDirectory(dir=stage.parent, prefix='hotel_headcheck_') as temp:
            candidate = Path(temp)/(name+'.int')
            cp = subprocess.run([str(Path(TOOLS_DIR)/'compile.exe'),'-p','-q','-s','-Iheaders','-O2',
                                 name+'.ssl','-o',str(candidate)],cwd=Path(TOOLS_DIR)/'_rpu_fork',capture_output=True)
            require(cp.returncode==0 and candidate.is_file(),str(cp.stderr[-350:]))
            def heads(blob):
                return [blob[i.start()-18:i.start()] for i in re.finditer(hx('80de'),blob)]
            require(heads(candidate.read_bytes())==heads(base),name+' heads')
        (stage/rel).write_bytes(night(name,base))

    surv_ru = """{100}{}{Полевой отдых восстановил силы (предел без припасов и ночлега: 25%).}

{101}{}{Без медицины, еды или гостиницы в поле выше 25% здоровья не восстановиться.}

{102}{}{Еда уже не лечит выше 70% здоровья. Нужна медицина или гостиница.}

{103}{}{Вы скоротали время, но на привале без долгого сна раны не затягиваются.}

{110}{}{Первая помощь без аптечки не лечит выше 65% здоровья.}

{111}{}{Недостаточно навыка Доктор (%d/%d). Нужна сумка или городской врач.}

{120}{}{Тяжело ранен! Без сознания!}

{121}{}{В бою напарника не поднять - сначала закончите бой!}

{122}{}{Бой окончен. Поднимите раненого напарника Первой помощью, Доктором или стимпаком (робота - Ремонтом).}

{123}{}{%s приведен в чувство.}

{124}{}{%s не дождался помощи и погиб от ран.}

{125}{}{%s без сознания (осталось ходов: %d).}

"""

    surv_en = """{100}{}{Field rest restored some strength (cap without supplies or inn: 25%).}

{101}{}{Without medicine, food, or an inn, field rest cannot heal above 25% HP.}

{102}{}{Food cannot heal above 70% HP. Use medicine or rest at an inn.}

{103}{}{You pass the time, but short waits do not heal your wounds.}

{110}{}{First Aid without a kit cannot heal above 65% HP.}

{111}{}{Doctor skill too low (%d/%d). Use a medical bag or visit a town doctor.}

{120}{}{Critically wounded! Unconscious!}

{121}{}{Cannot revive a downed companion mid-combat - finish the fight first!}

{122}{}{Combat ended. Revive your downed companion with First Aid, Doctor, or a Stimpak (Repair for robots).}

{123}{}{%s has been revived.}

{124}{}{%s bled out before help arrived.}

{125}{}{%s is unconscious (turns left: %d).}

"""

    with open(os.path.join(STAGE_DIR, r"text\russian\game\survival_rest.msg"), "w", encoding="cp1251") as f:

        f.write(survival_rest_v2(surv_ru, 'russian'))

    with open(os.path.join(STAGE_DIR, r"text\english\game\survival_rest.msg"), "w", encoding="ascii") as f:

        f.write(survival_rest_v2(surv_en, 'english'))



    ru_extra = """

{500}{}{Кха... гекконы... помоги...}

{501}{}{Нагор тяжело ранен, но еще дышит. Ему нужна Первая помощь или Доктор.}

{502}{}{Вы перевязали Нагора и остановили кровь. Он сможет вернуться в деревню с Дымком.}

{503}{}{Спасибо, кузен... Я и Дымок возвращаемся в Арройо.}

{504}{}{Держусь рядом. Надо найти Дымка.}

{505}{}{Пойдем со мной в угодья, с копьем вдвоем отобьемся быстрее.}

{506}{}{Ладно, я с тобой. Только не уходи далеко от Арройо, пока не найдем Дымка.}

{507}{}{Идем.}

"""

    en_extra = """

{500}{}{*Coughs* Geckos... help...}

{501}{}{Nagor is badly wounded, but still breathing. Use First Aid or Doctor.}

{502}{}{You bandage Nagor and stop the bleeding. He can return to the village with Smoke.}

{503}{}{Thank you, cousin... Smoke and I are heading back to Arroyo.}

{504}{}{Right behind you. Let's find Smoke.}

{505}{}{Come with me to the hunting grounds, two spears are better than one.}

{506}{}{Alright, I'm with you. Just don't leave Arroyo until we find Smoke.}

{507}{}{Let's go.}

"""



    for lang,extra,reply in [('russian',ru_extra,'Ладно. Иди за Дымком сам.'),('english',en_extra,'All right. Go look for Smoke on your own.')]:

        for area in ['dialog','dialog_female']:

            rel=f'text/{lang}/{area}/acnagor.msg'

            old=base_msg(root,rel)

            text,n=re.subn(rb'(?m)^(\{107\}\{[^}]*\}\{)[^}]*\}',lambda m:m[1]+reply.encode('cp1251')+b'}',old)

            require(n==1,rel+' #107')

            add=extra.replace('кузен','кузина') if area=='dialog_female' else extra

            out=text.rstrip(b'\r\n')+b'\r\n'+add.strip().replace('\n','\r\n').encode('cp1251')+b'\r\n'

            ids=re.findall(rb'(?m)^\{(\d+)\}',out)

            require(all(ids.count(str(i).encode())==1 for i in range(500,508)),rel+' duplicate')

            (stage/rel).write_bytes(out)



def main():

    parser = argparse.ArgumentParser(description='Build a Medicine V2 candidate; never installs to QA.')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    output = args.output.resolve()
    staging_root = Path(TOOLS_DIR).resolve()
    require(output.name == PACKAGE and output.is_relative_to(staging_root),
            'Output must be the package name inside the isolated staging directory')
    require(not Path(QA_ROOT).resolve().is_relative_to(staging_root)
            and not staging_root.is_relative_to(Path(QA_ROOT).resolve()),
            'Build script must be run from isolated staging, never under QA')
    output.parent.mkdir(parents=True, exist_ok=True)
    root=Path(QA_ROOT)

    require(root.resolve()==Path(r'E:\Games\Fallout2_QA_Artifacts_20261216\MedicineV2_Runtime').resolve(),'QA only')

    with tempfile.TemporaryDirectory(dir=output.parent,prefix='med4_') as temp:

        stage=Path(temp)/'files'

        build(root,stage)

        candidate=Path(temp)/PACKAGE

        pack_to_dat2(str(stage),str(candidate))

        files=[f for f in stage.rglob('*') if f.is_file()]

        require(len(files)==17,'Unexpected package contents')

        for f in files:

            require(f.read_bytes()==read_from_dat2(str(candidate),str(f.relative_to(stage))),str(f))

        os.replace(candidate, output)



if __name__ == '__main__':

    main()

