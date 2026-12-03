from pathlib import Path
import argparse,json,subprocess,tempfile
parser=argparse.ArgumentParser();parser.add_argument('--aura-source',type=Path);args=parser.parse_args()
root=Path(__file__).resolve().parents[3]
def block(s,marker):
 a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
auras=(args.aura_source or root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();infos=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
r=json.loads(Path(__file__).with_name('orb-travel-records.json').read_text())['debuff']['record'];assert r[95]==271 and r[80]==9 and r[110]==64 and r[208]==3
predicate=block(unit,'[caster, spellProto](AuraEffect const* aurEff) -> bool')
code=r'''
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using flag96=uint32;
constexpr int SPELL_AURA_MOD_DAMAGE_FROM_CASTER=271,SPELLFAMILY_GENERIC=0,SPELL_ATTR7_NO_ATTACK_MISS=1,SPELL_ATTR4_NO_CAST_LOG=1;
struct Unit{uint32 guid=1;bool area=true;Unit* ToPlayer(){return this;}uint32 GetGUID(){return guid;}};
struct SpellInfo{uint32 Id=955054,SpellFamilyName=3,SpellFamilyFlags=0,school=64,AttributesEx7=0,AttributesEx4=0;struct Effect{flag96 SpellClassMask=0;}Effects[3];uint32 GetSchoolMask()const{return school;}bool IsAffected(uint32,flag96 const&)const;};
namespace AscensionFreePick{bool Applies(Unit* p){return p&&p->area;}}
namespace Area52FollowupProcs{bool HealingOnly(bool,uint32){return false;}}
bool Area52FanaticismMarkAffected(Unit*,SpellInfo const*){return false;}
struct AuraEffect{SpellInfo const* m_spellInfo;Unit* caster;int m_effIndex=0;uint32 id=955054;Unit* GetCaster()const{return caster;}uint32 GetId()const{return id;}uint32 GetCasterGUID()const{return caster?caster->guid:0;}int GetAuraType()const{return 271;}int GetMiscValue()const{return 64;}bool IsAffectedOnSpell(SpellInfo const*)const;};
@METHODS@
bool Applies(Unit* caster,SpellInfo const* spellProto,AuraEffect const* aura){return (@PREDICATE@)(aura);}
int main(){SpellInfo auraInfo;Unit caster,foreign;foreign.guid=2;AuraEffect aura{&auraInfo,&caster};SpellInfo damage;damage.SpellFamilyName=7;assert(Applies(&caster,&damage,&aura));for(uint32 family:{3u,7u,6u}){damage.SpellFamilyName=family;for(uint32 school:{1u,2u,4u,8u,16u,32u,64u,72u}){damage.school=school;assert(Applies(&caster,&damage,&aura)==bool(school&64));assert(!Applies(&foreign,&damage,&aura));}}caster.area=false;damage.SpellFamilyName=7;damage.school=64;assert(!Applies(&caster,&damage,&aura));damage.SpellFamilyName=3;assert(Applies(&caster,&damage,&aura));caster.area=true;aura.id=123;damage.SpellFamilyName=7;assert(!Applies(&caster,&damage,&aura));aura.id=955054;aura.caster=nullptr;assert(!aura.IsAffectedOnSpell(&damage));assert(!aura.IsAffectedOnSpell(nullptr));}
'''.replace('@METHODS@',block(infos,'bool SpellInfo::IsAffected(uint32 familyName, flag96 const& familyFlags) const')+'\n'+block(auras,'bool AuraEffect::IsAffectedOnSpell(')).replace('@PREDICATE@',predicate)
code=code.replace('#include <cstdint>','#include <cstdint>\n#include <initializer_list>')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native AuraEffect/SpellInfo family-school classifier + native damage-fromcaster predicate: Orb10% applies to Area52caster Arcane acrossMage/Druid/Priest, rejects othercaster/nonArcane, includesSpellstorm, SAME-REALM nonArea52actor retains Mage-only behavior, unrelatedaura/missingcaster/nullspell controls. No realm metadata mutation.')
