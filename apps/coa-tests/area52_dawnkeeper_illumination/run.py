from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
assert 'ManaCostPercentage;                                   // 204' in (root/'src/server/shared/DataStores/DBCStructure.h').read_text()
records=json.loads((scope/'dependency-records.json').read_text());setup=[];ids=set()
for id in [20210,20212,20213]:
 r=records[str(id)]['fields'];assert r[35]=={20210:33,20212:66,20213:100}[id];assert r[81]+r[75]==50;assert (r[82]-2**32)+r[76]==-{20210:5000,20212:10000,20213:15000}[id]
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
 first,id,rank=map(int,line.split())
 if first not in [635,19750,20473,25914]:continue
 if str(id) not in records:continue
 r=records[str(id)]['fields'];ids.add(id);setup.append(f'{{auto&s=manager.rows[{id}];s.Id={id};s.rank={rank};s.first={first};s.ManaCost={r[42]};s.ManaCostPercentage={r[204]};s.SpellFamilyFlags[1]={r[210]};}}')
method=block(block((root/'src/server/scripts/Spells/spell_paladin.cpp').read_text(),'class spell_pal_illumination'),'void HandleProc(')
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();methods='\n'.join(block(mgr,key) for key in ['uint32 SpellMgr::GetSpellWithRankFor(','uint32 SpellMgr::GetSpellWithRank('])
code=Path(__file__).with_name('harness.cpp').read_text().replace('@HANDLER@',method).replace('@MAPPING@',methods).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact Illumination handler and whole native rank mapper: all captured Holy Light/Flash/HolyShock heal ranks refund50%original base cost; create-mana and integer boundaries, child-parent cost identity,missingheal/spell controls.33/66/100%rank chances and5/10/15secLightHammer metadata checked; chance admission, cooldown application and energize delivery are separate gates.')
