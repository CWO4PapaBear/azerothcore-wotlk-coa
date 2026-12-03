from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();name='class area52_steward_improved_moonfire'
 fn=extract(source[source.index(name):],'void OnSpellHitResult(').replace(' override','') if name in source else 'void OnSpellHitResult(Spell*,Unit*,uint8,uint32,uint32,bool){}'
 code=r'''
#include <cassert>
#include <map>
#include <set>
#include <vector>
using uint8=unsigned char;using uint32=unsigned;constexpr unsigned SPELL_MISS_NONE=0,SPELL_SCHOOL_MASK_ARCANE=64;
struct Aura{unsigned id=8921,caster=1;unsigned GetId()const{return id;}unsigned GetCasterGUID()const{return caster;}};struct AuraApplication{Aura*aura;Aura*GetBase(){return aura;}};
struct Player{bool area=true,replacements=false;unsigned guid=1,now=0;std::set<unsigned>auras{816823};std::map<unsigned,unsigned>cooldowns;std::map<unsigned,AuraApplication*>applied;std::vector<unsigned>casts;Player*ToPlayer(){return this;}bool HasAura(unsigned id){return auras.contains(id);}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(replacements&&root==8921&&id==900001)||(replacements&&root==888920&&id==900002);}unsigned GetGUID(){return guid;}auto const&GetAppliedAuras(){return applied;}bool HasSpellCooldown(unsigned id){return cooldowns.contains(id)&&cooldowns[id]>now;}void AddSpellCooldown(unsigned id,unsigned item,unsigned duration){assert(item==0&&duration==1500);cooldowns[id]=now+duration;}void CastSpell(Player*,unsigned id,bool triggered){assert(triggered);casts.push_back(id);}};
using Unit=Player;namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct SpellInfo{unsigned Id=2912,school=64;unsigned GetSchoolMask(){return school;}};struct Spell{Player*caster;SpellInfo info;Player*GetCaster(){return caster;}SpellInfo*GetSpellInfo(){return &info;}};
struct Probe{@FN@};
int main(){Player p,target;Aura moonfire;AuraApplication app{&moonfire};target.applied[8921]=&app;Spell spell{&p};Probe proc;
proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==1&&p.casts.back()==888920);proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==1);p.now=1499;proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==1);p.now=1500;proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==2);
p.now=3000;for(unsigned id:{888920u,900002u}){spell.info.Id=id;p.replacements=true;proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==2);}spell.info.Id=2912;moonfire.id=900001;proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==3);
p.now=4500;auto before=p.casts.size();moonfire.caster=2;proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==before);moonfire.caster=1;target.applied.clear();proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==before);target.applied[8921]=&app;
proc.OnSpellHitResult(&spell,&target,0,0,100,true);proc.OnSpellHitResult(&spell,&target,1,100,0,true);proc.OnSpellHitResult(&spell,&target,0,100,0,false);assert(p.casts.size()==before);spell.info.school=8;proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==before);spell.info.school=64;
p.auras={16822};proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==before);p.auras={816823};p.area=false;proc.OnSpellHitResult(&spell,&target,0,100,0,true);assert(p.casts.size()==before);p.area=true;proc.OnSpellHitResult(nullptr,&target,0,100,0,true);proc.OnSpellHitResult(&spell,nullptr,0,100,0,true);
}
'''.replace('@FN@',fn)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native ImprovedMoonfire posthit callback: owned original/replacementMoonfire, directArcanecrit,1500ms boundary/globalcaster cooldown, recursion, miss/heal/noncrit/school/rank/mode/null. Native damage scaling, cooldown storage and real replacement resolver separate.')
if __name__=='__main__':main()
