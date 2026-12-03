from pathlib import Path
import subprocess,tempfile,csv
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Spells/Spell.cpp').read_text();a=s.index('void Spell::TakeCastItem()');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
rows=list(csv.DictReader(Path(__file__).with_name('conjure-creation-items.tsv').open(),delimiter='\t'));assert len(rows)==22
cases=[]
for r in rows:
 slot=0 if int(r['spellid_1']) else 1;spell=int(r['spellid_1' if slot==0 else 'spellid_2']);charges=int(r['spellcharges_1' if slot==0 else 'spellcharges_2']);assert charges in (-1,-3) and int(r['stackable']) in (1,20)
 cases.append(f'Check({slot},{spell},{charges},{r['stackable']});')
code=r'''
#include <cassert>
#include <cstdint>
#include <string>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int MAX_ITEM_PROTO_SPELLS=5,ITEM_CHANGED=1,TRIGGERED_IGNORE_CAST_ITEM=1;
#define LOG_ERROR(...) ((void)0)
struct Guid{bool cleared=false;std::string ToString(){return "fixture";}void Clear(){cleared=true;}};
struct ItemTemplate{struct ItemSpell{int SpellId=0,SpellCharges=0;};ItemSpell Spells[5];int Stackable=1;};
struct Unit;struct Item{ItemTemplate* proto=nullptr;int charges[5]={},changes=0;Guid guid;ItemTemplate const* GetTemplate(){return proto;}Guid GetGUID(){return guid;}int GetSpellCharges(int i){return charges[i];}void SetSpellCharges(int i,int v){charges[i]=v;}void SetState(int,Unit*){++changes;}};
struct Unit{bool player=true;int destroyed=0;bool IsPlayer(){return player;}Unit* ToPlayer(){return this;}void DestroyItemCount(Item*,uint32& count,bool){destroyed+=count;}};
struct Targets{Item* item=nullptr;Item* GetItemTarget(){return item;}void SetItemTarget(Item* p){item=p;}};
struct Spell{Item* m_CastItem=nullptr;Unit* m_caster;Targets m_targets;Guid m_castItemGUID;bool ignore=false;bool HasTriggeredCastFlag(int){return ignore;}void TakeCastItem();};
@FUNC@
void Check(int slot,int id,int charge,int stack){ItemTemplate proto;proto.Stackable=stack;proto.Spells[slot]={id,charge};Item item;item.proto=&proto;item.charges[slot]=charge;Unit caster;Spell spell;spell.m_CastItem=&item;spell.m_caster=&caster;spell.m_targets.item=&item;
 spell.ignore=true;spell.TakeCastItem();assert(item.charges[slot]==charge&&caster.destroyed==0);spell.ignore=false;
 caster.player=false;spell.TakeCastItem();assert(item.charges[slot]==charge&&caster.destroyed==0);caster.player=true;
 for(int n=0;n<-charge;++n){spell.TakeCastItem();assert(item.charges[slot]==(stack==1?charge+n+1:charge));assert(caster.destroyed==(n==-charge-1?1:0));}
 assert(spell.m_CastItem==nullptr&&spell.m_targets.item==nullptr&&spell.m_castItemGUID.cleared);spell.TakeCastItem();assert(caster.destroyed==1);
}
int main(){@CASES@}
'''.replace('@FUNC@',s[a:b]).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native TakeCastItem for22 actual item templates: nine Water stacks consume one item without changing stack charge metadata, six Mana Gems3charges in slot2, seven Soulstones1charge in slot1, correct final deletion/pointer cleanup, triggered/nonplayer exclusions. Conjuration/bag/unique/category cooldown, actual mana/soul effects and persistence remain separate.')
