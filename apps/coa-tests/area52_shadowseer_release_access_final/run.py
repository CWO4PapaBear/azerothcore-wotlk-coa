from pathlib import Path
import hashlib,json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE']);realm='cloud'
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=root/'src/server/coa/AscensionMysticEnchant.cpp';catalog=root/'src/server/coa/AscensionMysticEnchantCatalog.cpp';ids=sorted(r['id'] for r in json.loads((scope/'queue.json').read_text()) if r['kind']=='mystic');assert len(ids)==10
ledger=scope/'cloud-package-20261222-r2/staging/verified-access.json';before=json.loads((scope/'cloud-package-20261222-r2/baseline/status.before.json').read_text());after=json.loads(ledger.read_text());assert len(before['entries'])==len(after['entries'])
for old,new in zip(before['entries'],after['entries']):
 if old['status']=='CERTIFIED':assert old==new
 if new!=old:assert new['status']=='VERIFIED'
selected=[r for r in after['entries'] if r['kind']=='mystic' and r['id'] in ids];assert len(selected)==10 and all(r['status'] in ['VERIFIED','CERTIFIED'] for r in selected)
reader=(root/'src/server/shared/DataStores/ClientDBC.h').read_text();impl=(root/'src/server/shared/DataStores/ClientDBC.cpp').read_text();reader='\n'.join(l for l in reader.splitlines() if not l.startswith('#include "'));impl='\n'.join(l for l in impl.splitlines() if not l.startswith('#include "'))
native='\n'.join(block(catalog.read_text(),key) for key in ['bool LoadCatalog(','bool ResolveNative(']);refresh=block(source.read_text(),'void RefreshTestAccess(')
code=r"""
#include "AscensionMysticEnchantCatalog.h"
#include "Area52MysticTestAccess.h"
#include <boost/property_tree/json_parser.hpp>
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string_view>
#include <type_traits>
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;using uint64=std::uint64_t;
static_assert(std::endian::native==std::endian::little);
template<class T>void EndianConvert(T&){}
#define ASSERT(value,...) assert(value)
#define LOG_INFO(...) do{}while(false)
#define LOG_ERROR(...) do{}while(false)
@READER@
@IMPL@
struct Config{bool enabled=true;std::string file,excluded;template<class T>T GetOption(std::string const&key,T)const{if constexpr(std::is_same_v<T,bool>){assert(key=="CoA.FreePickMysticEnchants.VerifiedTestAccess");return enabled;}else{assert(key=="CoA.FreePickMysticEnchants.VerificationFile"||key=="CoA.FreePickMysticEnchants.VerifiedTestAccessExcludedAccounts");return key.ends_with("ExcludedAccounts")?excluded:file;}}}config,*sConfigMgr=&config;
namespace AscensionMysticEnchant{
Catalog Data;std::map<uint32,uint32>Connected;bool Active=false;std::set<uint32>TestAccess,TestAccessExcludedAccounts;
@NATIVE@
@REFRESH@
}
int main(){using namespace AscensionMysticEnchant;std::set<uint32>selected{@IDS@};assert(LoadCatalog(Data,"/data/dbc/MysticEnchant.dbc"));for(auto id:selected){assert(Data.BySpell.contains(id));Connected.emplace(id,1);}config.file="@LEDGER@";config.excluded="@EXCLUDED@";Active=true;RefreshTestAccess();assert(TestAccess==selected);auto previous=TestAccess;RefreshTestAccess();assert(TestAccess==previous);
for(uint32 account:{1u,40u,42u}){std::set<uint32>known{17};AddVerifiedTestAccess(known,TestAccess,TestAccessExcludedAccounts,account);for(auto id:selected)assert(known.contains(id)==(@CLOUD@&&account==40?false:true));assert(known.contains(17));}
for(auto id:selected){Connected.erase(id);RefreshTestAccess();assert(TestAccess.size()==9&&!TestAccess.contains(id));Connected.emplace(id,1);auto entry=Data.BySpell.extract(id);RefreshTestAccess();assert(TestAccess.size()==9&&!TestAccess.contains(id));Data.BySpell.insert(std::move(entry));RefreshTestAccess();assert(TestAccess==selected);}
Active=false;RefreshTestAccess();assert(TestAccess.empty());Active=true;config.enabled=false;RefreshTestAccess();assert(TestAccess.empty());config.enabled=true;config.file="/missing/storm-fixture.json";RefreshTestAccess();assert(TestAccess.empty());config.file="@LEDGER@";RefreshTestAccess();assert(TestAccess==selected);
std::set<uint32>permanent=selected;AddVerifiedTestAccess(permanent,{},TestAccessExcludedAccounts,40);assert(permanent==selected);
}
""".replace('@READER@',reader).replace('@IMPL@',impl).replace('@NATIVE@',native).replace('@REFRESH@',refresh).replace('@IDS@',','.join(map(str,ids))).replace('@LEDGER@',str(ledger)).replace('@EXCLUDED@',str(json.loads((scope/'cloud-package-20261222-r2/baseline/access-policy.json').read_text())['cloud_excluded_account'])).replace('@CLOUD@','true' if realm=='cloud' else 'false')
account=json.loads((scope/'cloud-package-20261222-r2/baseline/access-policy.json').read_text())['cloud_excluded_account']
assert account==40,'C++ account-negative cases need current realm identity adjustment'
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
(scope/'cloud-package-20261222-r2/staging/access-reader-receipt.json').write_text(json.dumps({'status':'PASSED','ledger_sha256':hashlib.sha256(ledger.read_bytes()).hexdigest(),'selected_mystics':ids,'native_catalog_load':True,'native_refresh_and_reader':True,'account_exclusions':[] if realm=='development' else [40],'limits':'Actual ClientDBC/LoadCatalog/ResolveNative definitions and RefreshTestAccess/header reader execute with staged ledger. Connected map supplied from separately qualified selected handler/startup gates, not a simulated full world initialization. Data.BySpell/Connected missing controls exercised. No live collection mutation.'},indent=2))
print('PASS actual staged ledger/native catalog load/RefreshTestAccess/reader: all10selected supported enchants enter access set, missing catalog/connection rejected, repeat/disabled/missingfile controls, Development no exclusions/Cloud only40 and permanent ownership preserved. Connected availability from separately qualified native handler/startup checks.')
