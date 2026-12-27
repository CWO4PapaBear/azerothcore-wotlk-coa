
from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();native=block(effects,'void Spell::EffectKnockBack(')+'\n'+block(effects,'void Spell::EffectEnergizePct(')
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ranks=next(row['all_ranks'] for row in queue if row['root']==51490);cases=[]
for spell in ranks:
 row=records[str(spell)]['fields'];assert row[71:74]==[2,137,98] and row[111]==0 and row[81]+row[75]==10
 cases.append('Check('+','.join(map(str,[spell,row[112],row[82]+row[76],row[81]+row[75]]))+');')
code=r"""
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
using uint32=uint32_t;using int8=int8_t;using SpellEffIndex=int;using Powers=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,TARGET_CHECK_ENTRY=1,CREATURE_TYPE_BEAST=1,CREATURE_TYPE_GIANT=4,UNIT_STATE_ROOT=1,UNIT_STATE_ISOLATED=2,MAX_POWERS=8,POWER_MANA=0,SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED=1,SPELL_EFFECT_KNOCK_BACK_DEST=144;
struct ObjectGuid{uint32 value=0;bool IsEmpty()const{return !value;}};struct Position{float x=30,y=40;float GetPositionX()const{return x;}float GetPositionY()const{return y;}void GetPosition(float&a,float&b)const{a=x;b=y;}};
struct Creature;struct Unit{bool player=true,creature=false,vehicle=false,passenger=false,rooted=false,isolated=false,casting=false,alive=true,receive=true,worldboss=false,dungeonboss=false,immune=false;uint32 kind=0,maxMana=2000,mana=1000,gain=0;unsigned jumps=0,interrupts=0,energizes=0,immunityMessages=0;float x=1,y=2,speedxy=0,speedz=0;Creature*ToCreature();Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}bool IsVehicle()const{return vehicle;}uint32 GetCreatureType()const{return kind;}void*GetVehicle()const{return passenger?(void*)this:nullptr;}bool HasUnitState(int state)const{return state==UNIT_STATE_ROOT?rooted:isolated;}bool IsNonMeleeSpellCast(bool)const{return casting;}void InterruptNonMeleeSpells(bool value){assert(value);++interrupts;}void GetPosition(float&a,float&b)const{a=x;b=y;}void KnockbackFrom(float a,float b,float xy,float z){x=a;y=b;speedxy=xy;speedz=z;++jumps;}bool IsAlive()const{return alive;}bool CanReceivePowerFromSpell(int power)const{assert(power==0);return receive;}uint32 GetEntry()const{return 0;}Unit*GetOwner()const{return nullptr;}uint32 GetCreateMana()const{return 1000;}uint32 GetPower(int power)const{assert(power==0);return mana;}uint32 GetMaxPower(int power)const{assert(power==0);return maxMana;}void SendSpellDamageImmune(Unit*,uint32){++immunityMessages;}void EnergizeBySpell(Unit*target,uint32,uint32 amount,int power){assert(power==0);target->gain=amount;target->mana=std::min(target->maxMana,target->mana+amount);++target->energizes;}};
struct Creature:Unit{Creature(){creature=true;player=false;}bool isWorldBoss()const{return worldboss;}bool IsDungeonBoss()const{return dungeonboss;}bool IsImmuneToKnockback()const{return immune;}};Creature*Unit::ToCreature(){return creature?static_cast<Creature*>(this):nullptr;}
namespace ObjectAccessor{Unit*source=nullptr;Unit*GetUnit(Unit&,ObjectGuid){return source;}}
namespace AscensionFreePick{bool Applies(Unit*){return true;}}
struct Scripts{unsigned ack=0;void AnticheatSetUnderACKmount(Unit*p){assert(p);++ack;}}scripts,*sScriptMgr=&scripts;
struct Target{int check=0;int GetCheckType()const{return check;}};struct SpellInfo{uint32 Id=0;bool untilLearned=false;struct Effect{int MiscValue=0,Effect=98;Target TargetA,TargetB;}Effects[3];bool HasAttribute(int flag)const{assert(flag==SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED);return untilLearned;}};
struct Targets{bool dst=false;bool HasDst()const{return dst;}};struct Spell{int effectHandleMode=1,damage=60;Unit*unitTarget=nullptr,*m_caster=nullptr,*m_reflectionTarget=nullptr;ObjectGuid m_reflectionTargetGuid;Position m_reflectionTargetPosition,destination;Position*destTarget=&destination;SpellInfo info;SpellInfo const*m_spellInfo=&info;Targets m_targets;SpellInfo const*GetSpellInfo()const{return &info;}void EffectKnockBack(SpellEffIndex);void EffectEnergizePct(SpellEffIndex);};
template<class A,class B>auto CalculatePct(A a,B b){return a*b/100;}
@NATIVE@
void Check(uint32 id,int horizontal,int vertical,int percent){
 Unit caster,target;Spell spell;spell.info.Id=id;spell.m_caster=&caster;spell.unitTarget=&target;spell.info.Effects[2].MiscValue=horizontal;spell.damage=vertical;
 spell.EffectKnockBack(2);assert(target.jumps==1&&target.speedxy==horizontal*.1f&&target.speedz==vertical*.1f&&target.x==caster.x&&target.y==caster.y&&target.interrupts==0);
 for(int test=0;test<8;++test){Creature blocked;spell.unitTarget=&blocked;if(test==0){blocked.vehicle=true;}if(test==1){blocked.passenger=true;}if(test==2){blocked.worldboss=true;}if(test==3){blocked.dungeonboss=true;}if(test==4){blocked.immune=true;}if(test==5){blocked.kind=CREATURE_TYPE_GIANT;}if(test==6){blocked.rooted=true;}if(test==7){spell.effectHandleMode=2;}spell.EffectKnockBack(2);assert(blocked.jumps==0);spell.effectHandleMode=1;}
 target.casting=true;spell.unitTarget=&target;spell.EffectKnockBack(2);assert(target.interrupts==1);
 Unit reflect;reflect.x=11;reflect.y=12;spell.m_reflectionTarget=&reflect;spell.EffectKnockBack(2);assert(target.x==11&&target.y==12);spell.m_reflectionTarget=nullptr;spell.m_reflectionTargetGuid={7};ObjectAccessor::source=&reflect;spell.EffectKnockBack(2);assert(target.x==11&&target.y==12);ObjectAccessor::source=nullptr;spell.EffectKnockBack(2);assert(target.x==30&&target.y==40);spell.m_reflectionTargetGuid={};
 for(uint32 maximum:{0u,1000u,2000u,10000u}){Unit recipient;recipient.maxMana=maximum;recipient.mana=maximum;spell.unitTarget=&recipient;spell.info.Effects[1].MiscValue=0;spell.damage=percent;spell.EffectEnergizePct(1);assert(recipient.energizes==unsigned(maximum>0)&&recipient.gain==maximum*percent/100&&recipient.mana==maximum);}
 for(int test=0;test<6;++test){Unit recipient;spell.unitTarget=&recipient;spell.info.Effects[1].MiscValue=0;if(test==0){recipient.alive=false;}if(test==1){recipient.isolated=true;}if(test==2){recipient.receive=false;}if(test==3){spell.info.Effects[1].MiscValue=-1;}if(test==4){spell.info.Effects[1].MiscValue=MAX_POWERS;}if(test==5){spell.unitTarget=nullptr;}spell.EffectEnergizePct(1);assert(!recipient.energizes);}
}
int main(){@CASES@}
""".replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native Thunderstorm EffectKnockBack/EffectEnergizePct acrossallranks: actual10%maximum-mana(notcreateMana), cap/zero/dead/isolated/resourceinvalid controls; actualrankknockbackvectors, castinterrupt, vehicle/passenger/worldboss/dungeonboss/knockbackimmune/giant/root/wrongmode rejection andreflection pointer/GUID/fallbackorigins. Motionphysics/collision andEnergizeBySpell storage/log/packet transport adapted; no live displacement claim. Existing nativeEnergizeBySpell sharedconsumer evidence retained.')
