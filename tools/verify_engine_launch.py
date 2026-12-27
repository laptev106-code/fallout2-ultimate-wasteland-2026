"""Validate fresh startup evidence, ignoring old dumps and log data."""
import argparse
from pathlib import Path
import re
import subprocess
import time

BAD = re.compile(rb"Creating D3D9 Device.*?Failed!|Script Error|OPCODE ERROR|Couldn't open", re.I)

def snapshot(root):
    paths = [root/'sfall-log.txt', root/'debug.log', *root.glob('crash*.dmp')]
    return {f: (f.stat().st_mtime_ns, f.read_bytes() if f.suffix.lower() != '.dmp' else f.stat().st_size)
            for f in paths if f.is_file()}

def evidence(before, after, ce):
    ready = False
    for f, (stamp, data) in after.items():
        old_stamp, old = before.get(f, (None, b''))
        if (stamp, data) == (old_stamp, old):
            continue
        if isinstance(data, int):
            raise RuntimeError('Fresh dump: '+f.name)
        if data.startswith(old) and len(data)>len(old):
            data = data[len(old):]
        for line in data.splitlines():
            if BAD.search(line):
                raise RuntimeError(f'{f.name}: {line[:220]!r}')
        if ce and f.name == 'debug.log':
            ready |= b'Playing movie:' in data or b'endgameDeathEndingInit' in data
        elif not ce and f.name == 'sfall-log.txt':
            ready |= b'Creating D3D9 Device... Done' in data and b'Init Done.' in data
    return ready

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--profile', type=Path, default=Path(r"E:\Games\Fallout2_Ultimate\Fallout2_Gameplay"))
    parser.add_argument('--exe', default='fallout2.exe')
    parser.add_argument('--seconds', type=float, default=15)
    args = parser.parse_args()
    root = args.profile.resolve()
    before = snapshot(root)
    ce = args.exe.lower() in ('dustlight.exe','fallout2-ce.exe')
    proc = subprocess.Popen([str(root/args.exe)], cwd=root)
    try:
        until = time.monotonic()+args.seconds
        while True:
            ready = evidence(before, snapshot(root), ce)
            if proc.poll() is not None:
                raise RuntimeError(f'Early exit {proc.returncode}')
            if time.monotonic() >= until:
                break
            time.sleep(.25)
        if not ready:
            raise RuntimeError('No fresh engine initialization marker')
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)
    evidence(before, snapshot(root), ce)
    print('[PASS] Startup only', root.name, args.exe)

if __name__ == '__main__':
    try:
        main()
    except (OSError, RuntimeError, subprocess.SubprocessError) as err:
        raise SystemExit('[FAIL] '+str(err))
