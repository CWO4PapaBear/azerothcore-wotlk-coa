from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
 native=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text()
 base=(ROOT/'apps/coa-tests/area52_mystic_grant_ownership/harness.cpp').read_text().split('int main()')[0]
 base=base.replace('enum { PLAYERSPELL_NEW,','enum { PLAYERSPELL_REMOVED=-1, PLAYERSPELL_NEW,')
 base=base.replace('struct Spell { int State = PLAYERSPELL_UNCHANGED; };','struct Spell { int State=PLAYERSPELL_UNCHANGED; unsigned specMask=3; bool IsInSpec(unsigned spec)const{return specMask & (1u<<spec);} }; using PlayerSpellMap=std::map<uint32,Spell*>;')
 base=base.replace('spells','m_spells')
 base=base.replace('bool applies = true;','bool applies = true, investment=true; unsigned m_activeSpec=0; uint32 GetLevel()const{return 80;} std::map<uint32,uint32> replacements; void SetTemporarySpellReplacement(uint32 original,uint32 replacement){replacements[original]=replacement;} bool HasActiveSpell(uint32 id)const{return HasSpell(id);}')
 base=base.replace('bool HasSpell(uint32 spell) const { return m_spells.contains(spell); }','bool HasSpell(uint32 spell) const;')
 base=base.replace('bool Applies(Player* player)','bool Applies(Player const* player)')
 base=base.replace('GRANT_FUNCTION','void SetGrantedSpell(Player*,uint32,uint32,bool,bool=true);\n'+extract(source,'void SetGrantedSpell(')+'\n'+extract(native,'bool Player::HasSpell('))
 loop=extract(source[source.index('void Synchronize(Player* player)'):],'    for (auto const& grant : SpellGrants)')
 ext=Path(__file__).with_name('harness.cpp').read_text().replace('@REQUIRE@',extract(source,'bool GrantRequirementMet(')).replace('@READ@',extract(source,'Slots ReadSlots(')).replace('@ACTIVE@',extract(source,'bool GrantsActive(')).replace('@LOOP@',loop)
 code=base+extract(source,'bool HasIndependentGrant(Player const* player,')+'\n'+ext
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'grants.cpp';exe=Path(d)/'grants';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(ROOT/'src/server/coa'),str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS actual Mystic Synchronize grant loop -> SetGrantedSpell with native HasSpell, rank prerequisites, ReadSlots/GrantsActive, two preset/spec transitions and independent ownership; no fake add-grant loop')
if __name__=='__main__':main()
