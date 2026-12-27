from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
spell=(root/'src/server/game/Spells/Spell.cpp').read_text();gate=block(block(spell,'bool Spell::CheckEffectTarget('),'    switch (m_spellInfo->Effects[eff].ApplyAuraName)')
production=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text()
proposal=block(production,'class area52_soothe_level_cap')+';'
registration=block(production,'void AddSC_AscensionSummonedEffects()')
assert registration.count('new area52_soothe_level_cap();')==1
assert 'ALLSPELLHOOK_ON_SPELL_CHECK_CAST' in proposal
assert 'sScriptMgr->OnSpellCheckCast(this, strict, res);' in spell
assert spell.index('sScriptMgr->OnSpellCheckCast(this, strict, res);')<spell.index('// check cooldowns to prevent cheating')
typecheck=block(info,'bool SpellInfo::CheckTargetCreatureType(')
setup=''
for x in json.loads(Path(__file__).with_name('soothe-cases.json').read_text()):setup+='Run('+str(x['id'])+','+str(x['cap'])+','+str(x['type_mask'])+');'
code=r"""
#include <cassert>
#include <cstdint>
#include <vector>
using uint32=unsigned;using int32=int;using uint16=unsigned short;using SpellCastResult=int;
constexpr unsigned SPELL_CAST_OK=0,SPELL_FAILED_HIGHLEVEL=1,SPELL_FAILED_BAD_TARGETS=2,SPELLFAMILY_WARLOCK=5,SPELL_AURA_MOD_POSSESS=2,SPELL_AURA_MOD_CHARM=6,SPELL_AURA_MOD_POSSESS_PET=128,SPELL_AURA_AOE_CHARM=177,ALLSPELLHOOK_ON_SPELL_CHECK_CAST=1;
struct Unit{unsigned level=40,mask=1;bool player=false,area=true;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetLevel()const{return level;}unsigned GetCreatureTypeMask()const{return mask;}bool IsCreature()const{return !player;}bool IsVehicle()const{return false;}bool IsMounted()const{return false;}unsigned GetCharmerGUID()const{return 0;}bool IsPlayer()const{return player;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct SpellInfo{unsigned Id=2908,MaxTargetLevel=40,TargetCreatureType=3,SpellFamilyName=0;struct Effect{unsigned ApplyAuraName=91;}Effects[3];unsigned GetCategory()const{return 0;}bool CheckTargetCreatureType(Unit const*)const;};
@TYPE@
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id==2908||id==8955||id==9901||id==26995?2908:id;}}manager;auto*sSpellMgr=&manager;
struct Spell{Unit*caster;SpellInfo*info;struct Targets{Unit*target;Unit*GetUnitTarget(){return target;}}m_targets;Unit*GetCaster(){return caster;}SpellInfo const*GetSpellInfo(){return info;}int CalculateSpellDamage(unsigned,Unit const*)const{return 40;}bool NativeLevelGate(Unit const*target,unsigned eff)const{auto*m_spellInfo=info;@GATE@ return true;}};
struct AllSpellScript{AllSpellScript(char const*,std::vector<uint16>){}virtual void OnSpellCheckCast(Spell*,bool,SpellCastResult&){}};
@PROPOSAL@
void Run(unsigned id,unsigned cap,unsigned mask){Unit owner,target;owner.player=true;target.level=cap;SpellInfo info;info.Id=id;info.MaxTargetLevel=cap;info.TargetCreatureType=mask;Spell spell{&owner,&info,{&target}};area52_soothe_level_cap script;for(unsigned creatureMask:{1u,2u}){target.mask=creatureMask;for(unsigned level:{cap-1,cap,cap+1}){target.level=level;assert(info.CheckTargetCreatureType(&target));assert(spell.NativeLevelGate(&target,0));int result=0;script.OnSpellCheckCast(&spell,true,result);assert(result==(level>cap?1:0));}}target.level=cap+1;target.mask=4;assert(!info.CheckTargetCreatureType(&target));int result=0;script.OnSpellCheckCast(&spell,true,result);assert(result==0);target.mask=1;owner.area=false;script.OnSpellCheckCast(&spell,true,result);assert(result==0);owner.area=true;owner.player=false;script.OnSpellCheckCast(&spell,true,result);assert(result==0);owner.player=true;info.Id=467;script.OnSpellCheckCast(&spell,true,result);assert(result==0);info.Id=id;info.MaxTargetLevel=0;script.OnSpellCheckCast(&spell,true,result);assert(result==0);info.MaxTargetLevel=cap;result=2;script.OnSpellCheckCast(&spell,true,result);assert(result==2);result=0;spell.m_targets.target=nullptr;script.OnSpellCheckCast(&spell,true,result);assert(result==0);script.OnSpellCheckCast(nullptr,true,result);assert(result==0);}
int main(){@CASES@}
""".replace('@TYPE@',typecheck).replace('@GATE@',gate).replace('@PROPOSAL@',proposal).replace('@CASES@',setup)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual production narrow Soothe hook all4actualCloudrankcaps40/55/70/85 below/equal/above, native Beast/Dragonkin target masks, wrongtype unchanged, otherrealm/NPCcaster/unrelated/zero-limit/missingtarget/priorfailure preserved. Current native effect-level switch accepts aura91 above cap; target admission and full cast trace retained separately. Native constructor/one registration and actual Spell::CheckCast callback order structurally checked. ScriptMgr registry execution and final native build separate; no standalone VERIFIED claim.')
