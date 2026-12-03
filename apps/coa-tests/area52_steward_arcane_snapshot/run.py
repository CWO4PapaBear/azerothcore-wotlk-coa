from pathlib import Path
import re,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
header=(R/'src/server/coa/Area52ArcaneBlast.h').read_text();header=re.sub(r'^#include.*$','',header,flags=re.M)
ah=(R/'src/server/game/Spells/Auras/SpellAuras.h').read_text();sh=(R/'src/server/game/Spells/Spell.h').read_text();methods=lambda s:'\n'.join(block(s,x) for x in ['void SetScriptValue(', 'uint64 GetScriptValue('])
constants=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();names=set(re.findall(r'\b(?:SPELL_EFFECT_|SPELL_AURA_|SPELL_SCHOOL_MASK_|SPELL_DIRECT_)[A-Z_]+',header));enums=[]
for name in names:
 match=re.search(r'\b'+name+r'\s*=\s*(0x[\da-fA-F]+|\d+)',constants)
 if name=='SPELL_SCHOOL_MASK_ARCANE':value=64
 elif name=='SPELL_DIRECT_DAMAGE':value=1
 else:assert match,name;value=int(match[1],0)
 enums.append(f'constexpr int {name}={value};')
raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);records={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
pending=[5143,48505,50286,50288,50294,955032,955033,955034,955054,30451,1459,8921];selected={}
while pending:
 id=pending.pop()
 if id in selected or id not in records:continue
 r=records[id];selected[id]=r;pending.extend(x for x in r[116:119] if x)
init=[]
for id,r in selected.items():
 fields=[]
 for i in range(3):
  base=r[80+i]-(2**32 if r[80+i]>=2**31 else 0);fields.append('{'+','.join(map(str,[r[71+i],r[95+i],r[116+i],r[110+i],base+(1 if r[74+i] else 0)]))+'}')
 init.append(f'mgr.info[{id}]={{{id},{r[225]},{{'+','.join(fields)+'}};')
ae=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();aeh=(R/'src/server/game/Spells/Auras/SpellAuraEffects.h').read_text()
tick=block(ae,'void AuraEffect::HandlePeriodicDamageAurasTick(');tickAmount=next(line.strip() for line in tick.splitlines() if 'uint32 damage = std::max(GetAmount(), 0);' in line)
calc=block(ae,'int32 AuraEffect::CalculateAmount(');periodic=calc[calc.index('            case SPELL_AURA_PERIODIC_DAMAGE:'):calc.index('            case SPELL_AURA_PERIODIC_HEAL:')];tail=calc[calc.index('    m_area52PeriodicAgilityDamage *='):];recalc=block(aeh,'void RecalculateAmount(Unit* caster)');change=block(ae,'void AuraEffect::ChangeAmount(')
spell=(R/'src/server/game/Spells/Spell.cpp').read_text();effects=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();druid=(R/'src/server/scripts/Spells/spell_druid.cpp').read_text()
a=spell.index('        if (!GetScriptValue(Area52ArcaneBlast::SnapshotKey))');b=spell.index('        if (m_spellInfo->Id == 53352)',a);prepare=spell[a:b]
a=spell.index('        case SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT:');b=spell.index('        case ',a+10);setter=spell[a:b]
a=effects.index('    CustomSpellValues values;');b=effects.index('    // set basepoints for trigger with value effect',a);forward=effects[a:b]
a=effects.index('damage = m_originalCaster->SpellDamageBonusDone(');b=effects.index(';',a)+1;damage=effects[a:b]
a=spell.index('Area52ArcaneBlast::CaptureAura(m_spellAura');b=spell.index(';',a)+1;capture=spell[a:b]
dummy=block(druid[druid.index('class spell_dru_starfall_dummy'):],'void HandleDummy(')
assert spell.index('Area52ArcaneBlast::CaptureCast(this, m_caster->ToPlayer());') < spell.index('HandleLaunchPhase();') < spell.index('PROC_SPELL_PHASE_CAST',spell.index('HandleLaunchPhase();'))
summons=(R/'src/server/coa/AscensionSummonedEffects.cpp').read_text();assert 'Area52ArcaneBlast::CaptureSummon(GetSpell(), summon, row->Helper);' in summons
code=r'''
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <list>
#include <unordered_set>
#include "AscensionSummonedEffects.h"
using uint8=std::uint8_t;using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;using SpellEffIndex=int;constexpr int SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT=1,CREATURE_TYPE_BEAST=1,UNIT_STATE_CONTROLLED=1;constexpr int EFFECT_0=0,DOT=2,UNIT_AURA_TYPE=0,MAX_SPELL_EFFECTS=3,EFFECT_1=1,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,AURA_EFFECT_HANDLE_CHANGE_AMOUNT=1,AURA_EFFECT_HANDLE_REAPPLY=2,AURA_REMOVE_NONE=0;
@ENUMS@
struct Unit;struct Player;struct SpellEffectInfo{int Effect=0,ApplyAuraName=0;uint32 TriggerSpell=0;int MiscValue=0,value=0;int CalcValue(Unit*,int32 const* =nullptr,void* =nullptr)const{return value;}};
struct SpellInfo{uint32 Id=0,school=0;SpellEffectInfo Effects[3];uint32 GetSchoolMask()const{return school;}static constexpr int DmgClass=0;bool HasAura(int type)const{for(auto const&e:Effects)if(e.Effect&&e.ApplyAuraName==type)return true;return false;}};
struct Aura;struct AuraApplication;struct AuraEffect{int m_amount=0,m_baseAmount=0,m_effIndex=0,calculations=0;bool m_canBeRecalculated=true;float m_area52PeriodicAgilityDamage=0;SpellInfo const*m_spellInfo=nullptr;Aura*GetBase()const{return const_cast<Aura*>(base);}uint32 GetId()const{return m_spellInfo->Id;}int GetEffIndex()const{return m_effIndex;}SpellInfo const*GetSpellInfo()const{return m_spellInfo;}bool CanBeRecalculated()const{return m_canBeRecalculated;}void SetOldAmount(int){}void SetAmount(int v){m_amount=v;}void CalculateSpellMod(){}void GetApplicationList(std::list<AuraApplication*>&){}void HandleEffect(AuraApplication*,int,bool){}uint32 TickAmount()const{@TICK@ return damage;}int32 CalculateAmount(Unit*);void ChangeAmount(int32,bool=true,bool=false);@RECALC@ int type=0;float pct=1;int GetAuraType()const{return type;}void SetPctMods(float value){pct=value;}float GetPctMods()const{return pct;}Aura const*base=nullptr;int amount=0;int GetAmount()const{return m_spellInfo?m_amount:amount;}};
struct Unit{bool area=true,player=true;std::map<uint32,Aura*>owned;Aura*GetAura(uint32 id){auto i=owned.find(id);return i==owned.end()?nullptr:i->second;}uint64 forwarded=0;float lastTotal=0;unsigned GetCreatureType(){return 0;}bool IsMounted(){return false;}bool HasUnitState(int){return false;}void RemoveAurasDueToSpell(uint32){}void CastCustomSpell(uint32,int,int32 value,Unit*,bool){forwarded=value;}void CastSpell(Unit*,uint32,bool){forwarded=0;}uint32 SpellDamageBonusDone(Unit*,SpellInfo const*,uint32 damage,int,int,float total,int,float*){lastTotal=total;return uint32((damage+50)*total);}AuraEffect buff;bool HasAura(uint32)const{return false;}void _RegisterAuraEffect(AuraEffect*,bool){}Player*ToPlayer();AuraEffect const*GetAuraEffect(uint32 id,int)const{return id==36032&&buff.amount?&buff:nullptr;}float SpellPctDamageModsDone(Unit*,SpellInfo const*,int)const{return 1.2f*(1+buff.amount/100.f);}};
struct Player:Unit{bool MatchesSpellInteraction(uint32 id,uint32 original)const{return id==original;}};Player*Unit::ToPlayer(){return player?static_cast<Player*>(this):nullptr;}namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct Aura{SpellInfo const*info;std::map<uint32,uint64>m_scriptValues;Unit*owner=nullptr;int stacks=1,updates=0;int GetStackAmount()const{return stacks;}void SetNeedClientUpdateForTargets(){++updates;}void CallScriptEffectCalcAmountHandlers(AuraEffect*,int32&amount,bool&){amount+=7;}AuraEffect effects[3];explicit Aura(SpellInfo const*i):info(i){for(int j=0;j<3;++j){effects[j].type=i->Effects[j].ApplyAuraName;effects[j].base=this;effects[j].m_effIndex=j;effects[j].m_spellInfo=i;}}int GetType(){return UNIT_AURA_TYPE;}Unit*GetUnitOwner(){return owner;}AuraEffect*GetEffect(int i){return info->Effects[i].Effect?&effects[i]:nullptr;}SpellInfo const*GetSpellInfo()const{return info;}@AURA_METHODS@};
struct CustomSpellValues{std::map<int,int32>values;void AddSpellMod(int key,int32 value){values[key]=value;}};
struct AuraApplication{bool HasEffect(int){return false;}Unit*GetTarget(){return nullptr;}int GetRemoveMode(){return 0;}};struct Scripts{void OnAfterAuraEffectCalculateAmount(AuraEffect*,Unit*,int32&) {}}scripts;Scripts*sScriptMgr=&scripts;
struct Spell{Unit*caster;Aura*m_spellAura=nullptr;Unit*m_originalCaster=nullptr,*unitTarget=nullptr;SpellInfo const*m_spellInfo=nullptr;SpellInfo const*GetSpellInfo()const{return m_spellInfo;}void Prepare(AuraEffect const*);void Custom(int,int32);CustomSpellValues Forward();void Capture();uint32 Damage();bool triggered=false;std::map<uint32,uint64>m_scriptValues;Unit*GetCaster()const{return caster;}bool IsTriggered()const{return triggered;}@SPELL_METHODS@};
struct Manager{std::map<uint32,SpellInfo>info;SpellInfo const*GetSpellInfo(uint32 id){auto i=info.find(id);return i==info.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return id;}}mgr;Manager*sSpellMgr=&mgr;
@HEADER@
int32 AuraEffect::CalculateAmount(Unit* caster){++calculations;int32 amount=m_spellInfo->Effects[m_effIndex].CalcValue(caster,&m_baseAmount,nullptr);m_area52PeriodicAgilityDamage=0;if(caster)switch(GetAuraType()){@PERIODIC@ default:break;}GetBase()->CallScriptEffectCalcAmountHandlers(this,amount,m_canBeRecalculated);sScriptMgr->OnAfterAuraEffectCalculateAmount(this,caster,amount);@TAIL@
@CHANGE@
void Spell::Prepare(AuraEffect const* triggeredByAura){if(triggeredByAura){@PREPARE@}}
void Spell::Custom(int mod,int32 value){switch(mod){@SETTER@ default:break;}}
CustomSpellValues Spell::Forward(){@FORWARD@ return values;}
void Spell::Capture(){@CAPTURE@}
uint32 Spell::Damage(){uint32 damage=100;int effIndex=0;bool trackAgility=false;float agilityDamage=0;@DAMAGE@ return damage;}
struct Dummy{Unit*caster;Spell*cast;SpellInfo parent{48505};Unit*GetCaster(){return caster;}Unit*GetHitUnit(){return caster;}SpellInfo const*GetTriggeringSpell(){return &parent;}Spell*GetSpell(){return cast;}uint32 GetEffectValue(){return 50288;}@DUMMY@};
int main(){@INIT@ Player caster;Unit target;
for(auto ids:{std::array<uint32,2>{5143,@AM_CHILD@},std::array<uint32,2>{48505,50288}}){auto parent=mgr.GetSpellInfo(ids[0]);auto payload=mgr.GetSpellInfo(ids[1]);assert(parent&&payload);for(int snapshot:{0,15,30,45,60}){caster.buff.amount=snapshot;Aura aura{parent};Spell parentCast{&caster};parentCast.m_spellAura=&aura;parentCast.m_originalCaster=&caster;parentCast.m_spellInfo=parent;Area52ArcaneBlast::CaptureCast(&parentCast,&caster);assert(parentCast.GetScriptValue(36032)==uint64(snapshot+1));caster.buff.amount=0;parentCast.Capture();assert(aura.GetScriptValue(36032)==uint64(snapshot+1));Spell cast{&caster};AuraEffect triggering;triggering.base=&aura;cast.Prepare(&triggering);assert(cast.GetScriptValue(36032)==uint64(snapshot+1));auto values=cast.Forward();Spell forwarded{&caster};forwarded.Custom(SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT,values.values.at(SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT));assert(forwarded.GetScriptValue(36032)==uint64(snapshot+1));Dummy dummy{&caster,&cast};dummy.HandleDummy(0);assert(caster.forwarded==uint64(snapshot+1));cast.m_originalCaster=&caster;cast.unitTarget=&target;cast.m_spellInfo=payload;for(int current:{0,15,30,45,60}){caster.buff.amount=current;float result=Area52ArcaneBlast::DamageMultiplier(&cast,&caster,&target,payload);assert(std::abs(result-1.2f*(1+snapshot/100.f))<1e-5f);cast.Damage();assert(std::abs(caster.lastTotal-result)<1e-5f);}Aura inherited{parent};Area52ArcaneBlast::CaptureAura(&inherited,&caster,aura.GetScriptValue(36032));assert(inherited.GetScriptValue(36032)==uint64(snapshot+1));}}
Aura source{mgr.GetSpellInfo(48505)};source.SetScriptValue(36032,16);AuraEffect effect;effect.base=&source;Spell explicitValue{&caster};explicitValue.Custom(SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT,1);explicitValue.Prepare(&effect);assert(explicitValue.GetScriptValue(36032)==1);explicitValue.Custom(SPELLVALUE_AREA52_ARCANE_BLAST_SNAPSHOT,-5);assert(explicitValue.GetScriptValue(36032)==0);for(int snapshot:{0,15,30,45,60}){caster.buff.amount=snapshot;Spell orb{&caster};orb.m_spellInfo=mgr.GetSpellInfo(955032);Area52ArcaneBlast::CaptureCast(&orb,&caster);caster.buff.amount=0;Unit anchor;anchor.player=false;Aura helper{mgr.GetSpellInfo(955033)};helper.owner=&anchor;anchor.owned[955033]=&helper;Area52ArcaneBlast::CaptureAura(&helper,&anchor,0);assert(!helper.GetScriptValue(36032));Area52ArcaneBlast::CaptureSummon(&orb,&anchor,955033);assert(helper.GetScriptValue(36032)==uint64(snapshot+1));AuraEffect trigger;trigger.base=&helper;Spell child{&caster};child.Prepare(&trigger);caster.buff.amount=60;assert(std::abs(Area52ArcaneBlast::DamageMultiplier(&child,&caster,&target,mgr.GetSpellInfo(955034))-1.2f*(1+snapshot/100.f))<1e-5f);}
for(int snapshot:{0,15,30,45,60}){caster.buff.amount=snapshot;Spell dotCast{&caster};dotCast.m_spellInfo=mgr.GetSpellInfo(8921);Area52ArcaneBlast::CaptureCast(&dotCast,&caster);caster.buff.amount=0;Aura dot{mgr.GetSpellInfo(8921)};dot.owner=&target;dot.stacks=2;for(auto&e:dot.effects)if(e.type==SPELL_AURA_PERIODIC_DAMAGE){e.pct=caster.SpellPctDamageModsDone(&target,dot.info,DOT);e.m_amount=e.CalculateAmount(&caster);}dotCast.m_spellAura=&dot;dotCast.m_originalCaster=&caster;dotCast.Capture();for(auto&e:dot.effects)if(e.type==SPELL_AURA_PERIODIC_DAMAGE){float expectedPct=1.2f*(1+snapshot/100.f);assert(std::abs(e.GetPctMods()-expectedPct)<1e-5f);int expected=(int((dot.info->Effects[e.m_effIndex].value+50)*expectedPct)+7)*dot.stacks;assert(e.GetAmount()==expected&&e.TickAmount()==uint32(expected));int before=e.calculations;e.m_canBeRecalculated=false;e.RecalculateAmount(&caster);assert(e.calculations==before&&e.GetAmount()==expected);e.m_canBeRecalculated=true;int stable=e.calculations;dotCast.Capture();assert(e.calculations==stable);}caster.buff.amount=60;dotCast.Capture();for(auto&e:dot.effects)if(e.type==SPELL_AURA_PERIODIC_DAMAGE){float expectedPct=1.2f*(1+snapshot/100.f);assert(std::abs(e.GetPctMods()-expectedPct)<1e-5f);int expected=(int((dot.info->Effects[e.m_effIndex].value+50)*expectedPct)+7)*dot.stacks;assert(e.GetAmount()==expected&&e.TickAmount()==uint32(expected));int before=e.calculations;e.m_canBeRecalculated=false;e.RecalculateAmount(&caster);assert(e.calculations==before&&e.GetAmount()==expected);e.m_canBeRecalculated=true;int stable=e.calculations;dotCast.Capture();assert(e.calculations==stable);}}
Spell noSnapshot{&caster};assert(Area52ArcaneBlast::DamageMultiplier(&noSnapshot,&caster,&target,mgr.GetSpellInfo(50288))==0);caster.area=false;explicitValue.SetScriptValue(36032,61);assert(Area52ArcaneBlast::DamageMultiplier(&explicitValue,&caster,&target,mgr.GetSpellInfo(50288))==0);Aura other{mgr.GetSpellInfo(48505)};Area52ArcaneBlast::CaptureAura(&other,&caster,0);assert(!other.GetScriptValue(36032));caster.area=true;Aura utility{mgr.GetSpellInfo(1459)};Area52ArcaneBlast::CaptureAura(&utility,&caster,0);assert(!utility.GetScriptValue(36032));}
'''.replace('@TICK@',tickAmount).replace('@RECALC@',recalc).replace('@PERIODIC@',periodic).replace('@TAIL@',tail).replace('@CHANGE@',change).replace('@AM_CHILD@',str(next(x for x in records[5143][116:119] if x))).replace('@ENUMS@','\n'.join(enums)).replace('@AURA_METHODS@',methods(ah)).replace('@SPELL_METHODS@',methods(sh)).replace('@HEADER@',header).replace('@INIT@','\n'.join(init)).replace('@PREPARE@',prepare).replace('@SETTER@',setter).replace('@FORWARD@',forward).replace('@CAPTURE@',capture).replace('@DAMAGE@',damage).replace('@DUMMY@',dummy)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-I'+str(R/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual ArcaneBlast helper + native Aura/Spell keyed storage + actual summon catalog: AM/Starfall/Orb snapshots0/15/30/45/60 survive buff consumption and replace newly acquired current stacks without doublecount; inheritance,zero encoding,othermode,utility exclusion. Actual selected capture/prepare/typedsetter/generictrigger/Starfalldummy/damage-argument hooks executed; surrounding full cast validation and Unit damage formula remain separate.')
