
from pathlib import Path
import os,json,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
s=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();a=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();u=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()
records=json.loads((scope/'dependency-records.json').read_text());row=records['86360']['fields'];assert row[95:98]==[263,77,77] and row[110:113]==[0,12,6]
mask=block(s[s.index('case SPELL_AURA_MECHANIC_IMMUNITY:'):],'            {')
old=(R/'apps/coa-tests/area52_steward_evocation_immunity/run.py').read_text();start=old.index("code=r'''")+len("code=r'''");code=old[start:old.index("'''.replace",start)]
code=code.replace('MAX_MECHANIC=64,','');start=code.index(',MECHANIC_SNARE=11');end=code.index('struct AuraApplication;',start)
control=defs[defs.index('inline constexpr uint64 IMMUNE_TO_MOVEMENT_IMPAIRMENT_AND_LOSS_CONTROL_MASK'):];control=control[:control.index(';')+1]
code=code[:start]+';\n'+block(defs,'enum Mechanics')+';\n'+control+'\n'+code[end:]
for name in ['IMMUNITY_SCHOOL','IMMUNITY_MECHANIC','IMMUNITY_DISPEL','IMMUNITY_DAMAGE','IMMUNITY_STATE','IMMUNITY_EFFECT','SPELL_ATTR1_IMMUNITY_PURGES_EFFECT','SPELL_ATTR1_IMMUNITY_TO_HOSTILE_AND_FRIENDLY_EFFECTS']:
 value=int(re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)[1],0);code=re.sub(r'\b'+name+r'=0x[0-9a-fA-F]+|\b'+name+r'=\d+',name+'='+str(value),code)
pos=code.index('struct SpellInfo{');code=code[:pos]+'struct Manager{uint32 GetSpellTwinSource(uint32 id){return id;}}manager,*sSpellMgr=&manager;namespace Area52MysticRealm{bool enabled=true;bool UsesFreePickEngine(){return enabled;}}\n'+code[pos:]
pos=code.index('int main()');code=code[:pos]+r'''
int main(){
for(bool realm:{false,true}){Area52MysticRealm::enabled=realm;SpellInfo info;info.Id=86360;info.Init(1,12);info.Init(2,6);uint64 desired=(1ULL<<12)|(1ULL<<6);if(realm)desired|=IMMUNE_TO_MOVEMENT_IMPAIRMENT_AND_LOSS_CONTROL_MASK;assert((info._immunityInfo[1].MechanicImmuneMask|info._immunityInfo[2].MechanicImmuneMask)==desired);assert(info._immunityInfo[2].MechanicImmuneMask==(1ULL<<6));
Unit target;AuraApplication app{&target};AuraEffect effect{&info};effect.m_effIndex=1;effect.HandleModMechanicImmunity(&app,0,true);assert(target.m_spellImmune.empty());
for(int index:{1,2}){effect.m_effIndex=index;effect.HandleModMechanicImmunity(&app,1,true);}for(uint32 mechanic=1;mechanic<MAX_MECHANIC;++mechanic)assert((target.m_spellImmune[IMMUNITY_MECHANIC].count(mechanic)>0)==bool(desired&(1ULL<<mechanic)));
target.ApplySpellImmune(999,IMMUNITY_MECHANIC,MECHANIC_ROOT,true);for(int index:{1,2}){effect.m_effIndex=index;effect.HandleModMechanicImmunity(&app,1,false);}assert(target.m_spellImmune[IMMUNITY_MECHANIC].size()==1&&target.m_spellImmune[IMMUNITY_MECHANIC].find(MECHANIC_ROOT)->second==999);
}
Area52MysticRealm::enabled=true;SpellInfo unrelated;unrelated.Id=12051;unrelated.Init(1,12);assert(unrelated._immunityInfo[1].MechanicImmuneMask==(1ULL<<12));SpellInfo trinket;trinket.Id=42292;trinket.Init(1,12);assert(trinket._immunityInfo[1].MechanicImmuneMask==IMMUNE_TO_MOVEMENT_IMPAIRMENT_AND_LOSS_CONTROL_MASK);
}
'''
values={'ATTRS':str(row[5]),'SLOT':'1','MASK':mask,'APPLY':block(s,'void SpellInfo::ApplyAllSpellImmunitiesTo('),'HANDLER':block(a,'void AuraEffect::HandleModMechanicImmunity('),'IMMUNE':block(u,'void Unit::ApplySpellImmune(')}
for key,value in values.items():code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual HeroicLeap helper data->native mechanic immunity loading case->complete aura handler->complete ApplyAllSpellImmunitiesTo->complete per-source Unit::ApplySpellImmune. AllnativeCCmechanics+grip onArea52, rawstun/grip otherrealm, realmode-only, apply/remove and independentrootimmunity preserved; unrelated Evocation/trinket masks retained. Incoming spell admission/movement trajectory and helper timer delivery remain separate gates.')
