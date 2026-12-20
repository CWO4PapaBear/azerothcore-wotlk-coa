
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE']);source=(root/'src/server/scripts/Spells/spell_warrior.cpp').read_text();a=source.index('class spell_warr_execute');b=source.index('// Hit-phase scripts',a);native=source[a:b]
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ids=next(row['all_ranks'] for row in queue if row['root']==5308);assert len(ids)==9
constants={name:int(re.search(r'\b'+name+r'\s*=\s*(\d+)',source)[1]) for name in ['SPELL_WARRIOR_EXECUTE','SPELL_WARRIOR_GLYPH_OF_EXECUTION','WARRIOR_ICON_ID_SUDDEN_DEATH']};assert constants['SPELL_WARRIOR_EXECUTE']==20647
cases=[]
for spell in ids:
 r=records[str(spell)]['fields'];assert r[71]==3 and r[41]==1 and r[42]==150 and r[77]==0 and r[74]==1
 multiplier=struct.unpack('<f',struct.pack('<I',r[216]))[0];assert multiplier>0
 cases.append(f'Run({spell},{r[80]+r[74]},{multiplier!r}f);')
code=r'''
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <map>
#include <initializer_list>
#include "Area52HopliteSupportRules.h"
using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=int;using SpellMissInfo=int;using SpellSchoolMask=int;
constexpr int SPELL_MISS_NONE=0,POWER_RAGE=1,SPELL_AURA_PROC_TRIGGER_SPELL=42,SPELLFAMILY_GENERIC=0,SPELLFAMILY_WARRIOR=4,EFFECT_0=0,EFFECT_1=1,BASE_ATTACK=0,SPELLVALUE_BASE_POINT0=0,SPELLVALUE_AREA52_AGILITY_BASE_DAMAGE=1,TRIGGERED_FULL_MASK=1,SPELL_EFFECT_DUMMY=3;
@CONSTANTS@
#define PrepareSpellScript(...) public:
#define BeforeSpellHitFn(...) 0
#define SpellEffectFn(...) 0
struct Hook{void operator+=(int){}};
struct Unit;
struct SpellInfo{uint32 Id=0;int SchoolMask=1,cost=150;struct Effect{float DamageMultiplier=0;int amount=0;int CalcValue()const{return amount;}}Effects[3];int CalcPowerCost(Unit*,SpellSchoolMask)const{return cost;}};
struct AuraEffect{int amount=10;SpellInfo info;SpellInfo const* GetSpellInfo(){return &info;}int GetAmount(){return amount;}};
struct CustomSpellValues{std::map<int,int> values;void AddSpellMod(int type,int value){values[type]=value;}};
struct Unit{bool realm=true;int power=0,casts=0,misses=0,lastMiss=0;float ap=0,agilityAp=0;AuraEffect* sudden=nullptr;AuraEffect* glyph=nullptr;CustomSpellValues values;Unit* ToPlayer(){return this;}int GetPower(int){return power;}void SetPower(int,uint32 n){power=n;}AuraEffect* GetAuraEffect(int,int family,int,int){return family==SPELLFAMILY_WARRIOR?sudden:nullptr;}AuraEffect* GetAuraEffectOfRankedSpellOrTwin(int id,int){assert(id==58367);return glyph;}float GetTotalAttackPowerValue(int){return ap;}uint32 GetGUID(){return 17;}void CastCustomSpell(uint32 id,CustomSpellValues const& supplied,Unit* target,int,void*,void*,uint32 original){assert(id==20647&&target&&original==17);++casts;values=supplied;}void SendSpellMiss(Unit*,int id,int miss){assert(id==20647);++misses;lastMiss=miss;}};
namespace AscensionFreePick{bool Applies(Unit* p){return p&&p->realm;}float AgilityAttackPower(Unit* p,bool){return p->agilityAp;}}
struct SpellScript{virtual ~SpellScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit* caster=nullptr;Unit* target=nullptr;SpellInfo info;int base=0;bool missing=false;Hook BeforeHit,OnEffectHitTarget;Unit* GetCaster(){return caster;}Unit* GetHitUnit(){return target;}Unit* GetOriginalCaster(){return caster;}SpellInfo const* GetSpellInfo(){return &info;}int GetEffectValue(){return base;}bool ValidateSpellInfo(std::initializer_list<int> ids){assert(ids.size()==2);return !missing;}};
@NATIVE@
void Run(uint32 id,int base,float multiplier){
 for(bool realm:{false,true})for(int available:{0,1,149,150,299,300,449,450,600,1000})for(int cost:{100,150,200})for(float ap:{0.f,1.f,999.f,5000.f}){
 Unit caster,target;caster.realm=realm;caster.power=available;caster.ap=ap;caster.agilityAp=100;spell_warr_execute script;script.caster=&caster;script.target=&target;script.info.Id=id;script.info.cost=cost;script.info.Effects[0].DamageMultiplier=multiplier;script.base=base;
 script.HandleEffect(0);int extra=std::min(std::max(0,(realm?600:300)-cost),available);int expected=base+int(extra*multiplier+ap*(realm?.27f:.2f));assert(caster.power==available-extra&&caster.casts==1&&caster.values.values.at(0)==expected);assert(caster.values.values.count(1)==unsigned(realm));if(realm)assert(caster.values.values.at(1)==27);
 caster.casts=0;script.target=nullptr;int before=caster.power;script.HandleEffect(0);assert(caster.power==before&&caster.casts==0);
 }
 Unit caster,target;spell_warr_execute script;script.caster=&caster;script.target=&target;assert(script.Validate(nullptr));script.missing=true;assert(!script.Validate(nullptr));script.SendMiss(0);assert(caster.misses==0);script.SendMiss(2);assert(caster.misses==1&&caster.lastMiss==2);script.target=nullptr;script.SendMiss(2);assert(caster.misses==1);script.caster=nullptr;script.SendMiss(2);
 AuraEffect sudden,glyph;sudden.info.Effects[1].amount=10;caster.sudden=&sudden;caster.glyph=&glyph;caster.power=450;caster.ap=0;script.caster=&caster;script.target=&target;script.base=base;script.info.Effects[0].DamageMultiplier=multiplier;script.HandleEffect(0);assert(caster.power==100&&caster.values.values.at(0)==base+int(550*multiplier));
}
int main(){@CASES@}
'''.replace('@CONSTANTS@',''.join('constexpr int '+name+'='+str(value)+';\n' for name,value in constants.items())).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native Execute Validate/HandleEffect/SendMiss and registration compilation across9ranks: actual base/perrage damage, Area5260rage cap vs otherrealm30, modified basecost accounting,27%AP vs20%, deferred agilityAP basepoint, SuddenDeath/glyph controls, nulltarget/no-spend and miss dispatch. Power-cost calculation/base spending qualified separately; HP20%cast admission, helper finaldamage/critical engine and native transport remain separate gates.')
