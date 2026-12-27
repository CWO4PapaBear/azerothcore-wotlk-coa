from pathlib import Path
import subprocess,tempfile,os
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
policy=os.environ.get('CARNAGE_ENRAGE_ARMOR_POLICY','remove');assert policy in ['retain','remove']
s=(root/'src/server/scripts/Spells/spell_druid.cpp').read_text();s=s[s.index('class spell_dru_bear_form_passive'):]
code=r'''
#include <cassert>
#include <initializer_list>
using uint32=unsigned;using int32=int;
constexpr unsigned SPELL_DRUID_ENRAGE=5229,SPELL_DRUID_ITEM_T10_FERAL_4P_BONUS=70726,SPELL_DRUID_BEAR_FORM_PASSIVE=1178,SPELL_DRUID_DIRE_BEAR_FORM_PASSIVE=9635;
struct Unit{bool player=true,area=true,enrage=false,t10=false;Unit*ToPlayer(){return player?this:nullptr;}bool HasAuraOrTwin(unsigned id){assert(id==5229);return enrage;}bool HasAura(unsigned id){assert(id==70726);return t10;}};
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}}manager;auto*sSpellMgr=&manager;struct AuraEffect{};
struct Script{Unit*owner;unsigned id=1178;Unit*GetUnitOwner(){return owner;}unsigned GetId(){return id;}@METHOD@};
constexpr bool removePenalty=@REMOVE_POLICY@;
int main(){Unit owner;Script script{&owner};bool recalc=true;for(unsigned id:{1178u,9635u})for(int base:{65,85,110,180,370})for(int bonus:{0,6,12,18})for(bool enrage:{false,true}){script.id=id;owner.enrage=enrage;int amount=base+bonus;script.CalculateAmount(nullptr,amount,recalc);int expected=base+bonus-((enrage&&!removePenalty)?(id==1178?48:59):0);assert(amount==expected);amount=base+bonus;script.CalculateAmount(nullptr,amount,recalc);assert(amount==expected);}owner.area=false;owner.enrage=true;for(unsigned id:{1178u,9635u}){script.id=id;int amount=200;script.CalculateAmount(nullptr,amount,recalc);assert(amount==200-(id==1178?48:59));owner.t10=true;amount=200;script.CalculateAmount(nullptr,amount,recalc);assert(amount==200);owner.t10=false;}owner.enrage=false;int amount=200;script.CalculateAmount(nullptr,amount,recalc);assert(amount==200);owner.enrage=true;script.id=999;amount=200;script.CalculateAmount(nullptr,amount,recalc);assert(amount==200);owner.area=true;owner.player=false;script.id=1178;amount=200;script.CalculateAmount(nullptr,amount,recalc);assert(amount==152);}
'''.replace('@METHOD@',block(s,'void CalculateAmount(')).replace('@REMOVE_POLICY@',str(policy=='remove').lower())
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Bear/Dire Enrage amount callback policy='+policy+'; 0/6/12/18 Feral Resilience inputs, repeated recalculation, no-Enrage, stock -48/-59/T10, NPC and unrelated controls. Owner policy pending until root records answer; no implied repair approval. Item-mask/finalarmor have separate native fixtures.')


