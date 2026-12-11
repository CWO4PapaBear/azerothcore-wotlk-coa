import os,runpy
from pathlib import Path
runpy.run_path(str(Path(os.environ["CAMPING_TASK"])/"check_package.py"),run_name="__main__")
