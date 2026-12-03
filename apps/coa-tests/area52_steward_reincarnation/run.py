from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text();effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();res=extract(player,'uint32 Player::GetResurrectionSpellId(');effect=extract(effects,'void Spell::EffectSelfResurrect(')
 d=json.loads((Path(__file__).parent/'resource-helper-records.json').read_text())['records'];base=d['21169']['record'];assert base[71]==94 and base[80]+1==20 and base[29]==1800000
 amounts=[]
 for id in [16184,16209]:
  r=d[str(id)]['record'];assert r[95:97]==[107,107] and r[110:112]==[11,8];amounts.append((r[81]+1, r[80]-2**32+1))
 assert amounts==[(20,-600000),(40,-1200000)]
 code=r'''
#include <algorithm>
#include <cassert>
#include <map>
#include <set>
#include <vector>
using uint32=unsigned;using int32=int;using SpellEffIndex=unsigned;constexpr unsigned SPELL_EFFECT_HANDLE_HIT=1,POWER_MANA=0,POWER_RAGE=1,POWER_ENERGY=3,SPELL_AURA_DUMMY=4;
#define LOG_ERROR(...) ((void)0)
unsigned CalculatePct(unsigned v,int p){return v*p/100;}bool roll_chance_i(int){return false;}
struct SpellInfo{unsigned SpellVisual[1]={0},SpellIconID=0;struct Effect{unsigned MiscValue=0;}Effects[3];};
struct AuraEffect{unsigned id=0;SpellInfo info;unsigned GetId()const{return id;}SpellInfo const*GetSpellInfo()const{return &info;}};
struct Player{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;std::set<unsigned>known,cd;bool glyph=false,item=false,alive=false,player=true,world=true;unsigned health=0,maxHealth=10000,bones=0,resurrections=0;std::map<unsigned,unsigned>power{{0,0},{1,500},{3,0}},maxPower{{0,5000},{1,1000},{3,100}};AuraEffectList const&GetAuraEffectsByType(unsigned){return auras;}bool HasSpell(unsigned id){return known.contains(id);}bool HasSpellCooldown(unsigned id){return cd.contains(id);}bool HasAura(unsigned id){return id==58059&&glyph;}bool HasItemCount(unsigned id){return id==17030&&item;}bool IsAlive(){return alive;}bool IsPlayer(){return player;}bool IsInWorld(){return world;}Player*ToPlayer(){return player?this:nullptr;}unsigned CountPctFromMaxHealth(int p){return maxHealth*p/100;}unsigned GetMaxPower(unsigned p){return maxPower[p];}void ResurrectPlayer(float percent){assert(percent==0);alive=true;++resurrections;}void SetHealth(unsigned v){health=v;}void SetPower(unsigned p,unsigned v){power[p]=v;}void SpawnCorpseBones(){++bones;}unsigned GetResurrectionSpellId();};
struct Manager{std::vector<unsigned>GetSpellAndRelatives(unsigned id){assert(id==20608);return {20608,1020608};}unsigned GetSpellTwinFor(unsigned id,unsigned known){assert(id==21169);return known==1020608?1021169:21169;}}manager;auto sSpellMgr=&manager;
struct Spell{unsigned effectHandleMode=1;Player*m_caster=nullptr;SpellInfo const*m_spellInfo=nullptr;int damage=20;void EffectSelfResurrect(SpellEffIndex);};
@RES@
@EFFECT@
int main(){Player p;assert(p.GetResurrectionSpellId()==0);p.known={20608};assert(p.GetResurrectionSpellId()==0);p.item=true;assert(p.GetResurrectionSpellId()==21169);p.cd={21169};assert(p.GetResurrectionSpellId()==0);p.cd.clear();p.item=false;p.glyph=true;assert(p.GetResurrectionSpellId()==21169);p.known={1020608};assert(p.GetResurrectionSpellId()==1021169);p.cd={1021169};assert(p.GetResurrectionSpellId()==0);p.cd.clear();p.known.clear();assert(p.GetResurrectionSpellId()==0);
for(unsigned percent:{20u,40u,60u}){Player target;SpellInfo info;Spell spell{1,&target,&info,int(percent)};spell.EffectSelfResurrect(0);assert(target.health==100*percent&&target.power[0]==50*percent&&target.power[1]==0&&target.power[3]==100&&target.bones==1&&target.resurrections==1);spell.EffectSelfResurrect(0);assert(target.resurrections==1);target.alive=false;target.world=false;spell.EffectSelfResurrect(0);assert(target.resurrections==1);target.world=true;target.player=false;spell.EffectSelfResurrect(0);assert(target.resurrections==1);}
Player noMana;noMana.maxPower[0]=0;SpellInfo info;Spell spell{1,&noMana,&info,60};spell.EffectSelfResurrect(0);assert(noMana.health==6000&&noMana.power[0]==0);spell.m_caster=nullptr;spell.EffectSelfResurrect(0);spell.effectHandleMode=0;spell.EffectSelfResurrect(0);
}
'''.replace('@RES@',res).replace('@EFFECT@',effect)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS full native GetResurrectionSpellId and EffectSelfResurrect: learnedpassive/reagent-or-glyph/cooldown/twin/removal admission;20/40/60percent maxhealth+mana,zeroMana,ragezero/fullenergy,deadplayerworld guards andsingle resurrection. Exact30min base and-10/-20min,+20/+40points matched earlier native modifier receipt; cooldown calculation and native spellmodapplication remain separate.')
if __name__=='__main__':main()
