#include <cassert>
#include <set>
using uint32=unsigned;
constexpr int SUMMON_TYPE_LIGHTWELL=1;
#define LOG_ERROR(...) ((void)0)
struct TempSummon;struct Player;
struct Unit{std::set<Unit*>m_Controlled;uint32 guid=1,ownerGuid=0,charmerGuid=0;bool player=false,guardian=true,summon=true;virtual ~Unit()=default;bool IsPlayer(){return player;}virtual Player* ToPlayer(){return nullptr;}uint32 GetGUID(){return guid;}uint32 GetCharmerGUID(){return charmerGuid;}uint32 GetOwnerGUID(){return ownerGuid;}bool IsSummon(){return summon;}bool IsGuardian(){return guardian;}virtual TempSummon* ToTempSummon(){return nullptr;}void RemoveCharmAuras(){}uint32 GetEntry(){return 31216;}void RemoveAllControlled(bool);void SetMinion(Unit* u,bool add){if(add)m_Controlled.insert(u);else m_Controlled.erase(u);}};
struct Player:Unit{Player(){player=true;}Player* ToPlayer()override{return this;}void StopCastingCharm(){}};
struct TempSummon:Unit{struct Properties{int Type=0;}properties;Properties* m_Properties=&properties;int unsummons=0;bool inWorld=true;Unit* owner=nullptr;TempSummon* ToTempSummon()override{return this;}void UnSummon(){++unsummons;}void RemoveFromWorld(){inWorld=false;}bool IsInWorld(){return inWorld;}Unit* GetOwner(){return owner;}};
struct Minion:TempSummon{bool guardianPet=false;bool IsGuardianPet(){return guardianPet;}void RemoveFromWorld();};
@REMOVE_CONTROLLED@
@REMOVE_WORLD@
int main(){for(bool death:{false,true}){Player owner;Minion a,b,c;for(auto* image:{&a,&b,&c}){image->owner=&owner;image->ownerGuid=owner.guid;owner.SetMinion(image,true);}owner.RemoveAllControlled(death);assert(a.unsummons==1&&b.unsummons==1&&c.unsummons==1);for(auto* image:{&a,&b,&c})image->RemoveFromWorld();assert(owner.m_Controlled.empty());a.RemoveFromWorld();assert(owner.m_Controlled.empty());}
 Unit creature;Minion guardian;guardian.ownerGuid=creature.guid;creature.m_Controlled.insert(&guardian);creature.RemoveAllControlled(true);assert(guardian.unsummons==0);creature.RemoveAllControlled(false);assert(guardian.unsummons==1);
 Player owner;Minion lightwell;lightwell.ownerGuid=owner.guid;lightwell.properties.Type=SUMMON_TYPE_LIGHTWELL;owner.m_Controlled.insert(&lightwell);owner.RemoveAllControlled(true);assert(lightwell.unsummons==0);
}
