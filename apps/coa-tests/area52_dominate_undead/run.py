from pathlib import Path
import runpy
for name in ("taming.py","linked.py","channel.py","revival.py","target.py","aura.py"):
 runpy.run_path(str(Path(__file__).with_name(name)),run_name="__main__")
