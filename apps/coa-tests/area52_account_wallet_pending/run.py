from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import tempfile

p = Path(os.environ.get('PENDING_TEST_STAGE', Path(__file__).resolve().parent))
staging = 'PENDING_TEST_STAGE' in os.environ
root = Path('/home/dml/builds/area52-account-wallet-development-20261210') if staging else Path(__file__).resolve().parents[3]
pending = root / 'src/server/coa'
reserve = root
inputs = {}
with tempfile.TemporaryDirectory(prefix='area52-pending-adapter-') as directory:
    target = Path(directory)
    for name in ('Area52WalletBoundReserveDatabase.h', 'Area52WalletNativeCurrency.h', 'Area52WalletReserveSequence.h', 'Area52WalletAmount.h', 'Area52WalletConsolidation.h', 'Area52WalletOperation.h',
                 'Area52WalletDatabase.h', 'Area52WalletSnapshot.h', 'Area52WalletCurrencyCatalog.h'):
        inputs[name] = root / 'src/server/coa' / name
    for name in ('Area52WalletPending.cpp', 'Area52WalletPending.h'):
        inputs[name] = pending / name
    inputs['Transaction.h'] = root / 'src/server/database/Database/Transaction.h'
    for name in ('Area52WalletSettlement.h', 'Area52WalletCheckout.h'):
        inputs[name] = reserve / 'src/server/coa' / name
    inputs['Area52WalletBoundReserve.h'] = root / 'src/server/coa/Area52WalletBoundReserve.h'
    inputs['adapter.h'] = p / 'adapter.h'
    inputs['tests.cpp'] = p / 'tests.cpp'
    hashes = {}
    for name, file in inputs.items():
        data = file.read_bytes()
        (target / name).write_bytes(data)
        hashes[str(file)] = hashlib.sha256(data).hexdigest()
    stubs = {
        'ObjectGuid.h': '#pragma once\n#include <cstdint>\nusing ObjectGuid = std::uint64_t;\n',
        'DatabaseEnvFwd.h': '''#pragma once
#include <future>
#include <memory>
class CharacterDatabaseConnection;
template<class T> class Transaction;
template<class T> class PreparedStatement;
using CharacterDatabaseTransaction = std::shared_ptr<Transaction<CharacterDatabaseConnection>>;
using TransactionFuture = std::future<bool>;
using TransactionPromise = std::promise<bool>;
''',
        'Define.h': '#pragma once\n#define AC_DATABASE_API\n',
        'SQLOperation.h': '''#pragma once
#include <string>
class PreparedStatementBase {};
using SQLElementData = std::string;
class SQLOperation { public: virtual ~SQLOperation()=default; protected: virtual bool Execute() { return true; } };
''',
        'StringFormat.h': '''#pragma once
#include <string>
#include <string_view>
namespace Acore { template<class... T> std::string StringFormat(std::string_view text,T&&...) { return std::string(text); } }
''',
    }
    for name in ('AscensionFreePick.h', 'Config.h', 'DatabaseEnv.h', 'QueryResult.h', 'Player.h', 'Realm.h',
                 'World.h', 'WorldSession.h', 'WorldSessionMgr.h', 'Area52WalletRuntime.h'):
        stubs[name] = '#pragma once\n#include "adapter.h"\n'
    for name, text in stubs.items():
        (target / name).write_text(text)
    if staging:
        (p / 'tested-inputs.json').write_text(json.dumps(hashes, indent=2) + '\n')
    print('Tested input hashes:', json.dumps(hashes, sort_keys=True), flush=True)
    subprocess.run(['c++', '-std=c++20', '-O0', '-pthread', '-Wall', '-Wextra', '-I', str(target),
        str(target / 'Area52WalletPending.cpp'), str(target / 'tests.cpp'), '-o', str(target / 'test')], check=True)
    subprocess.run([str(target / 'test')], check=True, timeout=45)

print('Adapter limits: transaction SQL/worker and Player save are fakes; actual pending C++ and native inline '
      'observer/planner execute. No inventory materialization API exists in the Player adapter. Ordered physical '
      'steps use the actual planner; DB and Player save remain adapter boundaries.')


print('Runtime mode is an explicit caller boundary fixture here; actual startup/reload behavior is qualified separately by area52_account_wallet_runtime.')
