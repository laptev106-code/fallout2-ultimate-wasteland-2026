import re, sys
from pathlib import Path

sys.path.insert(0, r"c:\AG Projekt\Fallout2_Ultimate_Installer")
import tools.engine_full_audit as efa

vfs, _, _, _ = efa.build_profile_vfs(r"C:\AG Projekt\Fallout2_Ultimate\Fallout2_Gameplay")
for rel in [
    r"text\russian\dialog\acmorlis.msg",
    r"text\russian\dialog\ahelder.msg",
    r"text\russian\dialog\kcdunton.msg",
    r"text\russian\dialog\rcmarion.msg",
]:
    if rel in vfs:
        txt, _ = efa.read_vfs_text(vfs[rel])
        src = vfs[rel]["source"]
        print(f"=== {rel} ({src}) ===")
        for m in re.finditer(r"\{(\d+)\}\{\}\{([^\}]*)\}", txt):
            num = int(m.group(1))
            val = m.group(2).replace("\n", " ").strip()
            if (
                (rel.endswith("acmorlis.msg") and num in (150, 151, 152, 300, 301, 302))
                or (rel.endswith("ahelder.msg") and any(k in val.lower() for k in ("вор", "укра", "краж", "карман")))
                or (rel.endswith("kcdunton.msg") and any(k in val.lower() for k in ("вор", "укра", "краж", "полк", "лап", "трог")))
                or (rel.endswith("rcmarion.msg") and num in (100, 101, 102, 103, 104, 105))
            ):
                print(f"  {{{num}}} {val[:140]}")
