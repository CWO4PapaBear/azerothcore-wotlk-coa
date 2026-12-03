from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Spell.cpp').read_text();a=s.index('void Spell::TakeReagents(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
rows=json.loads(Path(__file__).with_name('rank-chains.json').read_text());cases=[]
for entry in rows:
 for rank in entry['chain']:
  r=rank['data']['record'];reagents=[v if v<2**31 else v-2**32 for v in r[52:60]];counts=r[60:68]
  expected={}
  for item,count in zip(reagents,counts):
   if item>0:expected[item]=expected.get(item,0)+count
  cases.append('{Info i{{'+','.join(map(str,reagents))+'},{'+','.join(map(str,counts))+'}};Player p;Spell s{&p,&i};s.TakeReagents();assert((p.used==std::map<uint32,uint32>('+('{'+','.join('{'+str(k)+','+str(v)+'}' for k,v in expected.items())+'}')+')));}')
code=r'''
#include <cassert>
#include <cstdint>
#include <cstdlib>
#include <map>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int MAX_SPELL_REAGENTS=8,MAX_ITEM_PROTO_SPELLS=5,ITEM_FLAG_NO_REAGENT_COST=1;
struct Info{int32 Reagent[8]{};uint32 ReagentCount[8]{};};
struct ItemTemplate{bool free=false;uint32 ItemId=123;struct Slot{int SpellCharges=-1;}Spells[5];bool HasFlag(int)const{return free;}};
struct Item{ItemTemplate info;ItemTemplate const* GetTemplate(){return &info;}int GetSpellCharges(int){return 1;}};
struct Player{bool player=true,free=false;std::map<uint32,uint32> used;bool IsPlayer(){return player;}Player* ToPlayer(){return this;}bool CanNoReagentCast(Info const*){return free;}void DestroyItemCount(uint32 id,uint32 count,bool){used[id]+=count;}};
struct Targets{uint32 item=0;uint32 GetItemTargetEntry(){return item;}void SetItemTarget(void*){item=0;}};
struct Guid{bool cleared=false;void Clear(){cleared=true;}};
struct Spell{Player* m_caster;Info const* m_spellInfo;Item* m_CastItem=nullptr;Guid m_castItemGUID{};Targets m_targets{};void TakeReagents();};
@FUNCTION@
int main(){@CASES@
 Info i{{123},{2}};Player p;Spell s{&p,&i};s.TakeReagents();assert(p.used[123]==2);p.used.clear();p.free=true;s.TakeReagents();assert(p.used.empty());p.free=false;p.player=false;s.TakeReagents();assert(p.used.empty());p.player=true;Item item;item.info.free=true;s.m_CastItem=&item;s.TakeReagents();assert(p.used.empty());item.info.free=false;s.m_targets.item=123;s.TakeReagents();assert(p.used[123]==3&&!s.m_CastItem&&s.m_castItemGUID.cleared&&s.m_targets.item==0);
}
'''.replace('@FUNCTION@',s[a:b]).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native TakeReagents for43 selected chains182 rank records using pinned native DBC52/60 arrays; synthetic positive/reagent-free/nonplayer/castitem exhaustion/target cleanup controls. Inventory destruction adapter; item availability admission and SQL overrides separate.')
