
from pathlib import Path
import os,re,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
source=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();native=block(source,'class area52_capacitor_damage')+';'
assert source.count('new area52_capacitor_damage();')==1
defs=(root/'src/server/shared/SharedDefines.h').read_text();stun=int(re.search(r'\bMECHANIC_STUN\s*=\s*(\d+)',defs)[1]);assert stun<64
records=json.loads((scope/'dependency-records.json').read_text());ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text());ids=[spell for first,spell,rank in ranks if first==954518];assert len(ids)==8
cases=[]
for spell in ids:
 r=records[str(spell)]['fields'];assert r[71]==28;cases.append(f'Check({spell},{r[110]});')
code=r'''
#include <cassert>
#include <cstdint>
#include <climits>
#include <algorithm>
#include <bitset>
#include <initializer_list>
#include "AscensionSummonedEffects.h"
using namespace AscensionSummonedEffects;using uint8=std::uint8_t;using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;using int64=std::int64_t;
constexpr int MECHANIC_STUN=@STUN@,UNIT_CREATED_BY_SPELL=0,ALLSPELLHOOK_ON_CALCULATED_TARGET=0;
struct Guid{bool player=false;bool IsPlayer()const{return player;}};
struct CreatureImmunities{std::bitset<64> Mechanic;};struct Manager{CreatureImmunities immunity;CreatureImmunities const* GetCreatureImmunities(int id){return id?&immunity:nullptr;}}manager,*sSpellMgr=&manager;
struct TempSummon;struct Creature;
struct Unit{bool player=true,realm=true;uint32 created=0,entry=0;TempSummon* summon=nullptr;Creature* creature=nullptr;virtual ~Unit()=default;Unit* ToPlayer(){return player?this:nullptr;}TempSummon* ToTempSummon(){return summon;}bool IsCreature()const{return creature!=nullptr;}Creature* ToCreature(){return creature;}uint32 GetUInt32Value(int)const{return created;}uint32 GetEntry()const{return entry;}};
struct TempSummon:Unit{Unit* owner=nullptr;Unit* GetSummonerUnit(){return owner;}};
struct Creature:Unit{int _creatureImmunitiesId=1;Guid guid;Guid GetOwnerGUID()const{return guid;}bool HasMechanicTemplateImmunity(uint64)const;};
@IMMUNITY@
namespace Area52MysticRealm{bool UsesFreePickEngine(){return true;}}
namespace AscensionFreePick{bool Applies(Unit* p){return p&&p->realm;}}
@ROW@
@OWNER@
struct SpellInfo{uint32 Id=954519;};struct Spell{Unit* caster=nullptr;Unit* original=nullptr;SpellInfo info;Unit* GetCaster(){return caster;}Unit* GetOriginalCaster(){return original;}SpellInfo const* GetSpellInfo(){return &info;}};
struct TargetInfo{int32 damage=100,damageBeforeTakenMods=0;float area52AgilityCriticalDamage=0;};
struct AllSpellScript{AllSpellScript(char const*,std::initializer_list<int>){}virtual ~AllSpellScript()=default;virtual void OnSpellCalculatedTarget(Spell*,Unit*,TargetInfo&) {}};
@NATIVE@
void Check(uint32 spellId,uint32 entry){auto const* row=Find(spellId,entry,false);assert(row&&row->Kind==Behaviour::Delay&&row->Payload==954519&&row->Milliseconds==2000);
Unit owner,other;TempSummon source;source.summon=&source;source.player=false;source.owner=&owner;source.created=spellId;source.entry=entry;Creature target;target.player=false;target.creature=&target;Spell spell;spell.caster=&source;spell.original=&owner;TargetInfo hit;area52_capacitor_damage script;
manager.immunity.Mechanic.reset();manager.immunity.Mechanic.set(MECHANIC_STUN);
for(int input:{1,10,100,231,1000000,INT_MAX/4,INT_MAX}){hit.damage=input;hit.damageBeforeTakenMods=input;hit.area52AgilityCriticalDamage=25;script.OnSpellCalculatedTarget(&spell,&target,hit);assert(hit.damage==std::min<int64>(int64(input)*4,INT_MAX));assert(hit.damageBeforeTakenMods==std::min<int64>(int64(input)*4,INT_MAX)&&hit.area52AgilityCriticalDamage==100);}
auto unchanged=[&](){hit.damage=100;hit.damageBeforeTakenMods=50;hit.area52AgilityCriticalDamage=25;script.OnSpellCalculatedTarget(&spell,&target,hit);assert(hit.damage==100&&hit.damageBeforeTakenMods==50&&hit.area52AgilityCriticalDamage==25);};
manager.immunity.Mechanic.reset();unchanged();manager.immunity.Mechanic.set(MECHANIC_STUN);target.guid.player=true;unchanged();target.guid.player=false;target._creatureImmunitiesId=0;unchanged();target._creatureImmunitiesId=1;
spell.original=&other;unchanged();spell.original=&owner;owner.realm=false;unchanged();owner.realm=true;owner.player=false;unchanged();owner.player=true;source.owner=nullptr;unchanged();source.owner=&owner;source.summon=nullptr;unchanged();source.summon=&source;
source.entry=1;unchanged();source.entry=entry;spell.info.Id=954520;unchanged();spell.info.Id=954519;source.created=954514;unchanged();source.created=spellId;
for(int input:{0,-1}){hit.damage=input;script.OnSpellCalculatedTarget(&spell,&target,hit);assert(hit.damage==input);}hit.damage=100;script.OnSpellCalculatedTarget(nullptr,&target,hit);script.OnSpellCalculatedTarget(&spell,nullptr,hit);script.OnSpellCalculatedTarget(&spell,&other,hit);assert(hit.damage==100);
}
int main(){@CASES@}
'''.replace('@STUN@',str(stun)).replace('@IMMUNITY@',block((root/'src/server/game/Entities/Creature/Creature.cpp').read_text(),'bool Creature::HasMechanicTemplateImmunity(')).replace('@ROW@',block(source,'Summon const* RowOf(')).replace('@OWNER@',block(source,'Unit* OwnerOf(')).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Capacitor damage callback+RowOf/OwnerOf+complete Creature::HasMechanicTemplateImmunity:all8rank descriptors,2second delay, exact4xpositive damage/int32saturation, wrong owner/original/realm/rank/creature/payload/player/NPC/null/zero/negative rejection. Temporary-only immunity and player-controlled creatures receive no bonus. Event timer/summon transport/stun application and actual SQL immunity transport remain separate gates.')
