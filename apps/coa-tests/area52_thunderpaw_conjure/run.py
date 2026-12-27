from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent.parent/'area52_thunderpaw_bear_utilities'
for step in ['conjure','conjured_expiry']:
 subprocess.run([sys.executable,'-B',str(here/(step+'.py'))],check=True)
print('PASS current mounted spell rows and freshly captured Cloud item templates: native conjure and timed conjured-item cleanup.')
