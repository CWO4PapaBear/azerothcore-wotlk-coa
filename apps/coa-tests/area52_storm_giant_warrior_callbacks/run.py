
from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE']);source=(root/'src/server/scripts/Spells/spell_warrior.cpp').read_text()
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
native='\n'.join(block(source,'class '+name)+';' for name in ['spell_warr_slam','spell_warr_overpower','spell_warr_intimidating_shout'])
constants={name:int(re.search(r'\b'+name+r'\s*=\s*(\d+)',source)[1]) for name in set(re.findall(r'\bSPELL_WARRIOR_\w+',native))}
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ids=next(row['all_ranks'] for row in queue if row['root']==1464);cases=[]
for spell in ids:
 r=records[str(spell)]['fields'];assert r[71]==3 and r[74]==1;cases.append(f'Slam({spell},{r[80]+r[74]});Slam({spell},{r[80]+r[74]+37});')
limit=records['5246']['fields'][212];assert limit==5
bindings=(scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text();assert '-1464\tspell_warr_slam' in bindings and '7384\tspell_warr_overpower' in bindings and '5246\tspell_warr_intimidating_shout' in bindings
code=r'''
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <list>
#include <set>
using uint32=std::uint32_t;using SpellEffIndex=int;using SpellMissInfo=int;
constexpr int SPELL_MISS_NONE=0,SPELLVALUE_BASE_POINT0=0,TRIGGERED_FULL_MASK=1,EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,SPELL_EFFECT_DUMMY=3,SPELL_EFFECT_ANY=0,UNIT_STATE_CASTING=1,TARGET_UNIT_SRC_AREA_ENEMY=15;
@CONSTANTS@
#define PrepareSpellScript(...) public:
#define BeforeSpellHitFn(...) 0
#define SpellEffectFn(...) 0
#define SpellObjectAreaTargetSelectFn(...) 0
struct Hook{void operator+=(int){}};
struct SpellInfo{uint32 Id=0,root=1464,MaxAffectedTargets=5;SpellInfo const* GetFirstRankSpell()const{static SpellInfo first;first.Id=root;return &first;}};
struct Manager{uint32 GetSpellTwinFor(uint32 original,uint32 source){assert(original==50783&&source==1464);return original;}}manager,*sSpellMgr=&manager;
struct WorldObject{};
struct Unit:WorldObject{bool player=true,casting=false;int casts=0,misses=0,value=0,miss=0;uint32 spell=0,original=0;Unit* hit=nullptr;std::set<uint32> auras;bool HasAuraOrTwin(uint32 id){return auras.count(id);}bool HasUnitState(int){return casting;}uint32 GetGUID(){return 17;}void SendSpellMiss(Unit* target,uint32 id,int result){++misses;hit=target;spell=id;miss=result;}void CastCustomSpell(uint32 id,int,int amount,Unit* target,int){++casts;spell=id;value=amount;hit=target;}void CastSpell(Unit* target,uint32 id,bool,int,int,uint32 owner){++casts;spell=id;hit=target;original=owner;}};using Player=Unit;
struct SpellScript{virtual ~SpellScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit* caster=nullptr;Unit* target=nullptr;WorldObject* primary=nullptr;SpellInfo info;int amount=0;bool missing=false;Hook BeforeHit,OnEffectHitTarget,OnObjectAreaTargetSelect;Unit* GetCaster(){return caster;}Unit* GetHitUnit(){return target;}Player* GetHitPlayer(){return target&&target->player?target:nullptr;}WorldObject* GetExplTargetWorldObject(){return primary;}SpellInfo const* GetSpellInfo(){return &info;}int GetEffectValue(){return amount;}bool ValidateSpellInfo(std::initializer_list<uint32> ids){assert(ids.size()>0);return !missing;}};
@NATIVE@
void Slam(uint32 id,int base){Unit caster,target;spell_warr_slam script;script.caster=&caster;script.target=&target;script.amount=base;script.info.Id=id;assert(script.Validate(&script.info));script.missing=true;assert(!script.Validate(&script.info));script.HandleDummy(0);assert(caster.casts==1&&caster.spell==50783&&caster.value==base&&caster.hit==&target);script.SendMiss(0);assert(caster.misses==0);script.SendMiss(2);assert(caster.misses==1&&caster.spell==50783&&caster.miss==2);script.target=nullptr;script.HandleDummy(0);script.SendMiss(2);assert(caster.casts==1&&caster.misses==1);script.caster=nullptr;script.SendMiss(2);}
int main(){@CASES@
Unit caster,target;spell_warr_overpower overpower;overpower.caster=&caster;overpower.target=&target;assert(overpower.Validate(nullptr));overpower.missing=true;assert(!overpower.Validate(nullptr));overpower.HandleEffect(0);assert(target.casts==0);
for(uint32 rank:{46859u,46860u}){caster.auras={rank};target.casting=true;int before=target.casts;overpower.HandleEffect(0);assert(target.casts==before+1&&target.hit==&target&&target.original==17&&target.spell==(rank==46859?64849u:64850u));target.casting=false;overpower.HandleEffect(0);assert(target.casts==before+1);target.casting=true;target.player=false;overpower.HandleEffect(0);assert(target.casts==before+1);target.player=true;overpower.target=nullptr;overpower.HandleEffect(0);assert(target.casts==before+1);overpower.target=&target;}
spell_warr_intimidating_shout shout;WorldObject primary;shout.primary=&primary;shout.info.MaxAffectedTargets=@LIMIT@;std::list<WorldObject*> targets;shout.FilterTargets(targets);assert(targets.empty());targets={&primary};shout.FilterTargets(targets);assert(targets.empty());WorldObject others[8];targets={&primary};for(auto& other:others)targets.push_back(&other);shout.FilterTargets(targets);assert(targets.size()==@LIMIT@);for(auto* object:targets)assert(object!=&primary);targets={&others[0],&others[1]};shout.FilterTargets(targets);assert(targets.size()==2);
}
'''.replace('@CONSTANTS@',''.join('constexpr uint32 '+name+'='+str(value)+';\n' for name,value in constants.items())).replace('@NATIVE@',native).replace('@CASES@',''.join(cases)).replace('@LIMIT@',str(limit))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native selected Slam/Overpower/IntimidatingShout callbacks and registration compilation:allnormalSlamranks rawbase and modified-effect-value forwarding/helper/miss/nulltarget,Overpower baseline noextra and optional UnrelentingAssault playercasting filters/originalcaster,Shout excludesprimary and caps5secondary. Actual twin service for normalSlam canonicalroot is adapted; StormSlam has separate ThunderSlam coverage. Native Slam CalcValue level scaling is a separate gate(first5ranks have nonzero scaling); finalweapon damage/dodgeactivation/fear application/targetscan remain separate gates.')
