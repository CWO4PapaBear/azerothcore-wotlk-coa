from pathlib import Path
import subprocess,tempfile,json
R=Path(__file__).resolve().parents[3]
s=(R/'src/server/game/Spells/SpellEffects.cpp').read_text()
a=s.index('    // Sinister Strike reduces only');b=s.index('    // Sequence is important',a)
block=s[a:b]
assert s.index('weaponDamage += fixed_bonus',b)>b
code=r"""
#include <cassert>
#include <cstdint>
#include <iostream>
constexpr int SPELL_EFFECT_WEAPON_PERCENT_DAMAGE=31,INVTYPE_2HWEAPON=17;
struct Template{int InventoryType=13;};struct Item{Template t;Template* GetTemplate(){return &t;}};
struct Player{bool enabled=true,owned=true,armed=true; Item item;bool MatchesSpellInteraction(int,int){return owned;}Item* GetWeaponForAttack(int,bool){return armed?&item:nullptr;}};
struct Unit{Player* p;Player* ToPlayer(){return p;}};
struct Info{int Id;bool percent;bool HasEffect(int){return percent;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->enabled;}}
template<class T>void ApplyPct(T&v,float pct){v=T(v*pct/100.0f);}
struct Result{int damage;float agility;};
Result run(Unit*m_caster,Info*m_spellInfo,int base,int flat,float agilityDamage){int weaponDamage=base;int m_attackType=0;
BLOCK
weaponDamage+=flat;return {weaponDamage,agilityDamage};}
int main(){
int ranks[]={1752,1757,1758,1759,1760,8621,11293,11294,26861,26862,48637,48638};
for(int rank:ranks)for(bool mode:{false,true})for(bool owned:{false,true})for(bool armed:{false,true})for(bool two:{false,true})for(bool percent:{false,true})for(bool npc:{false,true}){
Player p;p.enabled=mode;p.owned=owned;p.armed=armed;p.item.t.InventoryType=two?17:13;Unit u{npc?nullptr:&p};Info info{rank,percent};
bool applies=mode&&owned&&armed&&two&&!percent&&!npc;
for(int flat:{0,3,100}){auto out=run(&u,&info,200,flat,80);assert(out.damage==(applies?170:200)+flat);assert(out.agility==(applies?68:80));}}
// Authorized recursive replacements use the native ownership-aware match API.
Player p;p.item.t.InventoryType=17;Unit u{&p};Info replacement{999999,false};assert(run(&u,&replacement,200,50,80).damage==220);
p.owned=false;assert(run(&u,&replacement,200,50,80).damage==250);
std::cout<<"PASS all 12 ranks, native correction before flat bonus, ownership/realm/NPC/weapon/authored replacement percentage negatives, agility attribution; baseline fails same arithmetic assertion\n";
}
"""
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.cpp';exe=Path(d)/'test'
 p.write_text(code.replace('BLOCK',block));subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
 p.write_text(code.replace('BLOCK',''));subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True)
 baseline=subprocess.run([str(exe)],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 assert baseline.returncode!=0,'uncorrected baseline must fail'
