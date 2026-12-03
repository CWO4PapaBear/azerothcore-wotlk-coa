from pathlib import Path
import subprocess,tempfile,re
root=Path(__file__).resolve().parents[3];s=(root/'src/server/scripts/Spells/spell_warlock.cpp').read_text();scope=s[s.index('class spell_warl_eye_of_kilrogg'):]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
constants='\n'.join('constexpr unsigned '+n+'='+re.search(r'\b'+n+r'\s*=\s*(\d+)',s+(root/'src/server/game/Entities/Pet/PetDefines.h').read_text())[1]+';' for n in ['NPC_EYE_OF_KILROGG','SPELL_WARLOCK_EYE_OF_KILROGG_FLY'])
code=r'''
#include <cassert>
#include <cstdint>
using AuraEffectHandleModes=int;struct AuraEffect{};
constexpr int MAP_OUTLAND=530,MAP_NORTHREND=571;
@CONSTANTS@
struct ObjectGuid{unsigned value=0;bool IsEmpty()const{return value==0;}void Clear(){value=0;}bool operator==(ObjectGuid const&)const=default;};
struct Player;struct TempSummon;
struct Unit{virtual ~Unit()=default;virtual Player* ToPlayer(){return nullptr;}virtual TempSummon* ToTempSummon(){return nullptr;}};
struct Creature:Unit{};
struct TempSummon:Creature{unsigned entry=NPC_EYE_OF_KILROGG,map=0;ObjectGuid guid{5},summoner{1};int unsummons=0,casts=0;TempSummon* ToTempSummon()override{return this;}unsigned GetEntry(){return entry;}ObjectGuid GetSummonerGUID(){return summoner;}ObjectGuid GetGUID(){return guid;}unsigned GetMapId(){return map;}void CastSpell(TempSummon*,unsigned,bool){++casts;}void UnSummon(){++unsummons;}};
struct Player:Unit{Unit* charm=nullptr;ObjectGuid guid{1};bool glyph=false;int dismissed=0,restored=0;Player* ToPlayer()override{return this;}Unit* GetCharm(){return charm;}ObjectGuid GetGUID(){return guid;}void UnsummonPetTemporaryIfAny(){++dismissed;}void ResummonPetTemporaryUnSummonedIfAny(){++restored;}bool HasAura(unsigned){return glyph;}};
namespace ObjectAccessor{Creature* found=nullptr;Creature* GetCreature(Player&,ObjectGuid){return found;}}
struct Eye{Unit* target;ObjectGuid eyeGuid;Unit* GetTarget(){return target;}void PreventDefaultAction(){}
@APPLY@
@REMOVE@
};
int main(){Player owner;TempSummon summon;owner.charm=&summon;ObjectAccessor::found=&summon;Eye eye{&owner,{}};eye.HandleAuraApply(nullptr,0);assert(owner.dismissed==1&&eye.eyeGuid==summon.guid&&summon.casts==0);eye.HandleAuraRemove(nullptr,0);assert(summon.unsummons==1&&owner.restored==1&&eye.eyeGuid.IsEmpty());eye.HandleAuraRemove(nullptr,0);assert(owner.restored==1&&summon.unsummons==1);
 summon.summoner={2};eye.HandleAuraApply(nullptr,0);assert(owner.dismissed==1&&eye.eyeGuid.IsEmpty());summon.summoner={1};summon.entry=1;eye.HandleAuraApply(nullptr,0);assert(owner.dismissed==1);summon.entry=NPC_EYE_OF_KILROGG;
 owner.glyph=true;summon.map=MAP_OUTLAND;eye.HandleAuraApply(nullptr,0);assert(summon.casts==1);summon.summoner={2};eye.HandleAuraRemove(nullptr,0);assert(summon.unsummons==1&&owner.restored==2);
 summon.summoner={1};summon.map=MAP_NORTHREND;eye.HandleAuraApply(nullptr,0);assert(summon.casts==2);ObjectAccessor::found=nullptr;eye.HandleAuraRemove(nullptr,0);assert(owner.restored==3);
 Unit notPlayer;eye.target=&notPlayer;eye.HandleAuraApply(nullptr,0);eye.HandleAuraRemove(nullptr,0);assert(owner.restored==3);
}
'''.replace('@CONSTANTS@',constants).replace('@APPLY@',block(scope,'void HandleAuraApply(')).replace('@REMOVE@',block(scope,'void HandleAuraRemove('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Eye of Kilrogg apply/remove callbacks: own-summon recognition, temporary pet preservation, foreign/wrong/missing summon safeguards, duplicate cleanup, glyph map limits. Possession/movement/stats and persistence remain native-engine followups.')
