from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
source=(root/'src/server/coa/Area52WalletCurrencyCatalog.cpp').read_text()
source='\n'.join(s for s in source.splitlines() if not s.startswith('#include'))
stub=r'''
#include <cassert>
#include <cstdint>
#include <memory>
#include <mutex>
#include <set>
#include <string>
#include <vector>
#include "Area52WalletConsolidation.h"
struct Field {std::uint64_t value;template<class T>T Get(){return T(value);}};
struct Rows {std::vector<Field> rows;std::size_t pos=0;Field* Fetch(){return &rows[pos];}bool NextRow(){return ++pos<rows.size();}};
struct DB {bool fail=false;std::vector<Field> rows{{0},{975001},{375250},{383080},{383081},{97751},{1297306},{888888}};
 auto Query(std::string const& sql){assert(sql.find("BagFamily & 8192")!=std::string::npos);assert(sql.find("CurrencyTypes")==std::string::npos);
 return fail?std::shared_ptr<Rows>{}:std::make_shared<Rows>(Rows{rows,0});}}WorldDatabase;
'''
tests=r'''
int main(){using namespace Area52::Wallet;
 assert(!CurrencyCatalogReady()&&!IsSharedItemCurrency(975001));
 assert(LoadCurrencyCatalog()&&CurrencyCatalogReady());
 for(auto id:{975001U,375250U,97751U,1297306U,888888U})assert(IsSharedItemCurrency(id));
 for(auto id:{0U,383080U,383081U,2447U})assert(!IsSharedItemCurrency(id));
 assert(LoadCurrencyCatalog()&&IsSharedItemCurrency(975001));
 WorldDatabase.fail=true;assert(!LoadCurrencyCatalog()&&!CurrencyCatalogReady()&&!IsSharedItemCurrency(975001));
 WorldDatabase.fail=false;WorldDatabase.rows={{0},{375250}};
 assert(LoadCurrencyCatalog()&&!IsSharedItemCurrency(975001)&&IsSharedItemCurrency(375250));
 WorldDatabase.rows={{0}};assert(LoadCurrencyCatalog()&&CurrencyCatalogReady()&&!IsSharedItemCurrency(375250));
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory);(p/'test.cpp').write_text(stub+source+tests)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS actual currency catalog loader: raw tags independent of legacy DBC, Essence exclusion, cold/unready, repeated load, stale removal and failed-read closure')
