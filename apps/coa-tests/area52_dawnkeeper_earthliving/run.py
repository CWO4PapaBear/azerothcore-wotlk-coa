from pathlib import Path
import runpy
for name in ['duration.py','lifecycle.py','power.py','proc.py']:runpy.run_path(str(Path(__file__).with_name(name)),run_name='__main__')
