from pathlib import Path
import os,json,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/AscensionWhiteWalkerSupport.cpp').read_text();native=block(source,'class player_area52_frostbrand')+';\n'+block(source,'class item_area52_frostbrand')+';'
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();s=block(s,'void Spell::EffectEnchantItemTmp(');a=s.index('    uint32 duration = 3600;');b=s.index('    Player* item_owner',a);duration=s[a:b]
raw=(scope/'staged/server/Spell.dbc').read_bytes();_,n,f,z,size=struct.unpack_from('<4s4I',raw);pool=raw[20+n*z:];rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
roots=[8033,8038,10456,16355,16356,25500,58794,58795,58796]
setup=[]
for rank,id in enumerate(roots):
 r=rows[id];assert r[208]==11 and not r[209]&0x400000
 description=pool[r[170]:pool.find(b'\0',r[170])].decode();assert f'${965990+rank}s2' in description and '2 hours' in description
 setup.append('Run('+str(id)+','+str(rank)+');')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@DURATION@',duration).replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Frostbrand player/item callbacks:9ranks, item-scoped passive grant/remove/refresh and other-item preservation, wrongslot/unrelatedenchant/disabledrealm/null guards; new combat helper passes existing callback once without duplicate slow cast. Native temporary-enchant duration selector all9ranks2hours Area52/30minutes elsewhere, unrelated imbues unchanged. Final equipment aura stacking and apply/save services separate.')
