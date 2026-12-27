from pathlib import Path
import json
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
task = Path(__file__).resolve().parent
rows = json.loads((task / 'records.json').read_text())
rows.update(json.loads((task / 'dependencies.json').read_text()))
records = []
for key, record in rows.items():
    row = record['fields']
    records.append(f'{{ auto& i=manager.rows[{key}]; i.Id={key}; i.ProcFlags={row[34]}; i.ProcCharges={row[36]};')
    for slot in range(3):
        records.append(f'i.Effects[{slot}].Effect={row[71+slot]}; i.Effects[{slot}].ApplyAuraName={row[95+slot]}; i.Effects[{slot}].Amplitude={row[98+slot]}; i.Effects[{slot}].TriggerSpell={row[116+slot]};')
    records.append('}')
for filename in ['spell_ranks.tsv', 'dependencies-spell_ranks.tsv']:
    for line in (task / filename).read_text().splitlines():
        fields = line.split('\t')
        if len(fields) < 3:
            continue
        first, spell, rank = map(int, fields[:3])
        records.append(f'manager.roots[{spell}]={first}; manager.ranks[{{{first},{rank}}}]={spell};')
        if str(spell) in rows:
            records.append(f'manager.rows.at({spell}).rank={rank};')
source = root / 'src/server/coa/Area52StormMystics.inc'
code = (task / 'storm_harness.cpp').read_text().replace('@NATIVE@', source.read_text()).replace('@RECORDS@', '\n'.join(records))
with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)
    (path / 'test.cpp').write_text(code)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', str(path / 'test.cpp'), '-o', str(path / 'test')], check=True)
    subprocess.run([str(path / 'test')], check=True)
print('Limits: executes production Storm Mystics functions against adapters for spell/aura dispatch, replacement identities, world search, 64-bit GUID lookup, shield recasting and cooldown storage. Consumed-shield provenance is injected on the parent Spell; native Static Shock marker emission requires its separate production-function check. DBC metadata comes from captured JSON and ranks from SQL. Native immunity/diminishing returns, proc admission, actual spell damage pipeline, recursive authorization, persistence and measured duration passage need separate qualification. Script registration hooks are adapter placeholders; binding readiness is tested with an injected manager.')

