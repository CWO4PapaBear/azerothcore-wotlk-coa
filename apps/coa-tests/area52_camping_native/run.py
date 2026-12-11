from pathlib import Path
import json,os,re,subprocess,tempfile
r=Path(__file__).resolve().parents[3];task=Path(os.environ['CAMPING_TASK'])
s=(r/'modules/mod-coa-camping/src/CoACamping.cpp').read_text()
def block(text,marker):
    start=text.index(marker);a=text.index('{',start);n=1;i=a+1
    while n:
        n+=(text[i]=='{')-(text[i]=='}');i+=1
    return text[start:i]
settings=block(s,'struct CampingSettings')+';\nCampingSettings Settings;\n'
startup=block(s,'void OnBeforeWorldInitialized()').replace(' override','')
spells=json.loads((task/'spell-mappings.json').read_text())
prefix=r'''
#include <cassert>
#include <cmath>
#include <cstdint>
#include <map>
#include <set>
#include <string>
#include <tuple>
#include <vector>
#include <stdexcept>
#include "CoACampingMapping.h"
using namespace CoACamping;
using uint8=uint8_t;using uint32=uint32_t;using int32=int32_t;
constexpr int EFFECT_0=0,EFFECT_1=1,GAMEOBJECT_TYPE_SPELL_FOCUS=8,GAMEOBJECT_TYPE_GOOBER=10,GAMEOBJECT_TYPE_GENERIC=5,GAMEOBJECT_TYPE_CHAIR=7;
constexpr int UNIT_NPC_FLAG_VENDOR=128,UNIT_NPC_FLAG_REPAIR=4096,WORLD_TRIGGER=12999,SPELL_EFFECT_TRANS_DOOR=50,SPELL_EFFECT_APPLY_AURA=6,SPELL_AURA_MOD_STAT=29,STAT_INTELLECT=3,STAT_SPIRIT=4,SPELL_AURA_MOD_WEAPON_CRIT_PERCENT=52,SPELL_AURA_MOD_SPELL_CRIT_CHANCE=57;
constexpr float INTERACTION_DISTANCE=5;
#define LOG_INFO(...) ((void)0)
struct Config {bool enabled=false;template<class T>T GetOption(char const* k,T fallback){return std::string(k)=="CoACamping.Enable"?T(enabled):fallback;}} config;auto sConfigMgr=&config;
std::set<uint32> ReadAllowlist(char const* k,char const*){return std::string(k)=="CoACamping.AllowedMaps"?std::set<uint32>{0,1,530,571}:std::set<uint32>{};}
void RequireMapping(bool ok,char const* m){if(!ok)throw std::runtime_error(m);}
struct Store {bool ready=false;struct Row {bool Instanceable(){return false;}} row;Row* LookupEntry(uint32){return ready?&row:nullptr;}} sMapStore,sAreaTableStore,sGameObjectDisplayInfoStore,sCreatureDisplayInfoStore,sSkillLineStore;
struct GameObjectTemplate {uint32 type,displayId;std::string name;struct {int slots=1,height=1;} chair;};
struct CreatureTemplate {std::string Name;uint32 faction,npcflag;struct Model {uint32 CreatureDisplayID;};std::vector<Model> Models;};
struct VendorItemData {struct Item {uint32 maxcount=0,incrtime=0;};std::map<uint32,Item> items;size_t GetItemCount()const{return items.size();}Item const* FindItemCostPair(uint32 i,int)const{auto p=items.find(i);return p==items.end()?nullptr:&p->second;}};
struct Objects {std::map<uint32,GameObjectTemplate> go;std::map<uint32,CreatureTemplate> npc;std::map<uint32,VendorItemData> vendors;bool items=false;GameObjectTemplate const* GetGameObjectTemplate(uint32 i){auto p=go.find(i);return p==go.end()?nullptr:&p->second;}CreatureTemplate const* GetCreatureTemplate(uint32 i){auto p=npc.find(i);return p==npc.end()?nullptr:&p->second;}VendorItemData const* GetNpcVendorItemList(uint32 i){auto p=vendors.find(i);return p==vendors.end()?nullptr:&p->second;}bool GetItemTemplate(uint32){return items;}} objects;auto sObjectMgr=&objects;
struct SpellInfo {struct Effect {int Effect=0,ApplyAuraName=0,MiscValue=0;} Effects[3];int EquippedItemClass=-1;};
struct Spells {std::map<uint32,SpellInfo> rows;SpellInfo const* GetSpellInfo(uint32 i){auto p=rows.find(i);return p==rows.end()?nullptr:&p->second;}} spellStore;auto sSpellMgr=&spellStore;
'''
main='int main(){OnBeforeWorldInitialized();assert(!Settings.Enabled);config.enabled=true;bool rejected=false;try{OnBeforeWorldInitialized();}catch(...){rejected=true;}assert(rejected);\n'
main+='sMapStore.ready=sAreaTableStore.ready=sGameObjectDisplayInfoStore.ready=sCreatureDisplayInfoStore.ready=sSkillLineStore.ready=true;objects.items=true;\n'
for ident,typ,display,name in [(29784,8,192,'Basic Campfire'),(1999800,10,345,'Campsite Supplies'),(1999801,5,100,'Incense Candle'),(1999802,5,7194,'Camp Tent'),(1999803,7,39,'Camp Chair'),(1999804,5,5771,'Alliance Camp Banner'),(1999805,5,5773,'Horde Camp Banner')]:
    main+=f'objects.go.emplace({ident},GameObjectTemplate{{{typ},{display},"{name}"}});\n'
main+='objects.npc.emplace(12999,CreatureTemplate{"World Invisible Trigger",0,0,{}});\n'
for ident,name,flags in [(1999820,'Camp Reagent Bot',128),(1999821,'Camp Repair Bot',4224)]:
    main+=f'objects.npc.emplace({ident},CreatureTemplate{{"{name}",190,{flags},{{{{14379}}}}}});for(auto item:VendorItems)objects.vendors[{ident}].items[item]={{}};\n'
for ident,row in spells.items():
    for i in range(3):main+=f'spellStore.rows[{ident}].Effects[{i}]={{{row[f"Effect[{i}]"]},{row[f"EffectApplyAuraName[{i}]"]},{row[f"EffectMiscValue[{i}]"]}}};\n'
    main+=f'spellStore.rows[{ident}].EquippedItemClass={row["EquippedItemClass"]};\n'
main+='OnBeforeWorldInitialized();OnBeforeWorldInitialized();assert(Settings.Capacity==5&&Settings.AllowSoloContributions&&Settings.RestSeconds==60&&Settings.TentRestSeconds==30);spellStore.rows[34833].Effects[1].ApplyAuraName=0;rejected=false;try{OnBeforeWorldInitialized();}catch(...){rejected=true;}assert(rejected);}\n'
with tempfile.TemporaryDirectory() as d:
    p=Path(d);(p/'test.cpp').write_text(prefix+settings+startup+main)
    subprocess.run(['g++','-std=c++20','-I'+str(r/'modules/mod-coa-camping/src'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
world=(r/'src/server/game/World/World.cpp').read_text()
assert world.index('LoadSpellInfoStore()')<world.index('OnBeforeWorldInitialized()')
assert world.index('LoadGameObjectTemplates()')<world.index('OnBeforeWorldInitialized()')
assert world.index('LoadVendors()')<world.index('OnBeforeWorldInitialized()')
assert 'reward == CritSpell ? uint8(3) : RewardEffectMask' in s
assert 'index < (reward == CritSpell ? 2 : 1)' in s
reward=block(s,'void RewardAura(')
reward_prefix=r'''
#include <cassert>
#include <cstdint>
#include <map>
#include "CoACampingMapping.h"
using namespace CoACamping;
using uint8=uint8_t;using uint32=uint32_t;using uint64=uint64_t;using int32=int32_t;
constexpr int EFFECT_0=0,IN_MILLISECONDS=1000;
struct {int BenefitSeconds=3600;} Settings;
struct Guid {uint64 GetRawValue(){return 9001;}};
struct AuraEffect {int amount=99;void ChangeAmount(int n){amount=n;}};
struct Aura {uint8 mask=0;AuraEffect effects[3];int duration=0,maximum=0;bool removed=false;bool IsRemoved(){return removed;}Guid GetCasterGUID(){return {};}AuraEffect* GetEffect(int i){return mask&(1<<i)?&effects[i]:nullptr;}void SetMaxDuration(int n){maximum=n;}void SetDuration(int n){duration=n;}};
struct Application {Aura* aura;Aura* GetBase(){return aura;}};
struct Player;
struct Creature {Aura result;int calls=0;Aura* AddAura(int,uint8 m,Player*){++calls;result.mask=m;return &result;}} caster;
struct Map {Creature* GetCreature(int){return &caster;}} map;
struct Player {std::map<uint32,Application*> auras;Aura* existing=nullptr;int writes=0;auto const& GetAppliedAuras(){return auras;}Map* FindMap(){return &map;}};
struct Camp {int RewardCaster=1;};
struct Spells {int GetSpellInfo(uint32 i){return i;}} spells;auto sSpellMgr=&spells;
Aura* CampingAura(Player* p,uint32){return p->existing;}
bool EquivalentReward(uint32 s,uint32 r){return s==r;}
uint32 CasterSetting(uint32 r){return r==CritSpell?8:2;}
void WriteSettingPair(Player* p,uint32,uint64){++p->writes;}
'''
reward_main=r'''
int main(){Player p;Camp camp;RewardAura(&p,camp,CritSpell,2);assert(caster.calls==1&&caster.result.mask==3);assert(caster.result.effects[0].amount==2&&caster.result.effects[1].amount==2);assert(caster.result.duration==3600000&&p.writes==1);p.existing=&caster.result;RewardAura(&p,camp,CritSpell,2);assert(caster.calls==1);p.existing=nullptr;Aura other;Application app{&other};p.auras[CritSpell]=&app;RewardAura(&p,camp,CritSpell,2);assert(caster.calls==1);p.auras.clear();RewardAura(&p,camp,RewardSpell,2);assert(caster.result.mask==1&&caster.calls==2);}
'''
with tempfile.TemporaryDirectory() as d:
    p=Path(d);(p/'test.cpp').write_text(reward_prefix+reward+reward_main)
    subprocess.run(['g++','-std=c++20','-I'+str(r/'modules/mod-coa-camping/src'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
auras=(r/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
weapon=block(auras,'void AuraEffect::HandleAuraModWeaponCritPercent(')
assert 'UpdateAllWeaponDependentCritAuras()' in weapon
player=(r/'src/server/game/Entities/Player/Player.cpp').read_text()
crit=block(player,'void Player::UpdateAllWeaponDependentCritAuras()')
with tempfile.TemporaryDirectory() as d:
    p=Path(d)
    (p/'test.cpp').write_text('#include <cassert>\nusing uint8=unsigned char;enum WeaponAttackType{BASE_ATTACK,OFF_ATTACK,RANGED_ATTACK,MAX_ATTACK};struct Player{int seen[3]={};void UpdateWeaponDependentCritAuras(WeaponAttackType i){++seen[i];}void UpdateAllWeaponDependentCritAuras();};\n'+crit+'\nint main(){Player p;p.UpdateAllWeaponDependentCritAuras();for(int n:p.seen)assert(n==1);}')
    subprocess.run(['g++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
item=(r/'src/server/game/Handlers/ItemHandler.cpp').read_text()
assert 'if (pProto->SellPrice > 0)' in item and 'queryData << pProto->SellPrice' in item
assert re.search(r'else\s+_player->SendSellError\(SELL_ERR_CANT_SELL_ITEM',item)
assert 'proto.Quality != ITEM_QUALITY_HEIRLOOM' in (r/'src/server/coa/AscensionItemLadder.cpp').read_text()
print('PASS production startup body: disabled, cold unready rejection, effective Development spell records, repeated ready startup, wrong crit mapping rejection; startup order, crit handler and item-query/sell paths checked. Rendering/gameplay session not exercised.')
