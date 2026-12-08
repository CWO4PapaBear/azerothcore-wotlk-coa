
#include <cassert>
#include <initializer_list>
#include <cstdint>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=int;using SpellEffIndex=int;using SpellCastResult=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,UNIT_STATE_CONFUSED=1,UNIT_STATE_STUNNED=2,UNIT_STATE_FLEEING=4,IN_MILLISECONDS=1000;
constexpr int AURA_EFFECT_HANDLE_SEND_FOR_CLIENT_MASK=1,PLAYER_FIELD_BYTES=1,PLAYER_FIELD_BYTE_TRACK_STEALTHED=2,UNIT_DYNFLAG_TRACK_UNIT=4;
constexpr int SPELL_DK_DEATH_COIL_HEAL=47633,SPELL_DK_DEATH_COIL_DAMAGE=47632,SPELL_DK_ITEM_SIGIL_VENGEFUL_HEART=64962,EFFECT_1=1;
constexpr int CREATURE_TYPE_UNDEAD=6,SPELL_FAILED_BAD_TARGETS=1,SPELL_FAILED_UNIT_NOT_INFRONT=2,SPELL_CAST_OK=0,SPELL_FAILED_CANT_DO_THAT_RIGHT_NOW=3;
struct AuraEffect;
struct Motion{int duration=0,calls=0;void MoveDistract(int d){duration=d;++calls;}};
struct Unit{bool player=true,engaged=false,otherAura=false,friendly=false,front=true;unsigned state=0,track=0,dynamic=0,visible=0,cast=0,creatureType=6;int castAmount=0;float facing=0;Motion motion;AuraEffect*sigil=nullptr;
 bool IsEngaged(){return engaged;}bool HasUnitState(unsigned mask){return state&mask;}float GetAngle(void*){return 1.25f;}void SetFacingTo(float f){facing=f;}Motion*GetMotionMaster(){return &motion;}
 bool IsPlayer(){return player;}bool HasAuraType(int){return otherAura;}void ApplyModFlag(int,int flag,bool apply){if(apply)track|=flag;else track&=~flag;}
 void SetDynamicFlag(unsigned f){dynamic|=f;}void RemoveDynamicFlag(unsigned f){dynamic&=~f;}void UpdateObjectVisibility(bool){++visible;}
 bool IsFriendlyTo(Unit*){return friendly;}bool isInFront(Unit*){return front;}unsigned GetCreatureType(){return creatureType;}
 AuraEffect*GetAuraEffect(int,int){return sigil;}void CastCustomSpell(Unit*,unsigned id,int*v,void*,void*,bool){cast=id;castAmount=*v;}
 bool IsInCombat(){return engaged;}
};
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect{int amount=17;int GetBaseAmount()const{return amount;}int GetAuraType()const{return 151;}void HandleAuraTrackStealthed(AuraApplication const*,uint8,bool)const;void HandleAuraModStalked(AuraApplication const*,uint8,bool)const;};
@TRACK@
@MARK@
struct Spell{int effectHandleMode=1;Unit*unitTarget;void*destTarget=nullptr;int damage=10;void EffectDistract(SpellEffIndex);};
@DISTRACT@
struct Coil{Unit*caster;Unit*target;int value=100;Unit*GetCaster(){return caster;}Unit*GetHitUnit(){return target;}Unit*GetExplTargetUnit(){return target;}int GetEffectValue(){return value;}
@COIL_CAST@
@COIL_HIT@
};
struct Leap{Unit*caster;Unit*GetCaster(){return caster;}
@DISENGAGE@
};
int main(){Unit target;Spell spell{1,&target};spell.EffectDistract(0);assert(target.motion.calls==1&&target.motion.duration==10000&&target.facing==1.25f);
 for(unsigned state:{1u,2u,4u}){target.state=state;spell.EffectDistract(0);assert(target.motion.calls==1);}target.state=0;target.engaged=true;spell.EffectDistract(0);assert(target.motion.calls==1);target.engaged=false;spell.effectHandleMode=0;spell.EffectDistract(0);assert(target.motion.calls==1);spell.unitTarget=nullptr;spell.effectHandleMode=1;spell.EffectDistract(0);
 AuraEffect aura;AuraApplication app{&target};aura.HandleAuraTrackStealthed(&app,0,true);assert(!target.track);aura.HandleAuraTrackStealthed(&app,1,true);assert(target.track==2);target.otherAura=true;aura.HandleAuraTrackStealthed(&app,1,false);assert(target.track==2);target.otherAura=false;aura.HandleAuraTrackStealthed(&app,1,false);assert(!target.track);target.player=false;aura.HandleAuraTrackStealthed(&app,1,true);assert(!target.track);target.player=true;
 aura.HandleAuraModStalked(&app,0,true);assert(!target.dynamic);aura.HandleAuraModStalked(&app,1,true);assert(target.dynamic==4&&target.visible==1);target.otherAura=true;aura.HandleAuraModStalked(&app,1,false);assert(target.dynamic==4);target.otherAura=false;aura.HandleAuraModStalked(&app,1,false);assert(!target.dynamic&&target.visible==3);
 Unit caster;Coil coil{&caster,&target};caster.friendly=target.friendly=true;assert(coil.CheckCast()==0);coil.HandleDummy(0);assert(caster.cast==47633&&caster.castAmount==150);target.creatureType=1;assert(coil.CheckCast()==1);caster.friendly=target.friendly=false;caster.front=false;assert(coil.CheckCast()==2);caster.front=true;assert(coil.CheckCast()==0);coil.HandleDummy(0);assert(caster.cast==47632&&caster.castAmount==100);caster.sigil=&aura;coil.HandleDummy(0);assert(caster.castAmount==117);coil.target=nullptr;assert(coil.CheckCast()==1);coil.HandleDummy(0);assert(caster.castAmount==117);
 Leap leap{&caster};assert(leap.CheckCast()==3);caster.engaged=true;assert(leap.CheckCast()==0);caster.engaged=false;caster.player=false;assert(leap.CheckCast()==0);
}
