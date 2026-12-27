from pathlib import Path
import tempfile,hashlib,struct,shutil,subprocess,re,sys,os,json,zlib
P=Path(r'E:\FALLOUT Ult pjt')
G=Path(r'E:\Games\Fallout2_Ultimate\Fallout2_Gameplay')
S=P/'Agent_Bridge/Turn07/Medicine'
T=P/'tools'
MED='qa_medicine_nagor_revive.dat'
def sha(blob):
    return hashlib.sha256(blob).hexdigest()
def req(ok,desc):
    if not ok: raise ValueError(desc)
def int_info(blob):
    count=struct.unpack_from('>I',blob,42)[0]
    start=46+24*count
    names={}
    for i in range(count):
        off,flags,delay,cond,at,nargs=struct.unpack_from('>6I',blob,46+24*i)
        name=blob[start+off:blob.index(b'\x00',start+off)].decode('ascii')
        req(name not in names and at<len(blob),f'invalid procedure {name} @ {at}')
        names[name]=(i,at,nargs)
    return names
def readraw(path):
    b=path.read_bytes()
    size,total=struct.unpack_from('<II',b,len(b)-8)
    req(total==len(b),'invalid DAT size')
    p=total-size-8
    n=struct.unpack_from('<I',b,p)[0];p+=4
    ent={}
    for i in range(n):
        k=struct.unpack_from('<I',b,p)[0];p+=4
        name=b[p:p+k];p+=k
        comp,raw,z,offset=struct.unpack_from('<BIII',b,p);p+=13
        key=name.decode('ascii').lower().replace('\\','/')
        data=b[offset:offset+z]
        body=zlib.decompress(data) if comp else data
        req(len(body)==raw and key not in ent and offset+z<=total-size-8,key)
        ent[key]=(name,comp,raw,data,body)
    req(p==len(b)-8,'invalid DAT2 directory')
    return ent

HD=G.parent/'Fallout2_HD'
TARGETS={'scripts/'+name+'.int' for name in ['kctorr','gl_pbs_healing_skills','gl_companion_revive','gl_survival_rest','gl_pbs_apcost','scrobo','ncangbra','kcgnratr','qiwires','epai17','viautdoc','epac3']}
TARGETS|={'text/'+lang+'/'+area+'/kctorr.msg' for lang in ['english','russian'] for area in ['dialog','dialog_female']}
def scan_vfs(root):
    order=(root/'mods/mods_order.txt').read_text('utf-8-sig').splitlines()
    out={k:[] for k in sorted(TARGETS)}
    for line,mod in enumerate(order,1):
        m=mod.strip()
        if not m or m.startswith((';','#')): continue
        path=root/'mods'/m
        if path.is_dir():
            for n in out:
                direct=path/n
                if direct.is_file(): out[n].append((line,m,direct.read_bytes()))
        else:
            with path.open('rb') as f:
                f.seek(-8,2)
                size,total=struct.unpack('<II',f.read(8))
                req(total==f.tell() and 4<=size<=total-8,str(path))
                f.seek(total-size-8)
                ind=f.read(size)
                n=struct.unpack_from('<I',ind,0)[0];p=4
                for i in range(n):
                    k=struct.unpack_from('<I',ind,p)[0];p+=4
                    name=ind[p:p+k].decode('latin1').lower().replace('\\','/');p+=k
                    comp,raw,z,off=struct.unpack_from('<BIII',ind,p);p+=13
                    if name in out:
                        req(off+z<=total-size-8,'overrun '+m+' '+name)
                        f.seek(off);data=f.read(z)
                        data=zlib.decompress(data) if comp else data
                        req(len(data)==raw,name)
                        out[name].append((line,m,data))
                req(p==len(ind),'bad index '+str(path))
    return out

import itertools
def probe_hook(blob,name,args,down=(),player=False,types=None,prior=()):
    """Bounded interpreter for compiled FINDTARGET and early H3 guard opcodes.
    Mocks: object type/team, prior hook return chain, is_critter_downed.
    No game execution. Stops before ordinary treatment / item metadata lookup.
    """
    procs=int_info(blob)
    idx,ip,nargs=procs[name]
    st=list(args[:nargs]);args=iter(args[nargs:]);pop=st.pop
    returns=[];arr={};retval=None
    def obtain():
        nonlocal ip
        n=struct.unpack_from('>i',blob,ip)[0]
        ip+=4
        return n
    for _ in range(2600):
        op=struct.unpack_from('>H',blob,ip)[0];ip+=2
        if op in (0xc001,0x9001): st.append(obtain())
        elif op==0x802b: pass
        elif op==0x81e4: st.append(next(args))
        elif op==0x81e5: returns.append(pop())
        elif op==0x8031:
            i=pop();v=pop();st[i]=v
        elif op==0x8032: st.append(st[pop()])
        elif op in (0x8033,0x8034,0x8036,0x8037,0x8038,0x8039,0x803a):
            y=pop();x=pop()
            st.append(int({0x8033:x==y,0x8034:x!=y,0x8036:x>=y,0x8037:x<y,
                0x8038:x>y,0x8039:x+y,0x803a:x-y}[op]))
        elif op==0x8045: st.append(int(not pop()))
        elif op==0x801b: st.append(st[-1])
        elif op==0x8018: st[-1],st[-2]=st[-2],st[-1]
        elif op==0x801a: pop()
        elif op==0x802f:
            pred=pop();a=pop()
            if not pred: ip=a
        elif op==0x8030:
            if not pop(): ip=pop()
        elif op==0x8004: ip=pop()
        elif op==0x800d:
            a=pop()
            if blob[ip:ip+10]==bytes.fromhex('8019802a8029800c801c'):
                return 'return',a,returns
            retval=a
        elif op==0x8005:
            pid=pop();arity=pop()
            req(pid==procs['is_critter_downed'][0] and arity==1 and ip==retval,'unexpected call')
            st.append(int(pop() in down))
        elif op==0x80f3:
            req((pop(),pop(),pop())==(6,st[0],1),'team lookup')
            st.append(0 if player else 2)
        elif op==0x8233:
            req((pop(),pop())==(0,0),'temporary list shape')
            key=len(arr)+1;arr[key]=[];st.append(key)
        elif op==0x8257:
            val=pop();i=pop();a=arr[st[-1]]
            req(i==len(a),'list append');a.append(val);st.append(0)
        elif op==0x8231: st.append(len(arr[pop()]))
        elif op==0x8256:
            i=pop();req(i<len(arr[pop()]),'array key');st.append(i)
        elif op==0x822f:
            i=pop();a=arr[pop()];req(0<=i<len(a),'out-of-bounds read')
            st.append(a[i])
        elif op==0x8232:
            n=pop();a=arr[pop()];req(n==len(a)+1,'list resize');a.append(0)
        elif op==0x822e:
            val=pop();i=pop();a=arr[pop()];a[i]=val
        elif op==0x8276:
            req(pop()==0x132,'unexpected sfall_func0');st.append(len(prior))
        elif op==0x8277:
            req((pop(),pop())==(0,0x132),'unexpected sfall_func1');st.append(prior[0])
        elif op==0x80c8:
            obj=pop();req(obj!=0,'obj_type on null');st.append(types[obj])
        elif op==0x8128: return 'combat_check',None,returns
        elif op==0x8012: return 'lookup',None,returns
        else: raise ValueError(f'Unsupported opcode {op:04x} @{ip-2:04x}')
    raise ValueError('Runaway hook')
def exercise(dat):
    comp=dat['scripts/gl_companion_revive.int'][-1]
    heal=dat['scripts/gl_pbs_healing_skills.int'][-1]
    ko_cases=ko_changed=ko_zero=guard_cases=guard_exit=0
    for actor,friend in [(0,False),(99,True),(99,False)]:
        for lst in itertools.product((0,11,12,13,14),repeat=4):
            status,val,actual=probe_hook(comp,'findtarget_hook',[actor,*lst],(13,14),friend)
            req(status=='return' and val==0,'bad target return')
            keep=[x for x in lst if x in (11,12)]
            change=bool(actor) and not friend and any(x in (13,14) for x in lst)
            expected=keep+[0]*(4-len(keep)) if change else []
            req(actual==expected,repr((actor,friend,lst,actual,expected)))
            ko_cases+=1;ko_changed+=int(change);ko_zero+=int(change and not keep)
    for tgt,usr,item,prior in itertools.product((0,10,20,30),(0,11,21,31),(0,75,308,47,91,40),((),(-1,),(0,),(1,))):
        types={10:1,20:2,30:0,11:1,21:2,31:0}
        valid=tgt==10 and usr==11 and item!=0
        allowed=valid and (not prior or prior[0]<0)
        hook=probe_hook(heal,'useobjon_hook',[tgt,usr,item],types=types,prior=prior)
        req(hook==(('combat_check',None,[]) if allowed else ('return',0,[])),str((tgt,usr,item,prior,hook)))
        guard_cases+=1;guard_exit+=int(not allowed)
        if not prior:
            helper=probe_hook(heal,'protinst_use_item_on',[usr,tgt,item],types=types)
            req(helper==(('lookup',None,[]) if valid else ('return',-1,[])),str((tgt,usr,item,helper)))
            guard_cases+=1;guard_exit+=int(not valid)
    return dict(findtarget=ko_cases,filtered=ko_changed,all_KO_returns_four_zeros=ko_zero,guard_cases=guard_cases,guard_exits=guard_exit)

def validate_dll():
    # sha-bound PE32 layout: verify installed 5.1.5.1's own hook table and return policy,
    # not a similarly named version of the sFall headers in a source checkout.
    b=(G/'ddraw.dll').read_bytes()
    req(sha(b)=='6961040d672712f0df07ac52ae74f1bdea00c6e1eca952c8031a480e01f0bc22','other sFall: re-check ABI')
    def word(o): return struct.unpack_from('<H',b,o)[0]
    def dword(o): return struct.unpack_from('<I',b,o)[0]
    pe=dword(60);opt=pe+24;sec=opt+word(pe+20)
    req(b[pe:pe+4]==b'PE\0\0' and word(opt)==0x10b,'not PE32')
    def at(rva):
        for i in range(word(pe+6)):
            hdr=sec+40*i
            va,sz,raw=struct.unpack_from('<III',b,hdr+12)
            if va<=rva<va+sz: return rva-va+raw
        raise ValueError('bad RVA')
    for num,name in [(7,b'hs_findtarget'),(8,b'hs_useobjon'),(21,b'hs_useskill'),(35,b'hs_useskillon')]:
        off=at(0x1988c0+20*num)
        string=at(dword(off+4)-dword(opt+28))
        req(dword(off)==num and b[string:b.index(0,string)]==name, 'hook '+str(num))
    r=b[at(0x115420):at(0x1154e8)]
    req(sha(r)=='4ccb1e21b5e469b6a59727430e82516268a4ddca8243385a5ecc9bcc93585c1f','#7 changed')
    req(r.count(bytes.fromhex('83f8ff74'))==4,'#7: not four -1 branch sentinels')
    # Slot writes [edi+0/+4/+8/+12] are skipped only for missing returns or -1.
    for offset,code in [(0x1154a1,'8907'),(0x1154b7,'894704'),(0x1154ce,'894708'),(0x1154e5,'89470c')]:
        req(b.startswith(bytes.fromhex(code),at(offset)),'#7 slot')
    r=b[at(0x118b70):at(0x118bdd)]
    req(sha(r)=='843ac1fa57998ac9428ad2ab5c861dd64240101eec054fb74a629e5a1dbf183a','#8 changed')
    req(r.endswith(bytes.fromhex('83caff')),'#8 empty return no longer delegates')
    return '5.1.5.1 pinned #7, #8, #21, #35'

def verify(physical=False):
    m=json.loads((S/'manifest.json').read_text('utf-8'))
    for rec in m['writes']:
        f=S/rec['source']
        req(sha(f.read_bytes())==rec['after']['sha256'],str(f))
        if physical:
            req(sha(Path(rec['destination']).read_bytes())==rec['after']['sha256'],'not deployed '+rec['destination'])
    dat=readraw(S/'project/mods'/MED)
    req(len(dat)==17,'count')
    for rel,expect in m['effective_int'].items():
        body=dat[rel][-1]
        req(sha(body)==expect['after'] and len(int_info(body))==expect['procedures'],rel)
    game=scan_vfs(G)
    hd=scan_vfs(HD)
    for root in (G,HD):
        req(not any((root/'DATA'/name).is_file() for name in TARGETS),'unexpected loose files '+str(root))
    for n in ('gl_pbs_healing_skills','gl_survival_rest','gl_companion_revive','kctorr'):
        rel='scripts/'+n+'.int'
        req(game[rel][-1][1]==MED,rel+' not top')
        if physical: req(game[rel][-1][-1]==dat[rel][-1],rel+' live mismatch')
    req(not any(hd['scripts/'+n+'.int'] for n in ('gl_pbs_healing_skills','gl_survival_rest','gl_companion_revive','gl_pbs_apcost')),'HD medicine leak')
    req(not (HD/'mods'/MED).exists(),'unexpected HD DAT')
    for name in ('kcgnratr','qiwires','epai17','viautdoc','epac3'):
        b=game['scripts/'+name+'.int'][-1][-1]
        req('use_obj_on_p_proc' in int_info(b),name+' missing use_obj_on')
    donor=game['scripts/kctorr.int'][-2][-1]
    req(sha(donor)=='7b037a9966f3547f7bf3a404215cccf22e049c224f0f65bd31c7ba921a43ebd9','Torr donor')
    req(hd['scripts/kctorr.int'][-1][-1]==donor,'HD Torr changed')
    torr=dat['scripts/kctorr.int'][-1]
    req(torr==donor[:0x2b5a]+bytes.fromhex('c00100002b728004')+donor[0x2b62:],'Torr scope')
    d=int_info(torr)
    req(all(n in d for n in ('combat_p_proc','NodeBeatDuntons','NodeBeatDuntonsLow')),'Torr procedures')
    for lang in ('english','russian'):
        b=game['text/'+lang+'/dialog/kctorr.msg'][-1][-1]
        ids=re.findall(rb'(?m)^\s*\{(\d+)\}\{[^}]*\}',b)
        req(all(ids.count(str(n).encode())==1 for n in (247,248,256,257,900,901,902,903)),lang+' Torr IDs')
    # Do not infer direct Repair KO revival for Robodog: native override precedes #21.
    b=game['scripts/scrobo.int'][-1][-1]
    req(sha(b)=='a83258059d1203c0e6ed898290afba9fe1f4ed0efd360e1eeadcac7384ab3f38','scrobo changed')
    req(b[0x602e:0x6030]==bytes.fromhex('80b9') and b[0x604a:0x604c]==bytes.fromhex('8005'),'Repair override')
    b=game['scripts/ncangbra.int'][-1][-1]
    req(sha(b)=='f81b47db37a044976f390f496d81b424fe6e218e216bf397eea6d3a2cd9a5765','ncangbra changed')
    req(bytes.fromhex('c0010000006480a1') in b[0x52e:0x62c] and b[0x62c:0x62e]==bytes.fromhex('80b9'),'Doctor XP/override')
    return {'mode':'deployed' if physical else 'staged candidate against current VFS','DLL':validate_dll(),**exercise(dat)}


from contextlib import contextmanager
@contextmanager
def temporary_tool_dir():
    # Windows indexing can momentarily hold a header open after compilation.
    tmp=Path(tempfile.mkdtemp(dir=S,prefix='verify_med_'))
    try:
        yield tmp
    finally:
        for i in range(5):
            if not tmp.exists(): break
            req(tmp==tmp.resolve() and tmp.parent==S and tmp.name.startswith('verify_med_'),'temp scope')
            req(not any(f.is_symlink() or f.is_junction() for f in tmp.rglob('*')),'unsafe stage')
            try:
                shutil.rmtree(tmp)
                break
            except PermissionError as e:
                if i==4 or getattr(e,'winerror',None)!=32: raise

def rebuild():
    # Temp tree is limited to headers, compiler, sources and the single candidate DAT.
    # No live profile writes, no SAVEGAME inspection, no game launch.
    req(S.resolve()==S,'stage redirected')
    sys.dont_write_bytecode=True
    with temporary_tool_dir() as tmp:
        wd=Path(tmp)/'tools';wd.mkdir()
        for folder in ('headers','sfall','_pbs_headers','_pbs_fork','_rpu_fork'):
            shutil.copytree(T/folder,wd/folder)
        for rel in ('kctorr.ssl','gl_survival_rest.ssl','compile.exe','pack_dat.py','medicine_v2_messages.py'):
            shutil.copyfile(T/rel,wd/rel)
        for rel in ('gl_companion_revive.ssl','_pbs_fork/gl_pbs_healing_skills.ssl','pack_qa_medicine_revive.py'):
            shutil.copyfile(S/'project/tools'/rel,wd/rel)
        fresh=wd/'out'/MED
        cp=subprocess.run([sys.executable,'-B','pack_qa_medicine_revive.py','--output',str(fresh)],cwd=wd,capture_output=True)
        req(cp.returncode==0 and fresh.is_file(),str(cp.stdout+cp.stderr)[-1350:])
        req(fresh.read_bytes()==(S/'project/mods'/MED).read_bytes(),'nonreproducible candidate')
        for rel in ('gl_companion_revive.ssl','_pbs_fork/gl_pbs_healing_skills.ssl','gl_survival_rest.ssl','kctorr.ssl'):
            out=wd/(Path(rel).stem+'.int')
            src=wd/rel
            cp=subprocess.run([str(wd/'compile.exe'),'-p','-q','-s','-Iheaders','-O2',src.name,'-o',str(out)],cwd=src.parent,capture_output=True)
            req(not cp.returncode and out.read_bytes()==(S/'project/tools'/out.name).read_bytes(),rel+' compiler mismatch')
        sys.path.insert(0,str(wd))
        import pack_qa_medicine_revive as pk
        donor=(G/'mods/rpu_russian_uncensored.dat/scripts/kctorr.int').read_bytes()
        lower=pk.read_from_dat2(str(G/'mods/talking_heads_that_rpu_map_update_patch.dat'),'scripts/kctorr.int')
        for o in (lower,donor[:-1]+bytes([donor[-1]^1])):
            try: pk.night('kctorr',o)
            except ValueError: pass
            else: raise ValueError('failed to reject obsolete or modified Torr')
        for name in (b'NodeBeatDuntons',b'NodeBeatDuntonsLow',b'combat_p_proc'):
            try: pk.torr_node910(donor.replace(name+b'\0',b'Z'+name[1:]+b'\0'))
            except ValueError: pass
            else: raise ValueError('failed to reject absent '+repr(name))
        return 'DAT and four compiler outputs byte-identical; five negative Torr tests passed'

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description='Turn07 isolated medicine verification; does not launch Fallout.')
    parser.add_argument('--live',action='store_true',help='Require all eight master files and Gameplay DAT deployed.')
    parser.add_argument('--rebuild',action='store_true',help='Compile in temporary Turn07 stage; requires the original MedicineV2_Runtime QA donors.')
    args=parser.parse_args()
    res=verify(args.live)
    if args.rebuild: res['rebuild']=rebuild()
    print(json.dumps(res,indent=2))
