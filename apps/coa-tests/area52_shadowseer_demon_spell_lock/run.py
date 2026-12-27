from pathlib import Path
import os
root = Path(__file__).resolve().parents[3]
p = root / 'apps/coa-tests/area52_shadowseer_interrupt/run.py'
source = p.read_text()
for spell_id in (19244, 19647):
    candidate = source.replace("r=dbc('Spell')[2139]", f"r=dbc('Spell')[{spell_id}]")
    candidate = candidate.replace('Id=2139', f'Id={spell_id}')
    candidate = candidate.replace('Counterspell EffectInterruptCast', f'Spell Lock {spell_id} EffectInterruptCast')
    exec(compile(candidate, str(p), 'exec'), {'__file__': str(p), '__name__': '__main__'})
