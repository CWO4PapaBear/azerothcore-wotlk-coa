from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/AscensionHeroRogue.cpp').read_text();mark=s[s.index('class spell_area52_gloomblade'):];proc=s[s.index('class aura_area52_gloomblade'):];metadata=s[s.index('class area52_rogue_ability_metadata'):]
arrays=s[s.index('constexpr std::array<uint32, 6> AREA52_GLOOMBLADE_RANKS'):s.index('class spell_area52_gloomblade')]
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using SpellEffIndex=unsigned;
constexpr unsigned EFFECT_0=0,EFFECT_2=2,SPELL_AURA_DUMMY=4,SPELL_DAMAGE_CLASS_MELEE=2,PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS=32;
@ARRAYS@
struct AuraEffect{int amount=0;int GetAmount()const{return amount;}};
struct Unit{bool player=true,active=true,known=true;unsigned casts=0,custom=0,last=0;Unit*lastTarget=nullptr;Unit*ToPlayer(){return player?this:nullptr;}bool HasSpell(unsigned){return known;}void CastSpell(Unit*t,unsigned id,bool,void*,AuraEffect const*){++casts;last=id;lastTarget=t;}void CastCustomSpell(Unit*t,unsigned id,int*amount,void*,void*,bool){assert(id==760187);++custom;last=*amount;lastTarget=t;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->active;}}
namespace Area52MysticRealm{bool active=false;bool UsesFreePickEngine(){return active;}}
struct Effect{float BonusMultiplier=1.0f;unsigned ApplyAuraName=0;};struct SpellInfo{Effect Effects[3];unsigned Id=0,DmgClass=2,ProcCharges=0,ProcFlags=0,ProcChance=0;};
struct DamageInfo{unsigned damage=1;unsigned GetDamage()const{return damage;}};struct Spell{bool triggered=false;bool IsTriggered()const{return triggered;}};
struct ProcEventInfo{Unit*actor,*target;DamageInfo*damage;SpellInfo*info;Spell*spell;Unit*GetActor(){return actor;}Unit*GetActionTarget(){return target;}DamageInfo const*GetDamageInfo(){return damage;}SpellInfo const*GetSpellInfo(){return info;}Spell const*GetProcSpell(){return spell;}};
struct Mark{Unit*caster,*target;SpellInfo*info;unsigned prevented=0;Unit*GetCaster(){return caster;}Unit*GetHitUnit(){return target;}SpellInfo*GetSpellInfo(){return info;}void PreventHitDefaultEffect(unsigned){++prevented;}@MARK@};
struct Proc{Unit*caster,*target;unsigned prevented=0;Unit*GetCaster(){return caster;}Unit*GetTarget(){return target;}void PreventDefaultAction(){++prevented;}@CHECK@ void Run(AuraEffect const*effect,ProcEventInfo&){@PROC_BODY@}};
struct Metadata{@METADATA@};
int main(){Unit owner,target,other;DamageInfo damage;SpellInfo source;Spell cast;ProcEventInfo e{&owner,&target,&damage,&source,&cast};Proc p{&owner,&target};assert(p.Check(e));
for(unsigned i=0;i<6;++i){SpellInfo info;info.Id=AREA52_GLOOMBLADE_RANKS[i];Mark mark{&owner,&target,&info};mark.MarkEffect(2);assert(mark.prevented==1&&owner.last==AREA52_GLOOMBLADE_PAYLOADS[i]&&owner.lastTarget==&target);AuraEffect a{int(owner.last)};owner.casts=0;p.Run(&a,e);assert(owner.casts==1&&owner.last==AREA52_GLOOMBLADE_PAYLOADS[i]&&owner.lastTarget==&target);}
AuraEffect bad{0};owner.casts=0;p.Run(&bad,e);assert(!owner.casts);p.caster=nullptr;assert(!p.Check(e));p.caster=&owner;e.actor=&other;assert(!p.Check(e));e.actor=&owner;e.target=&other;assert(!p.Check(e));e.target=&target;damage.damage=0;assert(!p.Check(e));damage.damage=1;e.damage=nullptr;assert(!p.Check(e));e.damage=&damage;e.info=nullptr;assert(!p.Check(e));e.info=&source;source.DmgClass=1;assert(!p.Check(e));source.DmgClass=2;e.spell=nullptr;assert(!p.Check(e));e.spell=&cast;cast.triggered=true;assert(!p.Check(e));cast.triggered=false;owner.known=false;assert(!p.Check(e));owner.known=true;owner.active=false;assert(!p.Check(e));owner.active=true;owner.player=false;assert(!p.Check(e));owner.player=true;assert(p.Check(e));
for(bool active:{false,true})for(unsigned id:{760187u,954554u,5u}){Area52MysticRealm::active=active;SpellInfo info;info.Id=id;Metadata m;m.OnLoadSpellCustomAttr(&info);assert(info.ProcFlags==unsigned(active&&id==760187)*PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS);assert(info.ProcChance==unsigned(active&&id==760187)*100);m.OnLoadSpellCustomAttr(&info);assert(info.ProcFlags==unsigned(active&&id==760187)*PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS);}
}
"""
pr=method(proc,'void Proc(');body=pr[pr.index('{')+1:pr.rindex('}')]
for key,val in [('ARRAYS',arrays),('MARK',method(mark,'void Mark(').replace('void Mark(','void MarkEffect(')),('CHECK',method(proc,'bool Check(')),('PROC_BODY',body),('METADATA',method(metadata,'void OnLoadSpellCustomAttr('))]:code=code.replace('@'+key+'@',val.replace(' override',''))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native6rank Mark and Proc methods, exact caster/target/payload ownership, physical-melee spell/damage gate, wrongowner/target/magic/triggered/removedability/otherrealm/null exclusions; repeated config-first proc metadata. Full aura stack, SQL row application, native generated proc dispatch and damage coefficients require composed checks.')
