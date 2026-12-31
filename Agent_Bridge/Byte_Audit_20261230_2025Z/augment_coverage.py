import pathlib, sys, os, hashlib, csv, json, re, collections
P=pathlib.Path(r'E:\FALLOUT Ult pjt'); G=pathlib.Path(r'E:\Games\Fallout2_Ultimate')
OUT=P/'Agent_Bridge'/'Byte_Audit_20261230_2025Z'
sys.path.insert(0,str(P/'tools'))
from engine_full_audit import build_profile_vfs, extract_dat2_file
def sha(data): return hashlib.sha256(data).hexdigest()
def decode(b):
    for e in ('utf-8-sig','cp1251'):
        try:return b.decode(e)
        except UnicodeDecodeError:pass
    return b.decode('latin1')
def get_data(info): return pathlib.Path(info['disk_path']).read_bytes() if info.get('is_disk') else extract_dat2_file(info)
def main():
    target=OUT/'coverage.csv'
    with target.open(encoding='utf-8-sig',newline='') as f:
        rows=list(csv.DictReader(f))
    if any(x['kind']=='FIX_DECLARATION' for x in rows):raise RuntimeError('augmentation already present')
    count=collections.Counter()
    phys=[r for r in rows if r['kind']=='PHYSICAL' and pathlib.PureWindowsPath(r['resource']).suffix.lower() in ('.ini','.cfg')]
    lookups={}
    # All shadowed resources enumerated as names, never extract audio.
    with target.open('a',encoding='utf-8',newline='') as f:
        w=csv.writer(f)
        for profile in ('Fallout2_Gameplay','Fallout2_HD'):
            vfs,col,order,stats=build_profile_vfs(G/profile,verify_payloads=False);lookups[profile]=(vfs,col)
            for k,sequence in sorted(col.items()):
                if len(sequence)<2:continue
                info=vfs[k]
                w.writerow([profile,'VFS_SHADOW',k,info['source'],info.get('offset',''),info['real_size'],'','INVENTORY_VERIFIED','low to high: '+','.join(sequence)]);count['shadow']+=1
        for row in phys:
            p=G/row['scope']/row['resource']
            b=p.read_bytes()
            if sha(b)!=row['sha256']:
                w.writerow([row['scope'],'PHYSICAL_INI',row['resource'],'','','','','SOURCE_MISSING','changed between snapshots']);continue
            sec=''
            for lineno,line in enumerate(decode(b).splitlines(),1):
                val=line.split(';',1)[0].strip()
                if val.startswith('[') and val.endswith(']'): sec=val[1:-1]
                elif '=' in val and not val.startswith(('#',';')):
                    key,value=val.split('=',1)
                    if re.search('password|secret|token|apikey|api_key',key,re.I):value='[redacted]'
                    w.writerow([row['scope'],'PHYSICAL_INI_KEY',row['resource'],'','','',row['sha256'],'INVENTORY_VERIFIED',f'{lineno} [{sec}] {key.strip()}={value.strip()}']);count['physical_keys']+=1
        # Include every registry declaration/revision, and make explicit component-token link to current VFS, not behavioral proof.
        reg=P/'PATCHES_REGISTRY.md'; data=reg.read_bytes();lines=decode(data).splitlines()
        marker=re.compile(r'^\s*(?:#{1,6}\s+|\|\s*|[-*]\s+).*?\bFIX-(\d+)(?:\s*r(\d+))?\b',re.I)
        # Registry uses markdown table first, dated headings later. Include ID mentions missing declarations as references.
        declarations=[]; seen=set()
        for i,line in enumerate(lines):
            m=marker.match(line)
            if m:
                fix='FIX-'+m.group(1)+((' r'+m.group(2)) if m.group(2) else '')
                declarations.append((i,fix,line));seen.add('FIX-'+m.group(1))
        for i,line in enumerate(lines):
            for m in re.finditer(r'\bFIX-(\d+)\b',line):
                fix='FIX-'+m.group(1)
                if fix not in seen:declarations.append((i,fix,line));seen.add(fix)
        basename_index={}
        for profile,(vfs,c) in lookups.items():
            index=collections.defaultdict(list)
            for k in vfs:
                base=pathlib.PureWindowsPath(k).name.lower()
                if base.endswith(('.int','.msg','.pro','.ini','.cfg','.lst','.dat','.map')):index[base].append(k)
            basename_index[profile]=index
        for n,(i,fix,line) in enumerate(sorted(declarations)):
            # Use explicit names from the declaration and following nearby detail, bounded to next heading/table row.
            block=[line]
            if line.lstrip().startswith('#'):
                for j in range(i+1,min(len(lines),i+35)):
                    if lines[j].lstrip().startswith('#'):break
                    block.append(lines[j])
            tokens=set(x.lower() for x in re.findall(r'([A-Za-z0-9_][A-Za-z0-9_.-]*\.(?:ssl|int|msg|pro|ini|cfg|lst|dat|map))', '\n'.join(block),re.I))
            tokens.update(x.lower()+'.int' for x in re.findall(r'\b(gl_[A-Za-z0-9_]+)\b','\n'.join(block),re.I))
            tokens={x[:-4]+'.int' if x.endswith('.ssl') else x for x in tokens}
            count['fix_rows']+=1; matched=0
            w.writerow(['repository','FIX_DECLARATION',fix,'PATCHES_REGISTRY.md',i+1,'',sha(data),'NEEDS_LIVE_TEST','claim: '+line.strip()+'; link tokens: '+','.join(sorted(tokens))+'; semantic evidence in system findings, not certified by name'])
            for profile,(vfs,c) in lookups.items():
                for token in sorted(tokens):
                    if token.endswith('.dat'):
                        pp=G/profile/'mods'/token
                        if pp.exists():w.writerow([profile,'FIX_COMPONENT_LINK',fix,token,'','','','INVENTORY_VERIFIED','physical named component; not semantic proof']);matched+=1
                    for k in basename_index[profile].get(token,[]):
                        info=vfs[k]
                        try: h=sha(get_data(info))
                        except Exception:h=''
                        w.writerow([profile,'FIX_COMPONENT_LINK',fix,info['source'],info.get('offset',''),info['real_size'],h,'INVENTORY_VERIFIED','explicit basename link '+k+'; not proof behavior']);matched+=1
            count['fix_component_links']+=matched
            if matched==0:count['fix_no_component']+=1
        # New work sync absent locally, only add separate declarations.
        for fid,desc in [('FIX-208','9bfbef6 newer sync; home DAT mismatch'),('FIX-209','9bfbef6 newer sync; home V32 dormant'),('FIX-210','synced logs posture clipping'),('FIX-211','home PRO hard limit; new change queued'),('FIX-212','work prompt queued, not installed')]:
            w.writerow(['sync 9bfbef6','FIX_DECLARATION',fid,'Docs/PLAYTEST_FIX_QUEUE_20261230_RU.md','','','','NEEDS_LIVE_TEST',desc]);count['fix_rows']+=1
    print(json.dumps(dict(count),ensure_ascii=True),flush=True)
if __name__=='__main__':main()

