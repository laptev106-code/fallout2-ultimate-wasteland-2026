#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fallout 2: Ultimate Wasteland Edition (Dual-Engine 2026)
Automated Engine & Compatibility Audit Tool (engine_full_audit.py)
Static sFall checks only; no scene playback, CE runtime or exhaustive semantic guarantee.
"""

import os
import sys
import struct
import zlib
import re
import argparse
from pathlib import Path

# --- Helpers for binary and DAT2 parsing ---

def is_laa(exe_path):
    """Check if a PE executable has the IMAGE_FILE_LARGE_ADDRESS_AWARE (0x0020) flag."""
    if not os.path.isfile(exe_path):
        return None
    try:
        with open(exe_path, 'rb') as f:
            if f.read(2) != b'MZ':
                return False
            f.seek(0x3C)
            pe_offset = struct.unpack('<I', f.read(4))[0]
            f.seek(pe_offset)
            if f.read(4) != b'PE\0\0':
                return False
            f.seek(pe_offset + 4 + 18)  # Characteristics offset in COFF header
            characteristics = struct.unpack('<H', f.read(2))[0]
            return bool(characteristics & 0x0020)
    except Exception:
        return False

def _key(name):
    """The VFS is case insensitive. Do not silently collapse alias/traversal names."""
    name = str(name).replace('/', '\\')
    if (not name or any(k in name for k in ('\x00', ':')) or
            any(not x or x in ('.', '..') or x.rstrip('. ') != x for x in name.split('\\'))):
        raise ValueError(f'Bad resource name {name!r}')
    return name.lower()


def read_dat2_directory(dat_path):
    """Parse DAT2 strictly. A partial index is never returned, even on an invalid last record."""
    files, intervals = {}, []
    with open(dat_path, 'rb') as f:
        size = f.seek(0, os.SEEK_END)
        if size < 12:
            raise ValueError(f'{dat_path}: truncated DAT2 footer')
        f.seek(-8, os.SEEK_END)
        tree, total_size = struct.unpack('<II', f.read(8))
        if total_size != size:
            raise ValueError(f'{dat_path}: total_size {total_size} != physical size {size}')
        data_end = size - 8 - tree
        if data_end < 0 or tree < 4:
            raise ValueError(f'{dat_path}: invalid tree size {tree}')
        f.seek(data_end)
        count, = struct.unpack('<I', f.read(4))
        if not count or count > (tree - 4) // 18:
            raise ValueError(f'{dat_path}: invalid record count {count}')
        prev = ''
        for index in range(count):
            if f.tell() + 4 > size - 8:
                raise ValueError(f'{dat_path}: truncated tree at #{index}')
            num, = struct.unpack('<I', f.read(4))
            if not (1 <= num <= 259) or f.tell()+num+13 > size-8:
                raise ValueError(f'{dat_path}: invalid entry length at #{index}')
            name = f.read(num).decode('ascii')
            key = _key(name)
            if prev >= key:
                raise ValueError(f'{dat_path}: unsorted or duplicate DAT2 key {key!r} after {prev!r}')
            prev = key
            flag, real, packed, offset = struct.unpack('<BIII', f.read(13))
            if (flag not in (0, 1) or (not flag and real != packed)
                    or offset + packed > data_end or (flag and packed == 0)):
                raise ValueError(f'{dat_path}: invalid entry bounds/flags: {name}')
            if packed:
                intervals.append((offset, offset + packed, key))
            files[key] = dict(name=name, packed=flag, real_size=real, pack_size=packed,
                              offset=offset, archive=str(dat_path))
        if f.tell() != size - 8:
            raise ValueError(f'{dat_path}: unconsumed DAT2 directory bytes')
        end = 0
        for start, finish, key in sorted(intervals):
            if start < end:
                raise ValueError(f'{dat_path}: overlapping payload at {key}')
            end = finish
    return files


def _payload(stream, item):
    size, stored = item['real_size'], item['pack_size']
    label = f"{item['archive']}::{item['name']}"
    if max(size, stored) > 256 * 1024**2:
        raise ValueError(f'{label}: exceeds verification memory limit')
    stream.seek(item['offset'])
    data = stream.read(stored)
    if len(data) != stored:
        raise ValueError(f'{label}: truncated data')
    if item['packed']:
        decoder = zlib.decompressobj()
        try:
            data = decoder.decompress(data, size+1)
        except zlib.error as exc:
            raise ValueError(f'{label}: corrupt zlib data ({exc})') from exc
        if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
            raise ValueError(f'{label}: incomplete or trailing zlib data')
    if len(data) != size:
        raise ValueError(f'{label}: decompressed size {len(data)} != {size}')
    return data


def extract_dat2_file(file_info):
    with open(file_info['archive'], 'rb') as stream:
        return _payload(stream, file_info)


def _values(path):
    """Only non-commented section keys. Duplicate launch directives are ambiguous."""
    sec, values = '', {}
    for line in path.read_bytes().removeprefix(b'\xef\xbb\xbf').decode('cp1251').split('\n'):
        value = line.partition(';')[0].strip()
        if not value or value.startswith('#'):
            continue
        if value.startswith('[') and value.endswith(']'):
            sec = value[1:-1].strip().lower()
        elif '=' in value:
            key, _, arg = value.partition('=')
            name = (sec, key.strip().lower())
            if name in values and name[0] in ('extrapatches','system','main','misc','preferences'):
                raise ValueError(f'{path}: duplicate option {name}')
            values[name] = arg.strip()
    return values


def _ordinary(path):
    if path.is_symlink() or getattr(path, 'is_junction', lambda: False)():
        raise ValueError(f'Cannot verify redirected VFS layer {path}')
    return path


def _child(root, rel):
    # Reject redirected ancestors and private/runtime save trees, even in a custom PatchFile.
    key = _key(rel)
    if 'savegame' in key.split('\\'):
        raise ValueError('VFS layer points into SAVEGAME')
    result = root
    for part in str(rel).replace('\\', '/').split('/'):
        result = _ordinary(result / part)
    return result


def _raise_walk(err):
    raise err


def _loose(directory, verify):
    entries = {}
    for base, subs, names in os.walk(directory, followlinks=False, onerror=_raise_walk):
        subs[:] = [s for s in subs if s.lower() != 'savegame']
        for sub in subs:
            _ordinary(Path(base)/sub)
        for name in sorted(names):
            # Runtime saves, automap and exploration state are not static resources.
            if name.lower().endswith('.sav') or name.lower() in ('automap.db', 'worldmap.dat'):
                continue
            path = _ordinary(Path(base)/name)
            key = _key(path.relative_to(directory))
            if key in entries:
                raise ValueError(f'{directory}: duplicate loose key {key}')
            length = path.stat().st_size
            if verify:
                read_size = 0
                with path.open('rb') as f:
                    for part in iter(lambda: f.read(1024*1024), b''):
                        read_size += len(part)
                if read_size != length:
                    raise ValueError(f'{path}: changed during read')
            entries[key] = dict(name=key, real_size=length, is_disk=True, disk_path=str(path))
    return entries


def build_profile_vfs(profile_dir, *, verify_payloads=False, overlay=None):
    """sFall, low to high. Keep the four-value API and mods-only order for callers.
    The separate CE runner does not use this engine's complete chain.
    """
    root = _ordinary(Path(profile_dir).absolute())
    mods = _child(root, 'mods')
    cfg = _values(_child(root, 'fallout2.cfg'))
    dd = _values(_child(root, 'ddraw.ini'))
    if dd.get(('misc','dataloadorderpatch'), '1') != '1':
        raise ValueError('Unsupported non-sFall load order; cannot certify')
    if dd.get(('misc','patchfile'), 'patch%03d.dat').lower() != 'patch%03d.dat':
        raise ValueError('Custom patchXXX pattern not supported; cannot certify')
    order = []
    order_path = _child(mods, 'mods_order.txt')
    overlay_mods = None
    if overlay is not None:
        overlay_mods = _child(_ordinary(Path(overlay).absolute()),'mods')
        if not overlay_mods.is_dir():
            raise ValueError(f'Projection does not contain mods/: {overlay}')
        override_order = _child(overlay_mods,'mods_order.txt')
        if override_order.exists():
            order_path = override_order
    for line in order_path.read_text('utf-8-sig').split('\n'):
        line = line.partition(';')[0].strip()
        if line:
            order.append(line)
    if not order or len(order) != len({_key(s) for s in order}):
        raise ValueError(f'{order_path}: empty or duplicate order entries')
    vfs, collisions, source_stats = {}, {}, {}

    def add(path, label, merge=None):
        if not path.exists():
            raise FileNotFoundError(f'Missing active VFS layer: {path}')
        if label in source_stats:
            raise ValueError(f'Duplicate VFS layer label: {label}')
        if path.is_dir():
            table = _loose(path, verify_payloads)
            if merge is not None:
                table.update(_loose(merge, verify_payloads))
        elif path.suffix.lower() == '.dat':
            before = path.stat()
            table = read_dat2_directory(path)
            if verify_payloads:
                with path.open('rb') as f:
                    for item in sorted(table.values(), key=lambda i: i['offset']):
                        _payload(f, item)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
                raise ValueError(f'{path}: archive changed during verification')
        else:
            raise ValueError(f'Unsupported VFS layer: {path}')
        source_stats[label] = len(table)
        for key, info in table.items():
            info.setdefault('is_disk', False)
            info['source'] = label
            collisions.setdefault(key, []).append(label)
            vfs[key] = info

    def resource(name):
        return cfg.get(('system', name+'_dat'), name+'.dat')

    master = resource('master')
    add(_child(root, master), master)
    if dd.get(('main','hiresmode'), '0') == '1':
        hi = _values(_child(root, 'f2_res.ini'))
        for key in ('f2_res_dat','f2_res_patches'):
            item = hi.get(('main',key), cfg.get(('system',key), ''))
            if item:
                if key == 'f2_res_patches':
                    item = item.rstrip('/\\')
                    if item.lower() in {cfg.get(('system', k), 'data').lower().rstrip('/\\')
                                        for k in ('master_patches','critter_patches')}:
                        continue
                add(_child(root, item), item)
            elif key == 'f2_res_dat':
                raise ValueError('HiResMode=1 without a resolved f2_res_dat')
    critter = resource('critter')
    add(_child(root, critter), critter)
    if any(root.glob('sfall_??.dat')):
        raise ValueError('Localized sFall resource selection requires explicit review')
    add(_child(root, 'sfall.dat'), 'sfall.dat')
    for path in sorted(root.glob('patch[0-9][0-9][0-9].dat')):
        add(_ordinary(path), path.name)
    for i in range(100):
        entry = dd.get(('extrapatches', 'patchfile'+str(i)))
        if entry:
            add(_child(root, entry), f'PatchFile{i}:{entry}')
    for entry in order:
        source = _child(mods,entry)
        replacement = _child(overlay_mods,entry) if overlay_mods is not None else None
        if replacement is not None and replacement.exists():
            if source.is_dir() and replacement.is_dir():
                add(source,entry,merge=replacement)
            else:
                add(replacement,entry)
        else:
            add(source,entry)
    if overlay_mods is not None:
        active = {_key(s) for s in order}
        unused = [s.name for s in overlay_mods.iterdir()
                  if s.suffix.lower() == '.dat' and _key(s.name) not in active]
        if unused:
            raise ValueError(f'Unselected projection layers: {unused}')
    # master_patches wins over critter_patches; the stock profiles use DATA for both.
    loose = []
    for field in ('master_patches', 'critter_patches'):
        entry = cfg.get(('system',field), 'data').rstrip('/\\')
        if entry and _key(entry) not in {_key(x) for x in loose}:
            loose.append(entry)
    for entry in reversed(loose):
        path = _child(root, entry)
        if not path.is_dir():
            raise ValueError(f'Invalid loose patch root: {path}')
        add(path, 'loose:'+entry)
    return vfs, collisions, order, source_stats

def read_vfs_text(info):
    """Read and decode text from a VFS file entry."""
    if info.get('is_disk'):
        try:
            with open(info['disk_path'], 'rb') as f:
                data = f.read()
        except Exception:
            return None, None
    else:
        data = extract_dat2_file(info)
        if data is None:
            return None, None

    # Try CP1251 first (standard for Fallout 2 Russian), then UTF-8 / latin1
    try:
        text = data.decode('cp1251')
        return text, 'cp1251'
    except UnicodeDecodeError:
        try:
            text = data.decode('utf-8')
            return text, 'utf-8'
        except UnicodeDecodeError:
            return data.decode('latin1', errors='replace'), 'latin1'

# --- Audit Test Modules ---

class EngineAuditor:
    def __init__(self, profile_path, auto_fix=False, *, overlay=None):
        self.overlay = overlay
        self.profile = os.path.abspath(profile_path)
        self.name = os.path.basename(self.profile)
        self.auto_fix = auto_fix
        self.passes = []
        self.warnings = []
        self.failures = []

    def log_pass(self, code, msg):
        self.passes.append((code, msg))

    def log_warn(self, code, msg):
        self.warnings.append((code, msg))

    def log_fail(self, code, msg):
        self.failures.append((code, msg))

    def check_level0_infrastructure(self):
        """Check LAA, ddraw.ini, f2_res.ini configurations."""
        # Check fallout2.exe
        fo2_exe = os.path.join(self.profile, 'fallout2.exe')
        if os.path.isfile(fo2_exe):
            laa = is_laa(fo2_exe)
            if laa:
                self.log_pass('L0_LAA_FO2', f'fallout2.exe has LAA flag (4GB virtual address space enabled).')
            else:
                self.log_fail('L0_LAA_FO2', f'fallout2.exe lacks LAA flag (limited to 2GB)!')

        else:
            self.log_fail('L0_EXE_MISSING', 'fallout2.exe missing')
        if not (Path(self.profile)/'ddraw.dll').is_file():
            self.log_fail('L0_SFALL_MISSING', 'ddraw.dll missing')

        # Check dustlight.exe (Community Edition) if present
        dust_exe = os.path.join(self.profile, 'dustlight.exe')
        if os.path.isfile(dust_exe):
            laa = is_laa(dust_exe)
            if laa:
                self.log_pass('L0_LAA_DUST', f'dustlight.exe (CE) has LAA flag (4GB enabled).')
            else:
                self.log_fail('L0_LAA_DUST', f'dustlight.exe lacks LAA flag!')

        # Check ddraw.ini
        mode_val, locals_dd, proc_idle_val = None, "", None
        ddraw_ini = os.path.join(self.profile, 'ddraw.ini')
        if os.path.isfile(ddraw_ini):
            with open(ddraw_ini, 'r', encoding='utf-8-sig', errors='ignore') as f:
                locals_dd = content = f.read()
            
            # Check Graphics Mode (sFall 5.x DX9 modes: 4=Fullscreen, 5=Windowed, 6=Borderless)
            m_mode = re.search(r'^\s*Mode\s*=\s*(\d+)', content, re.MULTILINE | re.IGNORECASE)
            if m_mode:
                mode_val = int(m_mode.group(1))
                if mode_val in (4, 5, 6):
                    self.log_pass('L0_GFX_MODE', f'ddraw.ini Mode={mode_val} (Direct3D 9 active).')
                else:
                    self.log_warn('L0_GFX_MODE', f'ddraw.ini Mode={mode_val} (recommended: 4 or 6 for DX9).')

            # Check LimitFPS (in sFall 5.1.5.1, LimitFPS>0 forces GetDeviceState Refresh + 8ms post-EndScene skip; must be 0 with NVIDIA DRS/CPU_USAGE_FIX)
            m_lfps = re.search(r'^\s*LimitFPS\s*=\s*(\d+)', content, re.MULTILINE | re.IGNORECASE)
            if m_lfps:
                lfps = int(m_lfps.group(1))
                if lfps == 0:
                    self.log_pass('L0_LIMIT_FPS', 'ddraw.ini LimitFPS=0 (Avoids sFall 5.1.5.1 GetDeviceState busy-render; uses driver FRL/VSync).')
                else:
                    self.log_warn('L0_LIMIT_FPS', f'ddraw.ini LimitFPS={lfps} (sFall 5.1.5.1 renders 2560x1440 before 8ms skip, heating GPU; set 0).')

            # Check [System] ProcessorIdle in sFall 5.1.5.1 (0=smooth camera/city with NVIDIA FRL, >=1=idle sleep)
            proc_idle_val = None
            sys_sec_m = re.search(r'\[System\](.*?)(?:\n\[|\Z)', content, re.DOTALL | re.IGNORECASE)
            if sys_sec_m:
                pm = re.search(r'^\s*ProcessorIdle\s*=\s*(\d+)', sys_sec_m.group(1), re.MULTILINE | re.IGNORECASE)
                if pm:
                    proc_idle_val = int(pm.group(1))
                    self.log_pass('L0_SYS_IDLE', f'ddraw.ini [System] ProcessorIdle={proc_idle_val} present (Smooth scroll / FRL compatible).')
                else:
                    self.log_warn('L0_SYS_IDLE', 'ddraw.ini missing [System] ProcessorIdle (sFall 5.1.5.1 ignores ProcessorIdle in [Misc]).')
            else:
                self.log_warn('L0_SYS_IDLE', 'ddraw.ini missing [System] ProcessorIdle (sFall 5.1.5.1 ignores ProcessorIdle in [Misc]).')

            # Check TimeLimit
            m = re.search(r'^\s*TimeLimit\s*=\s*(-?\d+)', content, re.MULTILINE | re.IGNORECASE)
            if m:
                tl = int(m.group(1))
                if tl == -3:
                    self.log_pass('L0_TIMELIMIT', 'ddraw.ini TimeLimit=-3 (Hard 13-year engine limit disabled).')
                else:
                    self.log_warn('L0_TIMELIMIT', f'ddraw.ini TimeLimit={tl} (recommended: -3 for unlimited sandbox).')

            # Check AllowUnsafeScripting
            m = re.search(r'^\s*AllowUnsafeScripting\s*=\s*(\d+)', content, re.MULTILINE | re.IGNORECASE)
            if m:
                aus = int(m.group(1))
                if aus == 2:
                    self.log_pass('L0_SCRIPT_PERM', 'ddraw.ini AllowUnsafeScripting=2 (Enabled for InventoryFilter).')
                elif aus == 0 and self.name.upper().endswith('_HD'):
                    self.log_pass('L0_SCRIPT_PERM', 'ddraw.ini AllowUnsafeScripting=0 (Canon profile: InventoryFilter not loaded, unsafe calls stay disabled).')
                else:
                    self.log_fail('L0_SCRIPT_PERM', f'ddraw.ini AllowUnsafeScripting={aus} (InventoryFilter will fail without 2)!')

            # Check EnableMusicInDialogue
            m = re.search(r'^\s*EnableMusicInDialogue\s*=\s*(\d+)', content, re.MULTILINE | re.IGNORECASE)
            if m and int(m.group(1)) == 1:
                self.log_pass('L0_DIALOG_MUSIC', 'ddraw.ini EnableMusicInDialogue=1 (Prevents silence during talking heads).')
            else:
                self.log_warn('L0_DIALOG_MUSIC', 'ddraw.ini EnableMusicInDialogue not enabled.')

            # Check ElevatorsFile
            m_elev = re.search(r'^\s*ElevatorsFile\s*=\s*([^\r\n;]+)', content, re.MULTILINE | re.IGNORECASE)
            if m_elev:
                elev_val = m_elev.group(1).strip()
                self.log_pass('L0_ELEVATORS_INI', f'ddraw.ini ElevatorsFile={elev_val} (Custom EPA/Abbey sublevel elevators active).')
            else:
                self.log_fail('L0_ELEVATORS_INI_DISABLED', 'ddraw.ini ElevatorsFile is commented out (EPA elevators 24..28 will fail/crash)!')

        # Check f2_res.ini
        f2_res_ini = os.path.join(self.profile, 'f2_res.ini')
        if os.path.isfile(f2_res_ini):
            with open(f2_res_ini, 'r', encoding='utf-8-sig', errors='ignore') as f:
                res_content = f.read()

            # SCALE_2X
            m = re.search(r'^\s*SCALE_2X\s*=\s*(\d+)', res_content, re.MULTILINE | re.IGNORECASE)
            def dimension(data, key):
                match = re.search(r'^\s*'+key+r'\s*=\s*(\d+)', data, re.I | re.M)
                return int(match[1]) if match else 0
            logical = tuple(dimension(res_content, 'SCR_'+axis) for axis in ('WIDTH','HEIGHT'))
            physical = tuple(dimension(locals_dd, 'Graphics'+axis) for axis in ('Width','Height'))
            hardware = mode_val in (4,5,6) and min(logical)>0 and physical in (logical, tuple(n*2 for n in logical))
            if m and (m[1]=='1' or (m[1]=='0' and hardware)):
                self.log_pass('L0_SCALE_2X', f'SCALE_2X={m[1]} logical={logical} physical={physical}')
            else:
                self.log_warn('L0_SCALE_2X', 'Check SCALE_2X and DX9 dimensions.')

            # Dimensions
            mw = re.search(r'^\s*SCR_WIDTH\s*=\s*(\d+)', res_content, re.MULTILINE | re.IGNORECASE)
            mh = re.search(r'^\s*SCR_HEIGHT\s*=\s*(\d+)', res_content, re.MULTILINE | re.IGNORECASE)
            if mw and mh:
                w, h = int(mw.group(1)), int(mh.group(1))
                if w >= 1280 and h >= 720:
                    self.log_pass('L0_RESOLUTION', f'f2_res.ini Resolution is {w}x{h} (Clean modern aspect ratio).')
                else:
                    self.log_warn('L0_RESOLUTION', f'f2_res.ini Resolution {w}x{h} is below 720p standard.')

            # CPU_USAGE_FIX (must stay 0 when [System] ProcessorIdle=1 is active to avoid double idle slowdowns in run/scroll loops)
            m_cpu = re.search(r'^\s*CPU_USAGE_FIX\s*=\s*(\d+)', res_content, re.MULTILINE | re.IGNORECASE)
            if m_cpu:
                cpu_val = int(m_cpu.group(1))
                if (cpu_val == 0) or (cpu_val == 1 and proc_idle_val == 0):
                    self.log_pass('L0_CPU_IDLE_FIX', f'f2_res.ini CPU_USAGE_FIX={cpu_val} + ProcessorIdle={proc_idle_val} (Valid non-conflicting idle pair).')
                else:
                    self.log_warn('L0_CPU_IDLE_FIX', f'f2_res.ini CPU_USAGE_FIX={cpu_val} alongside ProcessorIdle={proc_idle_val} causes double slowdown.')
            else:
                self.log_warn('L0_CPU_IDLE_FIX', 'f2_res.ini missing CPU_USAGE_FIX.')

    def check_level1_vfs_order(self, vfs, collisions, order):
        """Check VFS loading order rules and banned watchdog scripts."""
        order_lower = [x.lower() for x in order]

        if 'rpu.dat' not in order_lower:
            self.log_fail('L1_RPU_MISSING','Required rpu.dat is absent')
        if self.name.lower().endswith('_gameplay') and 'rpu_y_ecco.dat' not in order_lower:
            self.log_fail('L1_ECCO_MISSING','Gameplay must include EcCo')
        if self.name.lower().endswith('_hd'):
            leaked = [s for s in order_lower if 'ecco' in s or s in ('qa_medicine_nagor_revive.dat','qa_dyn_blk.dat')]
            if leaked or (Path(self.profile)/'ecco_config').exists():
                self.log_fail('L1_HD_LAYERS',f'Unexpected EcCo configs/layers for HD: {leaked}')
        # Rule 0: Verify active mods_order.txt entries exist on disk
        mods_dir = os.path.join(self.profile, 'mods')
        missing_entries = [
            entry for entry in order
            if not os.path.exists(os.path.join(mods_dir, entry)) and not (self.overlay and (Path(self.overlay)/'mods'/entry).exists())
        ]
        if missing_entries:
            self.log_fail('L1_MISSING_MOD_ENTRY', f'Active entries in mods_order.txt not found on disk: {missing_entries}')

        # Rule 1: rpu.dat must be early (base)
        if 'rpu.dat' in order_lower:
            rpu_idx = order_lower.index('rpu.dat')
            if rpu_idx == 0:
                self.log_pass('L1_RPU_BASE', 'rpu.dat is at lowest index (Base foundation layer).')
            else:
                self.log_warn('L1_RPU_BASE', f'rpu.dat index is {rpu_idx} (recommended 0).')

        # Rule 2: talking_heads_that_rpu_map_update_patch.dat must load AFTER rpu_russian.dat
        patch_name = 'talking_heads_that_rpu_map_update_patch.dat'
        ru_name = 'rpu_russian.dat'
        if patch_name in order_lower and ru_name in order_lower:
            p_idx = order_lower.index(patch_name)
            ru_idx = order_lower.index(ru_name)
            if p_idx > ru_idx:
                self.log_pass('L1_LIP_ORDER', f'{patch_name} (#{p_idx}) loads AFTER {ru_name} (#{ru_idx}) -> Preserves lip-sync tags!')
            else:
                self.log_fail('L1_LIP_ORDER', f'{patch_name} (#{p_idx}) loads BEFORE {ru_name} (#{ru_idx}) -> Lip tags will be overwritten!')

        # Rule 3: rpu_russian_uncensored.dat should load after base russian
        uncensored_name = 'rpu_russian_uncensored.dat'
        if uncensored_name in order_lower and ru_name in order_lower:
            u_idx = order_lower.index(uncensored_name)
            ru_idx = order_lower.index(ru_name)
            if u_idx > ru_idx:
                self.log_pass('L1_UNCENSORED_ORDER', f'{uncensored_name} (#{u_idx}) loads with highest priority -> Overrides text cleanly.')
            else:
                self.log_warn('L1_UNCENSORED_ORDER', f'{uncensored_name} (#{u_idx}) loads before base russian.')

        # Rule 4: Check for banned watchdog script gl_iu_warning.int in VFS
        if r'scripts\gl_iu_warning.int' in vfs:
            src = vfs[r'scripts\gl_iu_warning.int']['source']
            self.log_fail('L1_WATCHDOG_SCRIPT', f'Banned watchdog script gl_iu_warning.int found in {src} (Causes CE crashes)!')
        else:
            self.log_pass('L1_NO_WATCHDOG', 'No dangerous watchdog injection scripts (gl_iu_warning) detected.')

    def check_level3_dialogue_and_lipsync(self, vfs):
        """Validate dialog strings, CP1251 encoding, and talking head markers."""
        # Key dialogue files that require lip-sync markers for custom talking heads
        test_heads = [
            (r'text\russian\dialog\dcsmitty.msg', 'SMIT', 'Smitty (Den)'),
            (r'text\russian\dialog\vcdrtroy.msg', 'TROY', 'Dr. Troy (Vault City)'),
            (r'text\russian\dialog\mcmiria.msg', 'MIRIA', 'Miria (Modoc)'),
            (r'text\russian\dialog\acklint.msg', 'KLINT', 'Klint (Arroyo)'),
            (r'text\russian\dialog\gcfestus.msg', 'FEST', 'Festus (Gecko)'),
            (r'text\russian\dialog\vcmclure.msg', 'MCCLR', 'McClure (Vault City)'),
            (r'text\russian\dialog\ccdoctor.msg', 'SCH', 'Dr. Schreber (Navarro)'),
            (r'text\russian\dialog\tribec4.msg', 'SHAM', 'Shaman (Primitive Tribe)'),
            (r'text\russian\dialog\dcmom.msg', 'MOM', 'Mom (Den)'),
            (r'text\russian\dialog\schenry.msg', 'HENRY', 'Dr. Henry (NCR)'),
            (r'text\russian\dialog\mcbaltha.msg', 'BAL', 'Balthas (Modoc)'),
            (r'text\russian\dialog\vcmainwk.msg', 'VCVAL', 'Valerie (Vault City)'),
        ]

        # Scan the effective winners, not samples. A female file is optional in
        # this engine; a supplied file must parse fully. Language-specific lines
        # and fallback-only variants are reported separately from tag corruption.
        from collections import Counter, defaultdict
        families, counts, anomalies = defaultdict(dict), Counter(), []
        import hashlib
        # The four inherited resources below have repeated literal {000} records.
        # Require exact bytes + no scripts.lst binding, direct INT reference, or script winner.
        legacy = {
            '2c19954d9a0f0c2b7505072d3131548779fc8448d19aed84faf44a668e803d5b':'ncheli',
            'e889179a7a3f9790ec4ec04a0aec6ad980556b404595af30eacb49cf98fd1123':'ncheli',
            'e682796762967ed4cdc9f8b697f2f1d2a9d634fd0128b2df2e03b6c86bef9ba1':'ncheli',
            'f1f65153327f532cdbf5528e20aec5e2e27dcb3c89d8527144ebc740f2ab08d9':'ncpitbox',
        }
        references = set()
        for key,info in vfs.items():
            if key == r'scripts\scripts.lst' or key.endswith('.int'):
                payload = (Path(info['disk_path']).read_bytes() if info.get('is_disk')
                           else extract_dat2_file(info)).lower()
                for stem in ('ncheli','ncpitbox'):
                    if stem.encode('ascii') in payload or key.endswith('\\'+stem+'.int'):
                        references.add(stem)
        repeated, zero_placeholders, rows, tags = [], Counter(), 0, 0
        record = re.compile(rb'\{\s*(-?\d+)\s*\}\s*\{([^{}]*)\}\s*\{([^{}]*)\}')
        for path, entry in sorted(vfs.items()):
            match = re.fullmatch(r'text\\(russian|english)\\(dialog(?:_female)?)\\([^\\]+\.msg)',path)
            if not match:
                continue
            lang, sex, name = match.groups()
            flavor = lang[:2] + ('F' if sex.endswith('_female') else 'M')
            counts[flavor] += 1
            raw = (Path(entry['disk_path']).read_bytes() if entry.get('is_disk')
                   else extract_dat2_file(entry))
            if not raw or b'\x00' in raw or raw.startswith((b'\xef\xbb\xbf',b'\xfe\xff',b'\xff\xfe')):
                anomalies.append((path,'empty/NUL/BOM'))
                continue
            try:
                raw.decode('cp1251' if lang == 'russian' else 'latin1')
            except UnicodeDecodeError:
                anomalies.append((path,'invalid single-byte encoding'))
            if not raw.isascii():
                try:
                    raw.decode('utf-8')
                except UnicodeDecodeError:
                    pass
                else:
                    anomalies.append((path,'UTF-8 high bytes; expected CP1251/ANSI'))
            records = record.findall(raw)
            if not records or raw.count(b'{') != len(records)*3 or raw.count(b'}') != len(records)*3:
                anomalies.append((path,'incomplete or nested {ID}{LipTag}{Text}'))
            index = {}
            inherited = None
            if name in ('ncheli.msg','ncpitbox.msg'):
                inherited = legacy.get(hashlib.sha256(raw).hexdigest())
            rows += len(records)
            for num, tag, body in records:
                number = int(num)
                if tag:
                    tags += 1
                    if not re.fullmatch(rb'[A-Za-z0-9_]+',tag):
                        anomalies.append((path,f'invalid LipTag at {number}'))
                if number in index:
                    if (num == b'000' and not tag and inherited and
                            name == inherited+'.msg' and inherited not in references):
                        zero_placeholders[path] += 1
                    elif (tag,body) != index[number]:
                        anomalies.append((path,f'conflicting duplicate {number}'))
                    else:
                        repeated.append((path,number))
                index[number] = (tag,body)
            families[name][flavor] = {i:x[0].upper() for i,x in index.items()}
        required = {'ruM','ruF','enM','enF'}
        if set(counts) != required:
            self.log_fail('L3_VARIANT_MISSING', f'Missing language/sex groups: {required-set(counts)}')
        if anomalies:
            self.log_fail('L3_MSG_STRUCTURE',f'{len(anomalies)} MSG anomalies: {Counter(anomalies).most_common(16)}')
        if repeated or zero_placeholders:
            self.log_warn('L3_REPEAT_IDS',f'Identical duplicates: {repeated[:8]}; legacy ID 000 repeats with no direct script references, dynamic use unproven: {dict(zero_placeholders)}')
        if not anomalies and set(counts) == required:
            self.log_pass('L3_MSG_STRUCTURE',f'Scanned {dict(counts)}, {rows} records, {tags} nonempty tag fields; brace and single-byte checks only.')
        else:
            print(f'    [L3] Scanned {dict(counts)}, {rows} parsed records, {tags} tag fields')
        # The 12 historical RU anchors must exist; a missing file is not a pass.
        for rel_path,prefix,who in test_heads:
            collection = families[rel_path.rsplit("\\",1)[1]].get('ruM',{})
            if not any(t.startswith(prefix.encode()) for t in collection.values()):
                self.log_fail('L3_HEAD_MARKER',f'Missing required marker {prefix} for {who}')
        # Direct regression gates across all four variants. Do not copy EcCo-only
        # dialogue or IDs to HD. Generic family comparisons follow these anchors.
        for name, key, required_tag, minimum in (
                ('vcdrtroy.msg',117,b'TROY1',78), ('scwestin.msg',103,b'WEST1',22),
                ('vcconnar.msg',813,b'',0)):
            variants = families[name]
            for flavor in sorted(required):
                table = variants.get(flavor, {})
                if key == 813 and self.name.lower().endswith('_hd') and flavor.startswith('en'):
                    if not table:
                        self.log_fail('L3_CONNAR', f'{name} missing HD {flavor}')
                    continue
                if table.get(key) != required_tag or sum(map(bool, table.values())) < minimum:
                    self.log_fail('L3_TARGET_TAG',f'{name}:{flavor}:{key}, wanted {required_tag!r}, >= {minimum} tags; got {table.get(key)!r}, {sum(map(bool,table.values()))}')
            for a,b in [('enM','enF'),('ruM','ruF')]:
                if variants.get(a,{}) != variants.get(b,{}):
                    self.log_fail('L3_TARGET_PAIR',f'{name} {a}/{b}: unequal IDs or tag table')
        for a,b in [('enM','enF'),('ruM','ruF'),('ruM','enM'),('ruF','enF')]:
            pairs, left_only, right_only, id_delta, tag_delta = 0,0,0,[],[]
            for name, flavors in sorted(families.items()):
                if a not in flavors or b not in flavors:
                    left_only += int(a in flavors)
                    right_only += int(b in flavors)
                    continue
                pairs += 1
                x,y = flavors[a], flavors[b]
                if x.keys() != y.keys():
                    id_delta.append((name,len(x.keys() ^ y.keys())))
                diff = [i for i in x.keys() & y.keys() if x[i] != y[i]]
                if diff:
                    tag_delta.append((name,len(diff),min(diff)))
            note = (f'{a}/{b}: {pairs} paired files, only left/right={left_only}/{right_only}; '
                    f'ID-set deltas: {len(id_delta)} files; differing common tag fields: '
                    f'{sum(n for _,n,_ in tag_delta)} across {len(tag_delta)} files {tag_delta[:5]}')
            if id_delta or tag_delta or right_only or (a[:2] != b[:2] and left_only):
                self.log_warn('L3_VARIANT_DELTA',note)
            else:
                self.log_pass('L3_VARIANT_TABLES',note)

    def check_level4_heads_lst_and_art(self, vfs):
        """Validate heads.lst canon indices 0-14 and verify art assets."""
        heads_lst_path = r'art\heads\heads.lst'
        if heads_lst_path not in vfs:
            self.log_fail('L4_HEADS_LST', 'art/heads/heads.lst missing from VFS!')
            return

        text, enc = read_vfs_text(vfs[heads_lst_path])
        if not text:
            self.log_fail('L4_HEADS_LST', 'Cannot read heads.lst from VFS!')
            return

        lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith(';')]
        
        # Canon Fallout 2 base heads
        canon_heads = ['reser', 'mrcus', 'myron', 'elder', 'lynet', 'hrld2', 'tndi2', 'power', 'sulik', 'presi', 'hakun', 'bosss', 'haku2', 'casdy', 'haku3']
        canon_match = True
        for i, expected in enumerate(canon_heads):
            if i >= len(lines):
                canon_match = False
                break
            entry_name = lines[i].split(',')[0].strip().lower()
            if entry_name != expected:
                canon_match = False
                self.log_fail('L4_HEADS_INDEX', f'heads.lst index {i}: expected "{expected}", found "{entry_name}"!')
                break

        if canon_match:
            self.log_pass('L4_HEADS_CANON', f'heads.lst indices 0-14 strictly match vanilla Fallout 2 / RPU canon.')

        if len(lines) != 248:
            self.log_fail('L4_HEADS_COUNT',f'Expected 248 indexed rows including reserved slots, got {len(lines)}')
        if len(lines) < len(canon_heads):
            self.log_fail('L4_HEADS_CANON', 'Truncated canonical index table')
        art = {k.rsplit('\\',1)[1][:-4] for k in vfs if k.startswith('art\\heads\\') and k.endswith('.frm')}
        missing, reserved, unresolved, phonemes = [], [], [], []
        checked = 0
        # Legacy names with no matching art in these source packs. Keep visible;
        # absence of a named set is NOT evidence the character is unused.
        no_set = {149,195,196,198,*range(209,218)}
        for index,line in enumerate(lines):
            if index == 0:
                continue
            parts = [s.lower().strip() for s in line.partition(';')[0].split(',')]
            if len(parts) != 4 or any(not v.isdigit() or int(v)>9 for v in parts[1:]):
                self.log_fail('L4_BAD_HEAD',f'Bad row #{index}: {line!r}')
                continue
            prefix = parts[0]
            if 218 <= index <= 244 and re.fullmatch(r'(?:head|face|objh)[1-9]',prefix):
                reserved.append(index)
                continue
            if not any(prefix+x in art for x in ('gf1','nf1','bf1','gp','bp','np')):
                if index in no_set:
                    unresolved.append((index,prefix))
                    continue
                self.log_fail('L4_NO_ART',f'No matching head files #{index}:{prefix}')
                continue
            for mood,quantity in zip('gnb',parts[1:]):
                if int(quantity) and prefix+mood+'p' not in art:
                    phonemes.append((index,prefix,mood+'p'))
                for n in range(1,int(quantity)+1):
                    key = f'{prefix}{mood}f{n}'
                    checked += 1
                    if key not in art:
                        missing.append((index,key))
        if unresolved:
            self.log_warn('L4_UNRESOLVED_HEADS',f'No matching art, use unresolved: {unresolved}')
        if phonemes:
            self.log_warn('L4_PHONEMES',f'No corresponding phoneme frames for: {phonemes}')
        if missing:
            self.log_fail('L4_FIDGET',f'{len(missing)}/{checked} declared fidgets unavailable: {missing[:40]}')
        else:
            self.log_pass('L4_FIDGET',f'{checked} declared FRM names present for resolved sets in {len(lines)} slots; reserved {len(reserved)}, unresolved {len(unresolved)}. No animation playback tested.')

    def check_level5_hotkeys_matrix(self):
        """Check scancode matrix and ensure no conflicting key bindings."""
        fo2tweaks_ini = os.path.join(self.profile, 'mods', 'fo2tweaks.ini')
        if os.path.isfile(fo2tweaks_ini):
            with open(fo2tweaks_ini, 'r', encoding='utf-8-sig', errors='ignore') as f:
                c = f.read()
            m_wm = re.search(r'^\s*worldmap_key\s*=\s*(\w+)', c, re.MULTILINE | re.IGNORECASE)
            m_tm = re.search(r'^\s*townmap_key\s*=\s*(\w+)', c, re.MULTILINE | re.IGNORECASE)

            # Check W conflict
            if m_wm and m_wm.group(1) == '0' and m_tm and m_tm.group(1) == '0':
                self.log_pass('L5_KEY_W_SAFE', 'fo2tweaks.ini worldmap_key=0 and townmap_key=0 (No collision with InventoryFilter "W").')
            else:
                wm_val = m_wm.group(1) if m_wm else 'None'
                self.log_fail('L5_KEY_W_COLLISION', f'fo2tweaks.ini worldmap_key={wm_val} conflicts with InventoryFilter scancode 17 (W)!')

    def check_level6_deep_linter(self, vfs):
        """Level 6: Deep Armor Bounds, Loose Script Hygiene, Heap Limits & Craft Integrity."""

        # 1. Check critters.lst length vs npcarmor.ini FIDs
        critters_rel = r'art\critters\critters.lst'
        if critters_rel in vfs:
            text, enc = read_vfs_text(vfs[critters_rel])
            critter_lines = [l.strip() for l in text.splitlines() if l.strip()]
            
            # Check npcarmor.ini
            npcarmor_path = os.path.join(self.profile, 'mods', 'npcarmor.ini')
            if os.path.isfile(npcarmor_path):
                import configparser
                cfg = configparser.ConfigParser()
                cfg.read(npcarmor_path)
                bounds_errors = []
                for sec in cfg.sections():
                    if sec == 'ArmorTypes': continue
                    for k, v in cfg.items(sec):
                        if k in ['pid', 'weaponanims']: continue
                        try:
                            fid = int(v)
                            idx = fid - 16777216
                            if idx < 0 or idx >= len(critter_lines):
                                bounds_errors.append((sec, k, fid, idx))
                        except ValueError:
                            bounds_errors.append((sec,k,v,'invalid FID'))
                if bounds_errors:
                    self.log_fail('L6_ARMOR_BOUNDS_OVERFLOW', f'{len(bounds_errors)} FIDs exceed critters.lst ({len(critter_lines)} lines): {bounds_errors[:3]}')
                else:
                    self.log_pass('L6_ARMOR_BOUNDS_OK', f'All companion armor FIDs safely bound within {len(critter_lines)}-line critters.lst.')
            else:
                self.log_warn('L6_NPCARMOR_ABSENT', 'mods/npcarmor.ini not found.')
        else:
            self.log_fail('L6_CRITTERS_LST_ABSENT', 'art/critters/critters.lst not found in VFS.')

        loose = [k for k,e in vfs.items() if e['source'].startswith('loose:') and k.startswith(('scripts\\','text\\'))]
        if loose:
            self.log_fail('L6_LOOSE_OVERRIDES',f'Loose script/text files were found: {loose[:8]}')
        else:
            self.log_pass('L6_LOOSE_CLEAN','No loose files under active patch scripts/ or text/.')

        # 3. Check Heap Safety (f2_res.ini NumPathNodes)
        f2_res_path = os.path.join(self.profile, 'f2_res.ini')
        if os.path.isfile(f2_res_path):
            with open(f2_res_path, 'r', encoding='utf-8-sig', errors='ignore') as f:
                c = f.read()
            m_nodes = re.search(r'^\s*NumPathNodes\s*=\s*(\d+)', c, re.MULTILINE | re.IGNORECASE)
            if m_nodes:
                val = int(m_nodes.group(1))
                if val <= 4:
                    self.log_pass('L6_HEAP_SAFETY', f'f2_res.ini NumPathNodes={val} <= 4 (Combat heap exhaustion protected).')
                else:
                    self.log_fail('L6_HEAP_OVERFLOW_RISK', f'f2_res.ini NumPathNodes={val} > 4 (Exceeds safe 8000 nodes limit)!')
            else:
                self.log_pass('L6_HEAP_SAFETY', 'f2_res.ini NumPathNodes not explicitly set (defaults to safe 1).')
        else:
            self.log_pass('L6_HEAP_SAFETY', 'f2_res.ini not present in profile (CE engine).')

        # 4. Check Craft Integrity (if pbs_craft.ini present)
        craft_rel = r'config\pbs_craft.ini'
        if craft_rel in vfs:
            import configparser
            text, enc = read_vfs_text(vfs[craft_rel])
            cfg = configparser.ConfigParser(interpolation=None,inline_comment_prefixes=(';',))
            cfg.read_string(text)
            existing_pids = set()
            table, _ = read_vfs_text(vfs[r'proto\items\items.lst'])
            for pid,row in enumerate(table.split('\n'),1):
                filename = row.partition(';')[0].strip().lower()
                item = vfs.get('proto\\items\\'+filename)
                if item:
                    proto = (Path(item['disk_path']).read_bytes() if item.get('is_disk')
                             else extract_dat2_file(item))
                    if len(proto)>=4 and int.from_bytes(proto[:4],'big') == pid:
                        existing_pids.add(pid)
            craft_errors,outputs = [],0
            for sec in cfg.sections():
                if sec.lower() == 'main':
                    continue
                output = cfg.get(sec,'output',fallback='')
                match = re.fullmatch(r'(\d+)(?::([1-9]\d*))?',output)
                if not match or int(match[1]) not in existing_pids:
                    craft_errors.append((sec,output))
                else:
                    outputs += 1
            if craft_errors or outputs == 0:
                self.log_fail('L6_CRAFT_PID_MISSING',f'{outputs} checked, invalid/absent outputs: {craft_errors[:4]}')
            else:
                self.log_pass('L6_CRAFT_INTEGRITY',f'{outputs} EcCo recipe output PIDs match items.lst and effective PRO headers.')
        elif self.name.lower().endswith('_gameplay'):
            self.log_fail('L6_CRAFT_MISSING','No EcCo craft configuration found')

    def check_level2_scripts_registry(self, vfs):
        """Verify scripts.lst presence and registered scripts."""
        scripts_lst = r'scripts\scripts.lst'
        if scripts_lst in vfs:
            text, enc = read_vfs_text(vfs[scripts_lst])
            if text:
                lines = [l.strip() for l in text.splitlines() if l.strip() and not l.strip().startswith(';')]
                self.log_pass('L2_SCRIPTS_LST', f'scripts.lst parsed successfully: {len(lines)} scripts registered.')
            else:
                self.log_fail('L2_SCRIPTS_LST', 'scripts.lst is empty or unreadable.')
        else:
            self.log_fail('L2_SCRIPTS_LST', 'Effective scripts.lst missing, including base DAT.')

    def check_level7_linguistic_and_mechanics(self, vfs, has_ecco=True):
        """Verify zero English leaks in Russian 7700+ dialogue lines and EcCo mechanics dialogue integrity."""
        ru_dialogs = [k for k in vfs if k.startswith(('text\\russian\\dialog\\','text\\russian\\dialog_female\\')) and k.endswith('.msg')]
        leaks = []
        for k in ru_dialogs:
            txt, enc = read_vfs_text(vfs[k])
            if not txt: continue
            for m in re.finditer(r'\{(\d+)\}\{([^}]*)\}\{(.*)\}', txt):
                num = int(m.group(1))
                body = m.group(3)
                if num >= 7700:
                    ascii_words = re.findall(r'\b[A-Za-z]{4,}\b', body)
                    cyr_words = re.findall(r'\b[а-яА-ЯёЁ]{4,}\b', body)
                    if len(ascii_words) > 2 and len(cyr_words) == 0:
                        leaks.append((k, num, body[:40]))
        if leaks:
            self.log_fail('L7_ENGLISH_LEAK', f'{len(leaks)} English text leaks found in 7700+ Russian lines: {leaks[:3]}')
        else:
            self.log_pass('L7_NO_ENGLISH_LEAKS', f'Surveyed all {len(ru_dialogs)} Russian dialogue files: no 3+ English-only words detected at IDs >=7700.')

        # Verify EcCo gameplay dialogue lines
        ecco_checks = [
            (r'text\russian\dialog\gcskeetr.msg', 1001, 'Skeeter ammo crafting'),
            (r'text\russian\dialog\dcvic.msg', 5100, 'Vic repair crafting'),
            (r'text\russian\dialog\dcmom.msg', 2001, 'Mom cooking training'),
            (r'text\russian\dialog\schenry.msg', 400, 'Dr. Henry mutant tentacle research'),
            (r'text\russian\dialog\mcbaltha.msg', 1001, 'Balthas leather tanning'),
            (r'text\russian\dialog\vcmainwk.msg', 501, 'Valerie tool crafting'),
            (r'text\russian\dialog\kctrapr.msg', 500, 'Klamath trapper gecko leather crafting'),
            (r'text\russian\dialog\rcascort.msg', 401, 'Ascorti Wanamingo mine leasing'),
            (r'text\russian\dialog\sckarl.msg', 200, 'Karl deputy security quests'),
            (r'text\russian\dialog\slvcc1.msg', 1001, 'Slaver camp Ranger infiltration'),
            (r'text\russian\dialog\vcconnar.msg', 800, 'Connar gun delivery negotiation'),
            (r'text\russian\dialog\fccrocke.msg', 129, 'Crockett dynamic price hardening ($%d)'),
        ]
        missing_ecco = []
        for rel_k, line_num, desc in ecco_checks:
            info = vfs.get(rel_k)
            txt, enc = read_vfs_text(info) if info else (None, None)
            if not txt or not re.search(rf'\{{{line_num}\}}', txt):
                missing_ecco.append((desc, line_num))

        if not missing_ecco:
            self.log_pass('L7_ECCO_INTEGRITY', f'All {len(ecco_checks)} EcCo gameplay dialogue mechanics lines verified present in VFS.')
        elif has_ecco:
            self.log_fail('L7_ECCO_LINES_MISSING', f'EcCo dialogue lines missing in VFS: {missing_ecco}')
        else:
            self.log_pass('L7_CANON_NO_ECCO', 'Canon/Clean profile without rpu_y_ecco.dat (EcCo dialogue check skipped).')

        # Verify Scenery descriptions translation (pro_scen.msg)
        scen_info = vfs.get(r'text\russian\game\pro_scen.msg')
        if scen_info:
            txt, enc = read_vfs_text(scen_info)
            scen_eng = []
            surveyed = 0
            for num in [230300, 230301, 230400, 230401, 230700, 230701, 230800, 230801, 231900, 232000, 232100, 232501, 232900]:
                m = re.search(rf'\{{{num}\}}\{{[^}}]*\}}\{{([^}}]*)\}}', txt)
                surveyed += int(m is not None)
                if m and re.search(r'[A-Za-z]{4,}', m.group(1)) and not re.search(r'[А-Яа-яЁё]', m.group(1)):
                    scen_eng.append((num, m.group(1)))
            if scen_eng:
                self.log_fail('L7_SCENERY_LEAK', f'{len(scen_eng)} scenery objects in pro_scen.msg have English descriptions: {scen_eng[:3]}')
            else:
                self.log_pass('L7_SCENERY_CLEAN', f'No English-only strings in {surveyed}/13 located scenery sample IDs.')
                if surveyed != 13:
                    self.log_warn('L7_SCENERY_COVERAGE',f'Only {surveyed}/13 sampled scenery IDs present')
        else:
            self.log_warn('L7_SCENERY_ABSENT', 'pro_scen.msg not found in VFS.')

        # Verify Party Orders hotkey deconfliction
        po_ini = os.path.join(self.profile, 'mods', 'party_orders.ini')
        if os.path.isfile(po_ini):
            with open(po_ini, 'r', encoding='cp1251', errors='ignore') as f:
                po_txt = f.read()
            if re.search(r'(?i)PickUpKey\s*=\s*20\b', po_txt) and not re.search(r'(?i)PickUpKey\s*=\s*20\s*\+', po_txt):
                self.log_fail('L7_HOTKEY_COLLISION', 'party_orders.ini uses bare PickUpKey=20 colliding with Town Map (T)!')
            else:
                self.log_pass('L7_HOTKEY_DECONFLICTED', 'No bare PickUpKey=20 conflict detected.')

        # Verify fo2tweaks ammo and grenade synergy
        fo2_ini = os.path.join(self.profile, 'mods', 'fo2tweaks.ini')
        if os.path.isfile(fo2_ini):
            with open(fo2_ini, 'r', encoding='utf-8-sig', errors='ignore') as f:
                fo2_txt = f.read()
            # 1. Ammo PIDs (EcCo 7.62mm AP - 642)
            if re.search(r'ammo_pids\s*=.*?\b642\b', fo2_txt):
                self.log_pass('L7_AMMO_SYNC', 'fo2tweaks.ini ammo_pids includes EcCo 7.62mm AP (PID 642).')
            else:
                self.log_fail('L7_AMMO_MISSING', 'fo2tweaks.ini ammo_pids is missing EcCo 7.62mm AP (PID 642)!')

            # 2. Improved grenades Crowbar isolation
            m_g = re.search(r'\[improved_grenades\].*?weapons\s*=\s*([^\r\n]+)', fo2_txt, re.DOTALL)
            if m_g and re.search(r'\b20\b', m_g.group(1)):
                self.log_fail('L7_CROWBAR_EXPLOSIVE', 'fo2tweaks.ini treats Crowbar (PID 20) as explosive grenade!')
            else:
                self.log_pass('L7_GRENADE_CROWBAR_SAFE', 'fo2tweaks.ini weapons isolates Crowbar (PID 20) from grenade mechanics.')

        # Verify InvenFilter tool group cleanup
        inv_ini = os.path.join(self.profile, 'mods', 'InventoryFilter.dat', 'InvenFilter.ini')
        if os.path.isfile(inv_ini):
            with open(inv_ini, 'r', encoding='cp1251', errors='ignore') as f:
                inv_txt = f.read()
            m_tools = re.search(r'ToolGroupPids\s*=\s*([^\r\n]+)', inv_txt)
            tool_pids = [p.strip() for p in m_tools.group(1).split(',')] if m_tools else []
            if any(bad in tool_pids for bad in ['393', '647', '556', '247']):
                self.log_fail('L7_INVEN_FILTER_DIRTY', f'InvenFilter.ini contains non-tool weapons or drugs: {m_tools.group(1)}')
            else:
                self.log_pass('L7_INVEN_FILTER_CLEAN', 'InvenFilter.ini ToolGroupPids verified clean of weapons and drugs.')

        # Verify NPC Armor Fire Gecko Armor mapping
        npc_ini = os.path.join(self.profile, 'mods', 'npcarmor.ini')
        if os.path.isfile(npc_ini):
            with open(npc_ini, 'r', encoding='utf-8', errors='ignore') as f:
                npc_txt = f.read()
            m_leather = re.search(r'\[ArmorTypes\].*?Leather\s*=\s*([^\r\n]+)', npc_txt, re.DOTALL)
            if m_leather and '652' in m_leather.group(1):
                self.log_pass('L7_NPC_ARMOR_GECKO', 'npcarmor.ini maps Fire Gecko Armor (PID 652) to Leather appearance.')
            else:
                self.log_fail('L7_NPC_ARMOR_GECKO_MISSING', 'npcarmor.ini does not recognize Fire Gecko Armor (PID 652)!')

        # Verify combatai.msg Miria combat floats
        cai_info = vfs.get(r'text\russian\game\combatai.msg')
        if cai_info:
            cai_txt, _ = read_vfs_text(cai_info)
            ids = {int(n) for n in re.findall(r'\{(\d+)\}\{',cai_txt or '') if 42800<=int(n)<=42973}
            if len(ids) == 139 and {42800,42920} <= ids:
                self.log_pass('L7_COMBATAI_MIRIA', 'combatai.msg includes all 139 Miria combat dialogue floats (42800..42973).')
            else:
                self.log_fail('L7_COMBATAI_MIRIA_MISSING', 'combatai.msg is missing Miria combat dialogue floats (42800..42973)!')
        else:
            self.log_fail('L7_COMBATAI_ABSENT', 'combatai.msg not found in VFS!')

        # Verify pro_crit.msg companion level progression
        crit_info = vfs.get(r'text\russian\game\pro_crit.msg')
        if crit_info:
            crit_txt, _ = read_vfs_text(crit_info)
            if crit_txt and all('{'+str(n)+'}' in crit_txt for n in (55000,55100,55200,55300)):
                self.log_pass('L7_PRO_CRIT_MIRIA', 'pro_crit.msg includes all Miria progression levels (PIDs 550..553).')
            else:
                self.log_fail('L7_PRO_CRIT_MIRIA_MISSING', 'pro_crit.msg is missing Miria progression levels (55000..55300)!')
        else:
            self.log_fail('L7_PRO_CRIT_ABSENT', 'pro_crit.msg not found in VFS!')

        # Verify scrnset.msg clean from Nevada artifacts
        scrn_info = vfs.get(r'text\russian\game\scrnset.msg')
        if scrn_info:
            scrn_txt, _ = read_vfs_text(scrn_info)
            if scrn_txt and 'Fallout: Nevada' in scrn_txt:
                self.log_fail('L7_SCRNSET_NEVADA', 'scrnset.msg contains leftover Fallout: Nevada text on line 57!')
            else:
                self.log_pass('L7_SCRNSET_CLEAN', 'scrnset.msg screen settings dialogue verified clean of external mod relics.')
        else:
            self.log_fail('L7_SCRNSET_ABSENT', 'scrnset.msg not found in VFS!')

        # Verify fo2tweaks.ini Miria level matching & max stages
        f2t_path = os.path.join(self.profile, 'mods', 'fo2tweaks.ini')
        if os.path.isfile(f2t_path):
            with open(f2t_path, 'r', encoding='utf-8', errors='ignore') as f:
                f2t_txt = f.read()
            if '16777380=4' in f2t_txt and '16777380=8,4' in f2t_txt:
                self.log_pass('L7_FO2TWEAKS_MIRIA_STAGES', 'fo2tweaks.ini correctly configured with Enhanced Miria 4 progression stages (16777380=4).')
            else:
                self.log_fail('L7_FO2TWEAKS_MIRIA_MISSING', 'fo2tweaks.ini lacks Enhanced Miria level matching configuration!')


    def _check_preferences(self, cfg_path):
        cfg = _values(Path(cfg_path))
        lang = cfg.get(('system','language'),'').lower()
        accelerated = cfg.get(('preferences','player_speedup'))
        raw = cfg.get(('system','cycle_speed_factor'),'')
        # CE stores this as int (settings.h, settings.cc). It controls the
        # palette period, not CPU/FPS. The launcher writes the literal 1.55.
        # Bound the slowest 200 ms period to the signed millisecond interval.
        if (lang not in ('english','russian') or accelerated not in ('0','1')
                or not re.fullmatch(r'\d+(?:\.\d+)?',raw)
                or not (1 <= float(raw) <= 2147483647//200)):
            self.log_fail('L8_CFG_SPEED_LANG',f'Invalid language/player_speedup/cycle_speed_factor: {lang}/{accelerated}/{raw}')
        elif accelerated != '1' or float(raw) != 1.55:
            context = ('CE integer serialization is compatible' if self.name.lower().endswith('_hd')
                       and float(raw)==1 else 'non-default preference')
            self.log_warn('L8_CFG_PREFERENCES',f'Player speedup={accelerated}, palette factor={raw}, language={lang}; {context}, launcher defaults are 1/1.55.')
        else:
            self.log_pass('L8_CFG_SPEED_LANG', f'Launcher preference defaults and language={lang} present.')

    def check_level8_regression_lock(self, vfs):
        """Level 8: Regression Lock for all approved fixes (FIX-68..FIX-75)."""
        # 1. Zero null bytes and valid sections in INI/CFG files
        ini_checks = [
            ('ddraw.ini', 20000, [b'[Main]', b'[Graphics]', b'[Misc]', b'[Debugging]']),
            ('f2_res.ini', 5000, [b'[MAIN]', b'[INPUT]', b'[MAPS]']),
            ('fallout2.cfg', 400, [b'[system]', b'[preferences]']),
            (os.path.join('mods', 'fo2tweaks.ini'), 4000, [b'[main]']),
        ]
        corrupt = []
        for rel, min_sz, secs in ini_checks:
            p = os.path.join(self.profile, rel)
            if not os.path.isfile(p):
                corrupt.append(f'{rel}:missing')
                continue
            raw = open(p, 'rb').read()
            if b'\x00' in raw or len(raw) < min_sz or any(s not in raw for s in secs):
                corrupt.append(f'{rel}:corrupt')
        if corrupt:
            self.log_fail('L8_INI_INTEGRITY', f'Corrupted or truncated config files: {corrupt}')
        else:
            self.log_pass('L8_INI_INTEGRITY', 'All INI/CFG files intact with zero null bytes and valid sections.')

        # 2. ddraw.ini critical invariants (ExtraCRC, WorldMapSlots=21, BackgroundMouse=1, InstantWeaponEquip=0, Foxx skill cursors 478..484)
        dd_path = os.path.join(self.profile, 'ddraw.ini')
        if os.path.isfile(dd_path):
            dd_txt = open(dd_path, encoding='cp1251', errors='ignore').read()
            if ('0xffd65e6d' in dd_txt
                    and re.search(r'^\s*WorldMapSlots\s*=\s*21\b', dd_txt, re.M)
                    and re.search(r'^\s*BackgroundMouse\s*=\s*1\b', dd_txt, re.M)
                    and re.search(r'^\s*InstantWeaponEquip\s*=\s*0\b', dd_txt, re.M)
                    and re.search(r'^\s*Lockpick\s*=\s*478\b', dd_txt, re.M)
                    and re.search(r'^\s*Repair\s*=\s*484\b', dd_txt, re.M)):
                self.log_pass('L8_DDRAW_LOCKS', 'ddraw.ini locks verified (ExtraCRC, WorldMapSlots=21, BackgroundMouse=1, InstantWeaponEquip=0, SkillCursors=478..484).')
            else:
                self.log_fail('L8_DDRAW_LOCKS', 'ddraw.ini missing ExtraCRC, WorldMapSlots=21, BackgroundMouse=1, InstantWeaponEquip=0, or SkillCursors=478..484.')
        else:
            self.log_fail('L8_DDRAW_LOCKS', 'ddraw.ini missing from profile!')

        # 3. fallout2.cfg language=russian, player_speedup=1, cycle_speed_factor=1.55, music paths
        cfg_path = os.path.join(self.profile, 'fallout2.cfg')
        if os.path.isfile(cfg_path):
            cfg_txt = open(cfg_path, encoding='cp1251', errors='ignore').read()
            self._check_preferences(cfg_path)

            music_dir = os.path.join(self.profile, 'data', 'sound', 'music')
            has_acm = os.path.isdir(music_dir) and any(fn.lower().endswith('.acm') for fn in os.listdir(music_dir))
            has_mus_cfg = (
                re.search(r'^\s*music\s*=\s*1\b', cfg_txt, re.M)
                and re.search(r'^\s*music_path1\s*=\s*data\\sound\\music\\', cfg_txt, re.M | re.I)
            )
            has_dd_mus = bool(os.path.isfile(dd_path) and re.search(r'^\s*OverrideMusicDir\s*=\s*2\b', open(dd_path, encoding='cp1251', errors='ignore').read(), re.M))
            if has_acm and has_mus_cfg and has_dd_mus:
                self.log_pass('L8_MUSIC_CONFIG', 'Music paths and sFall OverrideMusicDir=2 verified (data\\sound\\music\\ active).')
            else:
                self.log_fail('L8_MUSIC_CONFIG', f'Music playback config broken (has_acm={has_acm}, cfg_music_path={bool(has_mus_cfg)}, OverrideMusicDir=2:{has_dd_mus})!')
        else:
            self.log_fail('L8_CFG_SPEED_LANG', 'fallout2.cfg missing from profile!')

        # 4. Skill cursors in art/intrface/intrface.lst (485+ lines, CURScrak..CURSrepr)
        ilst_key = r'art\intrface\intrface.lst'
        if ilst_key in vfs:
            ilst_txt, _ = read_vfs_text(vfs[ilst_key])
            if 'curscrak.frm' in ilst_txt.lower() and 'cursrepr.frm' in ilst_txt.lower():
                self.log_pass('L8_SKILL_CURSORS', 'art/intrface/intrface.lst contains Foxx skilldex cursors (CURScrak..CURSrepr).')
            else:
                self.log_fail('L8_SKILL_CURSORS', 'art/intrface/intrface.lst missing Foxx skilldex cursors!')
        else:
            self.log_fail('L8_SKILL_CURSORS', 'art/intrface/intrface.lst missing from VFS!')

        # 5. gl_highlighting.int INI path check
        hl_key = r'scripts\gl_highlighting.int'
        if hl_key in vfs:
            hl_txt, _ = read_vfs_text(vfs[hl_key])
            if 'mods\\gl_highlighting.ini' in hl_txt:
                self.log_pass('L8_HIGHLIGHT_INI_PATH', 'gl_highlighting.int contains valid mods\\gl_highlighting.ini path.')
            else:
                self.log_fail('L8_HIGHLIGHT_INI_PATH', 'gl_highlighting.int has broken INI path!')

        # 6. No loose .msg shadowing in data/text/
        dt_dir = os.path.join(self.profile, 'data', 'text')
        loose_msgs = []
        if os.path.isdir(dt_dir):
            for dp, _, fns in os.walk(dt_dir):
                for fn in fns:
                    if fn.lower().endswith('.msg'):
                        loose_msgs.append(fn)
        if loose_msgs:
            self.log_fail('L8_NO_LOOSE_MSG', f'Found {len(loose_msgs)} loose .msg files in data/text/ shadowing DATs: {loose_msgs[:4]}')
        else:
            self.log_pass('L8_NO_LOOSE_MSG', 'Zero loose .msg files in data/text/ (no VFS shadowing).')

        # 7. Balance & Profile Isolation Lock (EcCo sfall INIs vs Canon clean VFS)
        is_ecco_profile = any(os.path.isfile(os.path.join(self.profile, 'mods', 'rpu_y_ecco.dat')) and
                              r'scripts\gl_pbs_damage_mod.int' in vfs for _ in [0])
        if os.path.isfile(dd_path):
            dd_txt2 = open(dd_path, encoding='cp1251', errors='ignore').read()
            ecco_keys = ('DerivedStats', 'SkillsFile', 'PerksFile', 'BooksFile', 'DrugsFile')
            active_ecco_keys = [k for k in ecco_keys if re.search(rf'^\s*{k}\s*=', dd_txt2, re.M | re.I)]
            if is_ecco_profile and not self.name.lower().endswith('_hd'):
                if len(active_ecco_keys) == len(ecco_keys):
                    self.log_pass('L8_ECCO_SFALL_INIS', 'ddraw.ini activates all 5 EcCo sfall INIs (Stats/Skills/Perks/Books/Drugs).')
                else:
                    self.log_fail('L8_ECCO_SFALL_INIS', f'EcCo profile missing active sfall INIs in ddraw.ini: {sorted(set(ecco_keys) - set(active_ecco_keys))}')
            else:
                leaked = [k for k in vfs if k.startswith('scripts\\gl_pbs_') or k == 'scripts\\gl_expforkill_mod.int']
                if leaked or active_ecco_keys:
                    self.log_fail('L8_CANON_ISOLATION', f'Canon profile leaked EcCo scripts ({leaked[:3]}) or sfall INIs ({active_ecco_keys})!')
                else:
                    self.log_pass('L8_CANON_ISOLATION', 'Canon profile cleanly isolated (0 EcCo scripts, 0 EcCo sfall INIs).')

    def run_all(self):
        """Execute full test suite."""
        print(f"\n{'='*75}")
        print(f" AUDITING PROFILE: {self.name}")
        print(f" Path: {self.profile}")
        print(f"{'='*75}")

        if not os.path.isdir(self.profile):
            self.log_fail('DIR_NOT_FOUND', f'Profile directory does not exist: {self.profile}')
            print(f'[FAIL] Missing profile: {self.profile}')
            return False

        # Build VFS
        print(f"[*] Parsing VFS layers and priority order from mods/mods_order.txt...")
        if self.overlay:
            print(f'    [PROJECTED] mods/ archives, directory overlays and order: {self.overlay}; other physical files remain original.')
        vfs, collisions, order, source_stats = build_profile_vfs(self.profile,verify_payloads=True,overlay=self.overlay)
        has_ecco = any(entry.lower() == 'rpu_y_ecco.dat' for entry in order)
        mode_label = "Ultimate / Expanded (EcCo)" if has_ecco else "Canon / Clean (RPU without EcCo)"
        print(f"    - Mode: {mode_label}")
        print(f"    - Validated {sum(source_stats.values())} VFS records / {len(vfs)} winners / {len(source_stats)} sources ({len(order)} ordered mods).")
        print('    - Scope: sFall incl. base, loose assets and all archive payloads. SAVEGAME, *.sav, automap.db, worldmap.dat excluded.')
        print('    - No live testing of CE/Dustlight, speech audio, scripted paths, game or saves.')
        if (Path(self.profile)/'ce.dat').is_file():
            ce = read_dat2_directory(Path(self.profile)/'ce.dat')
            with (Path(self.profile)/'ce.dat').open('rb') as stream:
                for item in ce.values():
                    _payload(stream,item)
            if any(k.startswith(('scripts\\gl_pbs_','config\\pbs_')) for k in ce):
                self.log_fail('CE_ECCO_LEAK','CE auxiliary archive contains EcCo files')
            print(f'    - CE-only ce.dat: {len(ce)} records separately verified. Not merged into sFall winners.')
        print(f"    - Detected {len([k for k, v in collisions.items() if len(v) > 1])} layered overrides.")

        # Run checks
        print(f"[*] Running Level 0: Infrastructure & Configs...")
        self.check_level0_infrastructure()

        print(f"[*] Running Level 1: VFS Loading Order & Watchdog Sanitization...")
        self.check_level1_vfs_order(vfs, collisions, order)

        print(f"[*] Running Level 2: Script Registries...")
        self.check_level2_scripts_registry(vfs)

        print(f"[*] Running Level 3: Dialogues, CP1251 & Lip-Sync Tags...")
        self.check_level3_dialogue_and_lipsync(vfs)

        print(f"[*] Running Level 4: Talking Heads LST & Art Assets...")
        self.check_level4_heads_lst_and_art(vfs)

        print(f"[*] Running Level 5: Scancode Matrix & Hotkey Isolation...")
        self.check_level5_hotkeys_matrix()

        print(f"[*] Running Level 6: Deep Armor Bounds, Scripts Hygiene & Craft Integrity...")
        self.check_level6_deep_linter(vfs)

        print(f"[*] Running Level 7: Linguistic Integrity & EcCo Mechanics...")
        self.check_level7_linguistic_and_mechanics(vfs, has_ecco=has_ecco)

        print(f"[*] Running Level 8: Regression Lock (Approved Invariants)...")
        self.check_level8_regression_lock(vfs)

        # Print Report
        print(f"\n--- AUDIT RESULTS FOR: {self.name} ---")
        print(f" [STATIC] Passing assertions: {len(self.passes)}")
        for code, msg in self.passes:
            print(f"   ✔ [{code}] {msg}")

        if self.warnings:
            print(f"\n [WARN] Findings requiring review: {len(self.warnings)}")
            for code, msg in self.warnings:
                print(f"   ⚠ [{code}] {msg}")

        if self.failures:
            print(f"\n [FAIL] CRITICAL FAILURES DETECTED: {len(self.failures)}")
            for code, msg in self.failures:
                print(f"   ✖ [{code}] {msg}")
            return False
        else:
            print(f"\n [STATIC] {self.name}: {len(self.passes)} checks passed; {len(self.warnings)} warnings. Live play not tested.")
            return True


def resolve_default_profiles(root_override=None):
    """Discover game profile directories relative to --root, cwd, repo, or default E:\\Games\\Fallout2_Ultimate."""
    profile_names = ("Fallout2_Gameplay", "Fallout2_HD")
    if root_override:
        base = os.path.abspath(root_override)
        return [base] if os.path.basename(base).lower() in [n.lower() for n in profile_names] else [os.path.join(base, name) for name in profile_names]

    repo_root = Path(__file__).resolve().parent.parent
    candidate_roots = [
        Path.cwd(),
        repo_root,
        repo_root.parent,
        repo_root.parent / "Fallout2_Ultimate",
        Path(r"E:\Games\Fallout2_Ultimate"),
    ]
    for base in candidate_roots:
        found = [str(base / name) for name in profile_names if (base / name).is_dir()]
        if found:
            return [str(base/n) for n in profile_names]

    return [
        r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay",
        r"E:\Games\Fallout2_Ultimate\Fallout2_HD",
    ]


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        try:
            sys.stdout.reconfigure(encoding='utf-8', errors='replace')
            sys.stderr.reconfigure(encoding='utf-8', errors='replace')
        except Exception:
            pass

    parser = argparse.ArgumentParser(
        description="Fallout 2 Ultimate Wasteland Edition Automated Engine Auditor",
        epilog='Example: py tools/engine_full_audit.py --profile "D:\\Games\\Fallout2_Gameplay"'
    )
    parser.add_argument(
        '--profile',
        action='append',
        type=str,
        help="Path to a specific profile directory to audit (can be passed multiple times)"
    )
    parser.add_argument(
        '--root',
        type=str,
        help="Root requiring both profiles; use --profile for a single component"
    )
    parser.add_argument('--overlay', type=Path, help='Read-only simulation: optional mods/ replacements plus mods_order.txt for one --profile')
    parser.add_argument('--auto-fix', action='store_true', help=argparse.SUPPRESS)
    args = parser.parse_args()

    profiles_to_audit = [os.path.abspath(p) for p in args.profile] if args.profile else resolve_default_profiles(args.root)

    if args.auto_fix:
        parser.error('This is a read-only audit; auto-fix is not implemented')
    if args.overlay and (not args.profile or len(args.profile)!=1):
        parser.error('--overlay requires exactly one --profile')
    overall_success, warnings = bool(profiles_to_audit), 0
    for p in profiles_to_audit:
        auditor = EngineAuditor(p,overlay=args.overlay)
        try:
            passed = auditor.run_all()
            warnings += len(auditor.warnings)
        except Exception as exc:
            print(f'[FAIL] Incomplete profile scan: {p}: {type(exc).__name__}: {exc}')
            passed = False
        if not passed:
            overall_success = False

    print(f"\n{'='*75}")
    if overall_success:
        print(f' FINAL STATIC VERDICT: no blocking assertions failed; profiles={len(profiles_to_audit)}, warnings={warnings}. Not a release or gameplay certification.')
        sys.exit(0)
    else:
        print(' FINAL STATIC VERDICT: FAILED OR INCOMPLETE')
        sys.exit(1)

if __name__ == '__main__':
    main()
