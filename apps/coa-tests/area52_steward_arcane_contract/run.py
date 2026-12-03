from pathlib import Path
import ast,json,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
base=ast.parse((root/'apps/coa-tests/area52_crusader_proc_admission/run.py').read_text());code=next(n.value.value for n in base.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='code' for t in n.targets));code=code[:code.index('unsigned Produce(')]
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();mh=(root/'src/server/game/Spells/SpellMgr.h').read_text();auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
helper=(root/'src/server/coa/Area52ArcaneBlast.h').read_text();helper=helper[helper.index('namespace Area52ArcaneBlast'):helper.index('inline uint32 CurrentPercent')]+ '\n}\n'
entry=block(mgr,'    if (spellId == 36032 && allowPlayerScopedOverrides')
actor=block(mgr,'SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(')
gate=block(auras[auras.index('uint8 Aura::GetProcEffectMask('):],'    if (GetId() == 36032 &&')
code=code.replace('@@ENUMS@@','\n'.join(block(mh,'enum '+n)+';' for n in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])).replace('@@FUNC@@',block(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent('))
constants=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();enums=[]
for name in sorted(set(re.findall(r'\b(?:SPELL_EFFECT_|SPELL_AURA_|SPELL_SCHOOL_MASK_)[A-Z_]+',helper+entry+" SPELL_EFFECT_APPLY_AURA SPELL_AURA_PERIODIC_TRIGGER_SPELL"))):
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',constants)
 if name=='SPELL_SCHOOL_MASK_ARCANE':value=64
 else:assert match,name;value=int(match[1],0)
 enums.append(f'constexpr int {name}={value};')
code=code.replace('#include <vector>','#include <vector>\n#include <unordered_set>\n#include "AscensionSummonedEffects.h"\n'+ '\n'.join(enums))
a=code.index('struct SpellInfo{');b=code.index('\nstruct Player;',a)
code=code[:a]+r'''
struct Unit;struct SpellEffectInfo{unsigned Effect=0,ApplyAuraName=0,TriggerSpell=0;int MiscValue=0,value=0;int CalcValue(Unit*)const{return value;}};
struct SpellInfo{unsigned Id=0,SpellFamilyName=0;flag96 mask;unsigned DmgClass=0,attr3=0,ManaCost=0,ManaCostPercentage=0,school=0;SpellEffectInfo Effects[3];bool IsAffected(unsigned f,flag96 m)const{return (!f||f==SpellFamilyName)&&(!(m.a|m.b|m.c)||(mask.a&m.a)||(mask.b&m.b)||(mask.c&m.c));}bool HasAttribute(unsigned)const{return false;}unsigned GetSchoolMask()const{return school;}};
'''+code[b:]
a=code.index('struct Player;');b=code.index('\nnamespace AscensionMysticEnchant',a)
code=code[:a]+r'''
struct Player;struct Unit{bool player=true;Player*ToPlayer();bool IsValidAttackTarget(Unit*){return true;}float GetExactDist(Unit*){return 30;}};
struct Player:Unit{bool area=true;unsigned abReplacement=0;std::vector<unsigned>GetSpellInteractionOrigins(unsigned)const{return {};}bool MatchesSpellInteraction(unsigned,unsigned)const;bool isHonorOrXPTarget(Unit*){return true;}};Player*Unit::ToPlayer(){return player?static_cast<Player*>(this):nullptr;}
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}bool Applies(Player const*p){return enabled&&p&&p->area;}}
struct Spell{Unit*caster;bool triggered=false;Unit*GetCaster()const{return caster;}bool IsTriggered()const{return triggered;}};
'''+code[b:]
code=code.replace('struct ProcEventInfo{Player actor;','struct ProcEventInfo{Spell*cast=nullptr;Spell*GetProcSpell(){return cast;}Player actor;')
code=code.replace('unsigned GetSchoolMask(){return 2;}','unsigned GetSchoolMask(){return spell?spell->school:0;}')
code=code.replace('struct SpellProcEntry{','struct SpellProcEntry{unsigned Chance=0,Charges=0;').replace('SpellFamilyName=10;flag96 SpellFamilyMask;unsigned SpellTypeMask=1,SpellPhaseMask=2','SpellFamilyName=0;flag96 SpellFamilyMask;unsigned SpellTypeMask=0,SpellPhaseMask=0')
code=code.replace('struct SpellMgr{','struct SpellMgr{std::map<unsigned,unsigned>roots;SpellProcEntry legacy;unsigned GetFirstSpellInChain(unsigned id)const{auto i=roots.find(id);return i==roots.end()?id:i->second;}SpellProcEntry const*GetSpellProcEntry(unsigned,bool)const;SpellProcEntry const*GetSpellProcEntryForActor(unsigned,Player const*)const;')
charge_source=Path(__file__).with_name('arcane-blast-consume-run.py').read_text()
charge_cpp=next(n.value.value for n in ast.parse(charge_source).body if isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name) and n.target.id=='code')
charge_types=charge_cpp[charge_cpp.index('using uint8='):charge_cpp.index('SpellMgr manager;')]
charge_effect=charge_cpp[charge_cpp.index('struct Effect{'):charge_cpp.index('struct Aura{')]
charge_aura=charge_cpp[charge_cpp.index('struct Aura{'):charge_cpp.index('@METHODS@')]
charge_aura=charge_aura.replace('struct Aura{','struct ChargeAura{').replace('};','};',1)
charge_methods='\n'.join(block(auras,x).replace('Aura::','ChargeAura::') for x in ['void Aura::PrepareProcToTrigger(','void Aura::TriggerProcOnEvent(','void Aura::ConsumeProcCharges('])
code+=r'''
SpellMgr manager;auto*sSpellMgr=&manager;
bool Player::MatchesSpellInteraction(unsigned id,unsigned original)const{return manager.GetFirstSpellInChain(id)==original||(original==30451&&id==abReplacement);}
@HELPER@
SpellProcEntry const*SpellMgr::GetSpellProcEntry(unsigned spellId,bool allowPlayerScopedOverrides)const{@ENTRY@ return &legacy;}
@ACTOR@
@CHARGE_TYPES@
struct AuraApplication{Unit*target;Unit*GetTarget(){return target;}bool HasEffect(int i){return i==0||i==1;}};
@CHARGE_EFFECT@
@CHARGE_AURA@
@CHARGE_METHODS@
struct Aura{int GetId(){return 36032;}unsigned Gate(AuraApplication*aurApp,ProcEventInfo&eventInfo){@GATE@return 1;}};
bool Eligible(unsigned id,bool area=true,bool triggered=false,bool foreign=false,unsigned replacement=0,unsigned phase=PROC_SPELL_PHASE_CAST){ProcEventInfo event;event.actor.area=area;event.actor.abReplacement=replacement;Spell cast{&event.actor,triggered};event.cast=&cast;event.spell=manager.GetSpellInfo(id);event.type=event.spell->DmgClass==1?PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG:PROC_FLAG_DONE_SPELL_NONE_DMG_CLASS_NEG;event.phase=phase;event.spellType=PROC_SPELL_TYPE_NO_DMG_HEAL;Player owner;owner.area=area;owner.abReplacement=replacement;AuraApplication app{foreign?&owner:&event.actor};Aura aura;auto*proc=manager.GetSpellProcEntryForActor(36032,app.target->ToPlayer());return manager.CanSpellTriggerProcOnEvent(*proc,event)&&aura.Gate(&app,event);}
int main(){@ROWS@ @ROOTS@
manager.legacy.ProcFlags=65536;manager.legacy.SpellFamilyName=3;manager.legacy.SpellFamilyMask={4096,32768,0};manager.legacy.SpellTypeMask=0;manager.legacy.SpellPhaseMask=PROC_SPELL_PHASE_CAST;
@TESTS@
assert(Eligible(1449,false)&&Eligible(44425,false)&&!Eligible(5143,false)&&!Eligible(2912,false));assert(!Eligible(5143,true,true)&&!Eligible(5143,true,false,true)&&!Eligible(5143,true,false,false,0,PROC_SPELL_PHASE_HIT));
manager.rows[999001]=manager.rows[2912];manager.rows[999001].Id=999001;assert(Eligible(999001));assert(!Eligible(999001,true,false,false,999001));
SpellInfo disabled;disabled.Id=999002;disabled.school=64;disabled.DmgClass=1;disabled.Effects[0].ApplyAuraName=SPELL_AURA_PERIODIC_DAMAGE;manager.rows[disabled.Id]=disabled;assert(!Eligible(disabled.Id));
SpellInfo cycle=disabled;cycle.Id=999003;cycle.Effects[0]={SPELL_EFFECT_APPLY_AURA,SPELL_AURA_PERIODIC_TRIGGER_SPELL,999004,0,0};manager.rows[cycle.Id]=cycle;cycle.Id=999004;cycle.Effects[0].TriggerSpell=999003;manager.rows[cycle.Id]=cycle;assert(!Eligible(999003));
AscensionFreePick::enabled=false;assert(!Eligible(5143)&&Eligible(1449));AscensionFreePick::enabled=true;
Player player;auto*proc=manager.GetSpellProcEntryForActor(36032,&player);assert(proc->SchoolMask==64&&proc->SpellFamilyName==0&&proc->SpellPhaseMask==PROC_SPELL_PHASE_CAST&&proc->Chance==100&&proc->Charges==1);
}
'''
data=json.loads(Path(__file__).with_name('arcane-contract-records.json').read_text());rows=[]
for key,r in data['rows'].items():
 effects=[]
 for i in range(3):
  base=r[80+i]-(2**32 if r[80+i]>=2**31 else 0)
  effects.append('{'+','.join(map(str,[r[71+i],r[95+i],r[116+i],(r[110+i]-(2**32 if r[110+i]>=2**31 else 0)),base+(1 if r[74+i] else 0)]))+'}')
 rows.append('manager.rows['+key+']=SpellInfo{'+f'{r[0]},{r[208]},flag96({r[209]}u,{r[210]}u,{r[211]}u),{r[213]},0,0,0,{r[225]},'+'{'+','.join(effects)+'}};')
tests=''.join(f'assert(Eligible({x["spell"]})=={str(x["eligible"]).lower()});' for x in data['tests'])
tests+='''for(unsigned id:{5143u,2912u,1449u,44425u}){assert(Eligible(id));ProcEventInfo event;event.spell=manager.GetSpellInfo(id);ChargeAura aura;AuraApplication app{&aura.owner};aura.PrepareProcToTrigger(&app,event,0);assert(aura.m_procCharges==0&&!aura.removed);aura.TriggerProcOnEvent(3,&app,event);assert(aura.removed&&aura.stacks==4&&aura.effects[0].calls==1&&aura.effects[1].calls==1&&aura.after==1);}'''
roots=''.join(f'manager.roots[{key}]={value};' for key,value in data['roots'].items())
for key,value in [('HELPER',helper),('ENTRY',entry),('ACTOR',actor),('GATE',gate),('CHARGE_TYPES',charge_types),('CHARGE_EFFECT',charge_effect),('CHARGE_AURA',charge_aura),('CHARGE_METHODS',charge_methods),('ROWS','\n'.join(rows)),('ROOTS',roots),('TESTS',tests)]:code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native ArcaneBlast actor proc override+CanSpellTriggerProcOnEvent+actual Aura predicate+damage graph across182assignedrank records: Missiles/Moonfire/Starfire/Starsurge/Orb/Starfall eligible; AB ranks and utility/heal/nonArcane excluded; actor/realm/trigger/phase isolation, explicit authorized AB replacement exclusion, unrelated replacement eligibility, disabled slots and recursive cycles. Rank/authorized-replacement identity APIs are explicit adapters to shared actual lifecycle/inheritance proof.')
