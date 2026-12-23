
from pathlib import Path
import re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];source=(R/'src/server/game/Spells/Spell.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
start=source.index('bool canEffectTrigger =');a=source.rfind('    uint64 const fearWardMechanics',0,start)
prefix=source[a:start] if a>=0 and start-a<1200 else ''
line=source[start:source.index(';',start)+1];dispatch=block(source,'    if (canEffectTrigger && !procAttacker && !procVictim)')
method=block(source,'bool Spell::CanExecuteTriggersOnHit(')
defs=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/SpellDefines.h').read_text()
names=set(re.findall(r'\b(?:SPELL_ATTR[0-9]+|SPELL_MISS|PROC_FLAG|SPELL_DAMAGE_CLASS|MECHANIC|EFFECT)_[A-Z0-9_]+\b',prefix+line+dispatch+method))
names.update(['SPELL_MISS_NONE','SPELL_MISS_IMMUNE','SPELL_MISS_IMMUNE2','MECHANIC_FEAR','MECHANIC_TURN','MECHANIC_HORROR','SPELL_DAMAGE_CLASS_MAGIC','SPELL_DAMAGE_CLASS_NONE','PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG','PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG'])
proc=(R/'src/server/game/Spells/SpellMgr.h').read_text();defs+=proc;constants=[]
for name in sorted(names):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
code=r"""
#include <cassert>
#include <array>
#include <cstdint>
using uint8=unsigned char;using uint32=unsigned;using uint64=std::uint64_t;constexpr unsigned MAX_SPELL_EFFECTS=3,TARGET_UNIT_CASTER=1;
@CONSTANTS@
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}}
struct Info{unsigned SpellIconID=0,DmgClass=SPELL_DAMAGE_CLASS_MAGIC,mechanic=5;bool suppressed=false;struct E{struct T{unsigned GetTarget()const{return 1;}}TargetA;};std::array<E,3>Effects;bool HasAttribute(unsigned flag)const{return suppressed&&flag==SPELL_ATTR3_SUPPRESS_CASTER_PROCS;}bool IsPositiveEffect(unsigned)const{return false;}uint64 GetAllEffectsMechanicMask()const{return uint64(1)<<mechanic;}};using SpellInfo=Info;
struct Unit{bool ward=true,canProc=true;bool CanProc(){return canProc;}bool HasAura(unsigned id){return ward&&id==6346;}};
struct Spell{Info*m_spellInfo;int m_damage=0,m_healing=0;bool CanExecuteTriggersOnHit(uint8,SpellInfo const* =nullptr)const;unsigned Resolve(Unit*unitTarget,unsigned missInfo,uint8 mask){unsigned procAttacker=0,procVictim=0;@PREFIX@ @LINE@ @DISPATCH@ return procVictim;}};
@METHOD@
int main(){Info info;Spell spell{&info};Unit target;
 for(unsigned mechanic:{5u,23u,24u})for(unsigned dmgclass:{SPELL_DAMAGE_CLASS_MAGIC,SPELL_DAMAGE_CLASS_NONE}){info.mechanic=mechanic;info.DmgClass=dmgclass;unsigned expected=dmgclass==SPELL_DAMAGE_CLASS_MAGIC?PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG:PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG;
 assert(spell.Resolve(&target,SPELL_MISS_IMMUNE,0)==expected);
 target.ward=false;assert(!spell.Resolve(&target,SPELL_MISS_IMMUNE,0));target.ward=true;AscensionFreePick::enabled=false;assert(!spell.Resolve(&target,SPELL_MISS_IMMUNE,0));AscensionFreePick::enabled=true;
 target.canProc=false;assert(!spell.Resolve(&target,SPELL_MISS_IMMUNE,0));target.canProc=true;info.suppressed=true;assert(!spell.Resolve(&target,SPELL_MISS_IMMUNE,0));info.suppressed=false;
 assert(spell.Resolve(&target,SPELL_MISS_NONE,1)==expected);assert(spell.Resolve(&target,SPELL_MISS_IMMUNE2,0)==expected);
 }
 info.mechanic=12;assert(!spell.Resolve(&target,SPELL_MISS_IMMUNE,0));
}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@PREFIX@',prefix).replace('@LINE@',line).replace('@DISPATCH@',dispatch).replace('@METHOD@',method)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS exact native hit-trigger enable and proc-kind dispatch with zero effectmask after full Fear/Horror immunity; eligible Area52 ward gets incoming negative event, no ward/realm/stun/suppressed/canproc negatives preserve existing policy. Actual CanExecuteTriggersOnHit extracted; hit-result classification and later aura charge delivery compositionally separate.')
