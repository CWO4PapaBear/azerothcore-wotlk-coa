from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text()
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
 info=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text()
 steward=(ROOT/'src/server/coa/Area52Steward.inc').read_text()
 mage=(ROOT/'src/server/scripts/Spells/spell_mage.cpp').read_text();mage=mage[mage.index('class spell_mage_missile_barrage :'):]
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@CHECK@',extract(mage,'bool CheckProc('))
 substitutions={'@CHANCE@':extract(aura,'float Aura::CalcProcChance('),'@APPLY@':'template<class T>\n'+extract(player,'void Player::ApplyTargetedSpellModTrackingDamage('),'@FAMILY@':extract(info,'bool SpellInfo::IsAffected('),'@TIMING@':extract(steward,'bool TimingApplies(')}
 start=player.index('    if (mod->spellId == 944403 && AscensionFreePick::Applies(this))')
 substitutions['@TIMING_GUARD@']=player[start:player.index('\n\n',start)]
 for token,value in substitutions.items():code=code.replace(token,value)
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'chance.cpp';exe=Path(d)/'chance';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(ROOT/'src/server/coa'),str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS full native CalcProcChance and ApplyTargetedSpellModTrackingDamage with native family predicate/Timing guard, all MB rank/category/copy cases; API adapter uses captured effective native data')
if __name__=='__main__':main()
