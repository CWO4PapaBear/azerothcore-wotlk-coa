from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectAscensionTriggerSpellDelayed(');b=s.index('void Spell::EffectAscensionResetCooldown(',a)
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <functional>
#include <set>
using uint32=std::uint32_t;using int32=std::int32_t;using ObjectGuid=int;using SpellEffIndex=int;using Milliseconds=int;
constexpr int SPELL_EFFECT_HANDLE_LAUNCH_TARGET=1,SPELL_EFFECT_HANDLE_LAUNCH=2,TARGET_FLAG_UNIT_MASK=1;
struct SpellEffectInfo{uint32 TriggerSpell=16246;int mask=0;int GetProvidedTargetMask()const{return mask;}};
struct SpellInfo{uint32 Id=16246;bool caster=false;SpellEffectInfo Effects[3];bool NeedsToBeTriggeredByCaster(SpellInfo const*,int)const{return caster;}};
struct Player;struct Unit{bool area=true,authorized=true;int casts=0;std::set<uint32>known,auras;struct Events{std::function<void()>fn;int delay=0;void AddEventAtOffset(std::function<void()>f,int d){fn=f;delay=d;}}m_Events;Player*ToPlayer();int GetGUID(){return 1;}void CastSpell(Unit*,uint32 id,bool){assert(id==16246);++casts;}bool HasAura(uint32 id,int){return auras.contains(id);}bool HasActiveSpell(uint32 id){return known.contains(id);}};struct Player:Unit{};Player*Unit::ToPlayer(){return static_cast<Player*>(this);}
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}namespace AscensionMysticEnchant{bool CanRetainBuffSource(Player*p,uint32){return p->authorized;}}
namespace ObjectAccessor{bool present=true;Unit*GetUnit(Unit&u,int){return present?&u:nullptr;}}
struct Manager{SpellInfo helper;SpellInfo const*GetSpellInfo(uint32 id){return id==16246?&helper:nullptr;}}manager;Manager*sSpellMgr=&manager;
struct Spell{int effectHandleMode=2,damage=0;SpellInfo const*m_spellInfo;Unit*unitTarget=nullptr,*m_caster;struct Targets{Unit*target=nullptr;Unit*GetUnitTarget(){return target;}}m_targets;struct Source{SpellInfo const*spellInfo=nullptr;}m_triggeredByAuraSpell;void EffectAscensionTriggerSpellDelayed(SpellEffIndex);};
'''+s[a:b]+r'''
int main(){Player p;SpellInfo trigger,parent;parent.Id=16164;Spell s;s.m_spellInfo=&trigger;s.m_caster=&p;s.m_triggeredByAuraSpell.spellInfo=&parent;p.auras.insert(16164);s.EffectAscensionTriggerSpellDelayed(0);assert(p.casts==0&&p.m_Events.delay==1);p.m_Events.fn();assert(p.casts==1);s.EffectAscensionTriggerSpellDelayed(0);p.auras.clear();p.m_Events.fn();assert(p.casts==1);p.known.insert(16164);s.EffectAscensionTriggerSpellDelayed(0);p.m_Events.fn();assert(p.casts==2);p.authorized=false;s.EffectAscensionTriggerSpellDelayed(0);p.m_Events.fn();assert(p.casts==2);p.area=false;p.known.clear();s.EffectAscensionTriggerSpellDelayed(0);p.m_Events.fn();assert(p.casts==3);p.area=true;s.m_triggeredByAuraSpell.spellInfo=nullptr;s.EffectAscensionTriggerSpellDelayed(0);p.m_Events.fn();assert(p.casts==4);ObjectAccessor::present=false;s.EffectAscensionTriggerSpellDelayed(0);p.m_Events.fn();assert(p.casts==4);}
'''
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS full native Elemental Focus delayed trigger: minimum1ms, no immediate grant, current aura/active learned parent, removal before callback, revoked ME authorization, other mode, source-less legacy, missing target.')
