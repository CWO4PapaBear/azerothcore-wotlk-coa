
from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
source=(root/'src/server/coa/AscensionClassMechanics.cpp').read_text();player=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
reader='\n'.join(line for line in (root/'src/server/shared/DataStores/ClientDBC.h').read_text().splitlines() if not line.startswith('#include "'));impl='\n'.join(line for line in (root/'src/server/shared/DataStores/ClientDBC.cpp').read_text().splitlines() if not line.startswith('#include "'))
parts={'READER':reader+'\n'+impl,'LOADER':block(source,'std::unordered_map<uint32, ClientSpellCharge> const& ClientSpellCharges('),'CUSTOM':block(source,'bool IsCustomClassFamily('),'APPLY':block(source,'void ApplyClientSpellCharges('),'REFRESH':block(source,'void RefreshArea52SpellCharges('),'CATEGORY':block(source,'uint32 GetClientSpellChargeCategory('),'CONSUME':block(player,'void Player::ConsumeSpellCharge('),'GET':block(player,'SpellChargeState Player::GetSpellCharges('),'STORE':block(player,'void Player::StoreSpellCharges(')}
ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text());roots=''.join(f'roots[{spell}]={first};' for first,spell,rank in ranks)
code=r"""
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <unordered_map>
#include <vector>
#include "SpellChargeState.h"
using uint8=uint8_t;using uint32=uint32_t;using int32=int32_t;using uint64=uint64_t;using Milliseconds=std::chrono::milliseconds;
#define ASSERT(value,...) assert(value)
#define LOG_ERROR(...) ((void)0)
#define LOG_INFO(...) ((void)0)
template<class T>void EndianConvert(T&){static_assert(__BYTE_ORDER__==__ORDER_LITTLE_ENDIAN__);}
@READER@
std::string GetClientDBCPath(std::string const&name){return "@DBC@/"+name;}
struct SpellInfo{uint32 Id=0,SpellFamilyName=4,MaxCharges=0,ChargeRecoveryTime=0,ChargeRecoveryKey=0,ChargeCategoryId=0;bool IsDeprecatedForPlayers=false;};
struct ClientSpellCharge{uint32 Maximum,RecoveryMs,Category;};
namespace Area52MysticRealm{bool enabled=true;bool UsesFreePickEngine(){return enabled;}}
@CUSTOM@
@LOADER@
std::map<uint32,uint32> roots;uint32 ChargeRankRoot(uint32 id){return roots.contains(id)?roots[id]:id;}
@APPLY@
struct Manager{std::map<uint32,SpellInfo>rows;SpellInfo const*GetSpellInfo(uint32 id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}uint32 GetFirstSpellInChain(uint32 id){return ChargeRankRoot(id);}}manager,*sSpellMgr=&manager;
struct Area52ChargeMetadata{uint32 Maximum,Recovery,Key,Category;};std::unordered_map<uint32,Area52ChargeMetadata>Area52OriginalCharges;std::unordered_map<uint32,uint32>Area52ClientChargeCategories;
@REFRESH@
@CATEGORY@
constexpr int DAY=86400,IN_MILLISECONDS=1000,SPELLMOD_COOLDOWN=1,CHEAT_COOLDOWN=1,CHEAT_SPELLCHARGES=2;
uint64 clockMs=100000;namespace GameTime{auto GetSystemTime(){return std::chrono::system_clock::time_point(Milliseconds(clockMs));}}
struct Spell{};struct Setting{uint32 value=0;};
struct Player{std::map<std::string,std::vector<Setting>>m_charSettingsMap;bool cooldownCheat=false,chargeCheat=false;int modifier=0;unsigned packets=0;bool HasAura(uint32)const{return false;}bool GetCommandStatus(int flag)const{return flag==1?cooldownCheat:chargeCheat;}void ApplySpellMod(uint32,int,int32&value,Spell*){value+=modifier;}void UpdatePlayerSetting(std::string const&name,uint32 index,uint32 value){auto&rows=m_charSettingsMap[name];rows.resize(5);rows[index].value=value;}void SendSpellChargeState(uint32){++packets;}SpellChargeState GetSpellCharges(SpellInfo const*)const;void StoreSpellCharges(SpellInfo const*,SpellChargeState const&);void ConsumeSpellCharge(SpellInfo const*,Spell*);};
namespace AscensionFreePick{bool Applies(Player*){return true;}}
struct Scripts{unsigned events=0;void OnPlayerSpellChargeConsumed(Player*,SpellInfo const*,Spell*,uint32,uint64){++events;}}scripts,*sScriptMgr=&scripts;
@GET@
@STORE@
@CONSUME@
int main(){
 @ROOTS@
 auto const&table=ClientSpellCharges();assert(!table.contains(100)&&table.at(6178).Maximum==2&&table.at(6178).RecoveryMs==16000&&table.at(6178).Category==9&&table.at(11578).Category==9);
 for(uint32 id:{100u,6178u,11578u}){manager.rows[id].Id=id;ApplyClientSpellCharges(&manager.rows[id]);assert(manager.rows[id].MaxCharges==0);}
 RefreshArea52SpellCharges({100,6178,11578});assert(manager.rows[100].MaxCharges==0);for(uint32 id:{6178u,11578u}){auto const&info=manager.rows[id];assert(info.MaxCharges==2&&info.ChargeRecoveryTime==16000&&info.ChargeRecoveryKey==100&&GetClientSpellChargeCategory(&info)==9);}
 auto const*rank2=&manager.rows[6178];auto const*rank3=&manager.rows[11578];Player p;Spell cast;p.ConsumeSpellCharge(rank2,&cast);assert(p.GetSpellCharges(rank3).Available==1&&p.packets==1);clockMs+=1000;p.ConsumeSpellCharge(rank3,&cast);assert(p.GetSpellCharges(rank2).Available==0&&p.packets==2);auto saved=p.m_charSettingsMap;p.ConsumeSpellCharge(rank3,&cast);assert(p.m_charSettingsMap==saved&&p.packets==2);
 Player restored;restored.m_charSettingsMap=p.m_charSettingsMap;clockMs=115999;assert(restored.GetSpellCharges(rank3).Available==0);clockMs=116000;assert(restored.GetSpellCharges(rank2).Available==1);clockMs=131999;assert(restored.GetSpellCharges(rank3).Available==1);clockMs=132000;assert(restored.GetSpellCharges(rank3).Available==2);
 for(bool cooldown:{false,true}){Player cheat;cheat.cooldownCheat=cooldown;cheat.chargeCheat=!cooldown;cheat.ConsumeSpellCharge(rank2,&cast);assert(cheat.m_charSettingsMap.empty()&&!cheat.packets);}
 Player modified;modified.modifier=-8000;modified.ConsumeSpellCharge(rank3,&cast);assert(modified.GetSpellCharges(rank2).NextRecovery==clockMs+8000);
 RefreshArea52SpellCharges({});assert(!manager.rows[6178].MaxCharges&&!manager.rows[11578].MaxCharges);RefreshArea52SpellCharges({6178,11578});assert(manager.rows[6178].MaxCharges==2);RefreshArea52SpellCharges({6178,11578});assert(manager.rows[11578].MaxCharges==2);
 Area52MysticRealm::enabled=false;SpellInfo outside;outside.Id=6178;ApplyClientSpellCharges(&outside);assert(outside.MaxCharges==2&&outside.ChargeRecoveryKey==100);
}
""".replace('@ROOTS@',roots).replace('@DBC@',str(scope/'dbc'))
code=code.replace('struct Setting{uint32 value=0;};','struct Setting{uint32 value=0;bool operator==(Setting const&)const=default;};')
for name,value in parts.items():code=code.replace('@'+name+'@',value)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/game/Spells'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native ClientDBC reader/charge loader/ApplyClientSpellCharges/RefreshArea52SpellCharges and native Consume/Get/Store+SpellChargeState header. MountedCharge rank1nocharges/ranks2-3twocharges16secsharedroot100/category9; sequential15999/16000/31999/32000boundaries, exhaustion, settingsserialize/restore, reload/eligibilityclear, cheats/modifiers/otherrealm. Ranklookup/config/settings-storage/packet transport adapted; full cast/movement/shared-gapcooldown separate.')
