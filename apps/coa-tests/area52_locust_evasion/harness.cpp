
#include <cassert>
#include <cstdint>
#include <set>
#include <initializer_list>
using uint32=unsigned;using uint8=unsigned char;using int32=int;using SpellCastResult=int;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_NOT_READY=1,SPELL_MISS_NONE=0,SPELL_AURA_MOD_STUN=12,EFFECT_0=0,EFFECT_1=1,SPELL_EFFECT_APPLY_AURA=6,TARGET_UNIT_CASTER=1,SPELL_AURA_MOD_ATTACKER_RANGED_HIT_CHANCE=185;
struct SpellImplicitTargetInfo{int value;SpellImplicitTargetInfo(int n=0):value(n){}};
struct SpellEffectInfo{int Effect=0,ApplyAuraName=0,BasePoints=0,DieSides=1;SpellImplicitTargetInfo TargetA,TargetB;int CalcValue()const{return BasePoints+DieSides;}};
struct SpellInfo{unsigned Id=5277;bool stun=false;SpellEffectInfo Effects[3];bool HasAura(int a)const{return stun&&a==12;}};
struct Player{bool area=true,exception=false,replacement=false;unsigned casts=0;std::set<unsigned>auras;Player*ToPlayer(){return this;}bool MatchesSpellInteraction(unsigned id,unsigned root){assert(root==5277);return id==5277||id==26669||(replacement&&id==900001);}bool HasAura(unsigned id){return auras.contains(id);}bool HasSpell(unsigned id){assert(id==973827);return exception;}void CastSpell(Player*,unsigned id,bool){assert(id==954672);auras.insert(id);++casts;}void RemoveAurasDueToSpell(unsigned id){auras.erase(id);}};
using Unit=Player;namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct Spell{Player*caster;SpellInfo info;Player*GetCaster(){return caster;}SpellInfo const*GetSpellInfo(){return &info;}};
struct Aura{SpellInfo info;SpellInfo const*GetSpellInfo(){return &info;}};
struct Probe{
@CHECK@
@HIT@
@STUN@
void Metadata(SpellInfo*info){@METADATA@}
};
int main(){Probe x;for(unsigned id:{5277u,26669u}){SpellInfo i;i.Id=id;i.Effects[0].BasePoints=49;x.Metadata(&i);x.Metadata(&i);assert(i.Effects[1].ApplyAuraName==185&&i.Effects[1].CalcValue()==-50&&i.Effects[1].TargetA.value==1);}
Player p,q;Spell s{&p,{}};int result=0;x.OnSpellCheckCast(&s,true,result);assert(result==0);x.OnSpellHitResult(&s,&p,0,0,0,false);assert(p.casts==1&&p.HasAura(954672));x.OnSpellHitResult(&s,&p,0,0,0,false);assert(p.casts==1);x.OnSpellCheckCast(&s,true,result);assert(result==1);p.auras.clear();result=0;p.exception=true;x.OnSpellHitResult(&s,&p,0,0,0,false);assert(p.casts==1);p.exception=false;x.OnSpellHitResult(&s,&p,1,0,0,false);x.OnSpellHitResult(&s,&q,0,0,0,false);p.area=false;x.OnSpellHitResult(&s,&p,0,0,0,false);assert(p.casts==1);p.area=true;s.info.Id=900001;x.OnSpellHitResult(&s,&p,0,0,0,false);assert(p.casts==1);p.replacement=true;x.OnSpellHitResult(&s,&p,0,0,0,false);assert(p.casts==2);s.caster=nullptr;x.OnSpellHitResult(&s,&p,0,0,0,false);x.OnSpellCheckCast(&s,true,result);x.OnSpellHitResult(nullptr,&p,0,0,0,false);
p.auras={5277,26669,777};Aura aura;x.OnAuraApply(&p,&aura);assert(p.HasAura(5277));aura.info.stun=true;p.area=false;x.OnAuraApply(&p,&aura);assert(p.HasAura(5277));p.area=true;x.OnAuraApply(&p,&aura);assert(!p.HasAura(5277)&&!p.HasAura(26669)&&p.HasAura(777));x.OnAuraApply(&p,&aura);x.OnAuraApply(nullptr,&aura);x.OnAuraApply(&p,nullptr);
}
