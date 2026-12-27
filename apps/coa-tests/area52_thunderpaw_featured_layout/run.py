from pathlib import Path
import json,os,subprocess,tempfile,sys,struct
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);sys.path.insert(0,str(root/'apps/coa-tests'));from coa_talent_catalog import STUBS
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();native=block(source,'bool ValidFeaturedEnchantLayout(')
build=json.loads((scope/'staged/build.candidate.json').read_text());queue=json.loads((scope/'queue.json').read_text());selected=[r for r in queue if r['kind']=='mystic'];assert len(selected)==9 and sum(r['copies'] for r in selected)==17
setup=','.join('{'+str(r['root'])+','+str(r['copies'])+'}' for r in selected)
raw=(scope/'staged/server/Spell.dbc').read_bytes();_,n,f,z,ss=struct.unpack_from('<4s4I',raw);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
limits=','.join('{'+str(r['root'])+','+str(rows[r['root']][49])+ '}' for r in selected)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@SELECTED@',setup).replace('@LIMITS@',limits)
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 for name,value in STUBS.items():q=p/name;q.parent.mkdir(parents=True,exist_ok=True);q.write_text(value)
 (p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(p),'-I'+str(root/'src/server/coa'),'-I'+str(root/'src/server/shared/DataStores'),'-I'+str(root/'src/common'),str(p/'check.cpp'),str(root/'src/server/coa/AscensionMysticEnchantCatalog.cpp'),str(root/'src/server/shared/DataStores/ClientDBC.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check'),str(scope/'dbc/MysticEnchant.dbc')],check=True)
print('PASS exact9selected17copy Featured enchant layout through actual ClientDBC/catalog quality load, native ArrangeSlots/ValidateSlots and accepted ValidFeaturedEnchantLayout;1Legendary+3Epic within shared limits, full planned-level80 independent of current editor level. Zero/excess/duplicate/unknown/unsupported/overcopy negatives retain native rejection. Connected map uses effective captured stack capacities; individual readiness admission is separately exercised by native ME readiness gates.')
