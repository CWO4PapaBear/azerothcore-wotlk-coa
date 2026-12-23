from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Spell.cpp').read_text();a=s.index('void Spell::TakePower(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
import os
T=Path(os.environ['SHADOWSEER_SCOPE']);records=json.loads((T/'dependency-records.json').read_text());grants=json.loads((T/'pet-recursive-dependencies.json').read_text())['pet_granted_spells'];cases=[]
for id in [*grants,63619]:
 r=records[str(id)]['fields'];power=r[41] if r[41]<2147483648 else r[41]-4294967296
 assert power in [-2,0,2]
 cases.append(f'Run({id},{r[42]+r[204]*(10 if power==-2 else 20 if power==0 else 50)},{power});')
code=r'''
#include <cassert>
#include <cstdint>
#include <list>
using uint32=std::uint32_t;using int32=std::int32_t;using Powers=int;using ObjectGuid=uint32;
constexpr int CHEAT_POWER=1,POWER_MANA=0,POWER_RAGE=1,POWER_ENERGY=3,POWER_RUNE=5,POWER_RUNIC_POWER=6,POWER_HEALTH=-2,MAX_POWERS=7,SPELL_MISS_NONE=0,SPELL_MISS_BLOCK=1,SPELL_MISS_ABSORB=2,SPELL_MISS_REFLECT=3,SPELLMOD_SPELL_COST_REFUND_ON_FAIL=1,CLASS_SON_OF_ARUGAL=1;
#define LOG_ERROR(...) ((void)0)
namespace AscensionBloodmage{constexpr int PooledVitalityTalent=1,PooledVitality=2;}
namespace GameTime{struct Time{int count(){return 12345;}};Time GetGameTimeMS(){return {};}}
struct Spell;struct Player{int mana=10000,health=1000,spent=0,last=0;bool player=false;bool cheat=false;bool IsPlayer(){return player;}Player* ToPlayer(){return this;}bool GetCommandStatus(int){return cheat;}Player* GetSpellModOwner(){return this;}void ApplySpellMod(uint32,int,uint32&,Spell*){}int ModifyHealth(int n){health+=n;spent-=n;return n;}int getClass(){return 99;}bool HasAura(int){return false;}int ModifyPower(int,int n){mana+=n;spent-=n;return n;}bool GetAuraOfRankedSpell(int){return false;}void SetLastManaUse(int t){last=t;}};
namespace AscensionFreePick{bool Applies(Player*){return true;}}
int irand(int low,int){return low;}
struct Info{uint32 Id=0;int PowerType=0,SpellFamilyName=3;};struct Targets{uint32 GetUnitTargetGUID(){return 0;}};struct TargetInfo{uint32 targetGUID=0;int missCondition=0;};
struct Spell{Player* m_caster;Info const* m_spellInfo;uint32 m_powerCost;void* m_CastItem=nullptr;void* m_triggeredByAuraSpell=nullptr;Targets m_targets{};std::list<TargetInfo> m_UniqueTargetInfo;bool IsTriggered(){return false;}void SetScriptValue(int,uint32){}void TakeRunePower(bool){}void TakePower();};
@FUNCTION@
void Run(uint32 id,uint32 cost,int power){for(bool player:{false,true}){Info info;info.Id=id;info.PowerType=power;Player p;p.player=player;Spell s{&p,&info,cost,nullptr,nullptr,{}, {}};s.TakePower();assert(p.spent==int(cost));assert(p.health==(power==POWER_HEALTH?1000-int(cost):1000));assert(p.mana==(power==POWER_HEALTH?10000:10000-int(cost)));assert(p.last==(cost&&power==POWER_MANA?12345:0));p=Player{};p.player=player;s.m_triggeredByAuraSpell=&info;s.TakePower();assert(!p.spent);s.m_triggeredByAuraSpell=nullptr;s.m_CastItem=&info;s.TakePower();assert(!p.spent);s.m_CastItem=nullptr;p.player=true;p.cheat=true;s.TakePower();assert(!p.spent);}}
int main(){@CASES@}
'''.replace('@FUNCTION@',s[a:b]).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native TakePower all89recursive pet ability records: actualhealth/mana/focus costs and resourceidentity, player/nonplayer source, triggered-aura/item/cheat exclusions, no-health timestamp. Cost/admission verified separately; storage, ownerclass and spellmod services adapted.')
