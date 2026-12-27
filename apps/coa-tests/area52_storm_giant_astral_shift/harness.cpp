#include <array>
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <set>
#include <utility>
using uint8=std::uint8_t;using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;
@ENUMS@
constexpr unsigned EFFECT_0=0;
#define ASSERT(value) assert(value)
struct Unit;struct Player;struct AuraEffect;struct AuraApplication;
struct Effect {int amount=10;int CalcValue(Unit*)const{return amount;}};
struct SpellInfo {
    uint32 Id=403;bool positive=false;uint32 school=SPELL_SCHOOL_MASK_NATURE;
    uint64 mechanics=uint64(1)<<MECHANIC_STUN;
    std::array<Effect,3> Effects;
    bool IsPositive()const{return positive;}uint32 GetSchoolMask()const{return school;}
    uint64 GetAllEffectsMechanicMask()const{return mechanics;}
};
struct Spell {
    SpellInfo info;bool triggered=false;uint32 state=SPELL_STATE_PREPARING;int castTime=2000;
    bool IsTriggered()const{return triggered;}SpellInfo const* GetSpellInfo()const{return &info;}
    uint32 getState()const{return state;}int GetCastTime()const{return castTime;}
};
struct Unit {
    Player* player=nullptr;bool alive=true;unsigned casts=0,controlled=0,registered=0;uint32 flags=0;
    uint64 mechanics=0;std::set<std::pair<uint32,uint32>> auras;
    std::array<Spell*,CURRENT_AUTOREPEAT_SPELL+1> current{};
    Player* ToPlayer(){return player;}bool IsAlive()const{return alive;}uint32 GetGUID()const{return 1;}
    bool HasAura(uint32 id,uint32 owner=1)const{return auras.contains({id,owner});}
    uint32 GetUnitFlags()const{return flags;}bool HasAuraWithMechanic(uint32 mask)const{return mechanics&mask;}
    Spell* GetCurrentSpell(CurrentSpellTypes slot){return current[slot];}
    void CastSpell(Unit* target,uint32 id,bool triggered,void*,AuraEffect const*){assert(target==this&&id==411252&&triggered);assert(current[CURRENT_GENERIC_SPELL]||current[CURRENT_CHANNELED_SPELL]);auras.insert({id,1});++casts;}
    void RemoveAurasDueToSpell(uint32 id,uint32 owner){auras.erase({id,owner});}
    void _RegisterAuraEffect(AuraEffect*,bool){++registered;}
};
struct Player:Unit {bool area=true;Player(){player=this;}};
namespace AscensionFreePick {bool Applies(Player const* player){return player&&player->area;}void OnAstralShiftControl(Unit*,AuraEffect const*);}
struct Base {
    bool prevented=false,removeOnScript=false;unsigned after=0;
    bool CallScriptEffectApplyHandlers(AuraEffect*,AuraApplication const*,AuraEffectHandleModes);
    bool CallScriptEffectRemoveHandlers(AuraEffect*,AuraApplication const*,AuraEffectHandleModes){return false;}
    void CallScriptAfterEffectApplyHandlers(AuraEffect*,AuraApplication*,AuraEffectHandleModes){++after;}
    void CallScriptAfterEffectRemoveHandlers(AuraEffect*,AuraApplication*,AuraEffectHandleModes){++after;}
};
struct AuraApplication {
    Unit* target;bool active=true;mutable bool removed=false;
    Unit* GetTarget()const{return target;}bool IsActive(unsigned)const{return active;}bool GetRemoveMode()const{return removed;}
};
bool Base::CallScriptEffectApplyHandlers(AuraEffect*,AuraApplication const* app,AuraEffectHandleModes){if (removeOnScript)app->removed=true;return prevented;}
struct AuraEffect {
    SpellInfo info;Base base;AuraType type=SPELL_AURA_MOD_STUN;
    unsigned GetEffIndex()const{return 0;}uint32 GetId()const{return info.Id;}uint32 GetCasterGUID()const{return 2;}
    AuraType GetAuraType()const{return type;}SpellInfo const* GetSpellInfo()const{return &info;}Base* GetBase(){return &base;}
    void ApplySpellMod(Unit*,bool){}
    void HandleEffect(AuraApplication*,uint8,bool);
    void HandleNoImmediateEffect(AuraApplication*,uint8,bool){}
    void Control(AuraApplication* app,uint8 mode,bool apply){if (!apply||!(mode&AURA_EFFECT_HANDLE_REAL))return;auto* target=app->target;++target->controlled;target->current.fill(nullptr);target->mechanics=info.mechanics;target->flags=type==SPELL_AURA_MOD_STUN?UNIT_FLAG_STUNNED:type==SPELL_AURA_MOD_FEAR?UNIT_FLAG_FLEEING:UNIT_FLAG_SILENCED;}
};
namespace AscensionFreePick {@ACTIVATION@}
using pAuraEffectHandler=void(AuraEffect::*)(AuraApplication*,uint8,bool);
std::array<pAuraEffectHandler,TOTAL_AURAS> AuraEffectHandler{};
@DISPATCH@
struct DamageInfo {uint32 value=1000;uint32 GetDamage()const{return value;}};
uint32 CalculatePct(uint32 value,uint32 percent){return value*percent/100;}
struct AbsorbScript {
    Unit* owner;SpellInfo info;uint32 absorbPct=0;
    explicit AbsorbScript(Unit* target):owner(target){}
    Unit* GetTarget(){return owner;}Unit* GetCaster(){return owner;}SpellInfo const* GetSpellInfo(){return &info;}
@LOAD@
@AMOUNT@
@ABSORB@
};
void prepare(Player& player,Spell& spell){player.current.fill(nullptr);player.current[CURRENT_GENERIC_SPELL]=&spell;player.auras={{51479,1}};}
int main(){
    for(auto type:{SPELL_AURA_MOD_STUN,SPELL_AURA_MOD_FEAR,SPELL_AURA_MOD_SILENCE}){
        AuraEffectHandler[type]=&AuraEffect::Control;
        AuraEffect effect;effect.type=type;effect.info.mechanics=uint64(1)<<(type==SPELL_AURA_MOD_STUN?MECHANIC_STUN:type==SPELL_AURA_MOD_FEAR?MECHANIC_FEAR:MECHANIC_SILENCE);
        Player player;Spell cast;prepare(player,cast);AuraApplication app{&player};
        effect.HandleEffect(&app,AURA_EFFECT_HANDLE_REAL,true);assert(player.casts==1&&player.controlled==1&&player.HasAura(411252)&&!player.current[CURRENT_GENERIC_SPELL]);
        AbsorbScript script{&player};assert(script.Load());int32 amount=0;bool recalc=true;script.CalculateAmount(nullptr,amount,recalc);assert(amount==-1);
        DamageInfo damage;uint32 absorb=999;script.Absorb(nullptr,damage,absorb);assert(absorb==0);
        player.auras.erase({411252,1});absorb=0;script.Absorb(nullptr,damage,absorb);assert(absorb==100);
        for(unsigned negative=0;negative<14;++negative){
            Player candidate;Spell current;prepare(candidate,current);AuraEffect control;control.type=type;control.info.mechanics=effect.info.mechanics;AuraApplication target{&candidate};uint8 mode=AURA_EFFECT_HANDLE_REAL;bool apply=true;
            if (negative==0)candidate.auras={{51478,1}};
            if (negative==1)candidate.auras={{51479,2}};
            if (negative==2)current.info.positive=true;
            if (negative==3)current.info.school=SPELL_SCHOOL_MASK_FIRE;
            if (negative==4)current.castTime=0;
            if (negative==5)current.triggered=true;
            if (negative==6)current.state=SPELL_STATE_FINISHED;
            if (negative==7)candidate.current.fill(nullptr);
            if (negative==8)candidate.area=false;
            if (negative==9)candidate.alive=false;
            if (negative==10)control.base.prevented=true;
            if (negative==11)target.active=false;
            if (negative==12)control.base.removeOnScript=true;
            if (negative==13)mode=AURA_EFFECT_HANDLE_SEND_FOR_CLIENT;
            control.HandleEffect(&target,mode,apply);assert(!candidate.casts&&!candidate.HasAura(411252));
        }
        Player channel;Spell channeled;prepare(channel,channeled);channel.current[CURRENT_GENERIC_SPELL]=nullptr;channel.current[CURRENT_CHANNELED_SPELL]=&channeled;channeled.state=SPELL_STATE_CASTING;channeled.castTime=0;AuraApplication channelApp{&channel};AuraEffect channelControl;channelControl.type=type;channelControl.info.mechanics=effect.info.mechanics;channelControl.HandleEffect(&channelApp,AURA_EFFECT_HANDLE_REAL,true);assert(channel.casts==1);
        Player removal;Spell active;prepare(removal,active);AuraApplication removalApp{&removal};effect.HandleEffect(&removalApp,AURA_EFFECT_HANDLE_REAL,false);assert(!removal.casts);
        Player sap;Spell activeSap;prepare(sap,activeSap);AuraEffect wrong;wrong.type=type;wrong.info.mechanics=uint64(1)<<MECHANIC_SAPPED;AuraApplication sapApp{&sap};wrong.HandleEffect(&sapApp,AURA_EFFECT_HANDLE_REAL,true);assert(!sap.casts);
        Unit npc;Spell activeNpc;npc.current[CURRENT_GENERIC_SPELL]=&activeNpc;AuraApplication npcApp{&npc};effect.HandleEffect(&npcApp,AURA_EFFECT_HANDLE_REAL,true);assert(!npc.casts);
        Player other;other.area=false;other.flags=UNIT_FLAG_STUNNED;other.mechanics=uint64(1)<<MECHANIC_STUN;other.auras={{411252,1}};AbsorbScript legacy{&other};legacy.Load();absorb=0;legacy.Absorb(nullptr,damage,absorb);assert(absorb==100);
    }
    for(int pct:{4,7,10}){
        Player owner;owner.flags=UNIT_FLAG_STUNNED;owner.mechanics=uint64(1)<<MECHANIC_STUN;
        AbsorbScript script{&owner};script.info.Effects[0].amount=pct;assert(script.Load());DamageInfo hit;uint32 amount=0;
        script.Absorb(nullptr,hit,amount);assert(amount==unsigned(pct*10));
        owner.auras.insert({411252,1});amount=999;script.Absorb(nullptr,hit,amount);assert(amount==0);
        owner.auras.clear();owner.flags=0;owner.mechanics=0;amount=0;script.Absorb(nullptr,hit,amount);assert(amount==0);
    }

}
