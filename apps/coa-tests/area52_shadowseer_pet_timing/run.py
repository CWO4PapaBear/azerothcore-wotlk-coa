from pathlib import Path
import runpy
p=Path(__file__).parent
runpy.run_path(str(p/'periods.py'),run_name='__main__')
runpy.run_path(str(p/'channels.py'),run_name='__main__')
