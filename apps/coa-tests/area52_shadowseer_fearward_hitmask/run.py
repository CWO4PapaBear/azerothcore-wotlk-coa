
from pathlib import Path
import subprocess,tempfile,re
R=Path(__file__).resolve().parents[3];source=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/SpellDefines.h').read_text()+(R/'src/server/game/Spells/SpellMgr.h').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
signature='DamageInfo::DamageInfo(SpellNonMeleeDamage const& spellNonMeleeDamage, DamageEffectType damageType, WeaponAttackType attackType, SpellMissInfo missInfo)'
native=block(source,signature);miss=block(defs,'enum SpellMissInfo')+';';constants=[]
for name in sorted(set(re.findall(r'\b(?:PROC_HIT|SPELL_HIT_TYPE)_[A-Z0-9_]+',native))):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
code=r"""
#include <cassert>
#include <initializer_list>
using uint32=unsigned;using SpellSchoolMask=unsigned;using DamageEffectType=int;using WeaponAttackType=int;
@ENUM@
@CONSTANTS@
struct SpellNonMeleeDamage{void*attacker=nullptr,*target=nullptr,*spellInfo=nullptr;unsigned damage=0,schoolMask=32,absorb=0,resist=0,blocked=0,cleanDamage=0,HitInfo=0;};
struct DamageInfo{void*m_attacker,*m_victim;unsigned m_damage;void*m_spellInfo;unsigned m_schoolMask;int m_damageType,m_attackType;unsigned m_absorb,m_resist,m_block,m_cleanDamage,m_hitMask;DamageInfo(SpellNonMeleeDamage const&,DamageEffectType,WeaponAttackType,SpellMissInfo);};
@NATIVE@
int main(){SpellNonMeleeDamage zero;for(auto miss:{SPELL_MISS_IMMUNE,SPELL_MISS_IMMUNE2}){DamageInfo info(zero,0,0,miss);assert(info.m_hitMask==PROC_HIT_IMMUNE&&!info.m_damage);}for(auto miss:{SPELL_MISS_NONE,SPELL_MISS_MISS,SPELL_MISS_RESIST,SPELL_MISS_DODGE,SPELL_MISS_PARRY,SPELL_MISS_REFLECT,SPELL_MISS_ABSORB}){DamageInfo info(zero,0,0,miss);assert(!(info.m_hitMask&PROC_HIT_IMMUNE));}}
""".replace('@ENUM@',miss).replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native DamageInfo miss constructor: both immunity results generate exact IMMUNE hit mask with zero damage; ordinary/miss/resist/dodge/parry/reflect/absorb do not. Transport and combat resolver input adapted.')
