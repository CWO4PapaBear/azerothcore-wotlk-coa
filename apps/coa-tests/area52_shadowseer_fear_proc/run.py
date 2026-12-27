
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
code=(R/'apps/coa-tests/area52_shadowseer_darkness_proc/harness.cpp').read_text();code=code[:code.index('int main()')].replace('@NATIVE_PROC_ENUMS@','')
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

import os,json
records=json.loads((Path(os.environ['SHADOWSEER_SCOPE'])/'dependency-records.json').read_text())
flags={records[str(id)]['fields'][34] for id in [5782,6213,6215]};assert len(flags)==1
code=code.replace('uint32 GetDamage()const{return 100;}','uint32 value=100;uint32 GetDamage()const{return value;}')
a=eff.index('        case SPELL_AURA_MOD_CONFUSE:',eff.index('bool AuraEffect::CheckEffectProc('));b=eff.index('        case SPELL_AURA_MECHANIC_IMMUNITY:',a)
branch=eff[a:b]
code=code.replace('using uint32=uint32_t;', 'constexpr int MAX_SPELL_EFFECTS=3;using uint32=uint32_t;').replace('DamageInfo const* GetDamageInfo()', 'DamageInfo* GetDamageInfo()')
code=code.replace('struct Aura{Player actor;', 'struct Aura{int duration=10000,max=10000;int GetDuration(){return duration;}int GetMaxDuration(){return max;}Player actor;')
code+='\nconstexpr unsigned SPELL_AURA_MOD_CONFUSE=5,SPELL_AURA_MOD_FEAR=7,SPELL_AURA_MOD_STUN=12,SPELL_AURA_MOD_ROOT=26,SPELL_AURA_TRANSFORM=56;\n'
code+='using FearDuration=Aura;struct FearFilter{FearDuration aura;SpellInfo*own;SpellInfo const*GetSpellInfo()const{return own;}FearDuration*GetBase(){return &aura;}bool Check(ProcEventInfo&eventInfo){auto*spellInfo=eventInfo.GetSpellInfo();switch(7){'+branch+'}return true;}};'
code=code.replace('bool allowPlayerScopedOverrides=true','bool /*allowPlayerScopedOverrides*/=true')
code+=r"""
int main()
{
 Player player;SpellInfo own,other;own.Id=5782;other.Id=686;ProcEventInfo event{};event.actor=&player;event.spell=&other;
 auto&proc=mgr.baseline;proc.ProcFlags=@FLAGS@;proc.SpellFamilyName=0;proc.SpellTypeMask=PROC_SPELL_TYPE_MASK_ALL;proc.SpellPhaseMask=PROC_SPELL_PHASE_HIT;proc.HitMask=0;proc.Charges=0;
 FearFilter filter{{},&own};event.phase=PROC_SPELL_PHASE_HIT;event.hit=PROC_HIT_NORMAL;
 for(unsigned flag:{unsigned(PROC_FLAG_TAKEN_MELEE_AUTO_ATTACK),unsigned(PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG),unsigned(PROC_FLAG_TAKEN_PERIODIC)})
 {
  event.type=flag;assert(mgr.CanSpellTriggerProcOnEvent(proc,event));
  for(unsigned damage:{0u,1u,100u}){event.damage.value=damage;assert(filter.Check(event)==(damage>0));}
 }
 event.spell=&own;event.damage.value=10;assert(!filter.Check(event));filter.aura.duration=9999;assert(filter.Check(event));
 event.spell=&other;event.type=PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG;assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));
}
""".replace('@FLAGS@',str(next(iter(flags))))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native proc-event admission using actual3Fear rank flags and native CC effect filter: melee/spell/periodic damage eligible, zero damage/own-application/outgoing rejected. Damage amount and aura duration event transports adapted; threshold consumption separately native-tested.')
