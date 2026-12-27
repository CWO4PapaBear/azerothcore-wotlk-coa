from pathlib import Path
import hashlib,os,subprocess,tempfile
p=Path(os.environ.get('HIGHRISK_STAGE',Path(__file__).resolve().parent))
root=Path(__file__).resolve().parents[3]
file=(p/'source' if 'HIGHRISK_STAGE' in os.environ else root)/'src/server/coa/AscensionHighRisk.cpp';source=file.read_text()
helpers=source[source.index('void RecoverWalletActor('):source.index('bool Transferable(')]
claim=source[source.index('void ClaimGold('):source.index('\nconstexpr char KillNoteKey')]
drop=source[source.index('void Drop('):source.index('\nclass RiskWorld')]
drop=drop[drop.index('    std::lock_guard<std::mutex> lock(mutex);'):]
code=(p/'adapter.h').read_text()+'\nnamespace HighRisk{\n'+helpers+claim+'void DropPrepared(Player* player,std::vector<Item*> losses,uint32 gold,uint32 insuranceFee,bool wallet)\n{\n'+drop+'}\n'+(p/'tests.cpp').read_text()
with tempfile.TemporaryDirectory(prefix='area52-highrisk-wallet-')as directory:
    temp=Path(directory);(temp/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-fsanitize=undefined','-fno-sanitize-recover=all',str(temp/'test.cpp'),'-o',str(temp/'test')],check=True)
    subprocess.run([str(temp/'test')],check=True)
print('PASS actual staged HighRisk ClaimGold, wallet helpers and Drop persistence body; selection/DB/runtime boundaries are adapters. Source SHA256:',hashlib.sha256(file.read_bytes()).hexdigest())
