from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 text=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();fn=extract(text,'void Spell::EffectDispel(')
 r=json.loads((Path(__file__).parent/'cleanse-record.json').read_text())['record'];assert [(r[71+i],r[80+i]+1,r[110+i]) for i in range(3)]==[(38,1,4),(38,1,3),(38,1,2)]
 code=r'''
#include <algorithm>
#include <cassert>
#include <list>
#include <vector>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using SpellEffIndex=unsigned;using DispelType=unsigned;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1,DISPEL_MAGIC=1,DISPEL_POISON=4,DISPEL_CURSE=2,DISPEL_DISEASE=3,SMSG_DISPEL_FAILED=1,SMSG_SPELLDISPELLOG=2,CLASS_CULTIST=1,SPELLFAMILY_WARLOCK=5,SPELLCATEGORY_DEVOUR_MAGIC=1,EFFECT_1=1;
unsigned urand(unsigned a,unsigned){return a;}bool roll_chance_i(int chance){return chance>=50;}
struct WorldPacket{unsigned type;WorldPacket(unsigned t,unsigned):type(t){}template<class T>WorldPacket&operator<<(T){return *this;}};
struct SpellInfo{unsigned Id=51886,SpellFamilyName=11;struct Effect{unsigned MiscValue;int CalcValue()const{return 1;}}Effects[3]={{4},{3},{2}};static unsigned GetDispelMask(unsigned type){return 1u<<type;}unsigned GetCategory()const{return 0;}};
struct Unit;struct Aura{unsigned id,type,charges=1;int chance=100;unsigned GetApplySequence(){return id;}int CalcDispelChance(Unit*,bool){return chance;}unsigned GetId(){return id;}unsigned GetCasterGUID(){return 2;}};using DispelChargesList=std::list<std::pair<Aura*,int>>;
struct Threat{unsigned assists=0;void ForwardThreatForAssistingMe(Unit*,float,SpellInfo const*){++assists;}};
struct Unit{std::vector<Aura>auras;unsigned logs=0,failures=0,removals=0;Threat threat;bool IsValidAssistTarget(Unit*){return true;}bool IsFriendlyTo(Unit*){return true;}bool HasAura(unsigned){return false;}void GetDispellableAuraList(Unit*,unsigned mask,DispelChargesList&out,SpellInfo const*){for(auto&a:auras)if(a.charges&&(mask&(1u<<a.type)))out.push_back({&a,int(a.charges)});}unsigned GetGUID(){return 1;}unsigned GetPackGUID(){return 1;}void SendMessageToSet(WorldPacket*p,bool){++logs;if(p->type==1)++failures;}Threat&GetThreatMgr(){return threat;}void RemoveAurasDueToSpellByDispel(unsigned id,unsigned dispeller,unsigned,Unit*,unsigned n){assert(dispeller==51886);for(auto&a:auras)if(a.id==id){assert(a.charges>=n);a.charges-=n;++removals;}}bool IsPlayer(){return true;}unsigned getClass(){return 0;}void CastSpell(Unit*,unsigned,bool){}void CastCustomSpell(Unit*,unsigned,int*,void*,void*,bool){}Unit*GetOwner(){return nullptr;}bool GetAuraOfRankedSpellOrTwin(unsigned){return false;}};
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget,*m_caster;SpellInfo const*m_spellInfo;int damage=1;void EffectDispel(SpellEffIndex);};
struct ScriptMgr{unsigned successes=0;void OnSpellSuccessfulDispel(Spell*,Unit*,unsigned,unsigned count){successes+=count;}}scripts;auto sScriptMgr=&scripts;
@FN@
int main(){Unit caster,target;SpellInfo info;Spell spell{1,&target,&caster,&info,1};target.auras={{10,4,2,100},{11,3,1,100},{12,2,1,100},{13,1,1,100},{14,4,1,100}};for(unsigned slot=0;slot<3;++slot)spell.EffectDispel(slot);assert(target.auras[0].charges==1&&target.auras[1].charges==0&&target.auras[2].charges==0&&target.auras[3].charges==1&&target.auras[4].charges==1);assert(target.removals==3&&scripts.successes==3&&target.threat.assists==3);
target.auras={{20,4,1,0},{21,4,1,100}};spell.EffectDispel(0);assert(target.auras[0].charges==1&&target.auras[1].charges==0);
target.auras={{22,4,1,25}};auto n=target.removals;spell.EffectDispel(0);assert(target.removals==n&&caster.failures==1);spell.damage=0;spell.EffectDispel(0);assert(target.removals==n);spell.damage=1;spell.effectHandleMode=0;spell.EffectDispel(0);assert(target.removals==n);spell.effectHandleMode=1;spell.unitTarget=nullptr;spell.EffectDispel(0);
}
'''.replace('@FN@',fn)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS full native EffectDispel for exact CleanseSpirit poison/disease/curse slots: onechargeeach, othermagic retained, immune-skip, resistfail, zeroamount/mode/null, successfuldispel callbacks. Native target eligibility/dispellable-list selection and aura on-dispel removal dispatcher separate.')
if __name__=='__main__':main()
