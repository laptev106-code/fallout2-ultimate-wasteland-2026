from pathlib import Path
import sys, importlib.util, json
P=Path(r"E:\FALLOUT Ult pjt")
S=P/"Agent_Bridge"/"Turn08"
d=Path(sys.argv[1]).resolve()
if d!=S/"apply_turn08_live-rollback": raise SystemExit("Unexpected rollback folder")
spec=importlib.util.spec_from_file_location("turn07_guard_orig",P/"Agent_Bridge/Turn07/Integration/guarded_install.py")
g=importlib.util.module_from_spec(spec); spec.loader.exec_module(g)
g.S=S
g.game_gate()
j=json.loads((d/"receipt.json").read_bytes())
print("Restored:",g.restore(j,d))
