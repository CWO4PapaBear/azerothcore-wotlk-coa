from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 source=(ROOT/'src/server/scripts/Spells/spell_priest.cpp').read_text().split('class spell_area52_spirit_redemption')[1]
 method=extract(source,'void Absorb(')
 load=extract(source,'bool Load(').replace(' override','')
 code=r'''
#include <algorithm>
#include <cassert>
#include <map>
#include <set>
using uint32=unsigned;constexpr unsigned MINUTE=60,IN_MILLISECONDS=1000,STAT_SPIRIT=4;
struct AuraEffect {};
struct DamageInfo {unsigned value;unsigned GetDamage(){return value;}};
struct Player {bool freepick=true;unsigned health=100;double spirit=100;std::set<unsigned> auras;std::map<unsigned,unsigned> cooldowns;unsigned casts=0;Player* ToPlayer(){return this;}unsigned GetHealth(){return health;}bool HasAura(unsigned s){return auras.contains(s);}bool HasSpellCooldown(unsigned s){return cooldowns.contains(s);}double GetStat(unsigned){return spirit;}void AddSpellCooldown(unsigned s,unsigned,unsigned duration){cooldowns[s]=duration;}void CastSpell(Player*,unsigned s,bool){assert(s==27727);auras.insert(s);++casts;}};
using Unit=Player; namespace AscensionFreePick {bool Applies(Player* p){return p && p->freepick;}};
struct Script {Player* player;Player* GetTarget(){return player;}Player* GetUnitOwner(){return player;}
@LOAD@
@METHOD@
};
int main(){
 {Script s{nullptr};assert(!s.Load());Player p;s.player=&p;assert(s.Load());p.freepick=false;assert(!s.Load());}
 for(unsigned damage:{0u,99u,100u,299u,300u,399u,400u,401u,1000000u}){
  Player p;Script s{&p};DamageInfo d{damage};unsigned absorbed=12345;s.Absorb(nullptr,d,absorbed);
  unsigned want=damage<100||damage>=400?0:std::min(damage,300u);assert(absorbed==want);
  bool survives=damage>=100&&damage-want<100;assert(p.casts==unsigned(survives));
  assert(p.cooldowns.size()==(survives?3:0));for(auto [id,duration]:p.cooldowns)assert(duration==120000);
 }
 for(unsigned cd:{66233u,31231u,20711u}){Player p;p.cooldowns[cd]=1;Script s{&p};DamageInfo d{100};unsigned a=77;s.Absorb(nullptr,d,a);assert(!a&&!p.casts&&p.cooldowns.size()==1);}
 {Player p;p.auras={27727};Script s{&p};DamageInfo d{100};unsigned a=77;s.Absorb(nullptr,d,a);assert(!a&&!p.casts);}
 for(double spirit:{-1.,0.,.2,33.5,10000000000.}){Player p;p.spirit=spirit;Script s{&p};DamageInfo d{100};unsigned a=77;s.Absorb(nullptr,d,a);assert(a==unsigned(std::min(100.,std::max(0.,3*spirit))));assert(p.casts==unsigned(a>0));}
 {Player p;Script s{&p};DamageInfo d{100};unsigned a;s.Absorb(nullptr,d,a);s.Absorb(nullptr,d,a);assert(p.casts==1&&a==0);}
}
'''.replace('@METHOD@',method).replace('@LOAD@',load)
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS extracted production redemption Absorb: nonlethal/lethal/survival threshold, spirit cap/fraction/negative/large, all shared cooldowns, repeat/form guard. Mocked player, no aura form/movement or SQL binding execution.')
if __name__=='__main__':main()
