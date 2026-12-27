
from pathlib import Path
import subprocess,tempfile,re
R=Path(__file__).resolve().parents[3];source=(R/'src/server/scripts/Spells/spell_priest.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
klass=block(source,'class spell_pri_shadowfiend_death').replace('class spell_pri_shadowfiend_death','struct spell_pri_shadowfiend_death')+';'
const=[]
for name in ['SPELL_PRIEST_GLYPH_OF_SHADOWFIEND_MANA','SPELL_PRIEST_GLYPH_OF_SHADOWFIEND']:
 m=re.search(r'\b'+name+r'\s*=\s*(\d+)',source);assert m;const.append('constexpr int '+name+'='+m[1]+';')
code=r"""
#include <cassert>
#include <initializer_list>
#define PrepareAuraScript(...)
#define AuraAfterCheckProcFn(...) 0
#define AuraEffectProcFn(...) 0
constexpr int EFFECT_0=0,SPELL_AURA_DUMMY=4,PROC_FLAG_KILLED=1;
struct Unit{Unit*owner=nullptr;bool glyph=false;unsigned casts=0;Unit*GetOwner(){return owner;}bool HasAura(int){return glyph;}void CastSpell(Unit*t,int,bool triggered){assert(t==this&&triggered);++casts;}};
struct AuraEffect{};struct ProcEventInfo{unsigned mask=0;unsigned GetTypeMask(){return mask;}};
struct Hook{void operator+=(int){}};
struct AuraScript{Unit*target=nullptr;bool prevented=false;Hook DoAfterCheckProc,OnEffectProc;virtual bool Validate(void const*){return true;}virtual void Register(){}bool ValidateSpellInfo(std::initializer_list<int>){return true;}Unit*GetTarget(){return target;}void PreventDefaultAction(){prevented=true;}};using SpellInfo=void;
@CONSTANTS@
@CLASS@
int main(){Unit owner,pet;spell_pri_shadowfiend_death aura;aura.target=&pet;ProcEventInfo event;
 for(bool triggered:{false,true})for(unsigned mask:{0u,1u,2u,3u}){event.mask=mask;assert(aura.AfterCheckProc(event,triggered)==(triggered&&bool(mask&1)));}
 aura.HandleProc(nullptr,event);assert(aura.prevented&&!owner.casts);pet.owner=&owner;aura.HandleProc(nullptr,event);assert(!owner.casts);
 owner.glyph=true;aura.HandleProc(nullptr,event);assert(owner.casts==1);owner.glyph=false;aura.HandleProc(nullptr,event);assert(owner.casts==1);
}
""".replace('@CONSTANTS@','\n'.join(const)).replace('@CLASS@',klass)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS exact native Shadowfiend death class: triggered killed-only admission, no owner/no glyph no reward, selected build has no glyph; optional glyph reward and default prevention. Aura registration transports adapted.')
