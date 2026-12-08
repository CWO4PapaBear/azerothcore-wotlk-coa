from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/scripts/Spells/spell_rogue.cpp').read_text();s=s[s.index('class spell_rog_cheat_death'):];fn=block(s,'void Absorb(')
code=r"""#include <cassert>
#include <map>
#include <set>
using uint32=unsigned;constexpr unsigned SPELL_ROGUE_CHEAT_DEATH_COOLDOWN=31231,SPELL_ROGUE_CHEATING_DEATH=45182,MINUTE=60,IN_MILLISECONDS=1000;
struct AuraEffect{};bool roll=true;bool roll_chance_i(unsigned n){return n&&roll;}
struct Player{bool enabled=true;unsigned health=100,max=1000;std::map<unsigned,unsigned>spells{{1856,1},{1857,1},{26889,1},{999,1},{123,0}};std::map<unsigned,unsigned>cd;std::set<unsigned>removed,cast;Player*ToPlayer(){return this;}bool HasSpellCooldown(unsigned id){return cd.contains(id);}unsigned GetHealth(){return health;}unsigned CountPctFromMaxHealth(unsigned n){return max*n/100;}void CastSpell(Player*,unsigned id,bool){cast.insert(id);}void AddSpellCooldown(unsigned id,unsigned,unsigned ms){cd[id]=ms;}auto const&GetSpellMap(){return spells;}bool HasSpell(unsigned id){return spells[id];}bool MatchesSpellInteraction(unsigned id,unsigned){return id==1856||id==1857||id==26889||id==123;}void RemoveSpellCooldown(unsigned id,bool){removed.insert(id);}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->enabled;}}
struct DamageInfo{unsigned amount=100;unsigned GetDamage(){return amount;}};
struct Script{Player p;unsigned id=31230,absorbChance=100;Player*GetTarget(){return &p;}unsigned GetId(){return id;}@FN@};
int main(){for(unsigned rank:{31228u,31229u,31230u}){Script s;s.id=rank;DamageInfo d;unsigned absorbed=0;s.Absorb(nullptr,d,absorbed);assert(s.p.cd[31231]==120000&&s.p.cd[66233]==120000&&s.p.cd[20711]==120000);assert(s.p.cast.contains(45182));assert(s.p.removed==(rank==31230?std::set<unsigned>{1856,1857,26889}:std::set<unsigned>{}));}for(unsigned blocked:{31231u,66233u,20711u}){Script s;s.p.cd[blocked]=1;DamageInfo d;unsigned a=0;s.Absorb(nullptr,d,a);assert(s.p.cast.empty()&&s.p.removed.empty());}Script s;DamageInfo d{99};unsigned a=0;s.Absorb(nullptr,d,a);assert(s.p.cast.empty());d.amount=100;roll=false;s.Absorb(nullptr,d,a);assert(s.p.cast.empty());roll=true;s.p.enabled=false;s.Absorb(nullptr,d,a);assert(s.p.cd[31231]==60000&&!s.p.cd.contains(66233)&&s.p.removed.empty());}
""".replace('@FN@',fn)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS production CheatDeath capstone-only owned Vanish ranks reset, lethal-only/forcedchance/shared120s cooldown gates, othermode60sunchanged. Absorption magnitude remains owner-decision pending.')
