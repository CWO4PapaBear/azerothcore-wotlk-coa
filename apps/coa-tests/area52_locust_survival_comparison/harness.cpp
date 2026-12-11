#include <cassert>
#include <algorithm>
#include <map>
#include <set>
#include <iostream>
using uint32=unsigned;using int32=int;
constexpr unsigned SPELL_ROGUE_CHEAT_DEATH_COOLDOWN=31231,SPELL_ROGUE_CHEATING_DEATH=45182,MINUTE=60,IN_MILLISECONDS=1000,PAL_SPELL_ARDENT_DEFENDER_DEBUFF=66233,PAL_SPELL_ARDENT_DEFENDER_HEAL=66235,SPELLVALUE_BASE_POINT0=0;
struct AuraEffect{};unsigned rolled=0;bool roll=true;bool roll_chance_i(unsigned n){rolled=n;return n&&roll;}
unsigned CalculatePct(unsigned n,unsigned p){return double(n)*p/100;}
struct Player{bool enabled=true;unsigned health=100,max=1000,defense=540,level=80,healed=0,healRequested=0;std::map<unsigned,unsigned>spells{{1856,1},{1857,1},{26889,1},{999,1},{123,0}};std::map<unsigned,unsigned>cd;std::set<unsigned>removed,cast,auras;Player*ToPlayer(){return this;}bool HasSpellCooldown(unsigned id){return cd.contains(id);}bool HasAura(unsigned id){return auras.contains(id);}unsigned GetHealth(){return health;}unsigned CountPctFromMaxHealth(unsigned n){return max*n/100;}unsigned GetLevel(){return level;}unsigned GetDefenseSkillValue(){return defense;}void CastSpell(Player*,unsigned id,bool){cast.insert(id);}void CastCustomSpell(unsigned id,unsigned,int amount,Player*,bool,void*,AuraEffect*){cast.insert(id);healRequested=amount;healed=std::min(max-health,unsigned(amount));health+=healed;}void AddSpellCooldown(unsigned id,unsigned,unsigned ms){cd[id]=ms;}auto const&GetSpellMap(){return spells;}bool HasSpell(unsigned id){return spells[id];}bool MatchesSpellInteraction(unsigned id,unsigned){return id==1856||id==1857||id==26889||id==123;}void RemoveSpellCooldown(unsigned id,bool){removed.insert(id);}};
using Unit=Player;
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->enabled;}}
struct DamageInfo{unsigned amount;unsigned GetDamage(){return amount;}};
struct Info{unsigned rank=3;unsigned GetRank(){return rank;}};
struct Rogue{Player p;unsigned id=31230,absorbChance=100;Player*GetTarget(){return &p;}unsigned GetId(){return id;}@ROGUE@};
struct Paladin{Player p;Info info;unsigned healPct=30,absorbPct=20;Player*GetTarget(){return &p;}Info*GetSpellInfo(){return &info;}@PALADIN@};
unsigned after(Player const&p,unsigned damage,unsigned absorbed){unsigned taken=damage-std::min(damage,absorbed);return taken>=p.health?0:p.health-taken;}
int main(){
for(unsigned health:{1u,50u,99u,100u,101u,349u,350u,500u,950u,1000u})for(unsigned damage:{health-1,health,health+149,health+150,health+151,1000000000u}){
Rogue r;r.p.health=health;Paladin p;p.p.health=health;DamageInfo d{damage};unsigned ra=0,pa=0;r.Absorb(nullptr,d,ra);p.Absorb(nullptr,d,pa);
bool lethal=damage>=health;bool rescue=lethal&&damage-std::min(damage,150u)<health;
assert(ra==(rescue?std::min(damage,150u):0));
assert(pa==(rescue?std::min(damage,150u):(health<350?damage/5:0)));
assert(r.p.cd.contains(31231)==rescue);assert(p.p.cd.contains(66233)==rescue);
assert(after(r.p,damage,ra)==(rescue?health-damage+std::min(damage,150u):(lethal?0:health-damage)));
if(lethal&&!rescue)assert(r.p.cast.empty()&&r.p.removed.empty());
if(rescue){assert(p.p.healRequested==300);assert(p.p.healed==std::min(1000-health,300u));assert(after(p.p,damage,pa)>0);}
}
for(unsigned rank:{1u,2u,3u}){Rogue r;r.id=31227+rank;r.absorbChance=rank==3?100:rank*33;Paladin p;p.info.rank=rank;DamageInfo d{100};unsigned a=0;rolled=0;r.Absorb(nullptr,d,a);assert(rolled==(rank==3?100:rank*33));assert(r.p.removed==(rank==3?std::set<unsigned>{1856,1857,26889}:std::set<unsigned>{}));rolled=0;a=0;p.Absorb(nullptr,d,a);assert(rolled==(rank==3?100:rank*33));for(unsigned id:{31231u,66233u,20711u}){assert(r.p.cd[id]==120000);assert(p.p.cd[id]==120000);}}
for(unsigned id:{31231u,66233u,20711u}){Rogue r;Paladin p;r.p.cd[id]=1;p.p.cd[id]=1;DamageInfo d{100};unsigned a=0;r.Absorb(nullptr,d,a);assert(a==0&&r.p.cast.empty());a=0;p.Absorb(nullptr,d,a);assert(a==20&&p.p.cast.empty());}
{Rogue r;Paladin p;roll=false;DamageInfo d{100};unsigned a=0;r.Absorb(nullptr,d,a);assert(a==0);p.Absorb(nullptr,d,a);assert(a==20&&p.p.cast.empty());roll=true;}
{Rogue r;Paladin p;r.p.auras.insert(66233);p.p.auras.insert(66233);DamageInfo d{100};unsigned a=0;r.Absorb(nullptr,d,a);assert(a==100);a=0;p.Absorb(nullptr,d,a);assert(a==20&&p.p.cast.empty());}
{Paladin p;p.p.defense=270;DamageInfo d{100};unsigned a=0;p.Absorb(nullptr,d,a);assert(p.p.healRequested==150);}
{Rogue r;Paladin p;r.p.enabled=false;p.p.enabled=false;DamageInfo d{1000};unsigned a=0;r.Absorb(nullptr,d,a);assert(a==1000&&r.p.cd[31231]==60000&&!r.p.cd.contains(66233)&&r.p.removed.empty());a=0;p.Absorb(nullptr,d,a);assert(a==1000&&p.p.cd.empty());}
for(auto pair:{std::pair{50u,100u},std::pair{500u,500u},std::pair{500u,649u},std::pair{500u,650u},std::pair{950u,950u},std::pair{50u,1000000000u}}){Rogue r;Paladin p;r.p.health=p.p.health=pair.first;DamageInfo d{pair.second};unsigned ra=0,pa=0;r.Absorb(nullptr,d,ra);p.Absorb(nullptr,d,pa);std::cout<<pair.first<<","<<pair.second<<","<<ra<<","<<after(r.p,d.amount,ra)<<","<<pa<<","<<p.p.healed<<","<<after(p.p,d.amount,pa)<<","<<p.p.cd.contains(66233)<<"\n";}
}
