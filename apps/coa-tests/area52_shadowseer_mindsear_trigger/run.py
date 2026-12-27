
from pathlib import Path
import json,os,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
eff=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/SpellInfo.h').read_text()+(R/'src/server/game/Spells/SpellDefines.h').read_text()
method=block(eff,'void AuraEffect::HandlePeriodicTriggerSpellAuraTick(');tail=method[method.index('    // Reget trigger spell proto'):];gate=block(method,'    if (caster && AscensionFreePick::Applies(caster->ToPlayer()) &&') if 'sSpellMgr->GetFirstSpellInChain(GetId()) == 48045' in method else ''
needs=block(info,'bool SpellInfo::NeedsToBeTriggeredByCaster(');channel=block(info,'bool SpellInfo::IsChannelCategorySpell(')
records=json.loads((T/'dependency-records.json').read_text());q=json.loads((T/'queue.json').read_text());row=next(r for r in q if r['key']=='ability:354');assert len(row['all_ranks'])==7
cases=[]
for id in row['all_ranks']:
 r=records[str(id)]['fields'];assert r[95:98]==[23,23,23] and r[117:119]==[977851,273751]
 for slot in range(3):
  child=r[116+slot];c=records[str(child)]['fields'];cases.append('Run('+','.join(map(str,[id,slot,child,c[86],c[89]]))+');')
names=set(re.findall(r'\b(?:TARGET|SPELLVALUE|TRIGGERED)_[A-Z0-9_]+',tail+needs+channel));constants=[]
for name in names:
 if name in ['TARGET_FLAG_UNIT_MASK','TRIGGERED_FULL_MASK']:continue
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)
 if m:constants.append('constexpr unsigned '+name+'='+m[1]+';')
 else:
  body=next((match.group(0)+';' for match in re.finditer(r'\benum(?: class)?\s+\w+(?:\s*:\s*\w+)?\s*\{[^}]*\}',defs) if re.search(r'\b'+name+r'\b',match.group(0))),None);assert body,name
  if body not in constants:constants.append(body)
code=r"""
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <set>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using SpellEffIndex=int;using TriggerCastFlags=unsigned;
constexpr unsigned EFFECT_1=1,EFFECT_2=2,MAX_SPELL_EFFECTS=3,TARGET_FLAG_UNIT_MASK=2,TRIGGERED_FULL_MASK=0xffffffff;
@CONSTANTS@
#define LOG_DEBUG(...)
struct Unit;struct SpellInfo;struct AuraEffect;
struct Target{unsigned id=0;unsigned GetTarget()const{return id;}unsigned GetCheckType()const{return 0;}unsigned GetSelectionCategory()const{return id==77||id==76?TARGET_SELECT_CATEGORY_CHANNEL:0;}};
struct SpellEffectInfo{unsigned TriggerSpell=0;Target TargetA,TargetB;bool IsEffect()const{return true;}unsigned GetProvidedTargetMask()const{return TargetA.id==77||TargetA.id==6||TargetB.id==16?2:0;}};
struct SpellInfo{unsigned Id=0;bool channeled=false;std::array<SpellEffectInfo,3>Effects;bool NeedsExplicitUnitTarget()const{return Effects[0].TargetA.id==6;}bool IsChanneled()const{return channeled;}bool NeedsToBeTriggeredByCaster(SpellInfo const*,uint8)const;bool IsChannelCategorySpell()const;};
@NEEDS@
@CHANNEL@
struct SpellCastTargets{Unit*target=nullptr;int dst=0,guid=0;void SetUnitTarget(Unit*p){target=p;}void SetDstChannel(int n){dst=n;}void SetObjectTargetChannel(int n){guid=n;}};
struct Unit{std::set<unsigned>auras;bool area=true;unsigned calls=0,spell=0;int dst=0,guid=0;Unit*target=nullptr;Unit*ToPlayer(){return this;}bool HasAura(unsigned id){return auras.contains(id);}void CastSpell(SpellCastTargets const&t,SpellInfo const*i,void*,unsigned,void*,AuraEffect const*){++calls;spell=i->Id;target=t.target;dst=t.dst;guid=t.guid;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct Manager{SpellInfo*row=nullptr;unsigned parent=0;unsigned GetFirstSpellInChain(unsigned id){return id==parent?48045:id;}SpellInfo const*GetSpellInfo(unsigned id){return row&&row->Id==id?row:nullptr;}}manager,*sSpellMgr=&manager;
struct AuraEffect{unsigned id=48045;int index=0;SpellInfo info,*m_spellInfo=&info;struct Channel{int spellDst=44,channelGUID=77;}data,*m_channelData=&data;unsigned GetId()const{return id;}unsigned GetEffIndex()const{return index;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}void Tick(Unit*,Unit*)const;};
void AuraEffect::Tick(Unit*target,Unit*caster)const{@GATE@ uint32 triggerSpellId=GetSpellInfo()->Effects[GetEffIndex()].TriggerSpell;SpellInfo const*triggeredSpellInfo=nullptr;
@TAIL@
void Run(unsigned id,int slot,unsigned childId,unsigned a,unsigned b){static SpellInfo child;child={};child.Id=childId;child.Effects[0].TargetA.id=a;child.Effects[0].TargetB.id=b;manager.row=&child;manager.parent=id;
for(bool realm:{false,true})for(bool enchant:{false,true})for(bool buff:{false,true}){AuraEffect aura;aura.id=id;aura.index=slot;aura.info.Id=id;aura.info.channeled=true;aura.info.Effects[slot].TriggerSpell=childId;Unit caster,target;caster.area=realm;if(enchant)caster.auras.insert(977826);if(buff)caster.auras.insert(273750);bool expected=!realm||slot==0||(slot==1?enchant:buff);
aura.Tick(&target,&caster);assert(caster.calls==unsigned(expected)&&!target.calls);if(expected){assert(caster.spell==childId&&caster.target==&target);assert(caster.dst==(slot==0?44:0)&&caster.guid==(slot==0?77:0));}auto prior=caster.calls;aura.Tick(&target,nullptr);assert(caster.calls==prior&&!target.calls);manager.row=nullptr;aura.Tick(&target,&caster);assert(caster.calls==prior&&!target.calls);manager.row=&child;
}}
int main(){@CASES@}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@NEEDS@',needs).replace('@CHANNEL@',channel).replace('@GATE@',gate).replace('@TAIL@',tail).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS all7MindSear ranks/21children native applicable ownership gate and generic trigger tail/NeedsCaster/Channel classifier: primaryAOE always retained,977851needs977826enchant,273751needs273750buff, allownership combinations/legacy/missingcaster/helper. Source branches for unrelated parent IDs not executed; actualtarget76channel-destination/16AOE and6explicit lookup classified by adapters, cast transport adapted.')
