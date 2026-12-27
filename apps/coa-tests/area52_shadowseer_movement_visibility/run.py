from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(path,marker):
 s=(root/path).read_text();a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
code=r'''
#include <cassert>
#include <cstdint>
#include <vector>
#include <array>
using uint8=std::uint8_t;using SpellEffIndex=int;using InvisibilityType=int;
constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_SEND_FOR_CLIENT_MASK=3,AURA_EFFECT_HANDLE_REAL=1,INVISIBILITY_GENERAL=0,INVISIBILITY_UNK10=10,PLAYER_FIELD_BYTES2=0,PLAYER_FIELD_BYTES_2_OFFSET_AURA_VISION=3,PLAYER_FIELD_BYTE2_INVISIBILITY_GLOW=1,SPELL_AURA_MOD_INVISIBILITY=18,AURA_INTERRUPT_FLAG_IMMUNE_OR_LOST_SELECTION=1;
struct AuraEffect;
struct Position{float x=20,y=30,z=40,o=1;float GetPositionX()const{return x;}float GetPositionY()const{return y;}float GetPositionZ()const{return z;}float GetOrientation()const{return o;}};
struct Destination{Position pos;Position GetPosition(){return pos;}};
struct Flags{std::array<bool,20> flags{};std::array<int,20> values{};void AddFlag(int t){flags[t]=true;}void DelFlag(int t){flags[t]=false;}bool HasFlag(int t){return flags[t];}void AddValue(int t,int v){values[t]+=v;}};
struct Guid{bool IsPlayer(){return false;}};struct Map{bool Instanceable(){return false;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect*>;AuraEffectList auras;Flags m_invisibility;bool player=true,flight=false,glow=false,bRequestForcedVisibilityUpdate=true,self=false;int teleport=0,visibility=0,interrupts=0;Position last;
 bool IsPlayer(){return player;}bool IsInFlight(){return flight;}void NearTeleportTo(float x,float y,float z,float o,bool s){++teleport;last={x,y,z,o};self=s;}
 void SetByteFlag(int,int,int){glow=true;}void RemoveByteFlag(int,int,int){glow=false;}bool HasInvisibilityAura(){return !auras.empty();}AuraEffectList const& GetAuraEffectsByType(int){return auras;}
 void RemoveAurasWithInterruptFlags(int){++interrupts;}Guid GetOwnerGUID(){return {};}Map* GetMap(){static Map m;return &m;}void UpdateObjectVisibility(bool,bool){++visibility;}
};
struct Targets{bool dst=true;bool HasDst(){return dst;}};
struct Spell{int effectHandleMode=1;Unit* unitTarget=nullptr;Unit* m_caster=nullptr;Targets m_targets;Destination* destTarget=nullptr;void EffectLeap(SpellEffIndex);};
struct AuraApplication{Unit* unit;Unit* GetTarget()const{return unit;}};
struct AuraEffect{int misc=0,amount=100;int GetMiscValue()const{return misc;}int GetAmount()const{return amount;}void HandleModInvisibility(AuraApplication const*,uint8,bool)const;};
@FUNCTIONS@
int main(){Unit u;Destination dst;Spell s;s.unitTarget=s.m_caster=&u;s.destTarget=&dst;s.EffectLeap(0);assert(u.teleport==1&&u.self&&u.last.x==20&&u.last.z==40&&u.last.o==1);s.effectHandleMode=0;s.EffectLeap(0);assert(u.teleport==1);s.effectHandleMode=1;u.flight=true;s.EffectLeap(0);assert(u.teleport==1);u.flight=false;s.m_targets.dst=false;s.EffectLeap(0);assert(u.teleport==1);s.m_targets.dst=true;s.unitTarget=nullptr;s.EffectLeap(0);assert(u.teleport==1);
 AuraEffect a,b;AuraApplication app{&u};a.HandleModInvisibility(&app,0,true);assert(u.visibility==0);a.HandleModInvisibility(&app,1,true);assert(u.glow&&u.m_invisibility.HasFlag(0)&&u.m_invisibility.values[0]==100&&u.interrupts==1&&!u.bRequestForcedVisibilityUpdate);u.auras={&b};a.HandleModInvisibility(&app,1,false);assert(u.glow&&u.m_invisibility.HasFlag(0)&&u.m_invisibility.values[0]==0);u.auras.clear();b.HandleModInvisibility(&app,1,true);b.HandleModInvisibility(&app,1,false);assert(!u.glow&&!u.m_invisibility.HasFlag(0)&&u.m_invisibility.values[0]==0);
 Unit pet;pet.player=false;AuraApplication pp{&pet};a.HandleModInvisibility(&pp,1,true);assert(!pet.glow&&pet.m_invisibility.HasFlag(0));a.HandleModInvisibility(&pp,1,false);assert(!pet.m_invisibility.HasFlag(0));
}
'''.replace('@FUNCTIONS@',method('src/server/game/Spells/SpellEffects.cpp','void Spell::EffectLeap(')+'\n'+method('src/server/game/Spells/Auras/SpellAuraEffects.cpp','void AuraEffect::HandleModInvisibility('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native EffectLeap destination/self/flight/missing-target/mode guards and invisibility flag/value/glow/overlap/remove/pet lifecycle. Destination collision selection, Blink stun/root immunity, fade timing/threat, map visibility transport remain separate gates.')
