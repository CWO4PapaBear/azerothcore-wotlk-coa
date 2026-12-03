from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
def method(sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
code=r'''
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using int32=int;using ObjectGuid=int;using LootType=int;using SkillType=int;using SpellCastResult=int;using SpellEffIndex=int;
enum{SPELL_EFFECT_HANDLE_HIT_TARGET=1,GAMEOBJECT_TYPE_BUTTON=1,GAMEOBJECT_TYPE_GOOBER,GAMEOBJECT_TYPE_FLAGSTAND,GAMEOBJECT_TYPE_TRAP,GAMEOBJECT_TYPE_DOOR,GAMEOBJECT_TYPE_QUESTGIVER,GAMEOBJECT_TYPE_SPELL_FOCUS,GAMEOBJECT_TYPE_CHEST,BATTLEGROUND_EY,GO_JUST_DEACTIVATED,SKILL_NONE=0,SPELL_CAST_OK=0,LOOT_SKINNING=2,ITEM_FIELD_FLAGS=3,ITEM_FIELD_FLAG_UNLOCKED=4,ITEM_CHANGED=5,IN_MILLISECONDS=1000};
#define LOG_DEBUG(...) ((void)0)
#define LOG_ERROR(...) ((void)0)
struct Object{};struct Unit;struct GameObject;
struct Battleground{void EventPlayerClickedOnFlag(Unit*,GameObject*){}int GetBgTypeID(bool){return 0;}};
struct Unit:Object{bool player=true,gm=false;int loot=0,skillups=0;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}Battleground*GetBattleground(){return nullptr;}ObjectGuid GetGUID(){return 1;}uint32 GetPureSkillValue(int){return 200;}void UpdateGatherSkill(int,int,int){++skillups;}bool IsGameMaster(){return gm;}void PrepareGossipMenu(GameObject*,int,bool){}void SendPreparedGossip(GameObject*){}void SendLoot(int,int){++loot;}};using Player=Unit;
struct GameObjectTemplate{int type=GAMEOBJECT_TYPE_CHEST;struct{bool noDamageImmune=false;int linkedTrap=0;}button;struct{bool losOK=false;}goober;struct{int gossipID=0;}questgiver;struct{int linkedTrapId=0;}spellFocus,chest;int GetLockId()const{return 10;}int GetAutoCloseTime()const{return 0;}};
struct AIType{bool GossipHello(Unit*,bool){return false;}};
struct GameObject:Object{GameObjectTemplate info;bool spawned=true,skilled=false;int opened=0,state=0;AIType ai;GameObjectTemplate const*GetGOInfo(){return &info;}int GetGUID(){return 2;}void SetLootState(int n){state=n;}int getLootState(){return state;}Unit*GetOwner(){return nullptr;}void SetRespawnTime(int){}bool IsInSkillupList(int){return skilled;}void AddToSkillupList(int){skilled=true;}bool isSpawned(){return spawned;}int GetGoType(){return info.type;}void Use(Unit*){++opened;}AIType*AI(){return &ai;}void UseDoorOrButton(int,bool,Unit*){++opened;}void TriggeringLinkedGameObject(int,Unit*){}};
struct ItemTemplate{int LockID=10;};struct Item:Object{ItemTemplate info;Unit*owner;bool unlocked=false;int changes=0;ItemTemplate const*GetTemplate(){return &info;}int GetGUID(){return 3;}void SetFlag(int,int){unlocked=true;}Unit*GetOwner(){return owner;}void SetState(int,Unit*){++changes;}};
struct Manager{int GetSpellTwinSource(int id){return id;}}manager;auto*sSpellMgr=&manager;struct Outdoor{bool HandleOpenGo(Unit*,GameObject*){return false;}}outdoor;auto*sOutdoorPvPMgr=&outdoor;struct Scripts{bool OnGossipHello(Unit*,GameObject*){return false;}}scripts;auto*sScriptMgr=&scripts;
struct Info{int Id=1804;};struct Spell{Unit*m_caster;Info info;Info*m_spellInfo=&info;GameObject*gameObjTarget=nullptr;Item*itemTarget=nullptr,*m_CastItem=nullptr;int effectHandleMode=1,result=0,errors=0,logs=0;int CanOpenLock(int,uint32 lock,SkillType&skill,int32&req,int32&value){assert(lock==10);skill=633;req=100;value=200;return result;}void SendCastResult(int){++errors;}void ExecuteLogEffectOpenLock(int,Object*){++logs;}void SendLoot(ObjectGuid,LootType);void EffectOpenLock(int);};
@METHODS@
int main(){Unit player;Item item;item.owner=&player;Spell spell;spell.m_caster=&player;spell.itemTarget=&item;spell.result=1;spell.EffectOpenLock(0);assert(!item.unlocked&&item.changes==0&&spell.errors==1);spell.result=0;spell.EffectOpenLock(0);assert(item.unlocked&&item.changes==1&&player.skillups==1);spell.itemTarget=nullptr;GameObject chest;spell.gameObjTarget=&chest;spell.EffectOpenLock(0);spell.EffectOpenLock(0);assert(player.loot==2&&player.skillups==2);chest.spawned=false;spell.EffectOpenLock(0);assert(player.loot==2);GameObject door;door.info.type=GAMEOBJECT_TYPE_DOOR;spell.gameObjTarget=&door;spell.EffectOpenLock(0);assert(door.opened==1&&player.loot==2);int logs=spell.logs;spell.effectHandleMode=0;spell.EffectOpenLock(0);spell.effectHandleMode=1;player.player=false;spell.EffectOpenLock(0);player.player=true;spell.gameObjTarget=nullptr;spell.EffectOpenLock(0);assert(spell.logs==logs);}
'''.replace('@METHODS@',method('void Spell::SendLoot(')+'\n'+method('void Spell::EffectOpenLock('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native PickLock EffectOpenLock+SendLoot: failed admission never unlocks, item unlocked/dirty persistence flag, chest loot dispatch, one skillup per respawn, despawned chest refusal, door opening, mode/player/null guards. CanOpenLock is compositional adapter to separately passed native admission suite; object/inventory APIs record actual requested mutations.')
