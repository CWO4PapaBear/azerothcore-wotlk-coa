from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 text=(ROOT/'src/server/scripts/Spells/spell_druid.cpp').read_text();fn=extract(text[text.index('class spell_dru_glyph_of_starfire'):],'void HandleScriptEffect(')
 code=r'''
#include <cassert>
#include <set>
using uint32=unsigned;using SpellEffIndex=unsigned;constexpr unsigned SPELL_AURA_PERIODIC_DAMAGE=3,SPELLFAMILY_DRUID=7,SPELL_DRUID_INCREASED_MOONFIRE_DURATION=38414,SPELL_DRUID_NATURES_SPLENDOR=57865;
struct SpellInfo{unsigned GetMaxDuration(){return 12000;}};
struct Aura{unsigned max=21000,duration=18000;SpellInfo info;unsigned GetMaxDuration(){return max;}unsigned GetDuration(){return duration;}SpellInfo*GetSpellInfo(){return &info;}void SetDuration(unsigned v){duration=v;}void SetMaxDuration(unsigned v){max=v;}};
struct AuraEffect{Aura aura;Aura*GetBase()const{return const_cast<Aura*>(&aura);}};
struct Unit{bool area=true,present=true;std::set<unsigned>auras;AuraEffect effect;Unit*ToPlayer(){return this;}unsigned GetGUID(){return 1;}bool HasAura(unsigned id){return auras.contains(id);}AuraEffect const*GetAuraEffect(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned){return present?&effect:nullptr;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct Probe{Unit caster,target;Unit*GetCaster(){return &caster;}Unit*GetHitUnit(){return &target;}@FN@};
int main(){for(unsigned rank:{57865u,857865u,857866u}){Probe p;p.caster.auras={rank};p.HandleScriptEffect(0);assert(p.target.effect.aura.max==(rank==857866?24000:21000));p.HandleScriptEffect(0);assert(p.target.effect.aura.max==(rank==857866?24000:21000));}
Probe other;other.caster.area=false;other.caster.auras={57865};other.HandleScriptEffect(0);assert(other.target.effect.aura.max==24000);Probe absent;absent.target.present=false;absent.caster.auras={857866};absent.HandleScriptEffect(0);assert(absent.target.effect.aura.max==21000);
Probe combined;combined.caster.auras={857866,38414};combined.target.effect.aura.max=24000;combined.HandleScriptEffect(0);assert(combined.target.effect.aura.max==27000);
}
'''.replace('@FN@',fn)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native GlyphStarfire handler respects Area52 NatureSplendor capstone only, all3ranks, repeated cap, absent target aura, combined duration talent and stock othermode. Target aura selection/storage mocked.')
if __name__=='__main__':main()
