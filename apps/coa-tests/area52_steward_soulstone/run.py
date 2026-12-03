from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(path,marker):
 s=(root/path).read_text();a=s.index(marker);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
rows=json.loads(Path(__file__).with_name('soulstone-records.json').read_text());cases=[]
for row in rows:
 a=row['auraRecord'];r=row['resurrectRecord'];assert a[95]==4 and a[131]==99 and a[133]==92 and r[71]==94 and row['duration'][1]==900000
 damage=r[80]-2**32+1;assert damage<0;cases.append(f'Run({row["aura"]},{row["resurrect"]},{damage},{r[110]});')
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <vector>
using uint32=std::uint32_t;using SpellEffIndex=int;
constexpr int SPELL_AURA_DUMMY=4,SPELL_EFFECT_HANDLE_HIT=1,POWER_MANA=0,POWER_RAGE=1,POWER_ENERGY=3;
#define LOG_ERROR(...) ((void)0)
bool roll_chance_i(int){return false;}int CalculatePct(int a,int b){return a*b/100;}
struct Info{uint32 SpellVisual[2]{99,0},SpellIconID=92;struct Effect{uint32 MiscValue=0;}Effects[3];};
struct AuraEffect{uint32 id;Info info;Info const* GetSpellInfo()const{return &info;}uint32 GetId()const{return id;}};
struct Manager{std::vector<uint32> GetSpellAndRelatives(uint32 id){return {id};}uint32 GetSpellTwinFor(uint32 id,uint32){return id;}}manager;Manager* sSpellMgr=&manager;
struct Player{using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList auras;bool alive=false,player=true,world=true;uint32 health=0,mana=0,rage=30,energy=0,bones=0,resurrections=0;AuraEffectList const& GetAuraEffectsByType(int){return auras;}bool HasSpell(uint32){return false;}bool HasSpellCooldown(uint32){return false;}bool HasAura(uint32){return false;}bool HasItemCount(uint32){return false;}bool IsAlive(){return alive;}bool IsPlayer(){return player;}bool IsInWorld(){return world;}Player* ToPlayer(){return this;}uint32 CountPctFromMaxHealth(int n){return n*100;}int GetMaxPower(int p){return p==POWER_ENERGY?100:10000;}void ResurrectPlayer(float){alive=true;++resurrections;}void SetHealth(uint32 n){health=n;}void SetPower(int p,uint32 n){if(p==0)mana=n;else if(p==1)rage=n;else energy=n;}void SpawnCorpseBones(){++bones;}uint32 GetResurrectionSpellId();};
struct Spell{Player* m_caster;Info const* m_spellInfo;int damage=0,effectHandleMode=1;void EffectSelfResurrect(SpellEffIndex);};
@METHODS@
void Run(uint32 auraId,uint32 resurrect,int damage,uint32 mana){Player p;AuraEffect aura{auraId,{}};p.auras={&aura};assert(p.GetResurrectionSpellId()==resurrect);p.auras.clear();assert(p.GetResurrectionSpellId()==0);aura.info.SpellIconID=0;p.auras={&aura};assert(p.GetResurrectionSpellId()==0);aura.info.SpellIconID=92;Info info;info.Effects[0].MiscValue=mana;Spell s{&p,&info,damage};s.EffectSelfResurrect(0);assert(p.alive&&p.health==uint32(-damage)&&p.mana==mana&&p.rage==0&&p.energy==100&&p.bones==1&&p.resurrections==1);s.EffectSelfResurrect(0);assert(p.resurrections==1);for(int invalid=0;invalid<3;++invalid){Player q;if(invalid==0)q.player=false;if(invalid==1)q.world=false;s.m_caster=&q;s.effectHandleMode=invalid==2?0:1;s.EffectSelfResurrect(0);assert(q.resurrections==0);}s.m_caster=nullptr;s.effectHandleMode=1;s.EffectSelfResurrect(0);}
int main(){@CASES@}
'''.replace('@METHODS@',block('src/server/game/Entities/Player/Player.cpp','uint32 Player::GetResurrectionSpellId(')+'\n'+block('src/server/game/Spells/SpellEffects.cpp','void Spell::EffectSelfResurrect(')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS7 Soulstone rank native death entitlement→correct resurrect spell and full native SelfResurrect exactHP/mana, rage reset/energy/corpse cleanup;15min storage metadata, absent/invalid aura and alive/nonplayer/outofworld/null/mode guards. Core aura expiry and player field/network APIs adapters, no live death session.')
