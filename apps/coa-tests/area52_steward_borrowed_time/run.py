from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 text=(ROOT/'src/server/scripts/Spells/spell_priest.cpp').read_text();fn=extract(text,'static int32 CalculateSpellAmount(')
 data=json.loads((Path(__file__).parent/'borrowed-records.json').read_text());amounts=[]
 for id in [52795,52797,52798,52799,52800]:
  r=data[str(id)]['record'];assert r[95+1]==4 and r[75]==1;amounts.append(r[81]+1)
 assert amounts==[8,16,24,32,40]
 code=r'''
#include <cassert>
#include <cmath>
#include <initializer_list>
using uint32=unsigned;using int32=int;
constexpr unsigned SPELLFAMILY_PRIEST=6,PRIEST_ICON_ID_BORROWED_TIME=1,EFFECT_1=1,EFFECT_0=0,SPELL_AURA_ADD_PCT_MODIFIER=108,SPELL_AURA_MOD_HEALING_DONE_PERCENT=135,SPELL_GENERIC_ARENA_DAMPENING=1,SPELL_GENERIC_BATTLEGROUND_DAMPENING=2;
float CalculatePct(float v,int p){return v*p/100;}template<class T>void AddPct(T&v,int p){v+=v*p/100;}
struct SpellInfo{unsigned Id=17;SpellInfo const* GetFirstRankSpell()const{return this;}unsigned GetSchoolMask()const{return 2;}};
struct AuraEffect{int amount=0;int GetAmount()const{return amount;}unsigned GetEffIndex()const{return 0;}};
struct Unit{bool player=true,replacement=false,borrowed=true,low=false,extra=false;float sp=1000,hp=2000,mod=1,penalty=1;int heal=0;AuraEffect effect{8},twin,arena,bg;Unit*ToPlayer(){return player?this:nullptr;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(replacement&&id==900001);}unsigned GetGUID(){return 1;}int SpellBaseDamageBonusDone(unsigned){return sp;}int SpellBaseHealingBonusDone(unsigned){return hp;}AuraEffect const*GetDummyAuraEffect(unsigned,unsigned,unsigned){return borrowed?&effect:nullptr;}float ApplyEffectModifiers(SpellInfo const*,unsigned,float v){return v*mod;}float CalculateLevelPenalty(SpellInfo const*){return penalty;}AuraEffect const*GetAuraEffect(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned){return twin.amount?&twin:nullptr;}AuraEffect const*GetAuraEffect(unsigned id,unsigned){return id==1?(arena.amount?&arena:nullptr):(bg.amount?&bg:nullptr);}int GetMaxPositiveAuraModifier(unsigned){return heal;}bool HealthBelowPct(unsigned){return low;}bool HasAura(unsigned){return extra;}};
bool Area52ShieldEnabled=true;
@FN@
int main(){Unit caster,target;SpellInfo shield;AuraEffect eff;
for(int amount:{8,16,24,32,40}){caster.effect.amount=amount;int expected=100+210+20*amount;assert(CalculateSpellAmount(&caster,&target,100,&shield,&eff)==expected);
shield.Id=900001;caster.replacement=true;assert(CalculateSpellAmount(&caster,&target,100,&shield,&eff)==expected);shield.Id=17;caster.replacement=false;
Area52ShieldEnabled=false;int native=100+int((0.8068f+amount/100.0f)*2000);assert(CalculateSpellAmount(&caster,&target,100,&shield,&eff)==native);Area52ShieldEnabled=true;
}
caster.borrowed=false;assert(CalculateSpellAmount(&caster,&target,100,&shield,&eff)==310);caster.borrowed=true;caster.effect.amount=8;assert(CalculateSpellAmount(&caster,nullptr,100,&shield,&eff)==470);
caster.mod=2;caster.penalty=0.5;assert(CalculateSpellAmount(&caster,&target,100,&shield,&eff)==470);
caster.mod=caster.penalty=1;caster.twin.amount=10;caster.heal=20;caster.arena.amount=-50;caster.bg.amount=-90;assert(CalculateSpellAmount(&caster,&target,100,&shield,&eff)==310);caster.twin.amount=0;caster.heal=0;caster.arena.amount=0;caster.bg.amount=0;target.low=true;caster.extra=true;assert(CalculateSpellAmount(&caster,&target,100,&shield,&eff)==822);
}
'''.replace('@FN@',fn)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native shield CalculateSpellAmount all5 BorrowedTime ranks, SP/healing distinction, original/replacement, othermode, removal/relearn, level/modifier ordering and dampening priority. Spell interaction resolver, aura grant and actual shield absorption separate.')
if __name__=='__main__':main()
