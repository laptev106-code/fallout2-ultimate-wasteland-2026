import argparse
import os
import subprocess
import sys
import time

parser = argparse.ArgumentParser(description="Smoke-test Fallout 2 engine executable startup.")
parser.add_argument("--profile", default=r"E:\Fallout2_Ultimate\Fallout2_Gameplay", help="Profile directory path")
parser.add_argument("--exe", default="fallout2.exe", help="Executable filename inside profile directory")
args = parser.parse_args()

cwd = os.path.abspath(args.profile)
exe_path = os.path.join(cwd, args.exe)

if not os.path.isfile(exe_path):
    print(f"ERROR: Executable not found: {exe_path}")
    sys.exit(1)

print(f"Launching {exe_path}...")
proc = subprocess.Popen([exe_path], cwd=cwd)
print(f"Process started with PID: {proc.pid}")

time.sleep(3)

# Check if process is still running
poll = proc.poll()
if poll is None:
    print(f"PID {proc.pid} is running smoothly!")
    proc.terminate()
    try:
        proc.wait(timeout=3)
        print("Process terminated gracefully.")
    except Exception:
        proc.kill()
        print("Process killed.")
else:
    print(f"Process exited early with return code: {poll}")
    sys.exit(1)

# Check for crash dumps
crash_dump = os.path.join(cwd, "crash.dmp")
if os.path.exists(crash_dump):
    print("CRASH DETECTED! crash.dmp found!")
    sys.exit(1)
else:
    print("Zero crashes detected. Engine launch verified successfully.")
