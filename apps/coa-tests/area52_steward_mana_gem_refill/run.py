from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Spell.cpp').read_text();effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
a=s.index('            case SPELL_EFFECT_CREATE_ITEM:',s.index('SpellCastResult Spell::CheckItems('));b=s.index('            case SPELL_EFFECT_CREATE_RANDOM_ITEM:',a);create=s[a:b]
a=s.index('            case SPELL_EFFECT_CREATE_MANA_GEM:',b);b=s.index('            default:',a);recharge=s[a:b]
a=effects.index('void Spell::EffectRechargeManaGem(');b=effects.index('{',a)+1;n=1
while n:n+=(effects[b]=='{')-(effects[b]=='}');b+=1
native=effects[a:b]
rows=json.loads(Path(__file__).with_name('rank-chains.json').read_text());gems=next(r['chain'] for r in rows if r['name']=='Conjure Mana Gem');helpers=json.loads(Path(__file__).with_name('mana-gem-helpers.json').read_text());cases=[]
for gem in gems:
 r=gem['data']['record'];child=r[81]+1;helper=helpers[str(child)]['record'];assert helper[71]==66 and helper[107]==r[107] and r[208]==3 and r[209]&0x40000000
 cases.append(f'Run({r[0]},{r[107]},{child});')
code=r'''
#include <algorithm>
#include <cassert>
#include <cstddef>
#include <cstdint>
#include <vector>
using uint32=std::uint32_t;using SpellEffIndex=int;using InventoryResult=int;using ItemPosCountVec=std::vector<int>;
constexpr int SPELL_EFFECT_CREATE_ITEM=24,SPELL_EFFECT_CREATE_ITEM_2=157,SPELL_EFFECT_CREATE_MANA_GEM=66,SPELL_EFFECT_HANDLE_HIT_TARGET=1,EFFECT_0=0,EFFECT_1=1,MAX_ITEM_PROTO_SPELLS=5,ITEM_CHANGED=1,EQUIP_ERR_ITEM_NOT_FOUND=1,EQUIP_ERR_INVENTORY_FULL=2,EQUIP_ERR_OK=0,SPELL_FAILED_DONT_REPORT=3,SPELL_FAILED_ITEM_NOT_FOUND=4,SPELL_FAILED_TOO_MANY_OF_ITEM=5,SPELL_FAILED_ITEM_AT_MAX_CHARGES=6,NULL_BAG=0,NULL_SLOT=0,SPELLFAMILY_MAGE=3;
struct Player;using Unit=Player;struct Spell;
struct ItemTemplate{uint32 ItemLimitCategory=4;struct Slot{int SpellCharges=0;}Spells[5];uint32 GetMaxStackSize()const{return 1;}};
struct Item{int charges[5]{},writes=0;int GetSpellCharges(int i){return charges[i];}void SetSpellCharges(int i,int n){charges[i]=n;}void SetState(int,Player*){++writes;}};
struct Manager{uint32 itemId=0;ItemTemplate item;ItemTemplate const* GetItemTemplate(uint32 id){return id==itemId?&item:nullptr;}}manager;Manager* sObjectMgr=&manager;
struct Info{uint32 Id=0,SpellFamilyName=3,SpellFamilyFlags[3]{0x40000000,0,0};struct EffectData{uint32 Effect=0,ItemType=0;int value=1;int CalcValue()const{return value;}}Effects[3];};
struct Player{bool has=true;uint32 itemId=0,casts=0,castId=0;InventoryResult result=EQUIP_ERR_INVENTORY_FULL;Item item;Spell* recharge=nullptr;bool IsPlayer(){return true;}Player* ToPlayer(){return this;}int GetFreeInventorySpace(){return 1;}void SendEquipError(int,void*,void*,uint32=0){}InventoryResult CanStoreNewItem(int,int,ItemPosCountVec&,uint32,uint32){return result;}bool HasItemCount(uint32 id){return has&&id==itemId;}Item* GetItemByEntry(uint32 id){return HasItemCount(id)?&item:nullptr;}void CastSpell(Player*,uint32,bool);};
struct Targets{Player* target=nullptr;Player* GetUnitTarget(){return target;}};
struct Spell{Player* unitTarget;Player* m_caster;Info const* m_spellInfo;Targets m_targets{};int effectHandleMode=1;bool triggered=false;bool IsTriggered(){return triggered;}int Check(){Player* player=m_caster;int i=0;switch(m_spellInfo->Effects[i].Effect){@CHECK@default:break;}return 0;}void EffectRechargeManaGem(SpellEffIndex);};
void Player::CastSpell(Player* target,uint32 id,bool trigger){assert(target==this&&!trigger);++casts;castId=id;assert(recharge&&recharge->m_spellInfo->Id==id);if(recharge->Check()==0)recharge->EffectRechargeManaGem(0);}
@RECHARGE@
void Run(uint32 parent,uint32 item,uint32 helper){manager.itemId=item;manager.item.Spells[1].SpellCharges=-3;Info creation,refill;creation.Id=parent;creation.Effects[0].Effect=24;creation.Effects[0].ItemType=item;creation.Effects[1].value=helper;refill.Id=helper;refill.Effects[0].Effect=66;refill.Effects[0].ItemType=item;Player p;p.itemId=item;p.item.charges[1]=-1;Spell r{&p,&p,&refill},c{&p,&p,&creation};p.recharge=&r;assert(c.Check()==SPELL_FAILED_DONT_REPORT);assert(p.casts==1&&p.castId==helper&&p.item.charges[1]==-3&&p.item.writes==1);assert(r.Check()==SPELL_FAILED_ITEM_AT_MAX_CHARGES);p.has=false;assert(c.Check()==SPELL_FAILED_DONT_REPORT&&p.casts==1);p.has=true;creation.SpellFamilyName=0;assert(c.Check()==SPELL_FAILED_TOO_MANY_OF_ITEM&&p.casts==1);creation.SpellFamilyName=3;p.result=EQUIP_ERR_OK;p.has=false;assert(c.Check()==0&&p.casts==1);r.unitTarget=nullptr;r.EffectRechargeManaGem(0);assert(p.item.writes==1);}
int main(){@CASES@}
'''.replace('@CHECK@',create+recharge).replace('@RECHARGE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS6 exact ManaGem ranks: actual native CheckItems create/unique fallback casts correct BasePoints+1 recharge helper, native recharge admission rejects fullcharges, full EffectRechargeManaGem restores allslots to template and markschanged; missingitem/wrongfamily/freshcreation/nulltarget guards. Inventory API adapter; no production repair needed.')
