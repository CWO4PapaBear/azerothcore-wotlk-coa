from pathlib import Path
import json
import os
import struct
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
s=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text()
body=s[s.index('class spell_sha_windfury_weapon'):]
damage=s[s.index('class spell_area52_windfury_damage'):]
parts={'HELPER':function(s,'static SpellInfo const* Area52WindfuryEnchantSpell('),
       'CHECK':function(body,'    bool CheckProc('),'PROC':function(body,'    void HandleProc('),
       'LOAD':function(damage,'    bool Load(').replace(' override',''),
       'HIT':function(damage,'    void HandleHit(')}
records=json.loads((scope/'dependency-records.json').read_text())
ranks=next(x['all_ranks'] for x in json.loads((scope/'queue.json').read_text()) if x['root']==8232)
data=(scope/'dbc/SpellItemEnchantment.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',data)
assert (f,z)==(38,152)
enchants={r[0]:r for r in struct.iter_unpack('<38I',data[20:20+n*z])}
setup=[]
for i,sid in enumerate(ranks):
    r=records[str(sid)]['fields'];enchant=r[110];ap=r[81]+r[75]
    assert 33757 in enchants[enchant][11:14]
    setup.append('manager.info['+str(sid)+']={'+str(sid)+',{Effect{'+str(enchant)+',0},Effect{0,'+str(ap)+'}}};')
    if i+1<len(ranks):setup.append(f'manager.next[{sid}]={ranks[i+1]};')
setup.append('std::array<unsigned,8>ranks={'+','.join(map(str,ranks))+'};')
assert records['33757']['fields'][35]==20
proc=[x.split('\t') for x in (scope/('sql-'+os.environ['STORM_REALM'])/'proc.tsv').read_text().splitlines()]
assert next(x for x in proc if x[0]=='33757')[14]=='3000'
code=Path(__file__).with_name('harness.cpp').read_text();parts['SETUP']='\n'.join(setup)
for name,value in parts.items():code=code.replace('@'+name+'@',value)
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS Windfury actual enchant rank resolver, CheckProc, HandleProc and target modifier: all8ranks/bothhands/fourweaponspeeds, two attacks/APconversion, item owner/equipped/slot/hand/stale-enchant exclusions, preserved four-attack capstone, single2H+30%PvE/2H-20%PvP and dualweapon/onehand/zero controls, legacy realm preservation. Cast dispatch, damage baseline and item storage are boundary adapters; native final damage consumer and actor cooldown are separate gates.')
