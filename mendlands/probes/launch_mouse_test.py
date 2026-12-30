"""Opens a separate copy to try the game by hand, or a probe: launch_mouse_test.py EVISTO [PROBE]."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

source = Path(__file__).resolve().parents[1]
exe = Path(sys.argv[1]).resolve(strict=True)
runtime = Path(tempfile.mkdtemp(prefix="mendlands-mouse-"))
shutil.copy2(exe, runtime / exe.name)
for dll in exe.parent.glob("*.dll"):
    shutil.copy2(dll, runtime)
for name in ("fonts", "lang", "icons", "dict"):
    if (exe.parent / name).is_dir():
        shutil.copytree(exe.parent / name, runtime / name)
(runtime / "portable").touch()
project = runtime / "presentation"
project.mkdir()
shutil.copy2(source / "presentation.json", project)
shutil.copytree(source / "packages", project / "packages", ignore=shutil.ignore_patterns("__pycache__"))
probe = ""
if len(sys.argv) > 2:
    shutil.copy2(sys.argv[2], runtime / "probe.py")
    probe = f'scriptcode 1 1 "{(runtime / "probe.py").as_posix()}"\n'
commands = runtime / "manual.txt"
commands.write_text(
    f'welcome done\nconnections deny\nopen "{(project / "presentation.json").as_posix()}"\n'
    f'connections deny\n{probe}scripts allow\ngoto 1\nedit\n',
    encoding="utf-8",
)
with (runtime / "launcher.log").open("wb") as log:
    process = subprocess.Popen(
        [str(runtime / exe.name), "--width", "1400", "--height", "1000", "--script", str(commands)],
        cwd=runtime, stdout=log, stderr=subprocess.STDOUT,
        creationflags=subprocess.DETACHED_PROCESS,
    )
print(f"PID {process.pid} | {runtime}")
