from pathlib import Path
import subprocess,tempfile
src=Path('src/server/game/AI/CoreAI/PetAI.cpp').read_text()
i=src.index('namespace PetTactics')
policy=src[i:src.index('\n}',i)+2]
dispatch=src[src.index('typedef std::vector<std::pair<Unit*, Spell*> > TargetSpellList'):src.index('            if (spellInfo->IsPositive())')]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp)
 (p/'test.cpp').write_text(Path(__file__).with_name('adapter.cpp').read_text().replace('@POLICY@',policy).replace('@DISPATCH@',dispatch))
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS production pet dispatch through candidate selection with adapted unit, movement, grid and cast APIs')
