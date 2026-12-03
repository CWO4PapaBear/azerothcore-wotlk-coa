from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();part=source[source.index('class area52_steward_capstones'):];method=extract(part,'void OnSpellHitResult(').replace(' override','')
 assert 'new area52_steward_capstones();' in source
 hitpath=extract((ROOT/'src/server/game/Spells/Spell.cpp').read_text(),'void Spell::DoAllEffectOnTarget(')
 assert hitpath.index('if (!target || target->processed)')<hitpath.index('target->processed = true')<hitpath.index('DoSpellHitOnUnit(')<hitpath.index('CallScriptAfterHitHandlers();')<hitpath.index('sScriptMgr->OnSpellHitResult(')
 assert hitpath.count('sScriptMgr->OnSpellHitResult(')==1 and 'scriptMissInfo = missInfo2;' in hitpath
 code=r'''
#include <cassert>
using uint32=unsigned;using uint8=unsigned char;constexpr unsigned SPELL_MISS_NONE=0;
struct SpellInfo{unsigned Id=2139;bool IsCritCapable()const{return false;}};
struct Player{bool area=true,capstone=true,hostile=true,replacement=false;unsigned calls=0;Player*ToPlayer(){return this;}bool HasAura(unsigned id){return id==811255&&capstone;}bool MatchesSpellInteraction(unsigned id,unsigned root){assert(root==2139);return id==2139||(replacement&&id==900001);}bool IsValidAttackTarget(Player*,SpellInfo const*){return hostile;}bool IsFriendlyTo(Player*){return !hostile;}void CastSpell(Player*,unsigned id,bool triggered){assert(id==55021&&triggered);++calls;}};
using Unit=Player;namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct Spell{Player*caster;SpellInfo info;Player*GetCaster(){return caster;}SpellInfo const*GetSpellInfo(){return &info;}};
struct TargetInfo{unsigned missCondition=0;};struct Probe{@METHOD@};
int main(){Player p,target;Spell spell{&p};TargetInfo hit;Probe probe;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);assert(p.calls==1);
 p.capstone=false;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);assert(p.calls==1);p.capstone=true;
 spell.info.Id=900001;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);assert(p.calls==1);p.replacement=true;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);assert(p.calls==2);
 spell.info.Id=55021;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);assert(p.calls==2);spell.info.Id=2139;
 p.area=false;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);p.area=true;hit.missCondition=1;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);hit.missCondition=0;p.hostile=false;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);p.hostile=true;
 probe.OnSpellHitResult(nullptr,&target,hit.missCondition,0,0,false);probe.OnSpellHitResult(&spell,nullptr,hit.missCondition,0,0,false);spell.caster=nullptr;probe.OnSpellHitResult(&spell,&target,hit.missCondition,0,0,false);assert(p.calls==2);
}
'''.replace('@METHOD@',method)
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS production Counterspell targetcallback capstone-only silence; lower rank, original/replacement ownership, wrongspell/selfrecursion, miss, invalidtarget, mode and null guards. Replacementresolver and hit/immunity engine mocked; native CastSpell retains immunity handling.')
if __name__=='__main__':main()
