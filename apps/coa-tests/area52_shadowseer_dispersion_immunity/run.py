from pathlib import Path
import struct,subprocess,tempfile,re
R=Path(__file__).resolve().parents[3]
def block(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();a=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();u=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text()
raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);row=next(r for r in struct.iter_unpack('<234I',raw[20:20+n*z]) if r[0]==63230);slot=next(i for i in range(3) if row[95+i]==77);assert slot==0 and row[110]==7 and row[111]==11 and row[96]==77 and row[5]&0x8000
mask=block(s[s.index('case SPELL_AURA_MECHANIC_IMMUNITY:'):],'            {')
incoming=block(u,'bool Unit::IsImmunedToSpellEffect(');defs=(R/'src/server/shared/SharedDefines.h').read_text();extra=''
for name in sorted(set(re.findall(r'\bSPELL_ATTR[0-9]+_[A-Z0-9_]+\b',incoming))):
 if name=='SPELL_ATTR1_IMMUNITY_TO_HOSTILE_AND_FRIENDLY_EFFECTS':continue
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;extra+='constexpr unsigned '+name+'='+m[1]+';'

code=r'''
#include <cassert>
#include <cstdint>
#include <map>
#include <array>
#include <algorithm>
#include <set>
#include <vector>
@EXTRA@
constexpr unsigned SPELL_AURA_MOD_IMMUNE_AURA_APPLY_SCHOOL=267,POWER_MANA=0;
using uint8=std::uint8_t;using uint32=std::uint32_t;using uint64=std::uint64_t;using AuraType=int;using SpellEffects=int;using SpellImmuneBlockType=int;
constexpr int MAX_SPELL_EFFECTS=3,MAX_MECHANIC=64,IMMUNITY_SCHOOL=0,IMMUNITY_MECHANIC=1,IMMUNITY_DISPEL=2,IMMUNITY_DAMAGE=3,IMMUNITY_STATE=4,IMMUNITY_EFFECT=5,AURA_REMOVE_BY_DEFAULT=0,AURA_EFFECT_HANDLE_REAL=1,SPELL_ATTR1_IMMUNITY_PURGES_EFFECT=0x8000,SPELL_ATTR1_IMMUNITY_TO_HOSTILE_AND_FRIENDLY_EFFECTS=0x10000,MECHANIC_SNARE=11,MECHANIC_ROOT=7,MECHANIC_STUN=12,MECHANIC_DAZE=27;constexpr uint64 IMMUNE_TO_MOVEMENT_IMPAIRMENT_AND_LOSS_CONTROL_MASK=0;
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}}manager,*sSpellMgr=&manager;
namespace Area52MysticRealm{bool UsesFreePickEngine(){return true;}}
constexpr int MECHANIC_SILENCE=9,MECHANIC_DISARM=3;
struct AuraApplication;struct SpellInfo;struct AuraEffect;struct SpellEffectInfo{int EffectIndex=0;unsigned Effect=6,Mechanic=0,ApplyAuraName=0,MiscValue=0;bool IsEffect()const{return Effect!=0;}};struct ImmunityInfo{uint32 SchoolImmuneMask=0,DispelImmuneMask=0,DamageSchoolMask=0;uint64 MechanicImmuneMask=0;std::set<int>AuraTypeImmune,SpellEffectImmune;};
struct Unit{using SpellImmuneContainer=std::multimap<uint32,uint32>;bool HasSpiritOfRedemptionAura()const{return false;}bool CanRestoreMana(SpellInfo const*)const{return true;}std::vector<AuraEffect*> GetAuraEffectsByType(unsigned)const{return {};}bool IsImmunedToSpellEffect(SpellInfo const*,uint32,Unit const* =nullptr)const;std::array<std::multimap<uint32,uint32>,6>m_spellImmune;int purges=0;uint64 purged=0;uint32 purgeSource=0;bool IsFriendlyTo(Unit const*)const{return false;}template<class F>void RemoveAppliedAuras(F){}void RemoveAurasWithMechanic(uint64 mask,int,uint32 source){++purges;purged|=mask;purgeSource=source;}void ApplySpellImmune(uint32,uint32,uint32,bool,SpellImmuneBlockType=0);};bool IsIgnoredCreatureImmunity(Unit*,uint32,uint32){return false;}
bool IsIgnoredCreatureMechanicImmunity(Unit const*,SpellInfo const*,unsigned){return false;}
struct SpellInfo{uint32 Id=63230,Dispel=0,attrs=@ATTRS@;SpellEffectInfo Effects[3]{{0},{1},{2}};ImmunityInfo _immunityInfo[3];bool HasAttribute(int bit)const{return attrs&bit;}bool IsPassive()const{return false;}uint32 GetSchoolMask()const{return 64;}bool CanDispelAura(SpellInfo const*)const{return true;}bool HasAura(int)const{return false;}void ApplyAllSpellImmunitiesTo(Unit*,SpellEffectInfo const*,bool)const;void Init(int index,int miscVal){uint64 mechanicImmunityMask=0;switch(77){case 77:@MASK@} _immunityInfo[index].MechanicImmuneMask=mechanicImmunityMask;}};
struct Aura{SpellInfo info;SpellInfo const*GetSpellInfo()const{return &info;}Unit*GetCaster()const{return nullptr;}};struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}Aura const*GetBase()const{static Aura a;return &a;}};
struct AuraEffect{unsigned GetMiscValue()const{return 0;}SpellInfo const*m_spellInfo;int m_effIndex=@SLOT@;void HandleModMechanicImmunity(AuraApplication const*,uint8,bool)const;};
@APPLY@
@INCOMING@
@HANDLER@
@IMMUNE@
int main(){for(int mechanic:{7,11}){SpellInfo info;int index=mechanic==7?0:1;info.Init(index,mechanic);assert(info._immunityInfo[index].MechanicImmuneMask==(1ULL<<mechanic));Unit target;AuraApplication app{&target};AuraEffect effect{&info};effect.m_effIndex=index;effect.HandleModMechanicImmunity(&app,0,true);assert(std::all_of(target.m_spellImmune.begin(),target.m_spellImmune.end(),[](auto const& list){return list.empty();})&&!target.purges);effect.HandleModMechanicImmunity(&app,1,true);SpellInfo attack;attack.attrs=0;attack.Effects[0].Mechanic=unsigned(mechanic);assert(target.IsImmunedToSpellEffect(&attack,0));attack.Effects[0].Mechanic=12;assert(!target.IsImmunedToSpellEffect(&attack,0));attack.Effects[0].Mechanic=unsigned(mechanic);assert(target.m_spellImmune[1].count(mechanic)==1&&target.purges==1&&target.purged==(1ULL<<mechanic)&&target.purgeSource==63230);assert(!target.m_spellImmune[1].count(12));target.ApplySpellImmune(999,1,mechanic,true);effect.HandleModMechanicImmunity(&app,1,false);assert(target.purges==1&&target.m_spellImmune[1].count(mechanic)==1&&target.m_spellImmune[1].find(mechanic)->second==999);target.ApplySpellImmune(999,1,mechanic,false);assert(target.m_spellImmune[1].empty());assert(!target.IsImmunedToSpellEffect(&attack,0));info.attrs=0;effect.HandleModMechanicImmunity(&app,1,true);assert(target.purges==1&&target.m_spellImmune[1].count(mechanic)==1);effect.HandleModMechanicImmunity(&app,1,false);assert(target.m_spellImmune[1].empty());info.ApplyAllSpellImmunitiesTo(&target,nullptr,true);assert(target.m_spellImmune[1].empty());}}

'''.replace('@EXTRA@',extra).replace('@INCOMING@',incoming).replace('@ATTRS@',str(row[5])).replace('@SLOT@',str(slot)).replace('@MASK@',mask).replace('@APPLY@',block(s,'void SpellInfo::ApplyAllSpellImmunitiesTo(')).replace('@HANDLER@',block(a,'void AuraEffect::HandleModMechanicImmunity(')).replace('@IMMUNE@',block(u,'void Unit::ApplySpellImmune('))
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS Dispersion63230 actual root7/snare11 rows and purge attribute -> native immunity initialization -> whole aura handler -> whole ApplyAllSpellImmunitiesTo -> whole per-source ApplySpellImmune. Correct root/snare cleanup mask/source dispatch, not stun; apply/removal/mode/independent source/attribute-disabled controls. Whole native incoming effect admission confirms root/snare blocked while registered and admitted after final source removal, stun unaffected; player-target creature exception helper adapted false. Actual traversal separately qualified.')
