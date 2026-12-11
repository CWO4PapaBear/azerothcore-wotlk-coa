from pathlib import Path
import hashlib,os,subprocess,tempfile
p=Path(os.environ.get('WALLET_RUNTIME_STAGE',Path(__file__).resolve().parent))
source=p/'source/src/server/coa' if 'WALLET_RUNTIME_STAGE' in os.environ else Path(__file__).resolve().parents[3]/'src/server/coa'
script=(source/'Area52WalletScripts.cpp').read_text()
world=script[script.index('class Area52WalletWorld final'):script.index('class Area52WalletPlayer final')]
pending=(source/'Area52WalletPending.cpp').read_text()
pending=pending[pending.index('bool InitializePending('):pending.index('bool ResolvePending(')]
gates=[]
for filename,function,name,result in [('Area52WalletSettlement.cpp','PrepareSettlementInternal','SettlementGate','CheckoutResult'),('Area52WalletNativeCurrency.cpp','ResetAll','ResetGate','QueueResult'),('Area52WalletNativeCurrency.cpp','AwardWeeklyArenaPoints','WeeklyGate','QueueResult')]:
    text=(source/filename).read_text();start=text.index('    if (!RuntimeReady())',text.index(function));end=text.index('        return '+result+'::Legacy;',start)+len('        return '+result+'::Legacy;')
    gates.append(result+' '+name+'(){\n'+text[start:end]+'\nreturn '+result+'::Ready;}\n')
with tempfile.TemporaryDirectory(prefix='area52-wallet-runtime-')as directory:
    temp=Path(directory)
    for name in ('Area52WalletRuntime.cpp','Area52WalletRuntime.h'):(temp/name).write_bytes((source/name).read_bytes())
    (temp/'adapter.h').write_bytes((p/'adapter.h').read_bytes())
    for name in ('AscensionFreePick.h','Config.h','DatabaseEnv.h','QueryResult.h','Realm.h','World.h','Log.h'):
        (temp/name).write_text('#pragma once\n#include "adapter.h"\n')
    (temp/'test.cpp').write_text('#include "adapter.h"\n#include "Area52WalletRuntime.h"\n'+world+'namespace Area52::Wallet{\n'+pending+''.join(gates)+'}\n'+(p/'tests.cpp').read_text())
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(temp),str(temp/'Area52WalletRuntime.cpp'),str(temp/'test.cpp'),'-o',str(temp/'test')],check=True)
    subprocess.run([str(temp/'test')],check=True)
print('PASS actual runtime guard + world startup/reload + pending login initialization + extracted settlement/reset/weekly entry guards. Guard tests stop before mutation bodies; database/config and catalog loader are adapters.')
print('Runtime source SHA256:',hashlib.sha256((source/'Area52WalletRuntime.cpp').read_bytes()).hexdigest())
