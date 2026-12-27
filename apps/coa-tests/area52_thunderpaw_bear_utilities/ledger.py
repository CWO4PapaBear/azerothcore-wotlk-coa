from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
u=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();d=(root/'src/server/scripts/Spells/spell_druid.cpp').read_text();a=(root/'src/server/game/Spells/Auras/SpellAuras.h').read_text();cl=d[d.index('class spell_dru_frenzied_regeneration'):];full=block(d,'class spell_dru_frenzied_regeneration')
assert 'bool Load(' not in full
body=block(u,'uint32 Unit::DealDamage(');start=body.index('int32 const healthChange = victim->ModifyHealth(-int32(damage));');end=body.index('if (damagetype == DIRECT_DAMAGE',start);boundary=body[start:end]
assert body.index('if (victim->CanSparringWith(attacker))')<start and body.index('GetCommandStatus(CHEAT_GOD)')<start and body.index('if (!damage)')<start
assert 'EFFECT_1, SPELL_AURA_DUMMY, AURA_EFFECT_HANDLE_REAL' in full
code=r'''
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <climits>
#include <map>
#include <initializer_list>
using uint32=unsigned;using uint64=uint64_t;using int32=int;using int64=int64_t;using AuraEffectHandleModes=int;
constexpr unsigned AURA_REMOVE_BY_EXPIRE=1,SPELL_DRUID_FRENZIED_REGENERATION_HEAL=22845,SPELLVALUE_BASE_POINT0=0;
struct Aura{std::map<unsigned,uint64>m_scriptValues;unsigned caster=1;@SET@ @GET@};
struct AuraEffect{};struct Application{unsigned mode=1;unsigned GetRemoveMode(){return mode;}};
struct Unit{bool player=true,owned=false,area=true,world=true;unsigned health=10000,maximum=10000,guid=1,casts=0,last=0;int heal=0;Aura*aura=nullptr;Unit*ToPlayer(){return player?this:nullptr;}bool IsAlive(){return health!=0;}bool IsInWorld(){return world;}bool IsCharmedOwnedByPlayerOrPlayer()const{return player||owned;}unsigned GetGUID(){return guid;}unsigned GetHealth(){return health;}unsigned GetMaxHealth(){return maximum;}void SetHealth(int64 n){health=unsigned(n);}Aura*GetAura(unsigned id,unsigned caster){return id==22842&&aura&&aura->caster==caster?aura:nullptr;}int32 ModifyHealth(int32);void CastCustomSpell(unsigned id,unsigned,int amount,Unit*,bool,void*,AuraEffect const*,unsigned){++casts;last=id;heal=amount;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
@MODIFY@
@RECORD@
void Resolve(Unit*victim,Unit const*attacker,unsigned damage){@BOUNDARY@}
struct Script{Aura*aura;Unit*owner;Application app{};unsigned caster=1;Aura*GetAura(){return aura;}Unit*GetTarget(){return owner;}Application*GetTargetApplication(){return &app;}unsigned GetCasterGUID(){return caster;}@REMOVE@};
int main(){Unit owner,npc,player,pet;Aura aura;owner.aura=&aura;npc.player=false;pet.player=false;pet.owned=true;Script script{&aura,&owner};AuraEffect effect;
Resolve(&owner,&npc,1000);assert(owner.health==9000&&aura.GetScriptValue(22842)==2000);script.AfterRemove(&effect,1);assert(owner.casts==1&&owner.last==22845&&owner.heal==500&&!aura.GetScriptValue(22842));script.AfterRemove(&effect,1);assert(owner.casts==1);
for(auto*source:{&player,&pet}){owner.health=10000;Resolve(&owner,source,1000);script.AfterRemove(&effect,1);assert(owner.heal==250);}
owner.health=10000;Resolve(&owner,&npc,1000);Resolve(&owner,&player,1000);assert(aura.GetScriptValue(22842)==3000);auto before=owner.casts;Resolve(&owner,&npc,0);assert(owner.casts==before&&aura.GetScriptValue(22842)==3000);script.AfterRemove(&effect,1);assert(owner.heal==750);
owner.health=10000;for(int n=0;n<4;++n)Resolve(&owner,&player,1);script.AfterRemove(&effect,1);assert(owner.heal==1);owner.health=10000;Resolve(&owner,nullptr,1000);script.AfterRemove(&effect,1);assert(owner.heal==500);
for(unsigned mode:{0u,2u,3u,4u,5u}){owner.health=10000;Resolve(&owner,&npc,1000);script.app.mode=mode;before=owner.casts;script.AfterRemove(&effect,1);assert(owner.casts==before&&!aura.GetScriptValue(22842));}script.app.mode=1;
for(unsigned guard:{0u,1u,2u,3u,4u}){owner.health=10000;Resolve(&owner,&npc,1000);before=owner.casts;if(guard==0)owner.health=0;if(guard==1)owner.world=false;if(guard==2)owner.area=false;if(guard==3)script.caster=2;if(guard==4)script.owner=nullptr;script.AfterRemove(&effect,1);assert(owner.casts==before&&!aura.GetScriptValue(22842));owner.health=10000;owner.world=true;owner.area=true;script.caster=1;script.owner=&owner;}
aura.caster=2;RecordArea52FrenziedDamage(&owner,&npc,1000);assert(!aura.GetScriptValue(22842));aura.caster=1;owner.area=false;RecordArea52FrenziedDamage(&owner,&npc,1000);assert(!aura.GetScriptValue(22842));owner.area=true;RecordArea52FrenziedDamage(nullptr,&npc,1000);
aura.SetScriptValue(22842,UINT64_MAX);RecordArea52FrenziedDamage(&owner,&npc,UINT32_MAX);assert(aura.GetScriptValue(22842)==uint64(INT32_MAX)*4);script.AfterRemove(&effect,1);assert(owner.heal==INT32_MAX);
Aura other;Unit second;second.guid=2;other.caster=2;second.aura=&other;Resolve(&second,&npc,100);assert(other.GetScriptValue(22842)==200&&!aura.GetScriptValue(22842));aura.SetScriptValue(22842,2000);auto retained=aura.GetScriptValue(22842);assert(retained==2000);Resolve(&owner,&npc,100);assert(aura.GetScriptValue(22842)==2200);script.AfterRemove(&effect,1);assert(owner.heal==550);}
'''
for k,v in [('SET',block(a,'void SetScriptValue(')),('GET',block(a,'uint64 GetScriptValue(')),('MODIFY',block(u,'int32 Unit::ModifyHealth(')),('RECORD',block(u,'static void RecordArea52FrenziedDamage(')),('BOUNDARY',boundary),('REMOVE',block(cl,'void AfterRemove('))]:code=code.replace('@'+k+'@',v)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Frenzied record/finalModifyHealthcaller/ModifyHealth/nativeAuraSetGet/AfterRemove: PvE/PvP/pet/null/mixed damage and fractionalrounding,0resolveddamage,expiryonly+once,death/cancel/dispel/foreigncaster/outofworld/realm cleanup, saturation andperownerisolation. God/absorb/duel/sparring gates structurallyprecedeextractedboundary; fullengineinputs are explicit resolveddamageadapter. Actualhelperhealing delivery separate.')

