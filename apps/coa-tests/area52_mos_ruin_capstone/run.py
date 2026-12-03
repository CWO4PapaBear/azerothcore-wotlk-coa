from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3];s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text()
a=s.index('    if (AscensionFreePick::Applies(ToPlayer()) && victim->HealthAbovePct(75)');b=s.index('    if (AscensionFreePick::Applies(ToPlayer())',a+10);fragment=s[a:b]
code=r'''#include <cassert>
#include <cmath>
#include <initializer_list>
constexpr unsigned SPELL_SCHOOL_MASK_FIRE=4,SPELL_SCHOOL_MASK_SHADOW=32,EFFECT_1=1;
struct AuraEffect{int amount=3;int GetAmount()const{return amount;}};
struct SpellInfo{unsigned mask=4;unsigned GetSchoolMask()const{return mask;}};
struct Unit;namespace AscensionFreePick{bool Applies(Unit const*);}
struct Unit{bool area=true,has=true,eligible=true;unsigned health=76;AuraEffect aura;Unit const*ToPlayer()const{return this;}bool HealthAbovePct(unsigned n)const{return health>n;}AuraEffect const*GetAuraEffect(unsigned,unsigned)const{return has?&aura:nullptr;}
float Calculate(Unit*victim,SpellInfo const*spellProto)const{float DoneTotalMod=has&&eligible&&(spellProto->mask&36)?1.03f:1.0f;auto damagePercentEligible=[this](AuraEffect const*){return eligible;};@FRAGMENT@ return DoneTotalMod;}};
namespace AscensionFreePick{bool Applies(Unit const*u){return u&&u->area;}}
int main(){Unit caster,target;SpellInfo spell;for(unsigned school:{4u,32u,36u}){spell.mask=school;for(unsigned hp:{0u,74u,75u,76u,100u}){target.health=hp;assert(std::abs(caster.Calculate(&target,&spell)-(hp>75?1.12f:1.03f))<0.00001);}}spell.mask=16;assert(caster.Calculate(&target,&spell)==1);spell.mask=4;caster.area=false;assert(std::abs(caster.Calculate(&target,&spell)-1.03f)<0.00001);caster.area=true;caster.has=false;assert(caster.Calculate(&target,&spell)==1);caster.has=true;caster.eligible=false;assert(caster.Calculate(&target,&spell)==1);}
'''.replace('@FRAGMENT@',fragment)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native capstone fragment:12%above75,3%at/below75, Fire/Shadow only, missing aura, effect eligibility and othermode isolation. Existing generic aura multiplier represented as input.')
