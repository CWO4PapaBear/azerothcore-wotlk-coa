from pathlib import Path
import runpy
task = Path(__file__).resolve().parent
runpy.run_path(str(task / 'storm_harness.py'))
scope = runpy.run_path(str(task / 'shield_lifecycle.py'))
scope['main']()
runpy.run_path(str(task / 'startup.py'))
runpy.run_path(str(task / 'shield_runtime.py'), run_name='__main__')
runpy.run_path(str(task / 'coefficients.py'))
runpy.run_path(str(task / 'proc_admission.py'))
runpy.run_path(str(task / 'login.py'))
