from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text();a=s.index('class spell_sha_earthliving_weapon :');s=s[a:];a=s.index('bool CheckProc(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
code=r"""
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;
constexpr unsigned SPELL_SHAMAN_EARTH_SHIELD_HEAL=379,SPELL_SHAMAN_BLESSING_OF_THE_ETERNALS_R1=51554,SPELL_SHAMAN_BLESSING_OF_THE_ETERNALS_HERO=951554,SPELL_SHAMAN_BLESSING_OF_THE_ETERNALS_ME=951554,EFFECT_1=1,AURA_STATE_HEALTHLESS_35_PERCENT=1,SPELLMOD_CHANCE_OF_SUCCESS=18,PROC_FLAG_DONE_PERIODIC=262144;
int rolled=0;bool roll_chance_i(int n){rolled=n;return true;}
struct AuraEffect{int amount=0;int GetAmount()const{return amount;}};
struct SpellInfo{unsigned Id=635;};
struct Unit{bool realm=true,low=false;int talent=0,mystic=0,glyph=0;Unit*ToPlayer(){return this;}unsigned GetGUID(){return 7;}AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(unsigned,unsigned,unsigned){static AuraEffect e;e.amount=talent;return talent?&e:nullptr;}AuraEffect const*GetAuraEffect(unsigned,unsigned,unsigned){static AuraEffect e;e.amount=mystic;return mystic?&e:nullptr;}bool HasAuraState(unsigned){return low;}Unit*GetSpellModOwner(){return this;}void ApplySpellMod(unsigned,unsigned op,int&chance){assert(op==18);chance+=glyph;}};using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}}manager,*sSpellMgr=&manager;
struct HealInfo{unsigned value=100;unsigned GetHeal()const{return value;}};
struct ProcEventInfo{HealInfo heal;bool hasHeal=true;unsigned flags=0;Unit*actor,*target;SpellInfo*info;Unit*GetActor(){return actor;}Unit*GetProcTarget(){return target;}SpellInfo const*GetSpellInfo(){return info;}HealInfo const*GetHealInfo(){return hasHeal?&heal:nullptr;}unsigned GetTypeMask(){return flags;}};
struct Script{unsigned GetId(){return 51940;}@CHECK@};
int main(){Unit owner,target;SpellInfo info;ProcEventInfo event{{},true,0,&owner,&target,&info};Script script;assert(script.CheckProc(event)&&rolled==20);event.hasHeal=false;assert(!script.CheckProc(event));owner.realm=false;assert(script.CheckProc(event));owner.realm=true;event.hasHeal=true;event.flags=PROC_FLAG_DONE_PERIODIC;assert(!script.CheckProc(event));event.flags=0;event.heal.value=0;assert(!script.CheckProc(event));event.heal.value=100;owner.glyph=10;assert(script.CheckProc(event)&&rolled==30);owner.glyph=0;owner.talent=40;owner.mystic=20;assert(script.CheckProc(event)&&rolled==20);target.low=true;assert(script.CheckProc(event)&&rolled==80);owner.realm=false;owner.talent=0;assert(script.CheckProc(event)&&rolled==40);owner.realm=true;owner.mystic=0;info.Id=379;assert(!script.CheckProc(event));info.Id=635;event.actor=nullptr;assert(!script.CheckProc(event));event.actor=&owner;event.target=nullptr;assert(!script.CheckProc(event));}
""".replace('@CHECK@',s[a:b])
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole Earthliving CheckProc20%base/10pointglyph, health-gated independent talent/ME bonuses, native legacy fallback, EarthShield/noactor/notarget exclusions. RNG deterministic records actual requested chance; Area52 no-heal/damage, periodic and zero-heal rejected while legacy admission preserved; outer event flags and child heal delivery separate.')
