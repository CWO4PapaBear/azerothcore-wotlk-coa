#include <cassert>
#include <cstdint>
#include <cstddef>
#include <initializer_list>
using uint32=std::uint32_t;using int32=std::int32_t;using SpellEffIndex=int;using TempSummonType=int;using AuraEffectHandleModes=int;using AuraRemoveMode=int;
constexpr int SPELL_EFFECT_HANDLE_HIT=1,SPELLMOD_DURATION=1,TEMPSUMMON_DEAD_DESPAWN=1,TEMPSUMMON_TIMED_DESPAWN=2,SUMMON_CATEGORY_ALLY=1,SUMMON_PROP_FLAG_ONLY_VISIBLE_TO_SUMMONER=16,AURA_REMOVE_BY_DEATH=4,SPELL_WARLOCK_CURSE_OF_DOOM_EFFECT=18662;
#define LOG_ERROR(...) ((void)0)
struct Position{float x=30,y=40,z=50,o=1;};struct SummonPropertiesEntry{uint32 Id=1221,Category=0,Type=0,Flags=1;};
struct PropertiesStore{SummonPropertiesEntry row;bool available=true;SummonPropertiesEntry const* LookupEntry(uint32 id){return available&&id==1221?&row:nullptr;}}sSummonPropertiesStore;
struct TempSummon{int type=0,owners=0,factions=0;void SetTempSummonType(int t){type=t;}void SetOwnerGUID(uint32){++owners;}void SetFaction(uint32){++factions;}};
struct WorldObject;struct Unit;struct Player;
struct Map{TempSummon summoned;uint32 entry=0,duration=0,count=0;WorldObject* actor=nullptr;Position where;bool fail=false,personal=false;TempSummon* SummonCreature(uint32 id,Position pos,SummonPropertiesEntry const*,uint32 dur,WorldObject* owner,uint32,uint32,bool hidden){++count;entry=id;where=pos;duration=dur;actor=owner;personal=hidden;return fail?nullptr:&summoned;}};
struct WorldObject{Map* map=nullptr;Position position;Map* FindMap()const{return map;}TempSummon* SummonCreature(uint32,Position const&,TempSummonType,uint32,uint32,SummonPropertiesEntry const*,bool)const;};
struct AuraEffect{};
struct Unit:WorldObject{bool pet=false;Unit* owner=nullptr;bool IsPet(){return pet;}Unit* GetOwner(){return owner;}virtual Player* ToPlayer(){return nullptr;}virtual Player* GetSpellModOwner(){return nullptr;}uint32 GetGUID(){return 7;}uint32 GetFaction(){return 1;}Position GetRandomPoint(Position p,float){return p;}virtual ~Unit()=default;};
struct Player:Unit{bool xp=true;int casts=0;Player* ToPlayer()override{return this;}Player* GetSpellModOwner()override{return this;}void ApplySpellMod(uint32,int,int32&){}bool isHonorOrXPTarget(Unit*){return xp;}void CastSpell(Unit*,uint32,bool,std::nullptr_t,AuraEffect const*);};
struct SpellInfo{uint32 Id=18662;int duration=15000;struct Effect{uint32 MiscValue=11859,MiscValueB=1221;float CalcRadius(){return 0;}}Effects[3];int GetDuration(){return duration;}};
struct SpellValue{uint32 MiscVal[3]{};};
struct Spell{int effectHandleMode=1,damage=60;SpellInfo* m_spellInfo;SpellValue* m_spellValue;Unit* m_originalCaster;Unit* m_caster;Position* destTarget;int logs=0;void ExecuteLogEffectSummonObject(int,TempSummon*){++logs;}void EffectSummonType(SpellEffIndex);};
@FORWARD@
@SUMMON@
void Player::CastSpell(Unit* target,uint32 id,bool triggered,std::nullptr_t,AuraEffect const*){assert(id==18662&&triggered);++casts;SpellInfo info;SpellValue value;Spell spell{1,60,&info,&value,this,this,&target->position};spell.EffectSummonType(0);}
struct Application{int mode=4;int GetRemoveMode(){return mode;}};
struct Doom{Player* caster;Unit* target;Application app;bool expired=true;Player* GetCaster(){return caster;}Unit* GetTarget(){return target;}Application* GetTargetApplication(){return &app;}bool IsExpired(){return expired;}@CALLBACK@};
int main(){for(uint32 rank:{603u,30910u,47867u}){(void)rank;Map map;Player player;player.map=&map;Unit corpse;Doom doom{&player,&corpse,{},true};AuraEffect effect;doom.OnRemove(&effect,0);assert(map.count==1&&map.entry==11859&&map.duration==15000&&map.actor==&player&&!map.personal&&map.where.x==corpse.position.x&&map.summoned.type==2&&!map.summoned.owners&&!map.summoned.factions);doom.expired=false;doom.OnRemove(&effect,0);doom.expired=true;doom.app.mode=1;doom.OnRemove(&effect,0);doom.app.mode=4;player.xp=false;doom.OnRemove(&effect,0);doom.caster=nullptr;doom.OnRemove(&effect,0);assert(map.count==1);}
 for(int guard=0;guard<6;++guard){Map map;Player player;player.map=&map;SpellInfo info;SpellValue value;Position dst;Spell spell{1,60,&info,&value,&player,&player,&dst};if(guard==0)spell.effectHandleMode=0;if(guard==1)info.Effects[0].MiscValue=0;if(guard==2)sSummonPropertiesStore.available=false;if(guard==3)spell.m_originalCaster=nullptr;if(guard==4)player.map=nullptr;if(guard==5)map.fail=true;spell.EffectSummonType(0);assert(spell.logs==0&&map.count==(guard==5?1u:0u));sSummonPropertiesStore.available=true;}
}
