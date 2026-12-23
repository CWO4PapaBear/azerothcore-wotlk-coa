from pathlib import Path
import runpy
p=Path(__file__).parent
for n in ['outgoing.py','incoming.py']:runpy.run_path(str(p/n),run_name='__main__')
