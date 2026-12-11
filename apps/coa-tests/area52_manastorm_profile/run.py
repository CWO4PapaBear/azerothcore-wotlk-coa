from pathlib import Path
import subprocess
import tempfile
root = Path(__file__).resolve().parents[3]
header = root / 'modules/mod-manastorm-endless/src/ManastormArea52CacheProfile.h'
program = r'''#include <cassert>
#include <set>
#include "ManastormArea52CacheProfile.h"
using namespace ManastormArea52CacheProfile;
int main() {
 for (unsigned level=10; level<80; ++level) assert(!RecipientEndgame(true,level,80,true));
 assert(RecipientEndgame(true,80,80,true));
 assert(!RecipientEndgame(false,80,80,true));
 assert(RecipientEndgame(true,20,80,false));
 assert(RecipientEndgame(true,60,60,true));
 std::set<unsigned> originals,rewards;
 for (auto const& row : Endgame) {
  assert(originals.insert(row.Original).second);
  assert(rewards.insert(row.Reward).second);
  assert(Translate(row.Original,80,true)==row.Reward);
  assert(Original(row.Reward)==row.Original);
  for (unsigned cap : {60,70,79}) assert(Translate(row.Original,cap,true)==row.Original);
  assert(Translate(row.Original,80,false)==row.Original);
 }
 assert(Translate(97877,80,true)==97877);
 assert(Translate(1987000,80,true)==1987000);
 assert(!IsNewCache(1986999)); assert(!IsNewCache(1987032));
 assert(IsNewCache(1987000)); assert(IsNewCache(1987031));
}
'''
with tempfile.TemporaryDirectory() as directory:
 p=Path(directory)
 (p/'test.cpp').write_text(program)
 subprocess.run(['c++','-std=c++20','-I'+str(header.parent),str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS 28 realm-cap mappings, old-cache identities, release-source mapping and realm isolation')
