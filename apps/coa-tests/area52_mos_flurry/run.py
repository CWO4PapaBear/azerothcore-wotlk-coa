from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 source=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();a=source.index('    // These Area52 tooltips add their flat bonus');b=source.index('    agilityDamage += agilityFlat;',a);native=source[a:b]
 a=source.index('    for (uint32 j = effIndex + 1;',source.index('void Spell::EffectWeaponDmg('));b=source.index('    // some spell specific modifiers',a);guard=source[a:b].replace('return;','return false;')
 code='''#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
using uint32=std::uint32_t;using int32=std::int32_t;constexpr int MAX_SPELL_EFFECTS=3,SPELL_EFFECT_WEAPON_DAMAGE=58,SPELL_EFFECT_WEAPON_DAMAGE_NOSCHOOL=17,SPELL_EFFECT_NORMALIZED_WEAPON_DMG=121,SPELL_EFFECT_WEAPON_PERCENT_DAMAGE=31;
constexpr int INVTYPE_2HWEAPON=17;struct ItemTemplate{int InventoryType=13;};struct Item{ItemTemplate data;ItemTemplate*GetTemplate(){return &data;}};struct Player{Player*ToPlayer(){return this;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root;}Item*GetWeaponForAttack(unsigned,bool){assert(false);return nullptr;}};namespace AscensionFreePick{bool Applies(Player*){return true;}}
struct Effect{int Effect;};struct Info{unsigned Id=965304;bool HasEffect(unsigned effect){for(auto e:Effects)if(unsigned(e.Effect)==effect)return true;return false;}std::array<Effect,3>Effects{{{58},{80},{31}}};bool AscensionFlatAfterWeaponPercent=true;};
template<class T>void ApplyPct(T&value,float pct){value=T(value*pct/100.0f);}
struct Test{Player player;Player*m_caster=&player;unsigned m_attackType=0;Info info;Info*m_spellInfo=&info;bool dispatch(unsigned effIndex){@GUARD@ return true;}int calc(int weaponDamage,float percent){float weaponDamagePercentMod=percent,agilityDamage=0;int fixed_bonus=50;bool area52FlatAfterPercent=false,area52CrusaderStrike=false,area52AimedShot=false;@NATIVE@ return weaponDamage;}};
int main(){Test t;assert(!t.dispatch(0)&&t.dispatch(2));for(unsigned rank=0;rank<=5;++rank)for(bool two:{false,true})for(int weapon:{0,100,200,400}){float pct=(100.f+3.f*rank)*(two?.8f:1.f);int expected=int(weapon*pct/100.f)+50;assert(t.calc(weapon,pct)==expected);}assert(t.calc(100,100)==150);assert(t.calc(100,80)==130);assert(t.calc(100,115)==165);assert(t.calc(100,92)==142);}
'''.replace('@NATIVE@',native).replace('@GUARD@',guard)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS extracted native weapon aggregation and last-effect dispatch: Flurry flat50 added after100–115%weapon, twohand80%ofweaponterm, flat never multiplied, damage executed once, nativecombo effect80 unchanged. Weapon roll/armor/hit/crit APIs not simulated; familycrit/modifier andproc eligibility separately qualified.')
if __name__=='__main__':main()
