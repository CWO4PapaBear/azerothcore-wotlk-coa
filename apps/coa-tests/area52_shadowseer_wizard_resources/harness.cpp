#include "Area52WorldforgedRules.h"
#include <algorithm>
#include <cassert>
#include <cstdint>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;
@POWERS@
struct SpellInfo{unsigned Id=781301;};struct Manager{SpellInfo spell;SpellInfo const*GetSpellInfo(unsigned id){return id==781301?&spell:nullptr;}}manager,*sSpellMgr=&manager;
struct Unit;using Player=Unit;struct Scripts{bool allow=true;bool OnPlayerCanEnergize(Player*,int){return allow;}}scripts,*sScriptMgr=&scripts;
struct AI{void OnPowerUpdate(Powers,int32,int32,int32){}};
struct Threat{float amount=0;void ForwardThreatForAssistingMe(Unit*,float n,SpellInfo const*,bool){amount+=n;}};
struct Unit{int power=0,maximum=5000,logs=0,logged=0,sets=0;bool noThreat=false;Threat threat;bool IsPlayer(){return true;}Player*ToPlayer(){return this;}unsigned GetPower(Powers){return unsigned(power);}unsigned GetMaxPower(Powers){return unsigned(maximum);}void SetPower(Powers,int n,bool){power=n;++sets;}AI*GetAI(){return nullptr;}bool GainsManaWithoutThreat(){return noThreat;}Threat&GetThreatMgr(){return threat;}void SendEnergizeSpellLog(Unit*,unsigned,unsigned n,Powers){logged=int(n);++logs;}int32 ModifyPower(Powers,int32,bool=true);void EnergizeBySpell(Unit*,uint32,uint32,Powers);};
bool IsClassicPlusCombat(Unit*,Unit*){return false;}namespace ClassicPlusCombat{constexpr float EnergyThreatPerPoint=.5f;}
@MODIFY@
@ENERGIZE@
int main(){for (unsigned copies=1;copies<=3;++copies)for (unsigned base:{0u,100u,1001u,2000u,100000u})for (int maximum:{5000,200000})for (int current:{0,maximum-1,maximum}){Unit caster,target;target.maximum=maximum;target.power=current;unsigned request=Area52Worldforged::Scaled(base,copies,4,100);caster.EnergizeBySpell(&target,781301,request,POWER_MANA);assert(target.power==std::min(maximum,current+int(request)));assert(caster.logged==int(request)&&caster.logs==1);scripts.allow=false;target.power=current;caster.EnergizeBySpell(&target,781301,request,POWER_MANA);assert(target.power==current&&caster.logged==0);scripts.allow=true;}
 Unit unit;unit.power=10;assert(unit.ModifyPower(POWER_MANA,-100)==-10&&unit.power==0);unit.power=4999;assert(unit.ModifyPower(POWER_MANA,100)==1&&unit.power==5000);assert(unit.ModifyPower(POWER_MANA,100)==0&&unit.power==5000);int sets=unit.sets;assert(unit.ModifyPower(POWER_MANA,0)==0&&unit.sets==sets);
}
