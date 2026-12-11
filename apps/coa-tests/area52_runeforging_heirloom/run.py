from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
s=(r/'src/server/game/Spells/Spell.cpp').read_text()
start=s.index('                        uint32 requiredLevel = targetItem->GetTemplate()->RequiredLevel;')
end=s.index('\n                    }',start)
block=s[start:end]
proto=(r/'src/server/game/Entities/Item/ItemTemplate.h').read_text()
start=proto.index('    [[nodiscard]] float GetItemLevelIncludingQuality(')
end=proto.index('    [[nodiscard]] uint32 GetSkill()',start)
method=proto[start:end]
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iterator>
using uint32=uint32_t;using uint8=uint8_t;
enum {ITEM_QUALITY_POOR,ITEM_QUALITY_NORMAL,ITEM_QUALITY_UNCOMMON,ITEM_QUALITY_RARE,
ITEM_QUALITY_EPIC,ITEM_QUALITY_LEGENDARY,ITEM_QUALITY_ARTIFACT,ITEM_QUALITY_HEIRLOOM};
constexpr uint32 ITEM_CLASS_WEAPON=2,SKILL_RUNEFORGING=776,SPELL_FAILED_LOWLEVEL=1;
struct Proto {uint32 RequiredLevel=1,ItemLevel=1,Quality=7,Class=2,ScalingStatDistribution=1;
@METHOD@
};using ItemTemplate=Proto;
struct Player {uint32 level=71;bool applies=true;uint32 GetLevel(){return level;}};
namespace AscensionFreePick {bool Applies(Player* p){return p&&p->applies;}}
struct Item {Proto proto;Player* owner;Proto const* GetTemplate(){return &proto;}Player* GetOwner(){return owner;}};
struct Distribution {uint32 MaxLevel=80;} distribution;
struct Store {Distribution const* LookupEntry(uint32 id){return id?&distribution:nullptr;}}sScalingStatDistributionStore;
struct Spell {uint32 BaseLevel=60,Id=53343;};
constexpr uint32 runes[]={53323,53331,53341,53342,53343,53344,54446,54447,62158,70164};
bool IsPartOfSkillLine(uint32 skill,uint32 id){assert(skill==776);return std::find(std::begin(runes),std::end(runes),id)!=std::end(runes);}
uint32 check(Item* targetItem,Player* player,Spell const* m_spellInfo){
@BLOCK@
return 0;}
int main(){Player p;Item item;item.owner=&p;Spell rune;
for(uint32 id:runes){rune.Id=id;rune.BaseLevel=40;assert(check(&item,&p,&rune)==0);p.level=10;assert(check(&item,&p,&rune)==1);p.level=71;}rune={};
for(uint32 level: {71u,72u,74u,80u}) {p.level=level;assert(check(&item,&p,&rune)==0);}
p.level=20;assert(check(&item,&p,&rune)==1);
p.level=80;distribution.MaxLevel=20;assert(check(&item,&p,&rune)==1);distribution.MaxLevel=80;
rune.BaseLevel=186;assert(check(&item,&p,&rune)==0);rune.BaseLevel=187;assert(check(&item,&p,&rune)==1);rune.BaseLevel=60;
item.proto.Quality=ITEM_QUALITY_RARE;assert(check(&item,&p,&rune)==1);item.proto.RequiredLevel=60;assert(check(&item,&p,&rune)==0);
item.proto.RequiredLevel=0;item.proto.ItemLevel=59;assert(check(&item,&p,&rune)==1);item.proto.ItemLevel=60;assert(check(&item,&p,&rune)==0);
item.proto={};rune.Id=1;assert(check(&item,&p,&rune)==1);rune.Id=53343;
p.applies=false;assert(check(&item,&p,&rune)==1);p.applies=true;
Player other;item.owner=&other;assert(check(&item,&p,&rune)==1);item.owner=&p;
item.proto.Class=4;assert(check(&item,&p,&rune)==1);item.proto.Class=2;
item.proto.ScalingStatDistribution=0;assert(check(&item,&p,&rune)==0);
}
'''.replace('@BLOCK@',block).replace('@METHOD@',method)
with tempfile.TemporaryDirectory() as d:
    p=Path(d);(p/'test.cpp').write_text(code)
    subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
assert s.count('IsPartOfSkillLine(SKILL_RUNEFORGING, m_spellInfo->Id)')==1
print('PASS extracted native enchant gate and native heirloom item-level formula: thresholds, cap, ownership, ordinary items, other spells and realm isolation')
