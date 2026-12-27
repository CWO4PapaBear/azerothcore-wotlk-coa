from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];records=json.loads(Path(__file__).with_name('records.json').read_text())
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_paladin.cpp').read_text();s=s[s.index('class spell_pal_lay_on_hands'):];cases=''
for id in [633,2800,10310,27154,48788]:
 r=records[str(id)]['fields'];assert r[71]==136 and r[110]==1 and r[80]+r[74]==50;cases+=f'Run({id},{r[80]+r[74]});'
assert 'OnHit += SpellHitFn(spell_pal_lay_on_hands::HandleCasterHealthHeal);' in s
code=r'''
#include <cassert>
#include <set>
#include <cstdint>
#include <initializer_list>
using uint32=unsigned;using int32=int;using SpellCastResult=int;
constexpr unsigned SPELL_PALADIN_FORBEARANCE=25771,SPELL_PALADIN_AVENGING_WRATH_MARKER=61987,SPELL_PALADIN_IMMUNE_SHIELD_MARKER=61988,SPELL_EFFECT_HEAL_PCT=136,EFFECT_0=0,HEAL=0,SPELL_CAST_OK=0,SPELL_FAILED_TARGET_AURASTATE=1,POWER_MANA=0,SPELLVALUE_BASE_POINT1=1;
struct Info;struct Unit{unsigned maximum=1000,mana=100,casts=0,last=0;bool alive=true;std::set<unsigned>auras;unsigned GetMaxHealth(){return maximum;}bool IsAlive(){return alive;}unsigned CountPctFromMaxHealth(int n){return maximum*n/100;}unsigned SpellHealingBonusDone(Unit*,Info const*,unsigned n,unsigned,unsigned){return n+10;}unsigned SpellHealingBonusTaken(Unit*,Info const*,unsigned n,unsigned){return n+5;}bool HasAnyAuras(unsigned a,unsigned b,unsigned c){return auras.contains(a)||auras.contains(b)||auras.contains(c);}bool HasActivePowerType(unsigned){return true;}unsigned GetPower(unsigned){return mana;}bool HasAuraOrTwin(unsigned){return false;}void CastSpell(Unit*t,unsigned id,bool){++casts;last=id;t->auras.insert(id);}void CastCustomSpell(unsigned,unsigned,int,Unit*,bool){assert(false);}};
struct Slot{unsigned Effect=136,MiscValue=1;int amount=50;int CalcValue(Unit*)const{return amount;}};using SpellEffectInfo=Slot;struct Info{unsigned Id=633;::Slot Effects[3];};struct Manager{unsigned GetSpellTwinSource(unsigned){return 633;}}manager;auto*sSpellMgr=&manager;
struct Script{Unit*caster,*target;Info info{};int heal=1,_manaAmount=-1;Unit*GetCaster(){return caster;}Unit*GetExplTargetUnit(){return target;}Unit*GetHitUnit(){return target;}Info const*GetSpellInfo(){return &info;}int GetHitHeal(){return heal;}void SetHitHeal(int n){heal=n;}@LOAD@ @USES@ @HEAL@ @CHECK@ @MARK@};
void Run(unsigned id,int pct){Unit owner,target;target.maximum=10000;Script s{&owner,&target};s.info.Id=id;s.info.Effects[0].amount=pct;assert(s.Load()&&s._manaAmount==0);assert(s.UsesCasterHealth());assert(s.CheckCast()==0&&s._manaAmount==100);s.HandleCasterHealthHeal();assert(s.heal==515);s.HandleScript();assert(target.auras.contains(25771)&&owner.last==25771);assert(s.CheckCast()==1);target.auras.clear();for(unsigned marker:{25771u,61987u,61988u}){target.auras={marker};assert(s.CheckCast()==1);}target.auras.clear();s.target=&owner;s.heal=1;s.HandleCasterHealthHeal();assert(s.heal==515);s.HandleScript();assert(owner.auras.contains(25771));owner.auras.clear();s.target=&target;target.alive=false;s.heal=1;s.HandleCasterHealthHeal();assert(s.heal==1);target.alive=true;s.heal=0;s.HandleCasterHealthHeal();assert(!s.heal);s.heal=1;s.info.Effects[0].MiscValue=0;s.HandleCasterHealthHeal();assert(s.heal==1);s.info.Effects[0].MiscValue=1;s.target=nullptr;s.HandleCasterHealthHeal();assert(s.heal==1);}
int main(){@CASES@}
'''
for k,v in [('LOAD',block(s,'bool Load()').replace(' override','')),('USES',block(s,'bool UsesCasterHealth(')),('HEAL',block(s,'void HandleCasterHealthHeal(')),('CHECK',block(s,'SpellCastResult CheckCast(')),('MARK',block(s,'void HandleScript(')),('CASES',cases)]:code=code.replace('@'+k+'@',v)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual LayOnHands all5Cloudranks Load/UsesCasterHealth/CheckCast/OnHitheal/AfterHitmarker:50percentCASTERmaxhealth independenttargethealth, done/takenbonusdispatch, self/friendly,3forbearancemarkers, dead/zero/null/incorrectmiscnegatives. Genericheal amountdelivery/admission andGlyphDivinitystockbranch are separate boundaries.')

