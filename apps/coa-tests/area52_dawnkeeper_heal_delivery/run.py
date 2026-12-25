from pathlib import Path
import os,json,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();aura=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();pal=(root/'src/server/scripts/Spells/spell_paladin.cpp').read_text()
r=json.loads((scope/'dependency-records.json').read_text());raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);dur={x[0]:x[1] for x in struct.iter_unpack('<4i',raw[20:20+n*z])}
assert [r[str(i)]['fields'][81]+1 for i in [20359,20360,20361]]==[5,10,15]
assert r['66922']['fields'][95]==8 and r['66922']['fields'][98]==1000 and dur[r['66922']['fields'][40]]==12000
assert [r[str(i)]['fields'][82]+1 for i in [53569,53576]]==[50,100]
infusion=block(pal,'class spell_pal_infusion_of_light :')
cases=[]
for id in [51945,51990,51997,51998,51999,52000]:
 f=r[str(id)]['fields'];assert f[71]==6 and f[95]==8 and f[98]==3000 and dur[f[40]]==12000
 cases.append('{AuraEffect tick;tick.id='+str(id)+';tick.info.Id='+str(id)+';tick.m_amount='+str(f[80]+f[74])+';target.health=0;target.absorption=0;critical=false;tick.HandlePeriodicHealAurasTick(&target,&caster);assert(target.logHeal=='+str(f[80]+f[74])+');assert(caster.procFlags==PROC_FLAG_DONE_PERIODIC);}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@EARTHLIVING@',''.join(cases)).replace('@CRITICAL@',block(unit,'uint32 Unit::SpellCriticalHealingBonus(')).replace('@PERIODIC@',block(aura,'void AuraEffect::HandlePeriodicHealAurasTick(')).replace('@INFUSION@',block(infusion,'void HandleProc('))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native critical-heal, periodic-heal tick and Infusion HandleProc: Sanctified5/10/15% Holy-only/legacy/unrelated modifiers, Twin all5ranks Holy-only periodic, critical HoT hit flags, heal absorb/effective/overheal log and threat delivery, Infusion50/100%12ticks/12sec on SacredShield with missing/wrongspell/noncritHolyShock controls. Unit final health/absorb/threat/packet/RNG transport deterministic adapters; general spellpower snapshot and proc dispatcher remain separate gates.')
