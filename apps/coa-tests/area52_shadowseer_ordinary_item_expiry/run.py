from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
source=(root/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
source=extract(source,'Item* Player::_LoadItem(')
expire=extract(source,'else if (timeDiff > 15 * MINUTE').replace('else if','if',1)
cleanup=extract(source,'        if (remove)')
fixture=json.loads((scope/'ordinary-items-world-fixture.json').read_text())['item_template']
col=fixture['columns'];rows=fixture['rows'];assert len(rows)==13
flags=[(int(row[col.index('entry')]),int(row[col.index('Flags')])) for row in rows]
header=(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text()
value=re.search(r'ITEM_FLAG_CONJURED\s*=\s*(0x[0-9A-Fa-f]+|[0-9]+)',header)
assert value
setup=','.join('{'+str(entry)+','+str(flag)+'}' for entry,flag in flags)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@FLAG@',value[1]).replace('@ROWS@',setup).replace('@EXPIRE@',expire).replace('@CLEANUP@',cleanup)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
 subprocess.run([str(p/'test')],check=True)
print('PASS native _LoadItem exact expiry/removal: all7actual Soulstones are conjured and expire only after900seconds offline; all6actual Spellstones lack the conjured flag and remain, consistent with their weapon-enchant-only tooltip.0/899/900retain,901/1800/86400expire forSoulstones; exact inventory deletion/state/save/null ordering and nonconjured controls. No production flags changed.')
