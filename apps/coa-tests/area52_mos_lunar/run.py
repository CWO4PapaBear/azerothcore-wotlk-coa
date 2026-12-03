from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/coa/Area52Dependencies.inc').read_text();a=s.index('        if (!sConfigMgr');b=s.index('        switch (info->Id)',a);guard=s[a:b];a=s.index('            case 33589:');b=s.index('            case 18697:',a);cases=s[a:b]
aura=block((r/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandleAuraModCritPct(')
code=r'''#include <cassert>
#include <string>
#include <type_traits>
using uint8=unsigned char;using uint32=unsigned;
constexpr unsigned SPELL_AURA_MOD_CRIT_PCT=290,EFFECT_1=1,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2;
struct Config{bool enabled=true;std::string model="hero",realm="live";unsigned mask=1024;template<class T>T GetOption(char const*key,T){if constexpr(std::is_same_v<T,bool>)return enabled;else if constexpr(std::is_same_v<T,std::string>)return std::string(key)=="CoA.ClassModel"?model:realm;else return mask;}}config;auto*sConfigMgr=&config;
struct Effect{unsigned ApplyAuraName=71,MiscValue=126;int amount=1;};struct SpellInfo{unsigned Id;Effect Effects[3];};
void metadata(SpellInfo*info){@GUARD@ switch(info->Id){@CASES@ default:break;}}
struct Unit{bool player=true;float m_baseSpellCritChance=5;unsigned weapon=0,spell=0;bool IsPlayer(){return player;}Unit*ToPlayer(){return this;}void UpdateAllWeaponDependentCritAuras(){++weapon;}void UpdateAllSpellCritChances(){++spell;}};
struct AuraApplication{Unit*unit;Unit*GetTarget()const{return unit;}};struct AuraEffect{int amount=1;int GetAmount()const{return amount;}void HandleAuraModCritPct(AuraApplication const*,uint8,bool)const;};
@AURA@
int main(){for(unsigned rank=0;rank<3;++rank){SpellInfo i{33589+rank};i.Effects[1].amount=rank+1;metadata(&i);assert(i.Effects[1].ApplyAuraName==290&&i.Effects[1].amount==int(rank+1));metadata(&i);assert(i.Effects[1].ApplyAuraName==290);Unit u;AuraApplication a{&u};AuraEffect e{int(rank+1)};e.HandleAuraModCritPct(&a,1,true);e.HandleAuraModCritPct(&a,1,false);assert(u.weapon==2&&u.spell==2);e.HandleAuraModCritPct(&a,0,true);assert(u.weapon==2&&u.spell==2);u.player=false;e.HandleAuraModCritPct(&a,1,true);assert(u.m_baseSpellCritChance==6+rank);e.HandleAuraModCritPct(&a,1,false);assert(u.m_baseSpellCritChance==5);}for(unsigned mode=0;mode<4;++mode){config={};if(mode==0)config.enabled=false;if(mode==1)config.model="coa";if(mode==2)config.realm="other";if(mode==3)config.mask=1;SpellInfo i{33589};metadata(&i);assert(i.Effects[1].ApplyAuraName==71);}}
'''.replace('@GUARD@',guard).replace('@CASES@',cases).replace('@AURA@',aura)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS production config gate/Lunar metadata cases/native allcrit aura callback:3ranks preserved, repeated metadata, player weapon+spell recalculation apply/remove, nonplayer numeric apply/remove, irrelevant mode excluded. Playerstat aggregation boundary recorded, not fullPlayer simulation.')
