
from pathlib import Path
import json,os,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
eff=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/SpellInfo.h').read_text()+(R/'src/server/game/Spells/SpellDefines.h').read_text()
native=block(eff,'void AuraEffect::HandlePeriodicTriggerSpellWithValueAuraTick(');needs=block(info,'bool SpellInfo::NeedsToBeTriggeredByCaster(');channel=block(info,'bool SpellInfo::IsChannelCategorySpell(')
records=json.loads((T/'dependency-records.json').read_text());q=json.loads((T/'queue.json').read_text());row=next(r for r in q if r['key']=='ability:3203');assert len(row['all_ranks'])==9
for id in row['all_ranks']:assert records[str(id)]['fields'][97]==227 and records[str(id)]['fields'][118]==58381
assert records['58381']['fields'][86]==77
names=set(re.findall(r'\b(?:TARGET|SPELLVALUE|TRIGGERED)_[A-Z0-9_]+',native+needs+channel));constants=[]
for name in names:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)
 if name in ['TARGET_FLAG_UNIT_MASK','TRIGGERED_FULL_MASK']:continue
 if m:constants.append('constexpr unsigned '+name+'='+m[1]+';')
 else:
  body=next((match.group(0)+';' for match in re.finditer(r'\benum(?: class)?\s+\w+(?:\s*:\s*\w+)?\s*\{[^}]*\}',defs) if re.search(r'\b'+name+r'\b',match.group(0))),None)
  assert body,name
  if body not in constants:constants.append(body)

code=r"""
#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <map>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using SpellEffIndex=int;
constexpr unsigned MAX_SPELL_EFFECTS=3,TARGET_FLAG_UNIT_MASK=2,TRIGGERED_FULL_MASK=0xffffffff;
@CONSTANTS@
#define LOG_DEBUG(...)
struct Unit;struct SpellInfo;struct AuraEffect;struct Creature{};
struct Target{unsigned id=0;unsigned GetTarget()const{return id;}unsigned GetCheckType()const{return 0;}unsigned GetSelectionCategory()const{return id==77?TARGET_SELECT_CATEGORY_CHANNEL:0;}};
struct SpellEffectInfo{unsigned TriggerSpell=0;Target TargetA,TargetB;bool IsEffect()const{return true;}unsigned GetProvidedTargetMask()const{return TargetA.id==77?2:0;}};
struct SpellInfo{unsigned Id=0;bool channeled=false;std::array<SpellEffectInfo,3>Effects;bool NeedsExplicitUnitTarget()const{return false;}bool IsChanneled()const{return channeled;}bool NeedsToBeTriggeredByCaster(SpellInfo const*,uint8)const;bool IsChannelCategorySpell()const;};
@NEEDS@
@CHANNEL@
struct SpellCastTargets{Unit*target=nullptr;int dst=0,guid=0;void SetUnitTarget(Unit*p){target=p;}void SetDstChannel(int n){dst=n;}void SetObjectTargetChannel(int n){guid=n;}};
struct CustomSpellValues{int amount=0;void AddSpellMod(unsigned,int n){amount=n;}};
struct Unit{unsigned calls=0,spell=0;int amount=0,dst=0,guid=0;Unit*target=nullptr;Unit*ToPlayer(){return this;}Creature*ToCreature(){return nullptr;}bool IsAlive(){return true;}bool HealthBelowPct(int){return false;}bool HasSpell(unsigned){return true;}void RemoveAurasDueToSpell(unsigned,int){}void CastCustomSpell(Unit*,unsigned,int*,int*,void*,bool,void*,AuraEffect const*){}
void CastSpell(SpellCastTargets const&t,SpellInfo const*i,CustomSpellValues*v,unsigned,void*,AuraEffect const*){++calls;spell=i->Id;amount=v->amount;target=t.target;dst=t.dst;guid=t.guid;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p!=nullptr;}}
struct Manager{SpellInfo*row=nullptr;SpellInfo const*GetSpellInfo(unsigned id){return row&&row->Id==id?row:nullptr;}}manager,*sSpellMgr=&manager;
struct Scripts{void OnDummyEffect(Unit*,unsigned,int,Creature*){}}scripts,*sScriptMgr=&scripts;
struct AuraEffect{unsigned id=15407;int m_effIndex=2,amount=100;SpellInfo info,*m_spellInfo=&info;struct Channel{int spellDst=44,channelGUID=77;}data,*m_channelData=&data;unsigned GetId()const{return id;}unsigned GetEffIndex()const{return m_effIndex;}int GetAmount()const{return amount;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}int GetCasterGUID()const{return 1;}void HandlePeriodicTriggerSpellWithValueAuraTick(Unit*,Unit*)const;};
@NATIVE@
int main(){static SpellInfo child;child.Id=58381;child.Effects[0].TargetA.id=77;manager.row=&child;
for(unsigned id:{@IDS@})for(int amount:{0,1,100,10000})for(bool channelData:{false,true}){AuraEffect aura;aura.id=id;aura.amount=amount;aura.info.Id=id;aura.info.channeled=true;aura.info.Effects[2].TriggerSpell=58381;if(!channelData)aura.m_channelData=nullptr;Unit caster,target;
aura.HandlePeriodicTriggerSpellWithValueAuraTick(&target,&caster);assert(caster.calls==1&&!target.calls&&caster.target==&target&&caster.spell==58381&&caster.amount==amount&&caster.dst==(channelData?44:0)&&caster.guid==(channelData?77:0));aura.HandlePeriodicTriggerSpellWithValueAuraTick(&target,nullptr);assert(!target.calls&&caster.calls==1);manager.row=nullptr;aura.HandlePeriodicTriggerSpellWithValueAuraTick(&target,&caster);assert(caster.calls==1&&!target.calls);manager.row=&child;
}}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@NEEDS@',needs).replace('@CHANNEL@',channel).replace('@NATIVE@',native).replace('@IDS@',','.join(str(i)+'u' for i in row['all_ranks']))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native MindFlay periodic-with-value tick, NeedsToBeTriggeredByCaster and IsChannelCategorySpell:all9ranks route58381fromoriginalcaster atenemy, amount forwarded once/channel destination+GUID preserved, missingcaster/helper rejects. Actual target77unit/channel metadata asserted; target-object mask lookup and cast transport adapted.')
