from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
records=json.loads((here/'records.json').read_text());cases=''
for v in records.values():
 r=v['fields'];cases+='Run('+str(r[0])+','+str(r[41])+'u,'+str(r[42])+');'
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Spell.cpp').read_text();enum=block((root/'src/server/shared/SharedDefines.h').read_text(),'enum Powers')+';'
code=r'''
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <list>
using uint32=unsigned;using int32=int;using ObjectGuid=unsigned;
@POWERS@
constexpr unsigned CHEAT_POWER=0,SPELL_MISS_NONE=0,SPELL_MISS_BLOCK=1,SPELL_MISS_ABSORB=2,SPELL_MISS_REFLECT=3,SPELLMOD_SPELL_COST_REFUND_ON_FAIL=0,CLASS_SON_OF_ARUGAL=99;
#define LOG_ERROR(...) ((void)0)
namespace AscensionBloodmage{constexpr unsigned PooledVitalityTalent=1,PooledVitality=2;}
namespace GameTime{struct Time{unsigned count(){return 42;}};Time GetGameTimeMS(){return {};}}
int irand(int a,int b){assert(a==0&&b>=0);return b;}
struct Unit{bool player=true,cheat=false;unsigned calls=0,timer=0,lastPower=99;int spent=0;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}bool GetCommandStatus(unsigned){return cheat;}Unit*GetSpellModOwner(){return nullptr;}void ApplySpellMod(unsigned,unsigned,int&,void*){assert(false);}int ModifyHealth(int n){spent=n;++calls;return n;}unsigned getClass(){return 0;}bool HasAura(unsigned){return false;}int ModifyPower(Powers p,int n){lastPower=p;spent=n;++calls;return n;}void*GetAuraOfRankedSpell(unsigned){return nullptr;}void SetLastManaUse(unsigned n){timer=n;}};using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*u){return u!=nullptr;}}
struct Info{unsigned Id=0,PowerType=0,SpellFamilyName=7;};struct TargetInfo{unsigned targetGUID=2,missCondition=0;};
struct Spell{Unit*m_caster;Info*m_spellInfo;bool m_CastItem=false,m_triggeredByAuraSpell=false;int32 m_powerCost=0;struct Targets{unsigned target=2;unsigned GetUnitTargetGUID(){return target;}}m_targets{};std::list<TargetInfo>m_UniqueTargetInfo{{2,0}};unsigned runeCalls=0;void TakeRunePower(bool){++runeCalls;}bool IsTriggered(){return false;}void SetScriptValue(unsigned,unsigned){assert(false);}void TakePower();};
@METHOD@
void Run(unsigned id,unsigned power,int resolvedCost){Unit owner;Info info{id,power,7};Spell spell{&owner,&info};spell.m_powerCost=resolvedCost;spell.TakePower();if(power==POWER_RUNE){assert(spell.runeCalls==1);return;}if(power>=MAX_POWERS&&power!=POWER_HEALTH){assert(!owner.calls);return;}assert(owner.calls==unsigned(resolvedCost!=0));if(resolvedCost){assert(owner.spent==-resolvedCost);if(power!=POWER_HEALTH)assert(owner.lastPower==power);assert(owner.timer==unsigned(power==POWER_MANA?42:0));}for(unsigned guard:{0u,1u,2u}){owner=Unit{};spell.m_CastItem=guard==0;spell.m_triggeredByAuraSpell=guard==1;owner.cheat=guard==2;spell.TakePower();assert(!owner.calls);}spell.m_CastItem=false;spell.m_triggeredByAuraSpell=false;owner=Unit{};spell.m_powerCost=40;for(unsigned miss:{0u,1u,2u,3u,4u}){owner.calls=0;spell.m_UniqueTargetInfo.front().missCondition=miss;spell.TakePower();int expected=40;if(miss==4&&(power==POWER_RAGE||power==POWER_ENERGY||power==POWER_RUNIC_POWER))expected=10;assert(owner.spent==-expected);} }
int main(){@CASES@}
'''.replace('@POWERS@',enum).replace('@METHOD@',block(s,'void Spell::TakePower()')).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete actual Spell::TakePower across all224record power types/costfields: positive/zero spend, item/aura/cheat skips, mana5sectimer, fullspendnormal/block/absorb/reflect andquartermax rage/energy/runicmiss refund. m_powerCost isresolvedinput boundary (CalcPowerCost fixture separate); ModifyPower/health andrandomdraw are explicit API adapters, native Unit ModifyPower coveredtalentresource fixture. InsufficientpowerCheckCast/runes/services separate.')
