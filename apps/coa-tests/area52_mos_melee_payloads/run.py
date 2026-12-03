from pathlib import Path
import json,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def method(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('                    // Eviscerate\n');native=method(s[a:],'                    else if').replace('else if','if',1)
code=r"""#include <cassert>
#include <string>
#include "AscensionWhiteWalkerSupportRules.h"
using uint32=unsigned;using int32=int;using uint8=unsigned char;
constexpr int BASE_ATTACK=0,SPELL_SCHOOL_MASK_MAGIC=127;
struct Player{bool area=true,isplayer=true,item=false;unsigned cp=0;float ap=1000,sp=500;bool IsPlayer(){return isplayer;}Player*ToPlayer(){return this;}unsigned GetComboPoints(){return cp;}float GetTotalAttackPowerValue(int){return ap;}float SpellBaseDamageBonusDone(int){return sp;}bool HasAura(unsigned){return item;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}float AgilityAttackPower(Player*,bool){return 400;}}
struct Config{template<class T>T GetOption(char const*key,T value){std::string k=key;if constexpr(std::is_same_v<T,std::string>){if(k=="CoA.ClassModel")return "hero";if(k=="CoA.RealmType")return "live";}return value;}}config;Config*sConfigMgr=&config;
struct Info{unsigned SpellFamilyFlags[3]={0x20000,0,0};bool HasComboPointPowerBonus(int){return false;}int GetComboPointPowerBonus(Player*,int,unsigned){return 0;}};
struct Test{Player p;Player*m_caster=&p,*agilityPlayer=&p;Info info;Info*m_spellInfo=&info;int effIndex=0;bool trackAgility=true;int damage=100,agilityDamage=0;void run(){@NATIVE@}};
int main(){for(unsigned cp=0;cp<=5;++cp)for(bool area:{false,true})for(bool item:{false,true}){Test t;t.p.cp=cp;t.p.area=area;t.p.item=item;t.run();int expected=100+int(area?1500*cp*cp*.02f:1000*cp*.07f)+(item?cp*40:0);assert(t.damage==expected);assert(t.agilityDamage==(area?int(1500*cp*cp*.02f)-int(1100*cp*cp*.02f):0));}Test t;t.p.isplayer=false;t.p.cp=5;t.run();assert(t.damage==100);}
""".replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-I'+str(R/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Eviscerate branch and current scaling helper:0–5combo,AP+SPquadratic2%/point-squared,agilityattribution,itemset,nonplayer andotherrealm.')

source=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();a=source.index('    // These Area52 tooltips add their flat bonus');b=source.index('    agilityDamage += agilityFlat;',a);native=source[a:b]
records=json.loads(Path(__file__).with_name('records.json').read_text());ranks=[v['record'] for v in records.values() if v['name']=='Heroic Strike'];assert len(ranks)==13
for row in ranks:assert row[71:74]==[58,0,0]
cases=','.join('{%d,%d}'%(r[0],r[80]+r[74]) for r in ranks)
code=r"""#include <array>
#include <cassert>
using uint32=unsigned;constexpr int MAX_SPELL_EFFECTS=3,SPELL_EFFECT_WEAPON_DAMAGE=58,SPELL_EFFECT_WEAPON_DAMAGE_NOSCHOOL=17,SPELL_EFFECT_NORMALIZED_WEAPON_DMG=121,SPELL_EFFECT_WEAPON_PERCENT_DAMAGE=31,INVTYPE_2HWEAPON=17;
struct ItemTemplate{int InventoryType=17;};struct Item{ItemTemplate data;ItemTemplate*GetTemplate(){return &data;}};struct Player{Player*ToPlayer(){return this;}bool MatchesSpellInteraction(unsigned,unsigned){return false;}Item*GetWeaponForAttack(unsigned,bool){assert(false);return nullptr;}};
namespace AscensionFreePick{bool Applies(Player*){return true;}}
struct Effect{int Effect;};struct Info{unsigned Id;bool AscensionFlatAfterWeaponPercent=false;std::array<Effect,3>Effects{{{58},{0},{0}}};bool HasEffect(unsigned effect){for(auto e:Effects)if(unsigned(e.Effect)==effect)return true;return false;}};
template<class T>void ApplyPct(T&v,float p){v=T(v*p/100.f);}
struct Test{Player player;Player*m_caster=&player;unsigned m_attackType=0;Info info;Info*m_spellInfo=&info;int run(unsigned id,int weaponDamage,int fixed_bonus){info.Id=id;float weaponDamagePercentMod=100,agilityDamage=0;bool area52FlatAfterPercent=false,area52CrusaderStrike=false,area52AimedShot=false;@NATIVE@ return weaponDamage;}};
int main(){unsigned rows[][2]={@CASES@};Test t;for(auto&row:rows)for(int weapon:{0,100,1000})assert(t.run(row[0],weapon,row[1])==weapon+int(row[1]));}
""".replace('@NATIVE@',native).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'heroic.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'heroic.cpp'),'-o',str(p/'heroic')],check=True);subprocess.run([str(p/'heroic')],check=True)
print('PASS all13HeroicStrike rank payloads through nativeweaponaggregation:flatbonusaddedonce,100%weapon,unaffectedbySinistertwohandpenalty. Hit/threat/queuednextswingdispatch remain separate native engine gates.')

evis=[v["record"] for v in records.values() if v["name"]=="Eviscerate"]
assert len(evis)==12
for row in evis:assert row[208]==8 and row[209]&0x20000 and row[71]==2
print("PASS all12Eviscerate ranks reach the tested Roguefamily damage branch.")
