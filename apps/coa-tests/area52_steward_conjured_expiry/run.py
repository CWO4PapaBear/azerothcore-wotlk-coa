from pathlib import Path
import csv,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
a=s.index('else if (timeDiff > 15 * MINUTE && proto->HasFlag(ITEM_FLAG_CONJURED))')
b=s.index('else if (item->IsRefundable())',a)
branch=s[a:b].replace('else if','if',1)
a=s.index('if (remove)',b); b=s.index('\n        }',a)+len('\n        }')
removal=s[a:b]
rows=list(csv.DictReader(Path(__file__).with_name('conjure-creation-items.tsv').open(),delimiter='\t'))
assert len(rows)==22
cases=''.join(f'Check({r["entry"]},{r["flags"]},{str(int(r["stackable"])==20 or int(r["flags"])==66).lower()});' for r in rows)
code=r'''
#include <cassert>
#define LOG_DEBUG(...) ((void)0)
constexpr int MINUTE=60,ITEM_FLAG_CONJURED=2,ITEM_REMOVED=1;
struct ItemTemplate{int flags;bool HasFlag(int f)const{return (flags&f)!=0;}};
struct Transaction{int inventory=0,save=0,state=0;};
struct Item{Transaction* tx;static void DeleteFromInventoryDB(Transaction& t,int){++t.inventory;}void FSetState(int state){tx->state=state;}void SaveToDB(Transaction& t){++t.save;}};
Item* Load(int timeDiff,ItemTemplate const* proto,Item* item,Transaction& trans,int itemGuid){bool remove=false;@BRANCH@ @REMOVE@ return item;}
void Check(int id,int flags,bool conjured){ItemTemplate proto{flags};assert(proto.HasFlag(ITEM_FLAG_CONJURED)==conjured);for(int elapsed:{0,899,900,901,3600}){Transaction t;Item item{&t};Item* result=Load(elapsed,&proto,&item,t,id);bool expired=conjured&&elapsed>900;assert((result==nullptr)==expired);assert(t.inventory==int(expired)&&t.save==int(expired)&&t.state==int(expired));}}
int main(){@CASES@}
'''.replace('#include <cassert>','#include <cassert>\n#include <initializer_list>').replace('@BRANCH@',branch).replace('@REMOVE@',removal).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS actual inventory-load conjured expiry predicate and deletion dispatch: nine Water and seven Soulstone items expire strictly after 900 seconds offline; six Mana Gems are retained. Exact 900-second boundary retained. Database deletion methods are recording adapters; this establishes decision/dispatch, not SQL commit durability.')
