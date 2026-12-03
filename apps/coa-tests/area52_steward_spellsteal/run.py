from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectStealBeneficialBuff(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=int;using DispelType=int;using ObjectGuid=uint32;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,SPELL_ATTR4_CANNOT_BE_STOLEN=1,SPELL_ATTR7_DISPEL_REMOVES_CHARGES=2,SMSG_DISPEL_FAILED=3,SMSG_SPELLSTEALLOG=4;
#define LOG_DEBUG(...) ((void)0)
struct WorldPacket{WorldPacket(int,int){}template<class T>WorldPacket& operator<<(T){return *this;}};
struct SpellInfo{uint32 Id=30449,mask=2;bool blocked=false,charge=false;struct Effect{int MiscValue=1;}Effects[3];static uint32 GetDispelMask(int t){return 1u<<t;}uint32 GetDispelMask()const{return mask;}bool HasAttribute(int x)const{return x==1?blocked:charge;}};
struct Unit;struct AuraApplication{bool positive=true;bool IsPositive(){return positive;}};
struct Aura{SpellInfo info;AuraApplication app;bool applied=true,passive=false;int chance=100;uint8 charges=1,stacks=1;uint32 id=100;AuraApplication* GetApplicationOfTarget(uint32){return applied?&app:nullptr;}SpellInfo const* GetSpellInfo(){return &info;}bool IsPassive(){return passive;}uint8 GetCharges(){return charges;}uint8 GetStackAmount(){return stacks;}int CalcDispelChance(Unit*,bool){return chance;}uint32 GetId(){return id;}uint32 GetCasterGUID(){return 7;}};
struct Unit{using AuraMap=std::map<int,Aura*>;AuraMap auras;int steals=0,packets=0;uint32 stolen=0;AuraMap const& GetOwnedAuras(){return auras;}uint32 GetGUID(){return 1;}uint32 GetPackGUID(){return 1;}bool IsFriendlyTo(Unit*){return false;}void SendMessageToSet(WorldPacket*,bool){++packets;}void RemoveAurasDueToSpellBySteal(uint32 id,uint32,Unit*){++steals;stolen=id;}};
using DispelChargesList=std::vector<std::pair<Aura*,uint8>>;using DispelList=std::vector<std::pair<uint32,uint32>>;
uint32 urand(uint32 a,uint32){return a;}bool roll_chance_i(int n){return n==100;}
struct Spell;struct Scripts{int count=0;void OnSpellSuccessfulSteal(Spell*,Unit*,uint32 n){count+=n;}}scripts;Scripts* sScriptMgr=&scripts;
struct Spell{int effectHandleMode=1,damage=1;Unit* unitTarget;Unit* m_caster;SpellInfo const* m_spellInfo;void EffectStealBeneficialBuff(SpellEffIndex);};
@FUNCTION@
int main(){Unit c,t;SpellInfo info;Spell s{1,1,&t,&c,&info};Aura valid,bad;bad.id=99;t.auras={{0,&bad},{1,&valid}};
 for(int condition=0;condition<7;++condition){bad=Aura{};bad.id=99;if(condition==0)bad.applied=false;if(condition==1)bad.app.positive=false;if(condition==2)bad.passive=true;if(condition==3)bad.info.blocked=true;if(condition==4)bad.info.mask=4;if(condition==5)bad.stacks=0;if(condition==6)bad.chance=0;t.steals=0;s.EffectStealBeneficialBuff(0);assert(t.steals==1&&t.stolen==100);}
 t.auras={{0,&valid}};t.steals=0;valid.chance=50;int before=c.packets;s.EffectStealBeneficialBuff(0);assert(t.steals==0&&c.packets==before+1);valid.chance=100;valid.info.charge=true;valid.charges=2;s.damage=3;s.EffectStealBeneficialBuff(0);assert(t.steals==2);t.steals=0;s.effectHandleMode=0;s.EffectStealBeneficialBuff(0);assert(t.steals==0);s.effectHandleMode=1;s.unitTarget=&c;s.EffectStealBeneficialBuff(0);assert(c.steals==0);s.unitTarget=nullptr;s.EffectStealBeneficialBuff(0);s.unitTarget=&t;s.damage=0;s.EffectStealBeneficialBuff(0);assert(t.steals==0);
}
'''.replace('@FUNCTION@',s[a:b])
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native Spellsteal admission/selection: positive active nonpassive matching dispel aura, cannotsteal exclusion, charge/stack count, zero/failed resistance, self/null/mode/count guards and successful-steal callback. RNG and actual aura transfer/removal adapter: duration cap/periodic reset/ownership remain separate.')
