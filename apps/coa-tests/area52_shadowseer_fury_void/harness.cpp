#include <cassert>
#include <cstdint>
#include <set>
#include <vector>
#include <utility>
using ObjectGuid=unsigned;enum SpellMissInfo {SPELL_MISS_NONE,SPELL_MISS_MISS,SPELL_MISS_IMMUNE};
struct Player;struct Unit {unsigned guid=1;bool alive=true,hostile=true;virtual Player* ToPlayer(){return nullptr;}bool IsAlive(){return alive;}unsigned GetGUID()const{return guid;}};
struct Player:Unit {bool area=true,active=true,aura=true,authorized=true;std::vector<std::pair<Unit*,unsigned>> casts;Player* ToPlayer()override{return this;}bool HasActiveSpell(unsigned id){assert(id==32521);return active;}bool HasAura(unsigned id,unsigned owner){assert(id==32521&&owner==guid);return aura;}bool IsValidAttackTarget(Unit* target){return target->hostile;}void CastSpell(Unit* target,unsigned id,bool triggered){assert(id==370&&triggered);casts.emplace_back(target,id);}};
namespace AscensionFreePick {bool Applies(Player const* p){return p&&p->area;}bool CanLearnSpell(Player const* p,unsigned id,bool temporary,bool owned){assert(id==32521&&!temporary&&owned);return p->authorized;}}
struct SpellInfo{};bool helperPresent=true;
struct SpellScript {Player* caster=nullptr;Unit* target=nullptr;unsigned BeforeHit=0,AfterHit=0;Player* GetCaster(){return caster;}Unit* GetHitUnit(){return target;}bool ValidateSpellInfo(std::initializer_list<unsigned> ids){assert(ids.size()==1&&*ids.begin()==370);return helperPresent;}virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}};
#define PrepareSpellScript(name) public:
#define BeforeSpellHitFn(method) 0
#define SpellHitFn(method) 0
@NATIVE@
int main()
{
 Player player;spell_area52_fury_void cast;cast.caster=&player;assert(cast.Validate(nullptr));helperPresent=false;assert(!cast.Validate(nullptr));helperPresent=true;
 std::vector<Unit> enemies(6);for(unsigned i=0;i<enemies.size();++i)enemies[i].guid=i+10;
 for(auto& enemy:enemies){cast.target=&enemy;cast.Before(SPELL_MISS_NONE);cast.After();cast.After();}assert(player.casts.size()==6);
 spell_area52_fury_void next;next.caster=&player;next.target=&enemies[0];next.Before(SPELL_MISS_NONE);next.After();assert(player.casts.size()==7);
 for(unsigned state=0;state<8;++state){spell_area52_fury_void rejected;rejected.caster=&player;Unit victim;victim.guid=100+state;rejected.target=&victim;player.area=state!=0;player.active=state!=1;player.aura=state!=2;player.authorized=state!=3;victim.alive=state!=4;victim.hostile=state!=5;rejected.Before(state==6?SPELL_MISS_MISS:state==7?SPELL_MISS_IMMUNE:SPELL_MISS_NONE);rejected.After();assert(player.casts.size()==7);}
 player.area=player.active=player.aura=player.authorized=true;spell_area52_fury_void missing;missing.caster=&player;missing.Before(SPELL_MISS_NONE);missing.After();assert(player.casts.size()==7);
}
