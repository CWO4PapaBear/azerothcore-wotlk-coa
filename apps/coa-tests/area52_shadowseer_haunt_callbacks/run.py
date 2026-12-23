from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
warlock=(root/'src/server/scripts/Spells/spell_warlock.cpp').read_text();dummy=(root/'src/server/coa/AscensionDummyFixWarlock.cpp').read_text()
assert 'RegisterSpellAndAuraScriptPair(spell_warl_haunt, spell_warl_haunt_aura);' in warlock
assert 'RegisterSpellScript(spell_dummyfix_warlock_soul_siphoner);' in dummy
source='\n'.join([block(warlock,'class spell_warl_haunt : public SpellScript')+';',block(warlock,'class spell_warl_haunt_aura : public AuraScript')+';',block(dummy,'class spell_dummyfix_warlock_soul_siphoner : public SpellScript')+';'])
constants='\n'.join(line for line in dummy.splitlines() if line.startswith('constexpr ') and re.search(r'\bSOUL_SIPHONER(?:_RANGE|_TARGETS)?\s*=',line));assert constants.count(';')==3
names=next(int(re.search(r'=\s*(\d+)',line)[1]) for line in constants.splitlines() if re.search(r'\bSOUL_SIPHONER\s*=',line));assert all(not(row['kind']=='mystic' and row['id']==names) for row in json.loads((scope/'queue.json').read_text()))
bindings=(scope/'sql/scripts.tsv').read_text()
for entry in ['-48181\tspell_warl_haunt','48210\tspell_dummyfix_warlock_soul_siphoner','1148210\tspell_dummyfix_warlock_soul_siphoner']:assert entry in bindings
tooltip=json.loads((scope/'haunt-tooltip-candidate.json').read_text());assert not tooltip['applied'] and len(tooltip['proposals'])==4
for row in tooltip['proposals']:
 assert row['before']==json.loads((scope/'dependency-records.json').read_text())[str(row['spell'])]['description']
 assert '20% of your Maximum Health' not in row['after'] and "Seed of Corruption's explosion" in row['after']
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@',constants).replace('@CLASSES@',source)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS full native Haunt SpellScript/AuraScript Validate/Register/AfterHit/OnEffectRemove and exact dualregistration/negativeSQLbinding, missinghelper rejection; exacteffect1dummy real-or-reapply hooks. Full native returnheal SoulSiphonerboundclass neutral without unselected81398, originalcaster/fallback/null/nonplayer/foreign/zero/no-group negatives, optional3lowest40ydgroup sharing and no secondaryrecursion. Spell/Aura event dispatch/Group/targetworld/CastCustomSpell transport adapters; returning payload/scaling and sourcehooks separately native-qualified.')
