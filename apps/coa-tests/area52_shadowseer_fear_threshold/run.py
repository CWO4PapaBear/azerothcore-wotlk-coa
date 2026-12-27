
from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3];s=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=s.index('        case SPELL_AURA_MOD_CONFUSE:',s.index('AuraEffect::CalculateAmount('));b=s.index('        case SPELL_AURA_SCHOOL_ABSORB:',a);native=s[a:b]
code=r"""
#include <cassert>
#include <vector>
#include <initializer_list>
constexpr int SPELL_AURA_MOD_CONFUSE=5,SPELL_AURA_MOD_FEAR=7,SPELL_AURA_MOD_STUN=12,SPELL_AURA_MOD_ROOT=26,SPELL_AURA_TRANSFORM=56,SPELL_AURA_PROC_TRIGGER_SPELL=42,SPELL_AURA_OVERRIDE_CLASS_SCRIPTS=112,EXPANSION_WRATH_OF_THE_LICH_KING=2;
namespace Classes{constexpr int CLASS_WARRIOR=1;}
struct SpellInfo{unsigned ProcFlags=664232;bool triggered=false;bool HasAura(int)const{return triggered;}};
struct AuraEffect{bool affected=true;int misc=7801,amount=10;bool IsAffectedOnSpell(SpellInfo const*)const{return affected;}int GetMiscValue()const{return misc;}int GetAmount()const{return amount;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect*>;AuraEffectList glyphs;unsigned level=1;unsigned GetLevel(){return level;}AuraEffectList const&GetAuraEffectsByType(int){return glyphs;}};
struct Stats{unsigned BaseHealth[3]={0,0,1000};};struct Objects{Stats stats;Stats*GetCreatureBaseStats(unsigned,int){return &stats;}}objects;auto*sObjectMgr=&objects;
template<class T,class U>void AddPct(T&value,U amount){value+=value*amount/100;}
int Calculate(SpellInfo*m_spellInfo,Unit*caster,bool&m_canBeRecalculated,int amount){switch(7){@NATIVE@}return amount;}
int main(){SpellInfo info;Unit caster;AuraEffect glyph;for(unsigned level:{1u,40u,80u})for(unsigned health:{1u,100u,475u,1000u,10000u}){caster.level=level;objects.stats.BaseHealth[2]=health;bool recalculated=true;int amount=Calculate(&info,&caster,recalculated,9999);assert(!recalculated&&amount==int(health/4.75f));caster.glyphs={&glyph};recalculated=true;int buffed=Calculate(&info,&caster,recalculated,0);assert(buffed==amount+amount/10);glyph.affected=false;assert(Calculate(&info,&caster,recalculated,0)==amount);glyph.affected=true;glyph.misc=1;assert(Calculate(&info,&caster,recalculated,0)==amount);glyph.misc=7801;caster.glyphs.clear();}bool rec=true;assert(Calculate(&info,nullptr,rec,10)==10&&!rec);info.ProcFlags=0;assert(Calculate(&info,&caster,rec,10)==10);info.ProcFlags=664232;info.triggered=true;assert(Calculate(&info,&caster,rec,10)==10);}
""".replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual native CC CalculateAmount branch: warrior base-health/4.75 damage budget, integer rounding, supported glyph, unrelated glyph/absent caster/no proc/trigger-aura controls. Base-stat lookup and aura enumeration are supplied boundary inputs, not a copied world stat table.')
