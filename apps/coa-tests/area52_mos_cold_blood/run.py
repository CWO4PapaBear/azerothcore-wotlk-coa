from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/coa/AscensionWhiteWalkerSupport.cpp').read_text();a=s.index('class aura_area52_cold_blood_support');s=s[a:];functions=block(s,'void Apply(')+'\n'+block(s,'void Remove(')
s=(r/'src/server/scripts/Spells/spell_rogue.cpp').read_text();check=block(s[s.index('class spell_rog_cold_blood'):],'bool CheckProc(')
code=r'''#include <cassert>
#include <set>
#include <array>
using AuraEffectHandleModes=unsigned;constexpr unsigned TRIGGERED_FULL_MASK=1,SPELLFAMILY_ROGUE=8;
namespace AscensionWhiteWalkerSupport{constexpr unsigned ColdBloodSupport=530921;}
struct AuraEffect{};struct Player{std::set<unsigned>known,auras;Player*ToPlayer(){return this;}bool HasSpell(unsigned n){return known.contains(n);}unsigned GetGUID(){return 1;}void CastSpell(Player*,unsigned id,unsigned){auras.insert(id);}void RemoveAurasDueToSpell(unsigned id,unsigned){auras.erase(id);}};
struct Support{Player owner;Player*GetTarget(){return &owner;}@FUNCTIONS@};
struct SpellInfo{unsigned SpellFamilyName=8;std::array<unsigned,3>SpellFamilyFlags{};};struct ProcEventInfo{SpellInfo*spell;SpellInfo const*GetSpellInfo(){return spell;}};
struct Cold{bool _usedByMutilate=false;@CHECK@};
int main(){Support p;p.Apply(nullptr,0);assert(p.owner.auras.contains(530921));p.Remove(nullptr,0);assert(!p.owner.auras.contains(530921));p.owner.known.insert(530921);p.Apply(nullptr,0);p.Remove(nullptr,0);assert(p.owner.auras.contains(530921));Cold c;SpellInfo spell;ProcEventInfo e{&spell};assert(c.CheckProc(e));for(unsigned mask:{2u,4u,6u}){spell.SpellFamilyFlags[1]=mask;assert(!c.CheckProc(e)&&c._usedByMutilate);}spell.SpellFamilyName=3;assert(c.CheckProc(e));e.spell=nullptr;assert(c.CheckProc(e));}
'''.replace('@FUNCTIONS@',functions).replace('@CHECK@',check)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native ColdBloodsupport apply/remove and independentlearnedhelperpreservation; nativeMutilatechildchargeguards. Critical/damage/range payload values are outside this ownership fixture.')
