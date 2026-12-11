from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'DatabaseEnvFwd.h').write_text('#pragma once\n#include <memory>\nstruct Transaction;\nusing CharacterDatabaseTransaction=std::shared_ptr<Transaction>;\n')
    (temp / 'main.cpp').write_text('''#include "Area52WalletSnapshot.h"
#include <cassert>
#include <iostream>
int main() {
    using namespace Area52::Wallet;
    std::vector<std::string> messages{"preserved"};
    assert(!SnapshotMessages("bad|token",{}, {},messages));
    assert(messages.size()==1 && messages[0]=="preserved");
    assert(!SnapshotMessages("1",{{383080,{5,0}}}, {},messages));
    assert(!SnapshotMessages("1",{}, {{975001,5}},messages));
    assert(SnapshotMessages("1",{{0,{MaximumBalance,0}},{975001,{9007199254740993ULL,4}}},
        {{383080,5},{383081,80}},messages));
    assert(messages.size()==6 && messages.front()=="BEGIN|1|1" && messages.back()=="END|1|4");
    for(auto const& message:messages) { assert(message.size()<=255); std::cout << message << '\\n'; }
}
''')
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    '-fno-sanitize-recover=all', '-I', str(temp), '-I', str(root / 'src/server/coa'),
                    str(temp / 'main.cpp'), '-o', str(temp / 'check')], check=True)
    result = subprocess.check_output([str(temp / 'check')]).decode().splitlines()
    assert result == ['BEGIN|1|1', 'ROW|1|0|18446744073709551615|A',
                      'ROW|1|975001|9007199254740993|A', 'ROW|1|383080|5|C',
                      'ROW|1|383081|80|C', 'END|1|4']
print('PASS native wallet snapshot: exact decimal wire values, scope isolation, framing and packet bounds')
