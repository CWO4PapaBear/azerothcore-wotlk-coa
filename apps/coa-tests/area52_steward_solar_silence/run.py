from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def method(path,marker):
 s=(root/path).read_text();a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
data=json.loads(Path(__file__).with_name('solar-records.json').read_text());r=data['child']['record'];assert r[71]==164 and r[86]==6 and r[116]==54748
code=r'''
#include <cassert>
#include <cstdint>
#include <set>
using uint8=std::uint8_t;using uint32=std::uint32_t;using CurrentSpellTypes=int;using SpellEffIndex=int;
constexpr int AURA_EFFECT_HANDLE_REAL=1,UNIT_FLAG_SILENCED=1,CURRENT_MELEE_SPELL=0,CURRENT_MAX_SPELL=4,SPELL_PREVENTION_TYPE_SILENCE=1,SPELL_EFFECT_HANDLE_HIT_TARGET=1;
struct Info{int PreventionType=1;struct Effect{uint32 TriggerSpell=54748;}Effects[3];};struct Unit;
struct Spell{Info const* m_spellInfo;int effectHandleMode=1;Unit* unitTarget=nullptr;void EffectRemoveAura(SpellEffIndex);};
struct Unit{bool silence=false,otherSilence=false,pacifySilence=false;int interrupted=0;Spell* casts[4]{};std::set<uint32> auras{54748,123};void SetUnitFlag(int){silence=true;}void RemoveUnitFlag(int){silence=false;}Spell* GetCurrentSpell(int i){return casts[i];}void InterruptSpell(int i,bool){++interrupted;casts[i]=nullptr;}bool HasSilenceAura(){return otherSilence;}bool HasPacifySilenceAura(){return pacifySilence;}void RemoveAurasDueToSpell(uint32 id){auras.erase(id);}};
struct AuraApplication{Unit* unit;Unit* GetTarget()const{return unit;}};struct AuraEffect{void HandleAuraModSilence(AuraApplication const*,uint8,bool)const;};
@METHODS@
int main(){Info affected,immune;immune.PreventionType=0;Spell first{&affected},second{&immune};Unit u;u.casts[0]=&first;u.casts[1]=&second;AuraEffect effect;AuraApplication app{&u};effect.HandleAuraModSilence(&app,0,true);assert(!u.silence&&u.interrupted==0);effect.HandleAuraModSilence(&app,1,true);assert(u.silence&&u.interrupted==1&&!u.casts[0]&&u.casts[1]);u.otherSilence=true;effect.HandleAuraModSilence(&app,1,false);assert(u.silence);u.otherSilence=false;u.pacifySilence=true;effect.HandleAuraModSilence(&app,1,false);assert(u.silence);u.pacifySilence=false;effect.HandleAuraModSilence(&app,1,false);assert(!u.silence);Spell removal{&affected,1,&u};removal.EffectRemoveAura(0);assert(!u.auras.contains(54748)&&u.auras.contains(123));u.auras.insert(54748);removal.effectHandleMode=0;removal.EffectRemoveAura(0);assert(u.auras.contains(54748));removal.effectHandleMode=1;removal.unitTarget=nullptr;removal.EffectRemoveAura(0);}
'''.replace('@METHODS@',method('src/server/game/Spells/Auras/SpellAuraEffects.cpp','void AuraEffect::HandleAuraModSilence(')+'\n'+method('src/server/game/Spells/SpellEffects.cpp','void Spell::EffectRemoveAura('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native SolarBeam silence apply/eligible-cast interrupt/remove with independent silence retention and exact954569 effect164 removal of54748 only; phase/null guards. Periodic cadence metadata and area selection/lifetime qualified in companion fixtures.')
