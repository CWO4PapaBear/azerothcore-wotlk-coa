from pathlib import Path
import runpy
p=Path(__file__).parent
for name in ['periods.py','cooldowns.py']:runpy.run_path(str(p/name),run_name='__main__')
print('PASS ShadowReach rawnative817323effect1trigger817324, 3second/1secticks throughwholeAuraEffectUpdate/GetTotalTicks, exactnativeAuraProcCooldown15sec boundaries/rearm, priorcooldowncontrols preserved; transportclock adapted.')
