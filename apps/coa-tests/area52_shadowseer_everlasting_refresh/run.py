
from pathlib import Path
import json,os,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
effect=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();aura=(R/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();warlock=(R/'src/server/scripts/Spells/spell_warlock.cpp').read_text()
native='\n'.join([block(effect,'void Spell::EffectAscensionRefreshAura('),block(unit,'AuraApplication* Unit::GetAuraApplication(uint32 spellId'),block(unit,'AuraApplication* Unit::GetAuraApplicationOfRankedSpell('),block(unit,'Aura* Unit::GetAuraOfRankedSpell('),block(aura,'void Aura::RefreshDuration('),block(aura,'void Aura::RefreshTimersWithMods(')])+'\n'+block(warlock,'class spell_warl_everlasting_affliction')+';'
effects=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();proc=block(effects,'void AuraEffect::HandleProcTriggerSpellAuraProc(');tail=proc[proc.index('    Unit* triggerCaster ='):];native+='\nvoid AuraEffect::TriggerNormal(AuraApplication* aurApp,ProcEventInfo& eventInfo){'+tail
records=json.loads((T/'dependency-records.json').read_text());r=records['47422']['fields'];assert r[71:74]==[173]*3 and r[80:83]==[0]*3 and r[74:77]==[1,1,0] and r[113:116]==[0]*3;assert r[110:113]==[172,997103,300073]
chains=json.loads((T/'ranks-effective-shadowseer.json').read_text());corruption=[id for root,id,rank in chains if root==172];setup=[]
for index,id in enumerate(corruption):setup.append('manager.first['+str(id)+']=172;manager.next['+str(id)+']='+str(corruption[index+1] if index+1<len(corruption) else 0)+';')
data=(T/'dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',data);row=next(x for x in struct.iter_unpack('<234I',data[20:20+n*z]) if x[0]==300073);assert row[95]==3 and row[208]==5 and row[209]&2
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@SETUP@',''.join(setup)).replace('@RANKS@',','.join(map(str,corruption)))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
(T/'everlasting-refresh-controls.json').write_text(json.dumps({'not_granted_or_promoted':True,'spell300073':{'name':'Shadow Arrow','fields':list(row),'role':'Unselected Corruption-family refresh target control from actual47422 slot2; not a new Featured selection or full ability qualification.'},'actual_slots':r[110:113]},indent=2))
print('PASS full native Effect173 plus ranked/application ownership lookup, AuraRefreshDuration and legacy script guard: all Corruption ranks, actual3refresh slots, foreign/missing/mode, hasted saved max, cumulative tickcounter reset without tick-clock/damage snapshot changes; legacy script-effect path only once. Aura storage, caster periodic-haste and script-twin context are explicit adapters.')
