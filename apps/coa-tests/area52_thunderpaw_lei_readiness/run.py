from pathlib import Path
import json,os,re,struct,subprocess,sys,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);sys.path.insert(0,str(root/'apps/coa-tests'));from coa_talent_catalog import STUBS
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();load=block(source,'void LoadConnections()');prefix=load[:load.index('    std::map<std::uint32_t, SpellNode> graph;')]
a=load.index('    for (auto const& [spell, entry] : Data.BySpell)',load.index('    while (!pending.empty())'));a=load.index('        auto const* info',a);b=load.index('        if (spell == 81520',a);guard=load[a:b]
branch=block(load,'        if (spell == Area52Thunderpaw::Thunderstruck ||')
native=block((root/'src/server/coa/Area52Thunderpaw.inc').read_text(),'bool Supported(uint32 spell)')
raw=(scope/'staged/server/Spell.dbc').read_bytes();_,n,f,z,size=struct.unpack_from('<4s4I',raw);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
setup=[]
for id in [979727, 997121, 6343, 997476, 33745, 81111, 421, 997129, 92832, 324, 17364, 987620, 987621, 92826, 92830, 92806, 92807, 92808, 92809, 92810, 92811, 92812, 92813, 92814, 92815, 92816, 92817, 92818, 92819, 92820, 92821, 92822, 92823, 92824, 92825, 93689, 93690, 93691, 93692, 93693, 93694, 93695, 93696, 93697, 93698, 93699, 93700, 93701, 93702]:
 r=rows[id];setup.append('{auto&info=manager.rows['+str(id)+'];info.StackAmount='+str(r[49])+';info.passive='+str(bool(r[4]&64)).lower()+';')
 for i in range(3):setup.append(f'info.Effects[{i}]={{{r[71+i]},{r[95+i]},{(r[80+i] if r[80+i]<2147483648 else r[80+i]-4294967296)},{r[74+i]},{(r[110+i] if r[110+i]<2147483648 else r[110+i]-4294967296)},{r[113+i]}}};')
 setup.append('}')
setup.append('for(unsigned slot=0;slot<3;++slot){auto&e=manager.rows[997129].Effects[slot];e.ApplyAuraName=337;e.BasePoints=slot==0?92806:slot==1?92815:92826;e.DieSides=0;e.MiscValueB=0;}')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@LOAD@',prefix+'for(auto const&[spell,entry]:Data.BySpell){'+guard+branch+'}Active=true;}').replace('@SETUP@',''.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 for name,value in STUBS.items():file=p/name;file.parent.mkdir(parents=True,exist_ok=True);file.write_text(value)
 (p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-I'+str(p),'-I'+str(root/'src/server/coa'),'-I'+str(root/'src/server/shared/DataStores'),'-I'+str(root/'src/common'),str(p/'check.cpp'),str(root/'src/server/coa/AscensionMysticEnchantCatalog.cpp'),str(root/'src/server/shared/DataStores/ClientDBC.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check'),str(scope/'dbc/MysticEnchant.dbc')],check=True)
print('PASS Lei Shen explicit dependency readiness and single-copy catalog admission. Runtime override normalization input is adapted and independently verified by native override contract harness. Existing3customME controls retained. Prior fixture caption: real ClientDBC+native LoadCatalog against actualCloud MysticEnchant table and exact LoadConnections configuration/quality/passive gates+Thunderpaw branch+Supported: Thunderstruck3copies/Pound1/Forked1, originalPound dummy fails, missingroot/dependency/override and config/catalog controls. Other catalog handlers excluded from this scoped readiness test; no live startup claim.')
