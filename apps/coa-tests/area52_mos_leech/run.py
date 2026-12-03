from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();damage=block(s,'void Spell::EffectHealthLeech(')
s=(R/'src/server/game/Spells/Spell.cpp').read_text();heal=block(s,'            if (m_spellInfo->HasEffect(SPELL_EFFECT_HEALTH_LEECH))')
code=r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using SpellEffIndex=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,SPELL_DIRECT_DAMAGE=1,HEAL=1,EFFECT_0=0,MAX_SPELL_EFFECTS=3,SPELL_EFFECT_HEALTH_LEECH=9;
#define LOG_DEBUG(...)
struct Unit;struct Spell;struct Info{struct Effect{int Effect=0;float multiplier=3;float CalcValueMultiplier(Unit*,Spell*){return multiplier;}}Effects[3];bool HasEffect(int e){for(auto&x:Effects)if(x.Effect==e)return true;return false;}int GetSchoolMask(){return 32;}};
struct HealInfo{unsigned amount;HealInfo(Unit*,Unit*,unsigned a,Info*,int):amount(a){}};
struct Unit{bool alive=true;int health=1000,done=0,taken=0,healDone=0,healTaken=0;unsigned healed=0;bool IsAlive(){return alive;}int SpellDamageBonusDone(Unit*,Info*,unsigned d,int,int){return d+done;}int SpellDamageBonusTaken(Unit*,Info*,unsigned d,int){return d+taken;}int GetHealthGain(int d){return std::max(d,-health);}unsigned SpellHealingBonusDone(Unit*,Info*,unsigned d,int,int){return d+healDone;}unsigned SpellHealingBonusTaken(Unit*,Info*,unsigned d,int){return d+healTaken;}void HealBySpell(HealInfo&h){healed=h.amount;}};
struct Spell{int effectHandleMode=1,damage=100,m_damage=0;Unit*m_caster,*unitTarget,*m_originalCaster;Info*m_spellInfo;struct{unsigned damage;}damageInfo;void EffectHealthLeech(int);void resolve(){HEALBLOCK}};
@@DAMAGE@@
int main(){Unit c,t;Info i;i.Effects[0].Effect=9;Spell s{1,100,0,&c,&t,&c,&i,{0}};c.done=20;t.taken=-10;s.EffectHealthLeech(0);assert(s.m_damage==110);s.effectHandleMode=0;s.EffectHealthLeech(0);assert(s.m_damage==110);s.effectHandleMode=1;t.alive=false;s.EffectHealthLeech(0);assert(s.m_damage==110);t.alive=true;
for(unsigned amount:{0u,100u,2000u})for(int health:{50,1000})for(bool alive:{false,true}){t.health=health;c.alive=alive;c.healed=0;s.damageInfo.damage=amount;s.resolve();assert(c.healed==(alive?std::min(amount,unsigned(health))*3:0));}
c.alive=true;t.health=1000;s.damageInfo.damage=100;c.healDone=10;c.healTaken=5;s.resolve();assert(c.healed==315);
}
""".replace('HEALBLOCK',heal).replace('@@DAMAGE@@',damage)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.cpp';exe=Path(d)/'test';p.write_text(code);subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS actual health-leech damage handler and hit-resolution healing block: done/taken modifiers, 300% resolved damage, overkill cap, alive/null phase gates, healing modifiers. Combat mitigation and coefficient functions are adapters, not reimplemented.')
