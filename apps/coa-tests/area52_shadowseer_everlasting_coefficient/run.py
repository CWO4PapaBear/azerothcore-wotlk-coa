
from pathlib import Path
import json,os,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
player=(R/'src/server/game/Entities/Player/Player.cpp').read_text();player=player[player.index('void Player::ApplyTargetedSpellModTrackingDamage('):];a=player.index('    if (shadowReach > similarRange)');end=player[a:player.index('\n}',a)]
prefix=(R/'apps/coa-tests/area52_shadowseer_talent_modifiers/harness.cpp').read_text().split('int main()')[0];prefix='\n'.join(line for line in prefix.splitlines() if not line.startswith('#include')).replace('@LAMBDA@',block(player,'auto calculateSpellMod =')+';').replace('@END@',end)
prefix=prefix.replace(' return basevalue;',chr(10)+'return basevalue;')
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();consumer=block(unit,'    if ((coeff || unleashedFrostGlyph) && DoneAdvertisedBenefit)')
records=json.loads((T/'dependency-records.json').read_text());values=[]
for id in [47201,47202,47203]:
 r=records[str(id)]['fields'];assert r[96]==108 and r[111]==24;values.append('{'+str(id)+','+str((r[81]^0x80000000)-0x80000000+r[75])+'}')
code=r"""
#include <algorithm>
#include <cassert>
#include <cmath>
#include <initializer_list>
#include <vector>
namespace NativeModifier{@PREFIX@}
constexpr int SPELLMOD_BONUS_MULTIPLIER=24,EFFECT_0=0;using uint32=unsigned;using int32=int;
struct SpellInfo{unsigned Id=172;};struct AuraEffect{int GetAmount()const{return 0;}};
struct Player{unsigned talent=0;int amount=0;bool eligible=true;int calls=0;void ApplySpellMod(unsigned id,int op,float&value){assert(id==172&&op==24);++calls;NativeModifier::Player native;value=eligible?native.calc(op,value,{{108,amount,int(talent),op}}):native.calc(op,value,{});}};
namespace AscensionFreePick{bool Applies(Player*p){return p!=nullptr;}}
template<class T>void AddPct(T&v,int p){v+=v*p/100;}
struct Unit{Player*owner;float penalty=1;Player*GetSpellModOwner(){return owner;}Player*ToPlayer(){return owner;}bool HasAura(unsigned){return false;}AuraEffect*GetAuraEffect(unsigned,unsigned){return nullptr;}float CalculateLevelPenalty(SpellInfo const*){return penalty;}int Damage(float coeff,float DoneAdvertisedBenefit){SpellInfo info;SpellInfo*spellProto=&info;bool unleashedFrostGlyph=false;unsigned stack=1;int DoneTotal=12;@CONSUMER@ return 100+DoneTotal;}};
int main(){for(auto pair:std::vector<std::pair<unsigned,int>>{@VALUES@})for(bool eligible:{false,true})for(bool owned:{false,true})for(float coefficient:{.1f,.2f,.4f,.8f,1.2f})for(float sp:{0.f,100.f,1000.f,1234.f})for(float penalty:{.5f,1.f}){Player player;player.talent=pair.first;player.amount=pair.second;player.eligible=eligible;Unit unit{owned?&player:nullptr,penalty};int actual=unit.Damage(coefficient,sp);float modified=coefficient;if(owned&&eligible){modified*=100.f;modified*=1.f+pair.second/100.f;modified/=100.f;}int expected=112+int(sp*modified*penalty);assert(actual==expected);assert(player.calls==(owned&&sp?1:0));if(!sp)assert(actual==112);}}
""".replace('@PREFIX@',prefix).replace('@CONSUMER@',consumer).replace('@VALUES@',','.join(values))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual native SP-coefficient consumer joined to native Player modifier arithmetic/finalizer:8/16/25percent relative scaling, coefficient/SP/level-factor matrix, base+AP portion unchanged, noowner/removed eligibility negatives. Modifier eligibility and coefficient lookup/level penalty independently native-qualified; owner/aura enumeration transport adapted.')
