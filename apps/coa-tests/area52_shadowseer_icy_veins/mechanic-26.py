from pathlib import Path
import struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();a=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();u=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text()
raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);row=next(r for r in struct.iter_unpack('<234I',raw[20:20+n*z]) if r[0]==854748);slot=next(i for i in range(3) if row[95+i]==77 and row[110+i]==26);assert row[110+slot]==26
mask=block(s[s.index('case SPELL_AURA_MECHANIC_IMMUNITY:'):],'            {')
code=r'''
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
using uint8=std::uint8_t;using uint32=std::uint32_t;using uint64=std::uint64_t;using AuraType=int;using SpellEffects=int;using SpellImmuneBlockType=int;
constexpr int MAX_SPELL_EFFECTS=3,MAX_MECHANIC=64,IMMUNITY_SCHOOL=0,IMMUNITY_MECHANIC=1,IMMUNITY_DISPEL=2,IMMUNITY_DAMAGE=3,IMMUNITY_STATE=4,IMMUNITY_EFFECT=5,AURA_REMOVE_BY_DEFAULT=0,AURA_EFFECT_HANDLE_REAL=1,SPELL_ATTR1_IMMUNITY_PURGES_EFFECT=0x8000,SPELL_ATTR1_IMMUNITY_TO_HOSTILE_AND_FRIENDLY_EFFECTS=0x10000,MECHANIC_SNARE=11,MECHANIC_ROOT=7,MECHANIC_STUN=12,MECHANIC_DAZE=27;constexpr uint64 IMMUNE_TO_MOVEMENT_IMPAIRMENT_AND_LOSS_CONTROL_MASK=0;
struct Manager{unsigned GetSpellTwinSource(unsigned id){return id;}}manager,*sSpellMgr=&manager;
namespace Area52MysticRealm{bool UsesFreePickEngine(){return true;}}
constexpr int MECHANIC_SILENCE=9,MECHANIC_DISARM=3;
struct AuraApplication;struct SpellInfo;struct SpellEffectInfo{int EffectIndex=0;};struct ImmunityInfo{uint32 SchoolImmuneMask=0,DispelImmuneMask=0,DamageSchoolMask=0;uint64 MechanicImmuneMask=0;std::set<int>AuraTypeImmune,SpellEffectImmune;};
struct Unit{std::map<uint32,std::multimap<uint32,uint32>>m_spellImmune;int purges=0;bool IsFriendlyTo(Unit*){return false;}template<class F>void RemoveAppliedAuras(F){}void RemoveAurasWithMechanic(uint64,int,uint32){++purges;}void ApplySpellImmune(uint32,uint32,uint32,bool,SpellImmuneBlockType=0);};bool IsIgnoredCreatureImmunity(Unit*,uint32,uint32){return false;}
struct SpellInfo{uint32 Id=854748,Dispel=0,attrs=@ATTRS@;SpellEffectInfo Effects[3]{{0},{1},{2}};ImmunityInfo _immunityInfo[3];bool HasAttribute(int bit)const{return attrs&bit;}bool IsPassive()const{return false;}uint32 GetSchoolMask()const{return 64;}bool CanDispelAura(SpellInfo const*)const{return true;}bool HasAura(int)const{return false;}void ApplyAllSpellImmunitiesTo(Unit*,SpellEffectInfo const*,bool)const;void Init(int index,int miscVal){uint64 mechanicImmunityMask=0;switch(77){case 77:@MASK@} _immunityInfo[index].MechanicImmuneMask=mechanicImmunityMask;}};
struct Aura{SpellInfo info;SpellInfo const*GetSpellInfo()const{return &info;}Unit*GetCaster()const{return nullptr;}};struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}Aura const*GetBase()const{static Aura a;return &a;}};
struct AuraEffect{SpellInfo const*m_spellInfo;int m_effIndex=@SLOT@;void HandleModMechanicImmunity(AuraApplication const*,uint8,bool)const;};
@APPLY@
@HANDLER@
@IMMUNE@
int main(){SpellInfo info;info.Init(@SLOT@,26);assert(info._immunityInfo[@SLOT@].MechanicImmuneMask==(1ULL<<26));Unit target;AuraApplication app{&target};AuraEffect e{&info};e.HandleModMechanicImmunity(&app,0,true);assert(target.m_spellImmune.empty());e.HandleModMechanicImmunity(&app,1,true);assert(target.m_spellImmune[1].count(26)==1);assert(target.m_spellImmune[1].count(7)==0);target.ApplySpellImmune(999,1,26,true);e.HandleModMechanicImmunity(&app,1,false);assert(target.m_spellImmune[1].count(26)==1&&target.m_spellImmune[1].find(26)->second==999);target.ApplySpellImmune(999,1,26,false);assert(target.m_spellImmune[1].empty());e.HandleModMechanicImmunity(&app,1,true);e.HandleModMechanicImmunity(&app,1,false);assert(target.m_spellImmune[1].empty());info.ApplyAllSpellImmunitiesTo(&target,nullptr,true);assert(target.m_spellImmune[1].empty());}
'''.replace('@ATTRS@',str(row[5])).replace('@SLOT@',str(slot)).replace('@MASK@',mask).replace('@APPLY@',block(s,'void SpellInfo::ApplyAllSpellImmunitiesTo(')).replace('@HANDLER@',block(a,'void AuraEffect::HandleModMechanicImmunity(')).replace('@IMMUNE@',block(u,'void Unit::ApplySpellImmune('))
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS IcyVeins854748 actual mechanic26 row->native immunity mask case->full mechanic aura handler->full ApplyAllSpellImmunitiesTo->full per-source ApplySpellImmune: real-mode only,stun notroot,apply/remove/reapply,independent immunity preserved. Incoming spell immunity admission is shared engine evidence, not simulated cast gameplay.')
