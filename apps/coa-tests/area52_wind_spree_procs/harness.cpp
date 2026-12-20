#include <cassert>
#include <initializer_list>
using uint32=unsigned;
constexpr unsigned SPELL_ATTR3_SUPPRESS_CASTER_PROCS=0x10000,SPELL_ATTR4_SUPPRESS_WEAPON_PROCS=0x800000,SPELL_ATTR0_CANCELS_AUTO_ATTACK_COMBAT=1,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,SPELL_MISS_IMMUNE2=99;
bool Area52WindMetadataEnabled=false;
struct FixtureDuration {uint32 ID=0;int Duration=0;};
struct FixtureDurationStore {FixtureDuration three{27,3000};FixtureDuration const* LookupEntry(uint32 id){assert(id==27);return &three;}} sSpellDurationStore;
constexpr int EFFECT_0=0,EFFECT_1=1,SPELL_AURA_NONE=0,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELL_AURA_DUMMY=4,SPELLMOD_RANGE=5;
struct flag96 {uint32 a,b,c;flag96(uint32 x=0,uint32 y=0,uint32 z=0):a(x),b(y),c(z){}};
struct MetadataEffect {int EffectIndex=0,Effect=0,ApplyAuraName=0,MiscValue=0,BasePoints=0;flag96 SpellClassMask;};
struct SpellInfo{
    uint32 SpellFamilyName=0;unsigned Id;
    MetadataEffect Effects[3];
    FixtureDuration const* DurationEntry=nullptr;unsigned AttributesEx3=0,AttributesEx4=0;int DmgClass=2;bool HasAttribute(unsigned a){return a==0x10000?(AttributesEx3&a):a==0x800000?(AttributesEx4&a):false;}float Speed=0.0f;uint32 EquippedItemSubClassMask=0;};
@CONFIG@
struct Unit{bool CanProc(){return true;}bool IsPlayer(){return true;}};
bool CanExecuteTriggersOnHit(int){return true;}
int main(){Unit unit;auto*unitTarget=&unit;auto*caster=&unit;int mask=1,missInfo=0;
for(bool area:{false,true}){Area52WindMetadataEnabled=area;for(unsigned id:{57841u,57842u}){SpellInfo info;info.Id=id;ConfigureArea52WindTalents(&info);auto*m_spellInfo=&info;bool proc=@PROC@;bool weapon=@WEAPON@;assert(proc==(!area||id==57841));assert(weapon==proc);}}}
