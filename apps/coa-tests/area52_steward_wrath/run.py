from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 text=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();callback=extract(text[text.index('class area52_steward_wrath'):],'void OnSpellHitResult(').replace(' override','')
 assert 'new area52_steward_wrath();' in text
 assert 'bool m_area52WrathCenariusUsed = false;' in (ROOT/'src/server/game/Spells/Spell.h').read_text()
 code=r'''
#include <algorithm>
#include <cassert>
#include <limits>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using int64=long long;constexpr unsigned SPELL_MISS_NONE=0;
struct Aura{int duration=4000,maximum=4000;int GetDuration(){return duration;}int GetMaxDuration(){return maximum;}void SetMaxDuration(int x){maximum=x;}void SetDuration(int x){duration=x;}};
struct SpellInfo{unsigned Id=5176;};
struct Player{bool area=true,capstone=true,replacement=false,hasGrace=true;unsigned beam=954523,calls=0;Aura grace;Player*ToPlayer(){return this;}bool HasAura(unsigned id){assert(id==33605);return capstone;}bool MatchesSpellInteraction(unsigned id,unsigned root){assert(root==5176);return id==5176||(id==900001&&replacement);}unsigned GetCastReplacement(unsigned id){assert(id==954523);return beam;}void ModifySpellCooldown(unsigned id,int amount){assert(id==beam&&amount==-1000);++calls;}unsigned GetGUID(){return 1;}Aura*GetAura(unsigned id,unsigned guid){assert(id==16886&&guid==1);return hasGrace?&grace:nullptr;}};
using Unit=Player;namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct Spell{Player*caster;SpellInfo info;bool m_area52WrathCenariusUsed=false;Player*GetCaster(){return caster;}SpellInfo const*GetSpellInfo(){return &info;}};
struct Probe{@CALLBACK@};
int main(){Player p;Spell s{&p};Probe probe;probe.OnSpellHitResult(&s,&p,0,1,0,false);assert(p.calls==1&&p.grace.duration==5000&&p.grace.maximum==5000);probe.OnSpellHitResult(&s,&p,0,100,0,true);assert(p.calls==1&&p.grace.duration==5000);
 s.m_area52WrathCenariusUsed=false;p.beam=900002;s.info.Id=900001;probe.OnSpellHitResult(&s,&p,0,1,0,false);assert(p.calls==1);p.replacement=true;probe.OnSpellHitResult(&s,&p,0,1,0,false);assert(p.calls==2&&p.grace.duration==6000);
 s.m_area52WrathCenariusUsed=false;p.capstone=false;probe.OnSpellHitResult(&s,&p,0,1,0,false);p.capstone=true;probe.OnSpellHitResult(&s,&p,1,1,0,false);probe.OnSpellHitResult(&s,&p,0,0,100,false);p.area=false;probe.OnSpellHitResult(&s,&p,0,1,0,false);p.area=true;assert(p.calls==2&&!s.m_area52WrathCenariusUsed);
 p.hasGrace=false;probe.OnSpellHitResult(&s,&p,0,1,0,false);assert(p.calls==3&&p.grace.duration==6000);p.hasGrace=true;
 s.m_area52WrathCenariusUsed=false;p.grace.duration=0;probe.OnSpellHitResult(&s,&p,0,1,0,false);assert(p.grace.duration==0);
 s.m_area52WrathCenariusUsed=false;p.grace.duration=std::numeric_limits<int>::max()-500;probe.OnSpellHitResult(&s,&p,0,1,0,false);assert(p.grace.duration==std::numeric_limits<int>::max());
 probe.OnSpellHitResult(nullptr,&p,0,1,0,false);s.caster=nullptr;probe.OnSpellHitResult(&s,&p,0,1,0,false);
}
'''.replace('@CALLBACK@',callback)
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native Wrath capstone: positive damage oncepercast, lower-rank/miss/heal/mode/null, active/missing/expiredGrace and overflow, authorizedWrath/SolarBeam replacements. Shared actualreplacementresolver and cooldownengine remain separate.')
if __name__=='__main__':main()
