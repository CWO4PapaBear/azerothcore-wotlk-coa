from pathlib import Path
import runpy
for name in ['amounts.py','targets.py','radius-proc.py']:runpy.run_path(str(Path(__file__).with_name(name)),run_name='__main__')
