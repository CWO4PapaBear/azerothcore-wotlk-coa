
from pathlib import Path
import json,os,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(R/'src/server/coa/Area52Shadowseer.inc').read_text();method=block(source,'    void OnLoadSpellCustomAttr(');a=method.index('        if (!Area52Shadowseer::MetadataEnabled');guard=method[a:method.index('return;',a)+len('return;')];branch=block(method,'        if (info->Id == 15407') if '        if (info->Id == 15407' in method else ''
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();native='\n'.join(block(unit,key) for key in ['int32 Unit::GetMaxNegativeAuraModifier(AuraType auraType,','int32 Unit::GetMaxNegativeAuraModifier(AuraType auraType) const'])
speed=unit[unit.index('void Unit::UpdateSpeed('):unit.index('float Unit::GetSpeed(')];a=speed.index('    int32 slow = GetMaxNegativeAuraModifier(');b=speed.index('    if (float minSpeedMod',a);slow=speed[a:b]
records=json.loads((T/'dependency-records.json').read_text());ids=[15407,17311,17312,17313,17314,18807,25387,48155,48156];cases=[]
for id in ids:
 r=records[str(id)]['fields'];assert r[95]==4 and r[116+2]==58381 and r[86]==6
 amount=r[80]-(4294967296 if r[80]>=2147483648 else 0)+r[74]
 cases.append('Run('+','.join(map(str,[id,r[95],amount,r[80]-(4294967296 if r[80]>=2147483648 else 0),r[74]]))+');')
helper=records['815408']['fields'];assert helper[96]==33 and helper[81]-4294967296+helper[75]==-50
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <functional>
#include <map>
#include <vector>
using uint32=unsigned;using int32=int;using AuraType=int;
constexpr int EFFECT_0=0,SPELL_AURA_MOD_DECREASE_SPEED=33,MECHANIC_SNARE=11;
struct SpellInfo{unsigned Id;struct E{int ApplyAuraName=4,BasePoints=-1,DieSides=1,Mechanic=0;}Effects[3];};
namespace Area52Shadowseer{bool MetadataEnabled=true;void Apply(SpellInfo*info){(void)info;@GUARD@ @BRANCH@}}
struct AuraEffect{int amount=0;int GetAmount()const{return amount;}};
template<class T>void AddPct(T&,int);
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;std::map<int,AuraEffectList>effects;AuraEffectList const&GetAuraEffectsByType(int type)const{static AuraEffectList empty;auto i=effects.find(type);return i==effects.end()?empty:i->second;}int GetMaxNegativeAuraModifier(int,std::function<bool(AuraEffect const*)>const&)const;int GetMaxNegativeAuraModifier(int)const;float Speed()const{float speed=1;@SLOW@ return speed;}};
template<class T>void AddPct(T&n,int p){n+=n*p/100;}
@NATIVE@
void Run(unsigned id,int rawAura,int rawAmount,int base,int die){for(bool enabled:{false,true}){Area52Shadowseer::MetadataEnabled=enabled;SpellInfo info;info.Id=id;info.Effects[0]={rawAura,base,die,0};Area52Shadowseer::Apply(&info);AuraEffect effect{info.Effects[0].BasePoints+info.Effects[0].DieSides};Unit target;target.effects[info.Effects[0].ApplyAuraName]={&effect};assert(std::abs(target.Speed()-(enabled?.5f:1.f))<.00001f);if(enabled){assert(info.Effects[0].Mechanic==11);AuraEffect other{-20};target.effects[33].push_back(&other);assert(std::abs(target.Speed()-.5f)<.00001f);target.effects[33]={&other};assert(std::abs(target.Speed()-.8f)<.00001f);target.effects[33].clear();assert(target.Speed()==1);}else assert(effect.amount==rawAmount);}}
int main(){@CASES@}
""".replace('@GUARD@',guard+'\n').replace('@BRANCH@',branch).replace('@NATIVE@',native).replace('@SLOW@',slow).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS all9MindFlay rank cachedmetadata/nativeGetMaxNegativeAuraModifier and actual speed consumer:advertised50percent slow/snaremechanic, strongestnotadditive, remove preservesother20percent slow, legacyraw untouched. Aura enumeration/callback and movement packet transport adapted.')
