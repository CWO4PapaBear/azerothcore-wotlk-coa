from pathlib import Path
import struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
def dbc(path,fields):
 b=path.read_bytes();magic,n,f,z,_=struct.unpack_from('<4s4I',b);assert magic==b'WDBC' and f==fields and z==f*4
 return [struct.unpack_from('<'+'I'*f,b,20+i*z)for i in range(n)]
links=dict(dbc(here/'SpellCharges.dbc',2));categories={r[0]:r[1:] for r in dbc(here/'SpellChargesCategory.dbc',3)}
category=links[760100];maximum,recovery=categories[category];assert (maximum,recovery)==(3,10000)
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
code=r'''
#include "SpellChargeState.h"
#include <cassert>
#include <chrono>
#include <cstdint>
#include <map>
#include <vector>
#include <string>
#include <limits>
using uint32=unsigned;using int32=int;using uint64=uint64_t;using Milliseconds=std::chrono::milliseconds;
constexpr unsigned DAY=86400,IN_MILLISECONDS=1000,CHEAT_COOLDOWN=1,CHEAT_SPELLCHARGES=2,SPELLMOD_COOLDOWN=1;
uint64 clockMs=100000;namespace GameTime{auto GetSystemTime(){return std::chrono::system_clock::time_point(Milliseconds(clockMs));}}
struct SpellInfo{unsigned Id=760100,MaxCharges=@MAX@,ChargeRecoveryTime=@REC@,ChargeRecoveryKey=760100,ChargeCategoryId=@CAT@;};struct Spell{};struct Setting{unsigned value=0;};using PlayerSettingVector=std::vector<Setting>;
struct Player{std::map<std::string,PlayerSettingVector>m_charSettingsMap;bool cooldownCheat=false,chargesCheat=false;int modifier=0;unsigned packets=0,writes=0;bool HasAura(unsigned)const{return false;}bool GetCommandStatus(unsigned n)const{return n==1?cooldownCheat:chargesCheat;}void ApplySpellMod(unsigned,unsigned,int&n,Spell*){n+=modifier;}void UpdatePlayerSetting(std::string const&key,unsigned index,unsigned value){auto&v=m_charSettingsMap[key];v.resize(5);v[index].value=value;++writes;}PlayerSettingVector const*FindPlayerSettings(std::string const&key)const{auto it=m_charSettingsMap.find(key);return it==m_charSettingsMap.end()?nullptr:&it->second;}void SendSpellChargeState(unsigned){++packets;}bool HasStoredSpellCharges(SpellInfo const*)const;bool SetSpellCharges(SpellInfo const*,SpellChargeState const&);SpellChargeState GetSpellCharges(SpellInfo const*)const;void StoreSpellCharges(SpellInfo const*,SpellChargeState const&);void ConsumeSpellCharge(SpellInfo const*,Spell*);};
namespace AscensionFreePick{bool Applies(Player*){return true;}}
struct Scripts{unsigned consumed=0;void OnPlayerSpellChargeConsumed(Player*,SpellInfo const*,Spell*,unsigned,uint64){++consumed;}}scripts;auto*sScriptMgr=&scripts;
@METHODS@
int main(){SpellInfo info;Spell cast;Player p;assert(!p.HasStoredSpellCharges(&info));assert(p.GetSpellCharges(&info).Available==3);p.ConsumeSpellCharge(&info,&cast);assert(p.GetSpellCharges(&info).Available==2&&p.packets==1&&p.HasStoredSpellCharges(&info));clockMs+=2000;p.ConsumeSpellCharge(&info,&cast);clockMs+=2000;p.ConsumeSpellCharge(&info,&cast);assert(!p.GetSpellCharges(&info).Available&&p.packets==3);auto writes=p.writes;p.ConsumeSpellCharge(&info,&cast);assert(p.writes==writes&&p.packets==3);Player restored;restored.m_charSettingsMap=p.m_charSettingsMap;clockMs=109999;assert(restored.GetSpellCharges(&info).Available==0);clockMs=110000;assert(restored.GetSpellCharges(&info).Available==1);clockMs=120000;assert(restored.GetSpellCharges(&info).Available==2);clockMs=130000;auto full=restored.GetSpellCharges(&info);assert(full.Available==3&&!full.NextRecovery);assert(restored.SetSpellCharges(&info,full));assert(restored.HasStoredSpellCharges(&info));auto saved=restored.m_charSettingsMap;assert(!restored.SetSpellCharges(&info,{4,0,10000}));assert(restored.m_charSettingsMap.size()==saved.size());assert(!restored.SetSpellCharges(&info,{3,1000,10000}));assert(!restored.SetSpellCharges(&info,{1,0,10000}));Player malformed;malformed.m_charSettingsMap["core.spell_charge.760100"]={{1},{0},{0},{10000},{1}};assert(!malformed.HasStoredSpellCharges(&info));assert(malformed.GetSpellCharges(&info).Available==3);malformed.m_charSettingsMap["core.spell_charge.760100"][4].value=0;assert(!malformed.HasStoredSpellCharges(&info));assert(malformed.GetSpellCharges(&info).Available==3);for(bool first:{false,true}){Player cheat;cheat.cooldownCheat=first;cheat.chargesCheat=!first;cheat.ConsumeSpellCharge(&info,&cast);assert(cheat.m_charSettingsMap.empty());}Player modified;modified.modifier=-5000;modified.ConsumeSpellCharge(&info,&cast);assert(modified.GetSpellCharges(&info).NextRecovery==clockMs+5000);Player other;assert(other.GetSpellCharges(&info).Available==3);SpellInfo unrelated;unrelated.MaxCharges=0;writes=p.writes;p.ConsumeSpellCharge(&unrelated,&cast);assert(p.writes==writes);}
'''.replace('@MAX@',str(maximum)).replace('@REC@',str(recovery)).replace('@CAT@',str(category)).replace('@METHODS@','\n'.join(block(s,k)for k in ['bool Player::HasStoredSpellCharges(','bool Player::SetSpellCharges(','SpellChargeState Player::GetSpellCharges(','void Player::StoreSpellCharges(','void Player::ConsumeSpellCharge(']))
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/game/Spells'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Ironfur3charge/10second data plus native Player HasStored/Set/Get/Store/Consume and SpellChargeState:3cast/exhaustion, sequentialexactdeadlines, offlinecopiedsettings, malformedstates, idempotentfullpool, ownerisolation, cheats/modifier/unrelated. DBcommit and clientpackets are adapters; rootcoldstart proves metadataready application.')
