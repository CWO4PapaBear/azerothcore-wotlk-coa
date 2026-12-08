from pathlib import Path
import json,re,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent;r=json.loads((ROOT/'apps/coa-tests/area52_locust_data/records.json').read_text())
s=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text()
method=s.split('bool SpellMgr::CanSpellTriggerProcOnEvent(',1)[1].split('\nSpellBonusEntry const* SpellMgr::GetSpellBonusData',1)[0]
h=(ROOT/'src/server/game/Spells/SpellMgr.h').read_text()
enums='\n'.join(re.search(r'enum '+name+r'\s*\{.*?\};',h,re.S).group(0) for name in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])
stub=r'''
#include <cassert>
#include <vector>
#include <map>
using uint32=unsigned;
struct flag96{uint32 a,b,c;};
enum{BASE_ATTACK=0,SPELLFAMILY_PALADIN=10};
struct SpellInfo{uint32 Id=0,SpellFamilyName=9,ManaCost=0,ManaCostPercentage=0;flag96 flags;bool IsAffected(uint32 family,flag96 m)const{return (!family||family==SpellFamilyName)&&(!(m.a||m.b||m.c)||(flags.a&m.a)||(flags.b&m.b)||(flags.c&m.c));}};
struct Player{bool IsValidAttackTarget(Player*){return true;}float GetExactDist(Player*){return 30;}bool MatchesSpellInteraction(unsigned,unsigned)const{return false;}std::vector<unsigned> origins;Player* ToPlayer(){return this;}Player const* ToPlayer()const{return this;}bool isHonorOrXPTarget(Player*){return true;}std::vector<unsigned> GetSpellInteractionOrigins(unsigned)const{return origins;}};
namespace AscensionMysticEnchant{bool DefiasPistolProcEligible(Player const*,unsigned){return false;}}
namespace AscensionFreePick{bool Enabled(){return true;}bool Applies(Player const* p){return p!=nullptr;}}
using Unit=Player;constexpr unsigned SPELL_SCHOOL_MASK_MAGIC=126,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0;struct DamageInfo{unsigned GetSchoolMask()const{return 126;}unsigned GetDamageType()const{return 1;}unsigned GetDamage()const{return 100;}unsigned GetAttackType()const{return 0;}};
struct ProcEventInfo{Player* actor;SpellInfo* spell;unsigned type=256,phase=2,hit=1;Player* GetActor(){return actor;}Player* GetActionTarget(){return nullptr;}DamageInfo const* GetDamageInfo(){return nullptr;}unsigned GetTypeMask(){return type;}SpellInfo const* GetSpellInfo(){return spell;}unsigned GetSchoolMask(){return 1;}unsigned GetSpellTypeMask(){return 1;}unsigned GetSpellPhaseMask(){return phase;}unsigned GetHitMask(){return hit;}};
struct SpellProcEntry{unsigned ProcFlags=320,AttributesMask=0,SchoolMask=0,SpellFamilyName=9;flag96 SpellFamilyMask;unsigned SpellTypeMask=0,SpellPhaseMask=2,HitMask=0;};
struct SpellMgr{std::map<unsigned,SpellInfo> spells;SpellProcEntry const* GetSpellProcEntry(unsigned)const{return nullptr;}SpellInfo const* GetSpellInfo(unsigned id)const{auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}
'''
cases=[]
for sid in [75,56641,3044,19434,2643,53351]:
 d=r[str(sid)];flags=','.join(str(d[f'SpellFamilyFlags[{i}]']) for i in range(3))
 cases.append('m.spells.emplace('+str(sid)+',SpellInfo{'+str(sid)+',9,0,0,{'+flags+'}});')
master=r['34506'];mask=','.join(str(master[f'EffectSpellClassMask[{i}]']) for i in range(3))
assert all(r[str(s)]['ProcChance']==15 and r[str(s)]['ProcFlags']==320 for s in [34506,34507,34508])
tests='int main(){SpellMgr m;'+''.join(cases)+'Player actor;ProcEventInfo e{&actor,&m.spells.at(56641)};SpellProcEntry p;p.SpellFamilyMask={'+mask+'};'
tests+=r'''
for(auto& [id,info]:m.spells){e.spell=&info;e.type=id==75?64:256;e.phase=2;for(unsigned hit:{1u,2u,1024u}){e.hit=hit;assert(m.CanSpellTriggerProcOnEvent(p,e));}for(unsigned hit:{4u,8u,256u}){e.hit=hit;assert(!m.CanSpellTriggerProcOnEvent(p,e));}e.hit=1;e.phase=1;assert(!m.CanSpellTriggerProcOnEvent(p,e));e.phase=2;for(unsigned type:{4u,16u,262144u}){e.type=type;assert(!m.CanSpellTriggerProcOnEvent(p,e));}}
p.SpellFamilyMask={1,1,0};e.spell=&m.spells.at(56641);e.type=256;e.phase=2;e.hit=1;assert(m.CanSpellTriggerProcOnEvent(p,e));SpellInfo replacement{999,8,0,0,{0,0,0}};e.spell=&replacement;assert(!m.CanSpellTriggerProcOnEvent(p,e));actor.origins={56641};assert(m.CanSpellTriggerProcOnEvent(p,e));actor.origins.clear();assert(!m.CanSpellTriggerProcOnEvent(p,e));
p.SpellFamilyMask={137216,8388609,1};p.HitMask=2;for(unsigned id:{56641u,3044u,19434u,2643u,53351u}){e.spell=&m.spells.at(id);e.hit=1;assert(!m.CanSpellTriggerProcOnEvent(p,e));e.hit=2;assert(m.CanSpellTriggerProcOnEvent(p,e));}}
'''
tests=tests.rsplit('}',1)[0]+r'''
p.ProcFlags=65536;p.SpellFamilyName=7;p.SpellFamilyMask={5,0,524288};p.HitMask=0;
for(flag96 flags:std::vector<flag96>{{1,0,0},{4,0,0},{0,0,524288}}){SpellInfo magic{777,7,0,0,flags};e.spell=&magic;e.type=65536;e.phase=2;e.hit=1;assert(m.CanSpellTriggerProcOnEvent(p,e));e.hit=2;assert(m.CanSpellTriggerProcOnEvent(p,e));e.type=262144;assert(!m.CanSpellTriggerProcOnEvent(p,e));magic.SpellFamilyName=9;e.type=65536;assert(!m.CanSpellTriggerProcOnEvent(p,e));}
}
'''
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text(stub.replace('struct SpellMgr{',enums+'\nstruct SpellMgr{')+'bool CanSpellTriggerProcOnEvent('+method+'};'+tests)
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS complete native proc eligibility method with native enum definitions: Master Tactician direct ranged hits/crit/absorb accepted, miss/resist/immune/melee/periodic/cast phase rejected; Wild Quiver Steady and authorized replacement inheritance; Piercing named shots require crit. Actor origin resolver and full aura dispatch remain adapter boundaries.')
