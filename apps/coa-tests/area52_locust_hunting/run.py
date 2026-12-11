from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/scripts/Spells/spell_hunter.cpp').read_text();s=s[s.index('class spell_hun_hunting_party'):];fn=block(s,'bool CheckShot(')
code=r"""#include <cassert>
#include <array>
#include <map>
using uint32=unsigned;constexpr unsigned DOT=1,PROC_HIT_CRITICAL=2;
struct Effect{unsigned TriggerSpell=0;};struct SpellInfo{unsigned Id=56641;Effect Effects[3];};struct Unit{bool enabled=true;Unit*ToPlayer(){return this;}std::map<unsigned,unsigned>origins;bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(origins.contains(id)&&origins[id]==root);}};using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->enabled;}}
struct Spell{Unit*owner;SpellInfo info,charge;bool triggered=false;Unit*GetCaster()const{return owner;}SpellInfo const*GetSpellInfo()const{return &info;}SpellInfo const*GetTriggeredByAuraSpellInfo()const{return triggered?&charge:nullptr;}};
struct DamageInfo{unsigned amount=100,type=0;unsigned GetDamage(){return amount;}unsigned GetDamageType(){return type;}};
struct ProcEventInfo{Spell*cast;DamageInfo*damage;unsigned hit=2;Spell const*GetProcSpell(){return cast;}DamageInfo*GetDamageInfo(){return damage;}unsigned GetHitMask(){return hit;}};
struct Manager{std::map<unsigned,SpellInfo>data;SpellInfo const*GetSpellInfo(unsigned id){auto i=data.find(id);return i==data.end()?nullptr:&i->second;}}manager;auto*sSpellMgr=&manager;
struct Script{Unit*owner;Unit*GetTarget(){return owner;}@FN@};
int main(){Unit player,other;Script s{&player};Spell cast{&player};DamageInfo damage;ProcEventInfo e{&cast,&damage};for(unsigned id:{3044u,53301u,954821u,56641u,1495u,19306u}){cast.info.Id=id;assert(s.CheckShot(e));e.hit=1;assert(!s.CheckShot(e));e.hit=2;}cast.info.Id=1;assert(!s.CheckShot(e));player.origins[1]=56641;assert(s.CheckShot(e));player.origins.clear();cast.info.Id=53352;assert(!s.CheckShot(e));cast.triggered=true;cast.charge.Id=53301;assert(s.CheckShot(e));cast.charge.Id=1;assert(!s.CheckShot(e));cast.info.Id=42;manager.data[954821].Effects[0].TriggerSpell=42;assert(s.CheckShot(e));damage.type=DOT;assert(!s.CheckShot(e));damage.type=0;damage.amount=0;assert(!s.CheckShot(e));damage.amount=100;cast.owner=&other;assert(!s.CheckShot(e));cast.owner=&player;e.cast=nullptr;assert(!s.CheckShot(e));player.enabled=false;assert(s.CheckShot(e));}
""".replace('@FN@',fn)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS HuntingParty native all six named sources, Explosive/Glaive child handling, replacements, crit/owner/direct/positive-damage/cast requirements and othermode behavior. Roll33/66/100 and replenishment targets separate data/dispatcher gates.')
