from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/AscensionHeroRogue.cpp').read_text();a=s[s.index('class spell_area52_dispatch'):];m=s[s.index('class area52_rogue_ability_metadata'):]
f=(root/'src/server/game/Spells/Spell.cpp').read_text();f=f[f.index('void Spell::_handle_finish_phase()'):];finish=method(f,'    if (m_needComboPoints')
code=r"""
#include <cassert>
#include <array>
#include <algorithm>
#include <initializer_list>
using uint8=unsigned char;using uint32=unsigned;using int32=int;using SpellEffIndex=unsigned;
constexpr unsigned BASE_ATTACK=0,EFFECT_0=0,EFFECT_1=1,EFFECT_2=2,SPELL_AURA_DUMMY=4,TRIGGERED_FULL_MASK=1,PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS=32;
struct AuraEffect{int GetAmount()const{return 0;}};bool roll_chance_i(int){return false;}
struct Unit{bool active=true,player=true;unsigned points=1,casts=0,health=34,clears=0,targetClears=0;float power=1000;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetComboPoints(){return points;}float GetTotalAttackPowerValue(unsigned){return power;}bool HealthBelowPct(unsigned pct){return health<pct;}void CastSpell(Unit*,unsigned s,unsigned){assert(s==954554);++casts;}bool HasPlayerComboPoints(){return player;}unsigned GetGUID(){return 1;}AuraEffect const*GetAuraEffect(unsigned,unsigned,unsigned){return nullptr;}bool HasAura(unsigned){return false;}void ModifySpellCooldown(unsigned,int){}void ClearComboPoints(){++clears;points=0;}void ClearTargetComboPoints(){++targetClears;points=0;}};
using Player=Unit;
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->active;}}
namespace Area52MysticRealm{bool enabled=false;bool UsesFreePickEngine(){return enabled;}}
unsigned ComboPoints(Unit*u){return u&&u->ToPlayer()?std::min(u->points,5u):0;}
bool high=false;int irand(int a,int b){return high?b:a;}
struct Effect{float BonusMultiplier=1.0f;unsigned ApplyAuraName=0;};struct SpellInfo{Effect Effects[3];unsigned Id=0,ProcCharges=0,ProcFlags=0,ProcChance=0;SpellInfo*GetFirstRankSpell(){return this;}};
struct Probe{Unit*caster,*target;int value=100;Unit*GetCaster(){return caster;}Unit*GetHitUnit(){return target;}int GetEffectValue(){return value;}void SetEffectValue(int v){value=v;}@LOAD@ @DAMAGE@ @EMPOWER@};
struct Metadata{@METADATA@};
struct Finish{bool m_needComboPoints=true;Unit*m_caster;SpellInfo*m_spellInfo;void Run(){@FINISH@}};
int main(){
for(unsigned points=0;points<=6;++points)for(bool endpoint:{false,true}){Unit u,t;u.points=points;Probe p{&u,&t};high=endpoint;assert(p.Load());p.Damage(0);unsigned cp=std::min(points,5u);assert(p.value==100+int(cp*1000.0f*(endpoint?0.07f:0.056f)));for(unsigned hp:{0u,1u,34u,35u,36u,100u}){t.health=hp;u.casts=0;p.Empower(0);assert(u.casts==(hp<35));}p.target=nullptr;u.casts=0;p.Empower(0);assert(!u.casts);u.active=false;assert(!p.Load());u.active=true;u.player=false;assert(!p.Load());}
for(bool active:{false,true})for(bool player:{false,true})for(bool need:{false,true})for(unsigned root:{954553u,2098u,32645u,7384u,1943u}){Unit u;u.active=active;u.player=player;u.points=5;SpellInfo info;info.Id=root;Finish f{need,&u,&info};f.Run();bool consume=need&&!(active&&player&&root==954553);assert((u.points==0)==consume);assert(u.clears+u.targetClears==unsigned(consume));}
for(bool active:{false,true})for(unsigned id:{954553u,954555u,954556u,954557u,954558u,954559u,954560u,954554u,123u}){Area52MysticRealm::enabled=active;SpellInfo info;info.Id=id;Metadata m;m.OnLoadSpellCustomAttr(&info);bool dispatch=id==954553||(id>=954555&&id<=954560);assert(info.Effects[0].BonusMultiplier==(active&&dispatch?0.0f:1.0f));assert(info.Effects[1].BonusMultiplier==1.0f&&info.Effects[2].BonusMultiplier==1.0f);assert(info.ProcCharges==unsigned(active&&id==954554));m.OnLoadSpellCustomAttr(&info);assert(info.ProcCharges==unsigned(active&&id==954554));}
}
"""
for k,v in [('LOAD',method(a,'bool Load()')),('DAMAGE',method(a,'void Damage(')),('EMPOWER',method(a,'void Empower(')),('METADATA',method(m,'void OnLoadSpellCustomAttr(')),('FINISH',finish)]:code=code.replace('@'+k+'@',v.replace(' override',''))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Dispatch AP callback endpoints0..5CP, null/35percent boundaries, realm/player gate; native finish branch for Dispatch/4otherfinishers and nonplayers; config-first helper charge metadata repeated. Native combat hit resolution and generic charged modifier application tested separately, not simulated here.')
