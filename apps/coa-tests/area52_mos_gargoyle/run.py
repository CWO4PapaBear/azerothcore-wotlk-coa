from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/scripts/Spells/spell_dk.cpp').read_text();a=s.index('class spell_dk_pet_scaling');s=s[a:]
p=(R/'src/server/scripts/Pet/pet_dk.cpp').read_text();p=p[p.index('class spell_pet_dk_gargoyle_strike'):]
code=Path(__file__).with_name('fixture.cpp').read_text().replace('@SP@',method(s,'void CalculateSPAmount(')).replace('@HASTE@',method(s,'void CalculateHasteAmount(')).replace('@STRIKE@',method(p,'void HandleDamageCalc('))
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'test.cpp';f.write_text(code);exe=Path(tmp)/'test';subprocess.run(['c++','-std=c++20',str(f),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS actual Gargoyle AP-to-SP75%, Impuritymodifier, owner/no-owner/wrongcreature, liveAPchanges, hasteclamp, and level60–80strikebonus; adapters expose scalarinputs, not gameplayAI.')

import json
records=json.loads(Path(__file__).with_name('records.json').read_text())
r=records['Spell']['49206'];assert r[71]==28 and r[110]==27829 and r[29]==180000
assert records['SpellDuration'][str(records['Spell']['61777'][40])][1]==30000
assert records['Spell']['51963'][225]==8
native=(R/'src/server/scripts/Spells/spell_dk.cpp').read_text();native=native[native.index('class spell_dk_summon_gargoyle'):]
code="""#include <cassert>
struct Position{float m_positionZ=4;float GetPositionX(){return 1;}float GetPositionY(){return 2;}float GetPositionZ(){return m_positionZ;}};
struct SpellDestination{Position _position;};struct Caster{bool los=true;bool IsWithinLOS(float,float,float){return los;}};
struct Script{Caster caster;Caster*GetCaster(){return &caster;}
"""+method(native,'void SetDest(')+"""};
int main(){Script s;SpellDestination d;s.SetDest(d);assert(d._position.m_positionZ==19);s.caster.los=false;d._position.m_positionZ=4;s.SetDest(d);assert(d._position.m_positionZ==4);}
"""
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'dest.cpp';f.write_text(code);exe=Path(tmp)/'dest';subprocess.run(['c++',str(f),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS current summon27829,3minrecovery,30secadvertisedcombatduration,Naturestrike, native LOS destination handling. AI lifetime/target ownership traced separately.')
