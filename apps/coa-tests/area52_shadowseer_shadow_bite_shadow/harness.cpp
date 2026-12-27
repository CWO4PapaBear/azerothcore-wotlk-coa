#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <vector>
using uint32=uint32_t;using int32=int32_t;using ObjectGuid=unsigned;using AuraType=int;using SpellSchoolMask=unsigned;
constexpr int SPELL_AURA_PERIODIC_DAMAGE=3,SPELL_AURA_PERIODIC_DAMAGE_PERCENT=89,SPELL_AURA_PERIODIC_LEECH=53,SPELL_AURA_NONE=0,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELLFAMILY_WARLOCK=5;
constexpr unsigned SPELL_SCHOOL_MASK_NONE=0,SPELL_SCHOOL_MASK_SHADOW=32,SPELL_SCHOOL_MASK_NATURE=8,SPELL_SCHOOL_MASK_FIRE=4;
template<class A,class B>void AddPct(A&a,B b){a+=a*b/100.f;}
struct SpellInfo{unsigned school=32;unsigned GetSchoolMask()const{return school;}unsigned Id=54049;std::array<unsigned,3>SpellFamilyFlags{0,0x400000,0};};
struct AuraEffect{SpellInfo info;SpellInfo const*GetSpellInfo()const{return &info;}unsigned caster=1,family=5,id=0;unsigned GetCasterGUID()const{return caster;}unsigned GetId(){return id;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect*>;std::map<int,AuraEffectList>effects;bool pet=true,player=false,creature=true;Unit*owner=nullptr;AuraEffect*talent=nullptr;unsigned restores=0;int restored=0;bool IsPet(){return pet;}bool IsCreature(){return creature;}Unit*GetOwner(){return owner;}Unit*ToPlayer(){return player?this:nullptr;}unsigned GetOwnerGUID(){return 1;}AuraEffectList const&GetAuraEffectsByType(int t)const{static AuraEffectList empty;auto i=effects.find(t);return i==effects.end()?empty:i->second;}uint32 GetDoTsByCaster(unsigned)const;float DamageBonus(Unit const*,SpellInfo const*,float=1);AuraEffect*GetAuraEffect(int t,int family,int icon,int index){assert(t==107&&family==5&&icon==214&&index==0);return talent;}void CastCustomSpell(Unit*target,unsigned id,int*amount,void*,void*,bool triggered){assert(target==this&&id==54425&&triggered);++restores;restored=*amount;}};using Player=Unit;
namespace AscensionFreePick{bool enabled=true;bool Applies(Unit*p){return enabled&&p;}}
unsigned CountRoothoundDots(Unit const*,unsigned,unsigned){assert(false);return 0;}
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id>=54049&&id<=54053?54049:id;}unsigned GetSpellTwinSource(unsigned id){return id;}}manager;auto*sSpellMgr=&manager;
@NATIVE@
int main(){
for(bool enabled:{false,true})for(unsigned id:{@IDS@})for(unsigned family:{3u,5u,6u})for(unsigned school:{1u,4u,8u,16u,32u,36u})for(int type:{3,89,53,8})for(unsigned n=0;n<=10;++n)for(float existing:{1.f,1.05f}){
 AscensionFreePick::enabled=enabled;Unit pet,target,owner;owner.player=true;pet.owner=&owner;SpellInfo spell;spell.Id=id;
 std::vector<AuraEffect>own(n),foreign(2);for(auto&e:own){e.family=family;e.info.school=school;target.effects[type].push_back(&e);}for(auto&e:foreign){e.caster=2;e.info.school=school;target.effects[type].push_back(&e);}
 unsigned expected=enabled?((type==3||type==89||type==53)&&(school&32)?n:0):((type==3||type==89)?n:0);
 assert(std::abs(pet.DamageBonus(&target,&spell,existing)-existing*(1+.15f*expected))<.0001f);
 pet.pet=false;assert(pet.DamageBonus(&target,&spell,existing)==existing);pet.pet=true;
 spell.SpellFamilyFlags[1]=0;assert(pet.DamageBonus(&target,&spell,existing)==existing);
}
for(unsigned id:{@IDS@}){Unit pet,owner;SpellInfo spell;spell.Id=id;Mana(&pet,&spell);assert(!pet.restores);pet.owner=&owner;Mana(&pet,&spell);assert(!pet.restores);owner.player=true;Mana(&pet,&spell);assert(!pet.restores);AuraEffect talent;owner.talent=&talent;talent.id=54037;Mana(&pet,&spell);assert(pet.restores==1&&pet.restored==4);talent.id=54038;Mana(&pet,&spell);assert(pet.restores==2&&pet.restored==8);pet.pet=false;Mana(&pet,&spell);assert(pet.restores==2);pet.pet=true;spell.SpellFamilyFlags[1]=0;Mana(&pet,&spell);assert(pet.restores==2);}
}
