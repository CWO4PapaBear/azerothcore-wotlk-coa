
from pathlib import Path
import json,os,re,subprocess,tempfile,struct
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
s=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text();native=block(s,'class spell_sha_earthbind_totem : public AuraScript')+';'
shared=(root/'src/server/shared/SharedDefines.h').read_text()
names=['SPELL_SHAMAN_STORM_EARTH_AND_FIRE','SPELL_SHAMAN_TOTEM_EARTHBIND_EARTHGRAB','SPELL_SHAMAN_TOTEM_EARTHBIND_TOTEM','SPELL_SHAMAN_TOTEM_EARTHEN_POWER']
constants=';'.join('constexpr uint32 '+name+'='+re.search(r'\b'+name+r'\s*=\s*(\d+)',s)[1] for name in names)+';'
records=json.loads((scope/'dependency-records.json').read_text());chances=[]
for spell,expected in [(51483,33),(51485,66),(51486,100)]:
 r=records[str(spell)]['fields'];assert r[96]==4 and r[81]+r[75]==expected;chances.append(expected)
root_record=records['64695']['fields'];assert root_record[95]==26 and root_record[83]==7
duration=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',duration);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',duration[20:20+n*z])};assert durations[root_record[40]]==3000
assert '6474\tspell_sha_earthbind_totem' in (scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text()
family=int(re.search(r'\bSPELLFAMILY_SHAMAN\s*=\s*(\d+)',shared)[1])
code=r"""
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <set>
#include <vector>
using uint32=uint32_t;using int32=int32_t;using AuraEffectHandleModes=int;
constexpr uint32 EFFECT_0=0,EFFECT_1=1,SPELL_AURA_PERIODIC_TRIGGER_SPELL=23,AURA_EFFECT_HANDLE_REAL=1,SPELLFAMILY_SHAMAN=@FAMILY@;
@CONSTANTS@
struct AuraEffect{int32 amount=0;int32 GetAmount()const{return amount;}int32 GetBaseAmount()const{return amount;}};
struct Player;struct Unit{Player*owner=nullptr;std::vector<uint32>casts;Player*GetCharmerOrOwnerPlayerOrPlayerItself(){return owner;}void CastSpell(Unit*target,uint32 id,bool triggered){assert((id==64695&&target==this&&!triggered)||(id==59566&&!target&&triggered));casts.push_back(id);}};
struct Player:Unit{AuraEffect*talent=nullptr;AuraEffect*earthen=nullptr;AuraEffect*GetAuraEffectOfRankedSpellOrTwin(uint32 id,uint32 effect){assert(id==51483&&effect==EFFECT_1);return talent;}AuraEffect*GetDummyAuraEffect(uint32 family,uint32 icon,uint32 effect){assert(family==SPELLFAMILY_SHAMAN&&icon==2289&&effect==0);return earthen;}};
int roll=0,rolls=0;bool roll_chance_i(int chance){++rolls;return roll<chance;}
struct Hook{int count=0;void operator+=(int){++count;}};std::set<uint32>available={6474,59566};
struct AuraScript{Unit*caster=nullptr;Unit*target=nullptr;Hook OnEffectPeriodic,OnEffectApply;virtual~AuraScript()=default;virtual bool Validate(void const*){return true;}virtual void Register(){}bool ValidateSpellInfo(std::initializer_list<uint32>ids){for(auto id:ids)if(!available.contains(id))return false;return true;}Unit*GetCaster(){return caster;}Unit*GetTarget(){return target;}};using SpellInfo=void;
#define PrepareAuraScript(...) public:
#define AuraEffectPeriodicFn(...) 1
#define AuraEffectApplyFn(...) 1
@NATIVE@
int main(){
 spell_sha_earthbind_totem script;assert(script.Validate(nullptr));available.erase(6474);assert(!script.Validate(nullptr));available.insert(6474);available.erase(59566);assert(!script.Validate(nullptr));available.insert(59566);script.Register();assert(script.OnEffectPeriodic.count==1&&script.OnEffectApply.count==1);
 script.Apply(nullptr,1);script.HandleEffectPeriodic(nullptr);assert(rolls==0);
 Unit totem;script.caster=&totem;script.target=&totem;script.Apply(nullptr,1);script.HandleEffectPeriodic(nullptr);assert(rolls==0&&totem.casts.empty());
 Player owner;totem.owner=&owner;script.Apply(nullptr,1);assert(totem.casts.empty());
 for(int chance:{33,66,100}){AuraEffect talent{chance};owner.talent=&talent;for(roll=0;roll<100;++roll){totem.casts.clear();int before=rolls;script.Apply(nullptr,1);assert(rolls==before+1);assert(totem.casts.size()==uint32(roll<chance));if(!totem.casts.empty())assert(totem.casts.front()==64695);int size=totem.casts.size();for(int tick=0;tick<20;++tick)script.HandleEffectPeriodic(nullptr);assert(int(totem.casts.size())==size&&rolls==before+1);}}
 owner.talent=nullptr;AuraEffect earthen{100};owner.earthen=&earthen;roll=0;totem.casts.clear();script.HandleEffectPeriodic(nullptr);assert(totem.casts==std::vector<uint32>{59566});script.Apply(nullptr,1);assert(totem.casts.size()==1);
 owner.earthen=nullptr;script.HandleEffectPeriodic(nullptr);assert(totem.casts.size()==1);
}
""".replace('@FAMILY@',str(family)).replace('@CONSTANTS@',constants).replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS full native Earthbind Validate/Apply/Periodic/Register: all3 talent ranks33/66/100%, all100 deterministic roll boundaries, missing caster/owner/talent,20pulses no reroot, optional EarthenPower independent. Actual binding and3sec root aura26/mechanic7 data checked. Aura owner/ranked lookup, RNG threshold, cast delivery and hook transport adapters; target geometry/root immunity/PvP diminution remain separate.')
