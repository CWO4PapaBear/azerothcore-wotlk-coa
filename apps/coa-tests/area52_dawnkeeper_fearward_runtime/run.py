
from pathlib import Path
import re,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
mgr=(R/'src/server/game/Spells/SpellMgr.cpp').read_text();mh=(R/'src/server/game/Spells/SpellMgr.h').read_text();aura=(R/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();eff=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()
enums='\n'.join(block(mh,'enum '+name)+';' for name in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])
names=set(re.findall(r'^\s*(\w+)\s*=',enums,re.M))
code=(R/'apps/coa-tests/area52_shadowseer_darkness_proc/harness.cpp').read_text();code=code[:code.index('int main()')]
def filterConstants(match):
 typ,values=match.groups();keep=[v for v in values.split(',') if v.split('=')[0].strip() not in names];return ('constexpr '+typ+' '+','.join(keep)+';') if keep else ''
code=re.sub(r'constexpr (uint32|unsigned) ([^;\n]+);',filterConstants,code)
code=code.replace('struct flag96',enums+'\nstruct flag96')
for name in sorted(set(re.findall(r'\bSPELL_ATTR[0-9]+_[A-Z0-9_]+',code))):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name
 code=re.sub(r'\b'+name+r'=[^,;]+',name+'='+m[1],code)
code=code.replace('return spellId==965738?','return spellId==6346?')
code=code.replace('struct SpellInfo{','using SpellEffectInfo=struct WardEffect;struct WardEffect{unsigned Mechanic=0;bool IsEffect()const{return true;}};\nstruct SpellInfo{uint32 Mechanic=0;std::array<WardEffect,3>Effects;auto const&GetEffects()const{return Effects;}uint64 GetAllEffectsMechanicMask()const;')
code=code.replace('@LOOKUP@','').replace('@ACTORLOOKUP@','SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(uint32 id,Player const*) const {return GetSpellProcEntry(id);}')
code=code.replace('@PROC@',block(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')).replace('@PREPARE@',block(aura,'void Aura::PrepareProcToTrigger(')).replace('@CONSUME@',block(aura,'void Aura::ConsumeProcCharges('))
section=aura[aura.index('uint8 Aura::GetProcEffectMask('):];code=code.replace('@TRIGGER@',block(section,'    if (Spell const* spell = eventInfo.GetProcSpell())'))
a=aura.index('    bool const area52Clearcasting =');b=aura.index('\n    }',a)+6;code=code.replace('@MODGATE@',aura[a:b])
a=eff.index('case SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT:');code=code.replace('@COST@',block(eff[a:],'        {').replace('            break;',''))
a=eff.index('case SPELL_AURA_MECHANIC_IMMUNITY:',eff.index('bool AuraEffect::CheckEffectProc('));b=eff.index('        case SPELL_AURA_MOD_CASTING_SPEED_NOT_STACK:',a);branch=eff[a:b]
code+='\n'+block(info,'uint64 SpellInfo::GetAllEffectsMechanicMask(')
code+='\nconstexpr unsigned SPELL_AURA_MECHANIC_IMMUNITY=77,SPELL_AURA_MOD_MECHANIC_RESISTANCE=117;\nstruct WardFilter{unsigned misc;unsigned GetMiscValue()const{return misc;}bool Check(SpellInfo const*spellInfo)const{switch(77){'+branch+'}return true;}};\n'
code+=r"""
int main(){Player player;SpellInfo fear;fear.Id=5782;fear.family=5;fear.ManaCost=0;fear.Mechanic=5;Spell cast;cast.info=&fear;ProcEventInfo event{&player,&fear};event.cast=&cast;event.school=32;event.phase=PROC_SPELL_PHASE_HIT;event.spelltype=PROC_SPELL_TYPE_NO_DMG_HEAL;
auto&proc=mgr.baseline;proc.ProcFlags=PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS|PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS|PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG|PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG;proc.SpellFamilyName=0;proc.SpellTypeMask=PROC_SPELL_TYPE_MASK_ALL;proc.SpellPhaseMask=PROC_SPELL_PHASE_HIT;proc.HitMask=PROC_HIT_IMMUNE;proc.Charges=1;proc.Chance=100;
for(unsigned mechanic:{0u,5u,24u,23u,12u,7u})for(bool triggered:{false,true})for(unsigned hit:{unsigned(PROC_HIT_NORMAL),unsigned(PROC_HIT_CRITICAL),unsigned(PROC_HIT_IMMUNE),unsigned(PROC_HIT_ABSORB)})for(unsigned flag:{unsigned(PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS),unsigned(PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS),unsigned(PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG),unsigned(PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG),unsigned(PROC_FLAG_DONE_MELEE_AUTO_ATTACK)}){
fear.Mechanic=mechanic;event.hit=hit;event.type=flag;cast.triggered=triggered;Aura ward;ward.id=6346;ward.info.attrs=SPELL_ATTR3_CAN_PROC_FROM_PROCS;bool blocked=false;for(unsigned immune:{5u,24u,23u})blocked|=WardFilter{immune}.Check(&fear);
bool admit=blocked&&mgr.CanSpellTriggerProcOnEvent(proc,event)&&ward.TriggerAllowed(&proc,event);bool expected=(mechanic==5||mechanic==24||mechanic==23)&&hit==PROC_HIT_IMMUNE&&flag!=PROC_FLAG_DONE_MELEE_AUTO_ATTACK;assert(admit==expected);
if(admit){AuraApplication app;ward.PrepareProcToTrigger(&app,event,0);assert(!ward.m_procCharges&&!ward.removed);ward.ConsumeProcCharges(&proc);assert(ward.removed);}
else assert(ward.m_procCharges==1&&!ward.removed);
}
fear.Mechanic=24;fear.attrs=SPELL_ATTR6_DO_NOT_CONSUME_RESOURCES;event.type=PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG;event.hit=PROC_HIT_IMMUNE;AscensionFreePick::enabled=true;Aura exempt;exempt.id=6346;AuraApplication app;exempt.PrepareProcToTrigger(&app,event,0);exempt.ConsumeProcCharges(&proc);assert(exempt.m_procCharges==0&&exempt.removed);
AscensionFreePick::enabled=false;Aura legacy;legacy.id=6346;legacy.PrepareProcToTrigger(&app,event,0);legacy.ConsumeProcCharges(&proc);assert(legacy.m_procCharges==1&&!legacy.removed);
AscensionFreePick::enabled=true;Aura other;other.id=965738;other.PrepareProcToTrigger(&app,event,0);other.ConsumeProcCharges(&proc);assert(other.m_procCharges==1&&!other.removed);
Aura rejected;rejected.id=6346;rejected.prepare=false;rejected.PrepareProcToTrigger(&app,event,0);rejected.ConsumeProcCharges(&proc);assert(rejected.m_procCharges==1&&!rejected.removed);
fear.attrs=0;AscensionFreePick::enabled=false;
assert(!WardFilter{5}.Check(nullptr));fear.Mechanic=0;fear.Effects[1].Mechanic=24;assert(WardFilter{24}.Check(&fear));
Aura self;self.id=6346;self.info.attrs=SPELL_ATTR3_CAN_PROC_FROM_PROCS;cast.origin=&self.info;assert(!self.TriggerAllowed(&proc,event));cast.origin=nullptr;
}
"""
code=code.replace('return spellId==6346?', 'return (spellId==6346||spellId==965738)?')
code=code.replace('bool allowPlayerScopedOverrides=true','bool /*allowPlayerScopedOverrides*/=true').replace('ProcEventInfo event{&player,&fear};','ProcEventInfo event{};event.actor=&player;event.spell=&fear;')
code=code.replace('using uint32=uint32_t;', 'constexpr int MAX_SPELL_EFFECTS=3;using uint32=uint32_t;')
code='namespace Area52Shadowseer{template<class...Args>bool InnerFocusBlocks(Args...){return false;}}\n'+code
code='constexpr unsigned SPELL_SCHOOL_MASK_HOLY=2;struct HealInfo{unsigned GetHeal()const{return 0;}};\n'+code.replace('struct ProcEventInfo{','struct ProcEventInfo{HealInfo const*GetHealInfo()const{return nullptr;}')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','Wall'.replace('Wall','-Wall'),'-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native proc event admission, mechanic-mask filter, triggered-spell gate and Prepare/ConsumeProcCharges: first blocked Fear/Horror/Turn consumes one ward; normal/crit/absorb/unrelated mechanics/outgoing events preserve charge. Native enum values used; eventtransport/auraremoval dispatch and immunity cleanup qualified separately.')
