
#include <algorithm>
#include <array>
#include <cassert>
#include <initializer_list>
using uint32=unsigned;using int32=int;
constexpr int EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,RANGED_ATTACK=2,MAX_SPELL_EFFECTS=3,SPELL_EFFECT_WEAPON_PERCENT_DAMAGE=31,SPELL_EFFECT_WEAPON_DAMAGE=58,SPELL_EFFECT_WEAPON_DAMAGE_NOSCHOOL=17,SPELL_EFFECT_NORMALIZED_WEAPON_DMG=121;
struct Unit{bool area=true,slow=false;float rap=1000;Unit*ToPlayer(){return this;}float GetTotalAttackPowerValue(int){return rap;}bool HasDecreaseSpeedAura(){return slow;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}float AgilityAttackPower(Unit*,bool){return 0;}}
struct Manager{unsigned root=0;unsigned GetFirstSpellInChain(unsigned){return root;}}manager;auto*sSpellMgr=&manager;
struct Info{unsigned Id=0,SpellFamilyFlags[3]{};struct Effect{int Effect=0;}Effects[3];};
template<class T>void ApplyPct(T&v,float n){v=T(v*n/100.f);}
struct Test{Unit caster,target;Unit*m_caster=&caster,*unitTarget=&target;Info info;Info*m_spellInfo=&info;std::array<int,3>amounts;int CalculateSpellDamage(unsigned i,Unit*){return amounts[i];}
bool SchoolSuppressed(){@GUARD@ return false;}
int damage(int weaponDamage,float percent,int fixed_bonus){bool trackAgility=false;Unit*agilityPlayer=&caster;float agilityFlat=0;int spell_bonus=0;@HUNTER@
unsigned area52WeaponRoot=caster.area?manager.root:0;@FLAT@
float agilityDamage=0,totalDamagePercentMod=100,weaponDamagePercentMod=percent;bool area52AimedShot=false,area52CrusaderStrike=false;@SEQUENCE@
return weaponDamage;}
};
void Run(unsigned id,unsigned root,std::array<int,3>effects,std::array<int,3>amounts,unsigned flag,float percent,int flat){manager.root=root;Test t;t.info.Id=id;t.info.SpellFamilyFlags[1]=flag;t.amounts=amounts;for(unsigned i=0;i<3;++i)t.info.Effects[i].Effect=effects[i];for(bool slow:{false,true}){t.target.slow=slow;int fixed=(root==53351)?flat:0;int expected=int(1000*percent/100)+(root==53351?flat*2+400:root==56641&&slow?flat:0);assert(t.damage(1000,percent,fixed)==expected);assert(t.SchoolSuppressed()==(root==56641));}t.caster.area=false;assert(!t.SchoolSuppressed());}
int main(){@CASES@}
