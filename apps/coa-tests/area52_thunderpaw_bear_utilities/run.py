from pathlib import Path
import subprocess,sys
here=Path(__file__).resolve().parent
steps=['levitate', 'revive', 'stat_buffs', 'evasion', 'utility_controls', 'ironfur', 'leader', 'leader_crit', 'bear_damage', 'lacerate', 'power_spend', 'feral_charge', 'linked_ownership', 'teleport']
failed=[]
for step in steps:
 print("RUN",step,flush=True)
 result=subprocess.run([sys.executable,"-B",str(here/(step+".py"))])
 if result.returncode:failed.append(step)
print("Selected native check failures:",failed,flush=True)
raise SystemExit(bool(failed))
