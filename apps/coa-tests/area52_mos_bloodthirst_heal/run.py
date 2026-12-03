from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/scripts/Spells/spell_warrior.cpp').read_text();dummy=block(s[s.index('class spell_warr_bloodthirst :'):],'void HandleDummy(');heal=block(s[s.index('class spell_warr_bloodthirst_heal'):],'void HandleHeal(')
code=r"""#include <cassert>
using int32=int;using SpellEffIndex=unsigned;constexpr unsigned SPELL_WARRIOR_BLOODTHIRST=23885,SPELL_WARRIOR_BLOODTHIRST_DAMAGE=23881,SPELL_WARRIOR_GLYPH_OF_BLOODTHIRST=58367,EFFECT_0=0,EFFECT_1=1;
template<class T>int AddPct(T&v,int p){v+=v*p/100;return v;}
struct AuraEffect{int amount=1;int GetAmount()const{return amount;}};
struct Unit{int hp=10000,cast=0,value=0;AuraEffect*buff=nullptr,*glyph=nullptr;int CountPctFromMaxHealth(int x){return hp*x/100;}AuraEffect const*GetAuraEffect(unsigned id,unsigned){assert(id==23885);return buff;}AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(unsigned,unsigned){return glyph;}void CastCustomSpell(Unit*target,unsigned id,int*amount,void*,void*,bool,void*){assert(target==this);cast=id;value=*amount;}};
struct SpellInfo{struct E{int CalcValue(Unit const*)const{return 1;}}Effects[3];};struct Manager{SpellInfo info;bool available=true;SpellInfo const*GetSpellInfo(unsigned id){assert(id==23881);return available?&info:nullptr;}}manager;auto*sSpellMgr=&manager;
struct Script{Unit caster;int value=1;Unit*GetCaster(){return &caster;}int GetEffectValue(){return value;}void SetEffectValue(int x){value=x;}@DUMMY@ @HEAL@};
int main(){Script s;s.HandleDummy(1);assert(s.caster.cast==23885&&s.caster.value==1);AuraEffect buff,glyph;buff.amount=1;s.caster.buff=&buff;s.HandleHeal(0);assert(s.value==100);s.caster.buff=nullptr;s.value=30;s.HandleHeal(0);assert(s.value==100);glyph.amount=100;s.caster.glyph=&glyph;s.HandleHeal(0);assert(s.value==200);s.caster.glyph=nullptr;s.caster.hp=12345;s.HandleHeal(0);assert(s.value==123);manager.available=false;s.value=30;s.HandleHeal(0);assert(s.value==30);}
""".replace('@DUMMY@',dummy).replace('@HEAL@',heal)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual Bloodthirst HandleDummy custom helper amount1 and HandleHeal current aura/fallback1% maxHP, glyph additive and rounding/missing data. Generic successful-melee proc/one-charge consume qualified separately; current DBC23885 flags4 charges1 trigger23880.')
