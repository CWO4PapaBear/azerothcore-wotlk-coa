import argparse,json,pathlib,re,subprocess,tempfile
p=argparse.ArgumentParser();p.add_argument('--source',default=str(pathlib.Path(__file__).resolve().parents[3]));p.add_argument('--data',default='/results/guardian-stats-world-current.json');p.add_argument('--compiler',default='g++');a=p.parse_args()
s=pathlib.Path(a.source); text=(s/'src/server/game/Entities/Unit/StatSystem.cpp').read_text(); funcs=[]
for name in ['UpdateArmor','UpdateMaxHealth','UpdateMaxPower']:
 start=text.index('void Guardian::'+name+'('); b=text.index('{',start); depth=1;i=b+1
 while depth:
  depth+=(text[i]=='{')-(text[i]=='}');i+=1
 funcs.append(text[start:i])
pets=(s/'src/server/game/Entities/Pet/PetDefines.h').read_text();names=set(re.findall(r'NPC_\w+', ''.join(funcs))); constants='\n'.join('constexpr int '+n+'='+re.search(r'\b'+n+r'\s*=\s*(\d+)',pets)[1]+';' for n in names)
head=r'''
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <cmath>
using uint32=uint32_t;using uint16=uint16_t;using int32=int32_t;
enum UnitMods{UNIT_MOD_ARMOR,UNIT_MOD_HEALTH,UNIT_MOD_POWER_START};enum Powers{POWER_MANA,POWER_RAGE};enum{BASE_VALUE,BASE_PCT,TOTAL_VALUE,TOTAL_PCT};enum{STAT_AGILITY,STAT_STAMINA,STAT_INTELLECT};enum{CLASS_NECROMANCER=1,CLASS_TINKER=2,UNIT_CREATED_BY_SPELL=0};
struct Owner{int cls=0;int getClass(){return cls;}};
struct Creature{int fallback=0;void UpdateArmor(){fallback++;}void UpdateMaxHealth(){fallback++;}void UpdateMaxPower(Powers){fallback++;}};
struct Guardian:Creature{
 int entry=0,spell=0,aura=0;Owner* owner=nullptr; float stats[3]{},base[3]{},mods[4][4]{};uint32 hp=0,mp=0;int32 armor=0;
 Owner* GetOwner(){return owner;}bool HasAura(int x){return aura==x;}uint32 GetUInt32Value(int){return spell;}int GetEntry(){return entry;}int GetStockPetEntry(int x){return x;}
 float GetStat(int x){return stats[x];}float GetCreateStat(int x){return base[x];}float GetFlatModifierValue(UnitMods m,int k){return mods[m][k];}float GetPctModifierValue(UnitMods m,int k){return mods[m][k];}int GetCreatePowers(Powers){return 27;}
 void SetArmor(int32 x){armor=x;}void SetMaxHealth(uint32 x){hp=x;}void SetMaxPower(Powers,uint32 x){mp=x;}
 void UpdateArmor();void UpdateMaxHealth();void UpdateMaxPower(Powers);
};
'''
rows=json.loads(pathlib.Path(a.data).read_text())['cloud']['rows']['levelstats']; assert len(rows)==320
body=['int main(){int count=0;']
for row in rows:
 e,level,hp,mana,armor,strength,agi,sta,intel,*_=map(int,row)
 assert e in (417,1860,1863,19668)
 for gain in (0,1,100,-100):
  for flat,pct,total,tp in ((0,1,0,1),(17,1.25,23,1.1)):
   mult={417:9.5,1860:11,1863:9.1,19668:10}[e]; mm=15 if e==19668 else 11.5
   body.append(f'''{{Guardian g;g.entry={e};g.base[0]={agi};g.base[1]={sta};g.base[2]={intel};for(int i=0;i<3;i++)g.stats[i]=g.base[i]+({gain});float vals[3]={{{armor},{hp},{mana}}};for(int i=0;i<3;i++){{g.mods[i][0]=vals[i]+{flat};g.mods[i][1]={pct}f;g.mods[i][2]={total};g.mods[i][3]={tp}f;}}g.UpdateArmor();g.UpdateMaxHealth();g.UpdateMaxPower(POWER_MANA);float add=std::max({gain},0);auto expected=[&](int i,float rate){{return uint32(((vals[i]+{flat})*{pct}f+{total}+add*rate)*{tp}f);}};if(g.armor!=int32(expected(0,2))||g.hp!=expected(1,{mult}f)||g.mp!=expected(2,{mm}f)){{std::cerr<<"entry {e} level {level} gain {gain} failed\\n";return 1;}}count++;}}''')
body.append('for(int branch=0;branch<3;branch++){Guardian g;Owner o;g.owner=&o;if(branch==0){o.cls=CLASS_NECROMANCER;g.aura=805015;}if(branch==1){o.cls=CLASS_TINKER;g.aura=707698;}if(branch==2)g.spell=290444;g.UpdateArmor();g.UpdateMaxHealth();g.UpdateMaxPower(POWER_MANA);if(g.fallback!=3)return 2;}std::cout<<count<<" derived cases passed\\n";}')
temporary=tempfile.TemporaryDirectory();out=pathlib.Path(temporary.name)/'generated.cpp';out.write_text(re.sub(r'(?<![\w.])(\d+)f\b', r'\1.0f', head+constants+'\n'+'\n'.join(funcs)+'\n'+'\n'.join(body)));exe=out.with_suffix('.exe');subprocess.run([a.compiler,'-std=c++17','-O0',str(out),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)

