from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);source=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
def block(key,start=0):
 a=source.index(key,start);b=source.index('{',a)+1;n=1
 while n:n+=(source[b]=='{')-(source[b]=='}');b+=1
 return source[a:b]
functions=''
for name in ['GetMaxPositiveAuraModifier','GetMaxNegativeAuraModifier']:
 functions+=block('int32 Unit::'+name+'(AuraType auraType,')+'\n'+block('int32 Unit::'+name+'(AuraType auraType) const')+'\n'
a=source.index('    // Healing taken percent');b=source.index('    // Tenacity increase healing % taken',a);prefix=source[a:b]
queue=json.loads((scope/'queue.json').read_text());records=json.loads((scope/'dependency-records.json').read_text());ranks=next(r['all_ranks'] for r in queue if r['root']==687);cases=[]
assert len(ranks)==10
for id in ranks:
 r=records[str(id)]['fields'];assert r[96]==118 and r[111]==127
 value=r[81]-(4294967296 if r[81]>=2147483648 else 0)+r[75];cases.append(f'Run({id},{value});')
code=r"""#include <algorithm>
#include <cassert>
#include <cmath>
#include <functional>
#include <vector>
using int32=int;using AuraType=int;constexpr int SPELL_AURA_MOD_HEALING_PCT=118,SPELL_AURA_ASCENSION_MOD_HEALING_RECEIVED_PCT=339,DOT=1;
struct SpellInfo{int SpellFamilyName=0;};
struct AuraEffect{unsigned id;int amount;SpellInfo info;int GetAmount()const{return amount;}unsigned GetId()const{return id;}SpellInfo const*GetSpellInfo()const{return &info;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;bool glacial=false;AuraEffectList const&GetAuraEffectsByType(int type)const{assert(type==118);return auras;}int32 GetMaxPositiveAuraModifier(AuraType,std::function<bool(AuraEffect const*)>const&)const;int32 GetMaxPositiveAuraModifier(AuraType)const;int32 GetMaxNegativeAuraModifier(AuraType,std::function<bool(AuraEffect const*)>const&)const;int32 GetMaxNegativeAuraModifier(AuraType)const;float GetTotalAuraMultiplier(int type)const{assert(type==339);return 1;}float Taken(Unit const*,SpellInfo const*,int)const;};
struct Scripts{bool OnSpellHealingBonusTakenNegativeModifiers(Unit const*,Unit const*,SpellInfo const*,float&)const{return false;}}scripts,*sScriptMgr=&scripts;
namespace AscensionMysticEnchant{bool HasGlacialLight(Unit const*u){return u->glacial;}}
void AddPct(float&value,float pct){value*=1+pct/100.f;}
@FUNCTIONS@
float Unit::Taken(Unit const*caster,SpellInfo const*spellProto,int damagetype)const{float TakenTotalMod=1,minval=0;@PREFIX@ return TakenTotalMod;}
void Run(unsigned id,int amount){Unit target,other;SpellInfo spell;AuraEffect armor{id,amount,{}},smaller{1,amount-1,{}},larger{2,amount+5,{}},negative{3,-25,{}},strongNegative{4,-50,{}};for(bool self:{false,true})for(int kind:{0,1}){Unit const*caster=self?&target:&other;target.auras={};assert(target.Taken(caster,&spell,kind)==1);target.auras={&armor};assert(std::abs(target.Taken(caster,&spell,kind)-(1+amount/100.f))<.00001f);target.auras={&armor,&smaller};assert(std::abs(target.Taken(caster,&spell,kind)-(1+amount/100.f))<.00001f);target.auras={&armor,&larger};assert(std::abs(target.Taken(caster,&spell,kind)-(1+(amount+5)/100.f))<.00001f);target.auras={&armor,&negative,&strongNegative};assert(std::abs(target.Taken(caster,&spell,kind)-.5f*(1+amount/100.f))<.00001f);target.auras.clear();assert(target.Taken(caster,&spell,kind)==1);}AuraEffect nature{707807,20,{37}};target.auras={&nature};assert(target.Taken(&target,&spell,0)==1);assert(std::abs(target.Taken(&other,&spell,0)-1.2f)<.00001f);}
int main(){@CASES@}
""".replace('@FUNCTIONS@',functions).replace('@PREFIX@',prefix).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native healing-taken percent path and actual highestpositive/lowestnegative aura predicates: all10 DemonSkin/Armor ranks, self/other heals, direct/periodic input, strongestpositive exclusivity, negativecombination, removal and unrelatedNatureCallself exception. Remaining final heal formula and script hooks separate gates; Ascension-specific multiplier neutral.')
