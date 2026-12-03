from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
 a=aura.index('        case FORM_SPIRITOFREDEMPTION:');b=aura.index('        case FORM_SHADOW:',a);branch=aura[a:b]
 info=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text();predicate=extract(info,'static bool Area52SpiritHealing(')
 records=json.loads((Path(__file__).parent/'spirit-heal-records.json').read_text())['records']
 actual=[]
 for id in [33076,41635,41637,33110,48112,48113,48110,48111,64843,64844,47757,47750,52986,52983,52987,52984,52988,52985,15237,23455]:
  r=records[str(id)]['record'];assert (r[208],r[225])==((0,1) if id==41637 else (6,2))
  effects=','.join('{%d,%d,%d}'%(r[71+i],r[95+i],r[116+i]) for i in range(3))
  actual.append('manager.spells[%d]={%d,%d,%d,true,{%s}};'%(id,id,r[208],r[225],effects))
 actual.extend('assert(Area52SpiritHealing(manager.GetSpellInfo(%d),&p));'%id for id in [33076,48112,48113,64843,47757,52986,52987,52988,23455])
 actual.append('assert(!Area52SpiritHealing(manager.GetSpellInfo(15237),&p));')
 code=r'''
#include <algorithm>
#include <cassert>
#include <map>
#include <set>
#include <vector>
using uint32=unsigned;
constexpr unsigned FORM_SPIRITOFREDEMPTION=32,UNIT_STATE_ROOT=1,UNIT_FLAG_PACIFIED=2,SPELLFAMILY_PRIEST=6,SPELL_SCHOOL_MASK_HOLY=2;
constexpr unsigned SPELL_EFFECT_HEAL=10,SPELL_EFFECT_HEAL_PCT=136,SPELL_EFFECT_HEAL_MAX_HEALTH=67,SPELL_AURA_PERIODIC_HEAL=8;
struct SpellEffectInfo{unsigned Effect=0,aura=0,TriggerSpell=0;bool IsEffect(unsigned v)const{return Effect==v;}bool IsAura(unsigned v)const{return Effect&&aura==v;}};
struct SpellInfo{unsigned Id=1,SpellFamilyName=6,school=2;bool positive=true;std::vector<SpellEffectInfo> effects;bool IsPositive()const{return positive;}unsigned GetSchoolMask()const{return school;}unsigned GetRank()const{return 1;}auto const& GetEffects()const{return effects;}};
struct Player{bool freepick=true,root=false,pacify=false,externalRoot=false,externalPacify=false;unsigned stops=0;std::vector<unsigned> origins;Player* ToPlayer(){return this;}void SetControlled(bool apply,unsigned){root=apply||externalRoot;}void SetUnitFlag(unsigned){pacify=true;}void RemoveUnitFlag(unsigned){pacify=false;}bool HasPacifyAura(){return externalPacify;}bool HasPacifySilenceAura(){return false;}void AttackStop(){++stops;}bool friendly=true;bool MatchesSpellInteraction(unsigned id,unsigned root)const{return id==root;}bool IsFriendlyTo(Player const*)const{return friendly;}auto GetSpellInteractionOrigins(unsigned)const{return origins;}};
using Unit=Player;struct Spell{struct Targets{Unit* target=nullptr;Unit* GetUnitTarget()const{return target;}}m_targets;};
namespace AscensionFreePick{bool Applies(Player* p){return p&&p->freepick;}}
struct Manager{unsigned GetSpellWithRank(unsigned id,unsigned){return id;}std::map<unsigned,SpellInfo> spells;SpellInfo const* GetSpellInfo(unsigned id){auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}}manager;
auto sSpellMgr=&manager;
@PREDICATE@
struct Script{unsigned id=27727;unsigned GetId(){return id;}std::pair<unsigned,unsigned> form(Player* target,bool apply){unsigned spellId=0,spellId2=0;switch(32){
@BRANCH@
}return {spellId,spellId2};}};
int main(){
 Player p;Script s;assert(s.form(&p,true)==std::pair(0u,0u));assert(p.root&&p.pacify&&p.stops==1);
 assert(s.form(&p,false)==std::pair(0u,0u));assert(!p.root&&!p.pacify);
 p.externalRoot=true;p.externalPacify=true;s.form(&p,true);s.form(&p,false);assert(p.root&&p.pacify);
 s.id=27827;assert(s.form(&p,true)==std::pair(27792u,27795u));s.id=27727;p.freepick=false;assert(s.form(&p,true)==std::pair(27792u,27795u));
 SpellInfo heal;heal.effects={{SPELL_EFFECT_HEAL,0,0}};assert(Area52SpiritHealing(&heal,&p));
 heal.effects={{6,SPELL_AURA_PERIODIC_HEAL,0}};assert(Area52SpiritHealing(&heal,&p));
 heal.effects={{6,0,0}};assert(!Area52SpiritHealing(&heal,&p));
 heal.effects={{SPELL_EFFECT_HEAL,0,0}};heal.positive=false;assert(!Area52SpiritHealing(&heal,&p));heal.positive=true;
 heal.SpellFamilyName=10;assert(!Area52SpiritHealing(&heal,&p));heal.SpellFamilyName=6;heal.school=4;assert(!Area52SpiritHealing(&heal,&p));heal.school=2;
 manager.spells[1]=heal;SpellInfo trigger{2,6,2,true,{{6,42,1}}};assert(Area52SpiritHealing(&trigger,&p));
 trigger.effects={{6,42,3}};manager.spells[3]={3,6,2,true,{{6,42,2}}};manager.spells[2]=trigger;assert(!Area52SpiritHealing(&trigger,&p));
 trigger.effects={{6,42,999}};assert(!Area52SpiritHealing(&trigger,&p));
 heal.Id=9;heal.SpellFamilyName=99;p.origins={1};assert(Area52SpiritHealing(&heal,&p));p.origins.clear();assert(!Area52SpiritHealing(&heal,&p));assert(!Area52SpiritHealing(nullptr,&p));
 @ACTUAL@
 SpellInfo penance;penance.Id=47540;penance.positive=false;Spell cast;cast.m_targets.target=&p;manager.spells[47757]={47757,6,2,true,{{SPELL_EFFECT_HEAL,0,0}}};
 assert(!Area52SpiritHealing(&penance,&p));assert(Area52SpiritHealing(&penance,&p,&cast));p.friendly=false;assert(!Area52SpiritHealing(&penance,&p,&cast));p.friendly=true;cast.m_targets.target=nullptr;assert(!Area52SpiritHealing(&penance,&p,&cast));
}
'''.replace('@PREDICATE@',predicate).replace('@BRANCH@',branch).replace('@ACTUAL@','\n'.join(actual))
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS production form dispatch fragment avoids stock death helpers on apply/removal; external root/pacify preserved; positive PriestHoly direct/periodic/trigger healing eligibility with replacement, missing/cyclic/negative/wrong-school controls. Mocked form state APIs, not full aura engine.')
if __name__=='__main__':main()
