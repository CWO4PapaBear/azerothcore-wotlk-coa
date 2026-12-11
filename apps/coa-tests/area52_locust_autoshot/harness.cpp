
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using SpellCastResult=int;
constexpr int CURRENT_AUTOREPEAT_SPELL=0,RANGED_ATTACK=2,BASE_ATTACK=0,OFF_ATTACK=1,TRIGGERED_FULL_MASK=1,SPELL_CAST_OK=0;
struct SpellInfo{unsigned Id=75;};struct Unit;
struct Spell{Unit*caster;SpellInfo const*m_spellInfo;int m_targets=0,result=0;Spell(Unit*u,SpellInfo const*s,int):caster(u),m_spellInfo(s){}int CheckCast(bool){return result;}void prepare(int*);};
struct Unit{Spell*m_currentSpells[1]={nullptr};bool m_AutoRepeatFirstCast=true,moving=false,casting=false,ignoreAuto=false;int timers[3]={0,0,0},resets[3]={0,0,0},shots=0,interrupts=0;bool IsPlayer(){return true;}Unit*ToPlayer(){return this;}bool isMoving(){return moving;}bool IsNonMeleeSpellCast(bool,bool,bool,bool ignore){ignoreAuto=ignore;return casting;}void InterruptSpell(int){m_currentSpells[0]=nullptr;++interrupts;}int getAttackTimer(int a){return timers[a];}void setAttackTimer(int a,int t){timers[a]=t;}bool isAttackReady(int a){return timers[a]==0;}void resetAttackTimer(int a){timers[a]=2000;++resets[a];}void _UpdateAutoRepeatSpell();};
void Spell::prepare(int*){++caster->shots;delete this;}
@UPDATE@
int main(){Unit u;u._UpdateAutoRepeatSpell();assert(u.shots==0);SpellInfo info;Spell active(&u,&info,0);u.m_currentSpells[0]=&active;u.moving=true;u._UpdateAutoRepeatSpell();assert(u.shots==1&&!u.m_AutoRepeatFirstCast&&u.ignoreAuto&&u.resets[0]==1&&u.resets[1]==1&&u.resets[2]==1);u._UpdateAutoRepeatSpell();assert(u.shots==1);u.timers[2]=0;u.casting=true;u._UpdateAutoRepeatSpell();assert(u.shots==1&&u.m_AutoRepeatFirstCast&&!u.interrupts);u.casting=false;active.result=1;u._UpdateAutoRepeatSpell();assert(u.shots==1&&u.m_currentSpells[0]==&active);active.result=0;u._UpdateAutoRepeatSpell();assert(u.shots==2);u.InterruptSpell(0);u.timers[2]=0;u._UpdateAutoRepeatSpell();assert(u.shots==2);
 Unit wand;SpellInfo wi{5019};Spell wa(&wand,&wi,0);wand.m_currentSpells[0]=&wa;wand._UpdateAutoRepeatSpell();assert(wand.shots==0&&wand.timers[2]==500);wand.timers[2]=0;wand._UpdateAutoRepeatSpell();assert(wand.shots==1);wand.moving=true;wand._UpdateAutoRepeatSpell();assert(wand.interrupts==1&&wand.m_currentSpells[0]==nullptr);
}
