# Single build definition. PyInstaller resolves Analysis inputs from SPECPATH.
from pathlib import Path
SPECPATH = str(Path(SPECPATH) / "launcher_nextgen")
SPEC = str(Path(SPECPATH) / "Fallout2_NextGen_Launcher.spec")
exec(compile(Path(SPEC).read_text(encoding="utf-8"), SPEC, "exec"))
