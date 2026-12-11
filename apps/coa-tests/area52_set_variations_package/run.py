import os,runpy
from pathlib import Path
runpy.run_path(str(Path(os.environ["AREA52_OUTFIT_FIXTURE"])/"check_package.py"),run_name="__main__")
