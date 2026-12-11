#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int SPEC_MASK_ALL=3;
bool Enabled=true;
constexpr uint32 Exorcist=986280,GhostlyBlow=983240;
constexpr std::array<uint32,13> HeroicStrike={78,284,285,1608,11564,11565,11566,11567,25286,29707,30324,47449,47450};
constexpr std::array<uint32,10> ExorcistSlash={986281,986347,986348,986349,986350,986351,986352,986353,986354,986355};
struct Session {bool PlayerLogout(){return false;}};
constexpr uint32 Light=926573,Hook=92580,Deconstruction=954081;
constexpr std::array<uint32,8> Consecration={26573,20116,20922,20923,20924,27173,48818,48819};
constexpr std::array<uint32,9> Devastate={20243,302035,302036,302037,302038,30016,30022,47497,47498};
constexpr std::array<uint32,9> Deconstruct={954082,954443,954444,954445,954446,954447,954448,954449,954450};
struct Aura {int Stack=1,Duration=0,Maximum=0;int GetStackAmount(){return Stack;}void SetDuration(int v){Duration=v;}void SetMaxDuration(int v){Maximum=v;}};
struct Player {
 Session session;Session* GetSession(){return &session;}Player* ToPlayer(){return this;}uint32 GetGUID(){return 1;}void RemoveAurasDueToSpell(uint32 id,uint32){Auras.erase(id);}
 uint32 ArtOfWarRank=0;int Level=80;float AP=1000;bool IsHuman=false;Aura Sunder,Buff;
 bool IsPlayer(){return IsHuman;}int GetLevel(){return Level;}float GetTotalAttackPowerValue(int){return AP;}
 Aura* GetAura(uint32){return &Sunder;}Aura* AddAura(uint32,Player*){return &Buff;}
 bool Allowed=true;std::set<uint32> Permanent,Temporary,Auras;std::map<uint32,uint32> Replacements;
 bool HasAura(uint32 id){return Auras.contains(id);}
 bool HasSpell(uint32 id){return Permanent.contains(id)||Temporary.contains(id);}
 bool HasActiveSpell(uint32 id){return HasSpell(id);}
 void learnSpell(uint32 id,bool){Temporary.insert(id);}
 void removeSpell(uint32 id,int,bool){Temporary.erase(id);}
 void SetTemporarySpellReplacement(uint32 id,uint32 value){Replacements[id]=value;}
 uint32 GetTemporarySpellReplacement(uint32 id){return Replacements[id];}
};
using Unit=Player;using SpellEffIndex=int;using SpellCastResult=int;constexpr int SPELL_FAILED_BAD_TARGETS=1,SPELL_CAST_OK=0,BASE_ATTACK=0;
bool Applies(Player* player){return Enabled&&player&&player->Allowed;}
struct flag96 {};
struct Effect {int BasePoints=0;float BonusMultiplier=0;int Effect=0,ApplyAuraName=0,DieSides=0,MiscValue=0,TargetA=0;flag96 SpellClassMask;};
struct SpellInfo {uint32 Id=0,SpellLevel=1,SchoolMask=0,CasterAuraSpell=0,ProcFlags=0,ProcCharges=0,AuraInterruptFlags=0;std::array<Effect,3> Effects;};

constexpr int EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,AURA_INTERRUPT_FLAG_LEAVE_COMBAT=1,SPELL_SCHOOL_MASK_NORMAL=1,SPELL_SCHOOL_MASK_HOLY=2,SPELL_AURA_DUMMY=4,SPELL_AURA_ABILITY_IGNORE_AURASTATE=262,SPELL_EFFECT_APPLY_AURA=6,SPELL_AURA_ADD_FLAT_MODIFIER=107,SPELLMOD_CRITICAL_CHANCE=7,TARGET_UNIT_CASTER=1;
constexpr uint32 PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS=16,PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS=256,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_POS=1024,PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG=2048;
struct Manager {SpellInfo info;SpellInfo const* GetSpellInfo(uint32 id){info.Id=id;info.SpellLevel=1;
 constexpr std::array<uint32,10> levels={30,32,40,47,52,58,62,66,72,76};
 for(unsigned i=0;i<ExorcistSlash.size();++i)if (id==ExorcistSlash[i])info.SpellLevel=levels[i];
 return &info;}} manager;Manager* sSpellMgr=&manager;
namespace AscensionMysticEnchant {bool GrantsActive(Player* p,uint32 id){return p->HasAura(id);}void SetGrantedSpell(Player* p,uint32,uint32 id,bool active,bool=false){if (active)p->Temporary.insert(id);else p->Temporary.erase(id);}}
void SynchronizeCryotherapist(Player*){}
void ConfigureConsecratedStrikes(SpellInfo*){}
void ConfigureNimbleMind(SpellInfo*){}
void ConfigureStayFrosty(SpellInfo*){}
void ConfigureWardOfLight(SpellInfo*){}
void ConfigureCosmicReprisal(SpellInfo*){}
void ConfigureWorldforged(SpellInfo*){}
namespace AscensionFreePick {
struct KnownEntry {uint32 EntryId,Rank;};
std::vector<KnownEntry> KnownEntries(Player* p){return {{1083,p->ArtOfWarRank}};}
constexpr uint32 AgilityEffectDamageKey=1;float AgilityAttackPower(Player*,bool){return 0;}}
struct Cast {void SetScriptValue(uint32,uint32){}};
REPLACEMENT
SYNCHRONIZE
constexpr std::array<uint32,0> CryoPenance={};
void RefreshWorldforged(Player*){}
struct Callbacks { REFRESH };
int main(){
 Callbacks callback;
 for(uint32 id:{53486u,53488u,853486u}){
  Player learn;learn.Level=30;learn.Permanent.insert(78);learn.Auras.insert(Exorcist);
  callback.Refresh(&learn,id);assert(learn.Temporary.empty());
  learn.ArtOfWarRank=1;callback.Refresh(&learn,id);assert(learn.HasSpell(986281));
  learn.ArtOfWarRank=0;callback.Refresh(&learn,id);assert(!learn.HasSpell(986281));
 }

 Player ex;ex.Level=20;ex.Auras.insert(Exorcist);ex.Permanent.insert(285);
 Synchronize(&ex);assert(ex.Temporary.empty());
 ex.Level=30;Synchronize(&ex);assert(ex.Temporary.empty());
 ex.Permanent.insert(53486);Synchronize(&ex);assert(ex.Temporary.empty());
 ex.ArtOfWarRank=1;Synchronize(&ex);assert(ex.Temporary==std::set<uint32>{986281});
 constexpr std::array<uint32,10> levels={30,32,40,47,52,58,62,66,72,76};
 for(unsigned i=0;i<levels.size();++i){
  ex.Level=levels[i];Synchronize(&ex);assert(ex.Temporary==std::set<uint32>{ExorcistSlash[i]});
  Synchronize(&ex);assert(ex.Temporary.size()==1);
 }
 for(uint32 rank:{3u,2u,1u}){ex.ArtOfWarRank=rank;Synchronize(&ex);assert(ex.HasSpell(986355));}
 ex.ArtOfWarRank=0;Synchronize(&ex);assert(ex.Temporary.empty());
 ex.ArtOfWarRank=1;Synchronize(&ex);assert(ex.HasSpell(986355));
 ex.Level=29;Synchronize(&ex);assert(ex.Temporary.empty());
 ex.Level=30;ex.Permanent.erase(285);Synchronize(&ex);assert(ex.Temporary.empty());
 ex.Permanent.insert(78);Synchronize(&ex);assert(ex.HasSpell(986281));
 ex.Permanent.insert(986281);ex.Auras.clear();Synchronize(&ex);assert(ex.HasSpell(986281));
 assert(ex.Temporary.empty());
 for(bool enchantFirst:{false,true}){
  Player login;login.Level=30;login.ArtOfWarRank=1;
  if (enchantFirst)login.Auras.insert(Exorcist);else login.Permanent.insert(78);
  Synchronize(&login);assert(login.Temporary.empty());
  login.Auras.insert(Exorcist);login.Permanent.insert(78);
  Synchronize(&login);assert(login.Temporary==std::set<uint32>{986281});
  login.Allowed=false;Synchronize(&login);assert(login.Temporary.empty());
 }

}
