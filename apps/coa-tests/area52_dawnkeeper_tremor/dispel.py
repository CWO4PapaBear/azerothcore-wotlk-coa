from pathlib import Path
import os,json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE']);r=json.loads((scope/'dependency-records.json').read_text());f=r['8146']['fields'];assert f[71:74]==[108]*3 and f[110:113]==[1,5,10] and f[86:89]==[22]*3 and f[89:92]==[33]*3
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectDispelMechanic(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
code=r"""
#include <cassert>
#include <cstdint>
#include <map>
#include <queue>
#include <utility>
#include <vector>
using uint32=std::uint32_t;using ObjectGuid=unsigned;using SpellEffIndex=unsigned;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1,AURA_REMOVE_BY_ENEMY_SPELL=1;
bool roll_chance_i(unsigned n){return n==100;}
struct SpellInfo{unsigned Id=8146;std::uint64_t mask=0;struct Effect{unsigned MiscValue=0,BasePoints=0;}Effects[3];std::uint64_t GetAllEffectsMechanicMask()const{return mask;}};
struct Aura{unsigned id,caster,chance=100;bool applied=true;SpellInfo info;void*GetApplicationOfTarget(unsigned){return applied?this:nullptr;}unsigned CalcDispelChance(void*,bool){return chance;}SpellInfo const*GetSpellInfo(){return &info;}unsigned GetId(){return id;}unsigned GetCasterGUID(){return caster;}};
struct Threat{unsigned assists=0;void ForwardThreatForAssistingMe(void*,float,SpellInfo const*){++assists;}};
struct Unit{using AuraMap=std::map<unsigned,Aura*>;AuraMap auras;Threat threat;bool friendly=true;unsigned GetGUID(){return 7;}AuraMap const&GetOwnedAuras(){return auras;}bool IsFriendlyTo(Unit*){return friendly;}Threat&GetThreatMgr(){return threat;}void RemoveAura(unsigned id,unsigned caster,unsigned,unsigned){for(auto i=auras.begin();i!=auras.end();)if(i->second->id==id&&i->second->caster==caster)i=auras.erase(i);else++i;}};
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget,*m_caster;SpellInfo const*m_spellInfo;void EffectDispelMechanic(unsigned);};
@BODY@
int main(){Unit caster,target;SpellInfo pulse;Spell cast{1,&target,&caster,&pulse};std::vector<Aura>auras;for(unsigned mechanic=0;mechanic<12;++mechanic)for(unsigned owner:{7u,99u}){auras.push_back({mechanic+1,owner,100,true,{}});auras.back().info.mask=1ULL<<mechanic;}for(unsigned i=0;i<auras.size();++i)target.auras[i]=&auras[i];for(unsigned slot=0;slot<3;++slot){pulse.Effects[slot].MiscValue=slot==0?1:slot==1?5:10;cast.EffectDispelMechanic(slot);}assert(target.auras.size()==18&&target.threat.assists==3);for(auto const&[id,a]:target.auras)assert(a->info.mask!=(1ULL<<1)&&a->info.mask!=(1ULL<<5)&&a->info.mask!=(1ULL<<10));
Aura resisted{50,7,0,true,{}};resisted.info.mask=1ULL<<5;Aura unapplied{51,99,100,false,{}};unapplied.info.mask=1ULL<<5;target.auras[50]=&resisted;target.auras[51]=&unapplied;cast.EffectDispelMechanic(1);assert(target.auras.contains(50)&&target.auras.contains(51));cast.effectHandleMode=0;cast.EffectDispelMechanic(1);cast.effectHandleMode=1;cast.unitTarget=nullptr;cast.EffectDispelMechanic(1);
}
""".replace('@BODY@',s[a:b])
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native Tremor effect mechanic dispel1Charm/5Fear/10Sleep, all matching caster-owned effects removed while unrelated mechanics/resisted/unapplied preserved; actual party target33 descriptors/data guarded. Spatial selection/radius/first pulse are separate from this dispel endpoint.')
