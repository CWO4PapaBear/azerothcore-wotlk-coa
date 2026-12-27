
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE']);source=(root/'src/server/scripts/Spells/spell_warrior.cpp').read_text();start=source.index('class spell_warr_rend :');end=source.index('// 64380',start);native=source[start:end]
header=(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text();components=int(re.search(r'#define MAX_ITEM_PROTO_DAMAGES\s+(\d+)',header)[1]);assert components==2
records=json.loads((scope/'dependency-records.json').read_text());ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text());ids=[(spell,rank) for first,spell,rank in ranks if first==772];assert len(ids)==10
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',raw[20:20+n*z])}
cases=[]
for spell,rank in ids:
 r=records[str(spell)]['fields'];assert r[71]==6 and r[95]==3 and r[98]==3000 and durations[r[40]]==15000 and r[77]==0
 pct=r[82]+r[76];assert pct==(35 if rank>=9 else 0)
 cases.append(f'Run({spell},{rank},{r[80]+r[74]},{pct});')
code=r'''
#include <cassert>
#include <cmath>
#include <cstdint>
#include <array>
#include <initializer_list>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int BASE_ATTACK=0,MINDAMAGE=0,MAXDAMAGE=1,MAX_ITEM_PROTO_DAMAGES=@COMPONENTS@,SPELLMOD_ALL_EFFECTS=0,SPELLMOD_EFFECT1=1,AURA_STATE_HEALTH_ABOVE_75_PERCENT=1,EFFECT_0=0,EFFECT_2=2,SPELL_AURA_PERIODIC_DAMAGE=3;
#define PrepareAuraScript(...) public:
#define AuraEffectCalcAmountFn(...) 0
struct Hook{void operator+=(int){}};
struct Unit;
struct SpellInfo{uint32 Id=0;int rank=1;struct Effect{int amount=0;int CalcValue(Unit*)const{return amount;}}Effects[3];int GetRank()const{return rank;}};
struct Unit{float attackPower=0,agilityAp=0,all=1,specific=1;int speed=2000;bool above=false;std::array<float,2> minimum{10,5},maximum{30,15};Unit* ToPlayer(){return this;}float GetTotalAttackPowerValue(int){return attackPower;}int GetAttackTime(int){return speed;}float GetWeaponDamageRange(int,int kind,int index){return kind==MINDAMAGE?minimum[index]:maximum[index];}void ApplySpellModTrackingDamage(uint32,int type,float& value,void*,bool,float* extra){float mod=type==SPELLMOD_ALL_EFFECTS?all:specific;value*=mod;*extra*=mod;}float ApplyEffectModifiers(SpellInfo const*,int,float value){return value*all*specific;}bool HasAuraState(int state,SpellInfo const*,Unit*){assert(state==AURA_STATE_HEALTH_ABOVE_75_PERCENT);return above;}};using Player=Unit;
namespace AscensionFreePick{float AgilityAttackPower(Unit* p,bool){return p?p->agilityAp:0;}}
template<class T>void AddPct(T& value,int pct){value+=T(value*pct/100);}
struct AuraEffect{mutable float snapshot=0;int GetEffIndex()const{return 0;}void AddAgilitySnapshotDamage(float amount)const{snapshot+=amount;}void ScaleAgilitySnapshotDamage(int pct)const{snapshot+=snapshot*pct/100;}};
struct AuraScript{virtual ~AuraScript()=default;virtual void Register(){}Unit* caster=nullptr;Unit* owner=nullptr;SpellInfo info;Hook DoEffectCalcAmount;Unit* GetCaster(){return caster;}Unit* GetUnitOwner(){return owner;}uint32 GetId(){return info.Id;}SpellInfo const* GetSpellInfo(){return &info;}};
@NATIVE@
void Run(uint32 id,int rank,int base,int pct){for(float ap:{0.f,1.f,500.f,10000.f})for(int speed:{1000,2000,3600})for(bool above:{false,true})for(float agility:{0.f,500.f})for(bool mods:{false,true}){
Unit caster,target;caster.attackPower=ap;caster.speed=speed;caster.agilityAp=agility;caster.all=mods?1.1f:1.f;caster.specific=mods?1.2f:1.f;target.above=above;spell_warr_rend script;script.caster=&caster;script.owner=&target;script.info.Id=id;script.info.rank=rank;script.info.Effects[2].amount=pct;AuraEffect effect;int amount=base;bool recalculate=true;script.CalculateAmount(&effect,amount,recalculate);
float raw=((10.f+5.f+30.f+15.f)/2+ap*speed/14000)*.2f;raw*=caster.all;raw*=caster.specific;int expected=base+int(raw);float snapshot=agility*speed/14000.f*.2f;snapshot*=caster.all;snapshot*=caster.specific;
if(rank>=9&&above){expected+=expected*pct/100;snapshot+=snapshot*pct/100;}
assert(!recalculate&&amount==expected&&std::abs(effect.snapshot-snapshot)<.0001f);
script.caster=nullptr;amount=base;recalculate=true;effect.snapshot=0;script.CalculateAmount(&effect,amount,recalculate);assert(amount==base&&recalculate&&effect.snapshot==0);
}}
int main(){@CASES@}
'''.replace('@COMPONENTS@',str(components)).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native Rend CalculateAmount/registration compilation across10ranks:2weaponcomponents+AP/speed per-tick formula, actual5ticks/15seconds, both normal/conditional-agility snapshot paths, all/effect spellmods, last2ranks35%above75%-state bonus and nullcaster. Actual weapon inventory/stat consumers, health-state transport, aura scheduler and final periodic damage/critical delivery remain separate gates.')
