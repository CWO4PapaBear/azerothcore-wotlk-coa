from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,marker):
 a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();a=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
native=method(a,'void AuraEffect::HandlePeriodicTriggerSpellAuraTick(');tail=native[native.index('    // Reget trigger spell proto'):]
rows=json.loads(Path(__file__).with_name('missile-channel-records.json').read_text());assert len(rows)==13
cases=[]
for row in rows:
 p=row['parent']['data']['record'];c=row['child']['record'];assert p[96]==23 and p[99]==800 and p[117]==c[0] and c[71]==2 and c[86]==77
 cases.append(f'Run({p[0]},{c[0]});')
code=r'''
#include <cassert>
#include <cstdint>
using uint8=std::uint8_t;using uint32=std::uint32_t;using TriggerCastFlags=int;
constexpr int MAX_SPELL_EFFECTS=3,TARGET_CHECK_ENTRY=1,TARGET_UNIT_CASTER=1,TARGET_DEST_CASTER=18,TARGET_FLAG_UNIT_MASK=2,TARGET_SELECT_CATEGORY_CHANNEL=1,TRIGGERED_FULL_MASK=255,TRIGGERED_IGNORE_POWER_AND_REAGENT_COST=4;
#define LOG_DEBUG(...) ((void)0)
struct Target{int id=0;int GetCheckType()const{return 0;}int GetTarget()const{return id;}int GetSelectionCategory()const{return id==77?1:0;}};
struct Effect{Target TargetA,TargetB;bool active=false;bool IsEffect()const{return active;}int GetProvidedTargetMask()const{return TargetA.id==77?2:0;}};
struct SpellInfo{uint32 Id=0;bool channel=false;Effect Effects[3];bool NeedsExplicitUnitTarget()const{return Effects[0].TargetA.id==6;}bool IsChanneled()const{return channel;}bool NeedsToBeTriggeredByCaster(SpellInfo const*,uint8)const;bool IsChannelCategorySpell()const;};
struct Unit;struct SpellCastTargets{Unit* target=nullptr;int dst=0,guid=0;void SetUnitTarget(Unit* u){target=u;}void SetDstChannel(int v){dst=v;}void SetObjectTargetChannel(int v){guid=v;}};
struct AuraEffect;struct Unit{int casts=0,flags=0,dst=0,guid=0;uint32 spell=0;Unit* target=nullptr;void CastSpell(SpellCastTargets t,SpellInfo const* i,void*,int f,void*,AuraEffect const*){++casts;spell=i->Id;flags=f;dst=t.dst;guid=t.guid;target=t.target;}};
struct Manager{SpellInfo const* child=nullptr;SpellInfo const* GetSpellInfo(uint32 id){return child&&child->Id==id?child:nullptr;}}manager;Manager* sSpellMgr=&manager;
struct Channel{int spellDst=9,channelGUID=42;};
struct AuraEffect{SpellInfo const* m_spellInfo;Channel* m_channelData;int GetEffIndex()const{return 1;}uint32 GetId()const{return m_spellInfo->Id;}SpellInfo const* GetSpellInfo()const{return m_spellInfo;}void Tick(Unit*,Unit*,uint32)const;};
@METHODS@
void AuraEffect::Tick(Unit* target,Unit* caster,uint32 triggerSpellId)const{SpellInfo const* triggeredSpellInfo=nullptr;
@TAIL@
void Run(uint32 parentId,uint32 childId){SpellInfo parent,child;parent.Id=parentId;parent.channel=true;child.Id=childId;child.Effects[0].active=true;child.Effects[0].TargetA.id=77;manager.child=&child;Unit caster,target;Channel channel;AuraEffect aura{&parent,&channel};assert(child.NeedsToBeTriggeredByCaster(&parent,1)&&child.IsChannelCategorySpell());aura.Tick(&target,&caster,childId);assert(caster.casts==1&&target.casts==0&&caster.target==&target&&caster.spell==childId&&caster.dst==9&&caster.guid==42&&(caster.flags&TRIGGERED_IGNORE_POWER_AND_REAGENT_COST));aura.Tick(&target,nullptr,childId);assert(target.casts==0);manager.child=nullptr;aura.Tick(&target,&caster,childId);assert(caster.casts==1);}
int main(){@CASES@ SpellInfo parent,child;parent.Id=954523;child.Id=954569;child.Effects[0].active=true;child.Effects[0].TargetA.id=6;manager.child=&child;Unit caster,target;AuraEffect aura{&parent,nullptr};aura.Tick(&target,&caster,954569);assert(caster.casts==1&&target.casts==0&&caster.spell==954569&&caster.target==&target&&caster.dst==0&&caster.guid==0);}
'''.replace('@METHODS@',method(s,'bool SpellInfo::NeedsToBeTriggeredByCaster(')+'\n'+method(s,'bool SpellInfo::IsChannelCategorySpell(')).replace('@TAIL@',tail).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS13 raw ArcaneMissiles channel-child mappings/800ms amplitude plus full native actor and channel classifiers and generic periodic dispatch tail: original caster, saved channel destination/target, triggered resource-free children, missingcaster/missingchild guards. Native target metadata and IsChanneled represented by scoped adapters; channel duration/cancellation and parent power formula remain separate.')
