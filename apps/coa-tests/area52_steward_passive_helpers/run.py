from pathlib import Path
import subprocess,tempfile,struct
ROOT=Path(__file__).resolve().parents[3]
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();helper=extract(source,'static bool SynchronizeStewardTalentHelpers(')
 assert 'changed |= SynchronizeStewardTalentHelpers(player);' in extract(source,'bool SynchronizeTalentRanks(')
 code=r'''
#include <cassert>
#include <set>
#include <utility>
using uint32=unsigned;
struct Player{std::set<unsigned> auras,spells;unsigned casts=0;unsigned GetGUID(){return 1;}bool HasAura(unsigned id,unsigned){return auras.contains(id);}bool HasSpell(unsigned id){return spells.contains(id);}void CastSpell(Player* p,unsigned id,bool triggered){assert(p==this&&triggered);auras.insert(id);++casts;}void RemoveAurasDueToSpell(unsigned id,unsigned guid){assert(guid==1);auras.erase(id);}};
@HELPER@
int main(){
 for(auto [parent,child]:{std::pair<unsigned,unsigned>{857866,857867},{31579,731579},{31582,731582},{31583,731583}}){
  Player p;assert(!SynchronizeStewardTalentHelpers(&p));p.auras={parent,999};assert(SynchronizeStewardTalentHelpers(&p));assert(p.HasAura(child,1)&&p.HasAura(999,1)&&p.casts==1);assert(!SynchronizeStewardTalentHelpers(&p)&&p.casts==1);
  p.auras.erase(child);assert(SynchronizeStewardTalentHelpers(&p)&&p.casts==2);
  p.auras.erase(parent);assert(SynchronizeStewardTalentHelpers(&p));assert(!p.HasAura(child,1)&&p.HasAura(999,1));assert(!SynchronizeStewardTalentHelpers(&p));
  p.auras={child};p.spells={child};assert(!SynchronizeStewardTalentHelpers(&p));assert(p.HasAura(child,1));p.spells.clear();assert(SynchronizeStewardTalentHelpers(&p)&&p.auras.empty());
 }
 Player p;p.auras={857866,31583};assert(SynchronizeStewardTalentHelpers(&p));assert(p.auras==std::set<unsigned>({857866,31583,857867,731583}));p.auras.erase(31583);p.auras.insert(31579);assert(SynchronizeStewardTalentHelpers(&p));assert(!p.HasAura(731583,1)&&p.HasAura(731579,1)&&p.HasAura(857867,1));
}
'''.replace('@HELPER@',helper)
 raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert(f,z)==(234,936);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
 assert rows[857867][71:74]==(6,6,6) and rows[857867][95:98]==(107,107,107)
 assert rows[857867][80:83]==(2999,5999,1999)
 for id,amount in ((731579,0),(731582,1),(731583,2)):
  assert rows[id][71]==65 and rows[id][95]==79 and rows[id][80]==amount
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code)
  subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
  subprocess.run([str(p/'test')],check=True)
 print('PASS native helper reconciliation: absent/missing aura restoration, independent grants, stale cleanup, repeat idempotence, multi-talent/rank downgrade. DBC 3/6/2second duration helper and1/2/3%party damage validated. Area aura propagation/strongest-source aggregation and spellmod calculations remain separate.')
if __name__=='__main__':main()
