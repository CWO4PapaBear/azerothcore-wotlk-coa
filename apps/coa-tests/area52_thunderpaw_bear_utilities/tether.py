from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
h=(root/'src/server/scripts/Spells/spell_hunter.cpp').read_text();h=h[h.index('class spell_hun_tame_beast'):]
creature=(root/'src/server/game/Entities/Creature/CreatureData.h').read_text()
e=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();info=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
code=r'''
#include <cassert>
#include <cstdint>
#include <set>
using uint32=std::uint32_t;using uint8=std::uint8_t;using SpellCastResult=int;using SpellEffIndex=int;
constexpr unsigned CREATURE_TYPE_FLAG_TAMEABLE=1,CREATURE_TYPE_FLAG_TAMEABLE_EXOTIC=0x10000;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_DONT_REPORT=1,SPELL_FAILED_ALREADY_HAVE_SUMMON=2,PET_TAME_INVALID_CREATURE=3,PET_TAME_TOO_HIGHLEVEL=4,PET_TAME_CANT_CONTROL_EXOTIC=5,PET_TAME_NOT_TAMEABLE=6,PET_TAME_TOO_MANY=7,PET_TAME_ANOTHER_SUMMON_ACTIVE=8,PET_TAME_CREATURE_ALREADY_OWNED=9,SPELLFAMILY_WARLOCK=5,SPELL_EFFECT_HANDLE_HIT_TARGET=1,CLASS_HUNTER=3,CLASS_CONTEXT_PET=1,UNIT_FIELD_LEVEL=1,PET_SAVE_AS_CURRENT=0;
struct Player;struct Creature;struct Pet;struct Template{uint32 type=4,family=1,type_flags=1;@EXOTIC@ @TAMEABLE@};
struct Unit{bool player=false,creature=false,hunter=false;uint8 level=80;uint32 typeMask=8,petGuid=0;int failure=0;Pet* created=nullptr;int minions=0;virtual ~Unit()=default;bool IsPlayer()const{return player;}bool IsCreature(){return creature;}Player* ToPlayer();Creature* ToCreature();uint32 GetCreatureTypeMask()const{return typeMask;}uint8 GetLevel(){return level;}uint32 GetPetGUID(){return petGuid;}bool IsClass(int,int){return hunter;}void SendTameFailure(int f){failure=f;}Pet* CreateTamedPetFrom(Creature*,uint32){return created;}void SetMinion(Pet*,bool){++minions;}};
struct PetStable{bool CurrentPet=false,unslotted=false;void* GetUnslottedHunterPet()const{return unslotted?(void*)this:nullptr;}};
struct Player:Unit{bool exotic=false;uint32 charm=0;int initialized=0;std::set<uint32> known={91606};PetStable stable;Player(){player=true;}bool CanTameExoticPets(){return exotic;}PetStable const* GetPetStable(){return &stable;}uint32 GetCharmGUID(){return charm;}bool HasSpell(uint32 id){return known.contains(id);}void PetSpellInitialize(){++initialized;}};
struct Creature:Unit{Template proto;bool pet=false;uint32 owner=0;int despawns=0;Creature(){creature=true;}Template* GetCreatureTemplate(){return &proto;}uint32 GetOwnerGUID(){return owner;}bool IsPet(){return pet;}void DespawnOrUnsummon(){++despawns;}};
Player* Unit::ToPlayer(){return player?static_cast<Player*>(this):nullptr;}Creature* Unit::ToCreature(){return creature?static_cast<Creature*>(this):nullptr;}
struct Map{int adds=0;void AddToMap(Creature*,bool){++adds;}};
struct Pet:Creature{Map map;int talents=0,saves=0;uint32 lastLevel=0;void SetUInt32Value(int,uint32 v){lastLevel=v;}Map* GetMap(){return &map;}void InitTalentForLevel(){++talents;}void SavePetToDB(int mode){assert(mode==PET_SAVE_AS_CURRENT);++saves;}};
struct SpellInfo{uint32 Id=91603,SpellFamilyName=0,TargetCreatureType=8,category=0;uint32 GetCategory()const{return category;}bool CheckTargetCreatureType(Unit const*)const;};
@TYPE@
namespace Area52DeadPet{bool Process(Player*){return true;} void Queue(Player*){}};
struct Check{Unit* caster;Unit* target;Unit* GetCaster(){return caster;}Unit* GetExplTargetUnit(){return target;}@CHECK@};
namespace AscensionTaming{bool Attention=true;bool HasDominationAttention(Unit*,Creature*,uint32){return Attention;}}
struct Spell{int effectHandleMode=1;Unit* m_caster;Unit* unitTarget;SpellInfo* m_spellInfo;struct Trigger{SpellInfo const* spellInfo;}m_triggeredByAuraSpell;int finished=0;void finish(){++finished;}void EffectTameCreature(SpellEffIndex);};
@EFFECT@
int main(){Player p;Creature c;Check check{&p,&c};SpellInfo data;assert(data.CheckTargetCreatureType(&c));c.typeMask=4;assert(!data.CheckTargetCreatureType(&c));c.typeMask=8;assert(check.CheckCast()==SPELL_CAST_OK);
 c.level=81;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT&&p.failure==PET_TAME_TOO_HIGHLEVEL);c.level=80;c.proto.type_flags|=CREATURE_TYPE_FLAG_TAMEABLE_EXOTIC;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT&&p.failure==PET_TAME_CANT_CONTROL_EXOTIC);p.exotic=true;assert(check.CheckCast()==SPELL_CAST_OK);c.proto.type_flags=0;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT&&p.failure==PET_TAME_NOT_TAMEABLE);c.proto.type_flags=CREATURE_TYPE_FLAG_TAMEABLE;c.proto.type_flags&=~CREATURE_TYPE_FLAG_TAMEABLE_EXOTIC;
 p.stable.CurrentPet=true;assert(check.CheckCast()==SPELL_FAILED_ALREADY_HAVE_SUMMON);p.stable.CurrentPet=false;p.stable.unslotted=true;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT&&p.failure==PET_TAME_TOO_MANY);p.stable.unslotted=false;p.charm=1;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT&&p.failure==PET_TAME_ANOTHER_SUMMON_ACTIVE);p.charm=0;c.owner=1;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT&&p.failure==PET_TAME_CREATURE_ALREADY_OWNED);c.owner=0;
 check.target=nullptr;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT);check.target=&p;assert(check.CheckCast()==SPELL_FAILED_DONT_REPORT);check.target=&c;
 Pet pet;p.created=&pet;SpellInfo channel;channel.Id=91606;Spell tame{1,&p,&c,&data,{&channel}};c.level=10;tame.EffectTameCreature(0);assert(pet.lastLevel==75&&pet.map.adds==1&&pet.saves==1&&pet.talents==1&&p.initialized==1&&p.minions==1&&c.despawns==1);
 p.petGuid=1;tame.EffectTameCreature(0);assert(pet.saves==1);p.petGuid=0;c.pet=true;tame.EffectTameCreature(0);assert(pet.saves==1);c.pet=false;p.known.clear();tame.EffectTameCreature(0);assert(pet.saves==1);p.known={91606};p.created=nullptr;tame.EffectTameCreature(0);assert(c.despawns==1);
 SpellInfo doom;doom.SpellFamilyName=SPELLFAMILY_WARLOCK;doom.category=1179;assert(!doom.CheckTargetCreatureType(&p));assert(doom.CheckTargetCreatureType(&c));
}
'''.replace('@TYPE@',block(info,'bool SpellInfo::CheckTargetCreatureType(')).replace('@CHECK@',block(h,'SpellCastResult CheckCast()')).replace('@EFFECT@',block(e,'void Spell::EffectTameCreature(')).replace('@EXOTIC@',block(creature,'bool IsExotic() const')).replace('@TAMEABLE@',block(creature,'bool IsTameable(bool exotic) const'))
import json
r=json.loads(Path(__file__).with_name('records.json').read_text());assert r['91606']['fields'][17]==8 and r['91606']['fields'][117]==91603 and r['91603']['fields'][71]==55 and r['91603']['fields'][17]==8
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS Elemental91606->91603 bound native tame CheckCast+creaturetype filter+EffectTameCreature: type/level/exotic/tameable/owned/current/unslotted/charm guards; authorized nonhunter channel creates,levels,storescurrent pet once; failures preserve creature. Actual DBtransaction/serialization and channel hit/timing are adapters. CurseDoom no-player filter also executed.')
