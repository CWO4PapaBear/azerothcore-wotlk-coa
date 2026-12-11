from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
s=(r/'src/server/scripts/Spells/spell_hunter.cpp').read_text();a=s.index('    void HandleArea52Stings(');b=s.index('    void HandleScriptEffect(',a);fn=s[a:b]
code=r"""#include <cassert>
#include <map>
#include <vector>
#include <algorithm>
using uint32=unsigned;using int32=int;using int64=long long;
constexpr unsigned EFFECT_0=0,DOT=1,POWER_MANA=0,SPELL_HUNTER_CHIMERA_SHOT_SERPENT=53353,SPELL_HUNTER_CHIMERA_SHOT_VIPER=53358,SPELL_HUNTER_CHIMERA_SHOT_SCORPID=53359;
template<class A,class B>auto CalculatePct(A n,B p){return n*p/100;}
struct Unit;using Player=Unit;struct SpellInfo{};struct AuraEffect{int amount=100,ticks=5,recalculated=150;int GetAmount(){return amount;}int GetTotalTicks(){return ticks;}int CalculateAmount(Unit*){return recalculated;}void ChangeAmount(int n,bool){amount=n;}};
struct Aura{unsigned id=1978,caster=1,stacks=1;bool effect=true;unsigned refreshed=0;AuraEffect tick;SpellInfo info;unsigned GetCasterGUID(){return caster;}AuraEffect*GetEffect(unsigned){return effect?&tick:nullptr;}unsigned GetId(){return id;}SpellInfo const*GetSpellInfo(){return &info;}unsigned GetStackAmount(){return stacks;}void RefreshDuration(){++refreshed;}};
struct App{Aura*a;Aura*GetBase(){return a;}};
struct Unit{unsigned guid=1,maxmana=10000;float taken=1;std::map<unsigned,App*>auras;std::map<unsigned,unsigned>cd;std::vector<std::pair<unsigned,int>>casts;std::map<unsigned,unsigned>origins;auto&GetAppliedAuras(){return auras;}unsigned GetGUID(){return guid;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(origins.contains(id)&&origins[id]==root);}int SpellDamageBonusTaken(Unit*,SpellInfo const*,int amount,unsigned,unsigned){return int(amount*taken);}unsigned GetMaxPower(unsigned){return maxmana;}bool HasSpellCooldown(unsigned id){return cd.contains(id);}void AddSpellCooldown(unsigned id,unsigned,unsigned ms){cd[id]=ms;}void CastCustomSpell(Unit*,unsigned id,int*amount,void*,void*,bool){casts.emplace_back(id,*amount);}};
struct Script{@FN@};
int main(){Script s;Player p;Unit target;Aura serpent;App one{&serpent};target.auras[1]=&one;serpent.tick.amount=100+60;serpent.tick.recalculated=100+120;s.HandleArea52Stings(&p,&target);assert((p.casts==std::vector<std::pair<unsigned,int>>{{53353,720}}));assert(serpent.refreshed==1&&serpent.tick.amount==220);p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts[0].second==990);serpent.tick.ticks=6;p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts[0].second==1188);serpent.caster=2;p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts.empty());serpent.caster=1;serpent.id=900000;p.origins[900000]=1978;p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts.size()==1);p.origins.clear();p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts.empty());serpent.id=1978;Aura viper;viper.id=3034;viper.tick.amount=4;viper.tick.ticks=4;viper.tick.recalculated=4;App two{&viper};Aura scorpid;scorpid.id=3043;App three{&scorpid};target.auras[2]=&two;target.auras[3]=&three;p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts.size()==3&&p.casts[1]==std::pair<unsigned,int>(53358,480)&&p.casts[2].first==53359&&p.cd[53359]==60000);p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts.size()==2&&scorpid.refreshed==2);p.maxmana=1000;p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts[1].second==96);serpent.effect=false;p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts.size()==1);target.auras.clear();p.casts.clear();s.HandleArea52Stings(&p,&target);assert(p.casts.empty());}
""".replace('@FN@',fn)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native Chimera90%current full Serpent ticks including0.06RAP/tick inputs, refresh/resnapshot,durationextension, allsimultaneousstings, foreigncaster, authorizedreplacement, Viper30%withcastercap, Scorpid60sICD, no/missingauras. Parent/child weapon formula and casting engine separate.')
