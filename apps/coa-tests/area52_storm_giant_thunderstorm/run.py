from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature)
    end=text.index('{',start)+1
    depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]
shared=(root/'src/server/shared/SharedDefines.h').read_text()
enums='\n'.join(function(shared,'enum '+name)+';' for name in ['SpellAttr5','SpellCastResult','Mechanics','SpellPreventionType'])
enums+=function((root/'src/server/game/Entities/Unit/UnitDefines.h').read_text(),'enum UnitFlags :')+';'
method=function((root/'src/server/game/Spells/Spell.cpp').read_text(),'SpellCastResult Spell::CheckCasterAuras(')
start=method.index('    bool usableInStun =')
end=method.index('    // Attr must make flag drop')
native=method[start:end]
queue=json.loads((scope/'queue.json').read_text())
ranks=next(item['all_ranks'] for item in queue if item['root']==51490)
records=json.loads((scope/'dependency-records.json').read_text())
assert len(ranks)==4 and all(records[str(spell)]['fields'][9]&8 for spell in ranks)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@NATIVE@',native).replace('@RANKS@',','.join(str(spell)+'u' for spell in ranks))
with tempfile.TemporaryDirectory() as directory:
    path=Path(directory)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS native CheckCasterAuras stun/prevention block for all four Thunderstorm ranks: capstone absent/lower/current/foreign aura, true stun vs sleep, silence, triggered prevention-only, recursive replacement boundary, unrelated spell and other-realm/NPC controls. Native enums and pinned default allow-stun attributes used. Full cast cost/range/cooldown and immunity override branches remain separate gates; Unit/Aura lookup and replacement origins adapted.')
