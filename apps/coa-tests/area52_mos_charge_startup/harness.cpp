#include <vector>
#include <string_view>
#include "AscensionMysticSpellGrants.h"
#include "AscensionFreePickLinkedSpells.h"
#include "Area52StewardRules.h"
#define LOG_INFO(...) ((void)0)
constexpr int SKILL_CATEGORY_CLASS=7,SPELL_AURA_MOD_HEALING_RECEIVED=283;
bool realm=true,catalogReady=true,mysticReady=true;
namespace Area52MysticRealm{bool UsesFreePickEngine(){return realm;}}
struct DurationStore{Duration value;Duration const* LookupEntry(uint32 id){return id==31?&value:nullptr;}}sSpellDurationStore;
@METADATA@
struct Config{template<class T>T GetOption(char const*,T){return T(realm);}}config;auto* sConfigMgr=&config;
std::string GetClientDBCPath(char const* name){return name;}
namespace AscensionMysticEnchant{struct Catalog{std::map<uint32,int> BySpell;};Catalog Data;bool Active=false;std::set<uint32> TestAccess;uint32 accessRefreshes=0;
bool LoadCatalog(Catalog& data,std::string const&){if(!mysticReady)return false;data.BySpell={{986162,0},{81389,0},{944401,0}};return true;}
void RefreshTestAccess(){++accessRefreshes;}
@LOAD@
@START@
}
namespace Area52Worldforged{void RefreshAccess();}
@ACCESS@
struct Area52ChargeMetadata{uint32 Maximum,Recovery,Key,Category;};struct ClientCharge{uint32 Maximum,RecoveryMs,Category;};std::map<uint32,Area52ChargeMetadata>Area52OriginalCharges;std::map<uint32,uint32>Area52ClientChargeCategories;std::map<uint32,ClientCharge> clientCharges{{986165,{2,6000,70}},{6178,{2,16000,9}},{11578,{2,16000,9}}};
auto const& ClientSpellCharges(bool){return clientCharges;}bool IsCustomClassFamily(uint32){return false;}
struct ClientDBC{bool Load(std::string const&,int){return true;}uint32 GetRecordCount(){return 1;}struct Row{uint32 GetUInt32(uint32){return 70;}};Row GetRecord(uint32){return {};}};
@CHARGES@
struct SkillAbility{uint32 ClassMask=0,SkillLine=0,Spell=0;};struct AbilityStore{uint32 GetNumRows(){return 0;}SkillAbility const* LookupEntry(uint32){return nullptr;}}sSkillLineAbilityStore;
struct Skill{uint32 categoryId=7;};struct SkillStore{Skill const* LookupEntry(uint32){return nullptr;}}sSkillLineStore;
uint32 contractsRefreshed=0;void RefreshArea52DruidControlContracts(){}void RefreshArea52StewardTalentContracts(){++contractsRefreshed;}
namespace AscensionFreePick{bool& Active=::enabled;struct Entry{std::vector<uint32>Spells;uint32 TE=0;};struct Catalog{std::map<uint32,Entry> Entries;std::vector<uint32>Budgets;};Catalog Data;std::set<uint32>ClassSpells,TalentSpells;
bool LoadCatalog(Catalog& data){if(!catalogReady||!realm)return false;data.Entries={{1,{{8921,139,5143,100,6178,11578},0}}};return true;}
void ExpandGrantedSpells(std::set<uint32>&,bool){}
@INIT@
}
void cold(){enabled=false;setup();for(uint32 id:{100u,6178u,11578u})manager.infos[id];Area52OriginalCharges.clear();Area52ClientChargeCategories.clear();for(auto&[id,info]:manager.infos){info.Id=id;info.MaxCharges=0;info.ChargeRecoveryTime=0;info.ChargeCategoryId=0;info.ChargeRecoveryKey=0;}manager.infos[986165].Effects[0].Amplitude=800;for(auto&[id,info]:manager.infos){(void)id;OnLoadSpellCustomAttr(&info);}}
int main(){cold();assert(manager.infos[986165].Effects[0].Amplitude==1000);AscensionMysticEnchant::OnStartup();assert(Connected.empty());assert(!manager.GetSpellProcEntry(986164));assert(manager.infos[986165].MaxCharges==0);
 catalogReady=false;AscensionFreePick::Initialize(true);assert(!enabled&&Connected.empty());catalogReady=true;AscensionFreePick::Initialize(true);assert(enabled&&Connected.size()==3);assert(manager.infos[986165].MaxCharges==2&&manager.infos[986165].ChargeRecoveryTime==6000);assert(Area52OriginalCharges.contains(986165));for(uint32 id:{6178u,11578u}){auto const& c=manager.infos[id];assert(c.MaxCharges==2&&c.ChargeRecoveryTime==16000&&c.ChargeRecoveryKey==100&&c.ChargeCategoryId==9);}assert(manager.infos[100].MaxCharges==0);assert(manager.GetSpellProcEntry(986164));auto state=Connected;AscensionMysticEnchant::OnStartup();assert(Connected==state);AscensionFreePick::Initialize(true);assert(Connected==state&&manager.infos[986165].MaxCharges==2);
 auto bindings=objects.bindings;auto [begin,end]=objects.bindings.equal_range(986163);assert(begin!=end);objects.bindings.erase(begin);AscensionFreePick::Initialize(true);assert(!Connected.count(986162));objects.bindings=bindings;AscensionFreePick::Initialize(true);assert(Connected.count(986162));
 AscensionFreePick::Initialize(false);assert(!enabled&&Connected.empty()&&manager.infos[986165].MaxCharges==0&&!manager.GetSpellProcEntry(986164));AscensionFreePick::Initialize(true);assert(Connected.size()==3&&manager.infos[986165].MaxCharges==2);
 realm=false;AscensionFreePick::Initialize(true);assert(Connected.empty()&&!enabled&&manager.infos[986165].MaxCharges==0);realm=true;mysticReady=false;AscensionFreePick::Initialize(true);assert(Connected.empty()&&manager.infos[986165].MaxCharges==0);mysticReady=true;AscensionFreePick::Initialize(true);assert(Connected.size()==3);assert(contractsRefreshed>=8);
}
