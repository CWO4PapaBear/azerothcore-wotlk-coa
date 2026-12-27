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
for id in [979727,997121,6343,997476,33745,81111,421,103030,912287,965561,933589]:
 r=rows[id];setup.append('{auto&info=manager.rows['+str(id)+'];info.StackAmount='+str(r[49])+';info.passive='+str(bool(r[4]&64)).lower()+';')
 for i in range(3):setup.append(f'info.Effects[{i}]={{{r[71+i]},{r[95+i]},{(r[80+i] if r[80+i]<2147483648 else r[80+i]-4294967296)},{r[74+i]},{(r[110+i] if r[110+i]<2147483648 else r[110+i]-4294967296)},{r[113+i]}}};')
 setup.append('}')
graph_start=load.index('    std::map<std::uint32_t, SpellNode> graph;');graph_end=load.index('    for (auto const& [spell, entry] : Data.BySpell)',load.index('    while (!pending.empty())'));graph=load[graph_start:graph_end]
tail_start=load.index('        if (!ResolveNative(spell, graph))');tail_end=load.index('    Active = true;',tail_start);tail=load[tail_start:tail_end]
headers=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
names=['TOTAL_SPELL_EFFECTS','TOTAL_AURAS','SPELL_EFFECT_DUMMY','SPELL_EFFECT_SCRIPT_EFFECT','SPELL_EFFECT_APPLY_AURA','SPELL_AURA_DUMMY','SPELL_AURA_PERIODIC_DUMMY','SPELL_AURA_PROC_TRIGGER_SPELL_WITH_VALUE','SPELL_AURA_PROC_TRIGGER_DAMAGE','SPELL_AURA_PROC_TRIGGER_SPELL','SPELL_AURA_PERIODIC_TRIGGER_SPELL']
constants=''
for name in names:
 match=re.search('(?<![A-Za-z0-9_])'+name+'[ ]*=[ ]*(0x[0-9a-fA-F]+|[0-9]+)',headers);assert match,name
 constants+='constexpr unsigned '+name+'='+match[1]+';\n'
def handlers(path,marker,owner):
 text=path.read_text();a=text.index(marker);b=text.index('};',a);methods=re.findall('&'+owner+'::([A-Za-z_][A-Za-z_0-9]*)',text[a:b]);assert methods
 definition='struct '+owner+'{'+''.join('void '+method+'(){}' for method in sorted(set(methods)))+'};\n'
 definition+='using '+owner+'MemberPointer=void('+owner+'::*)();'+owner+'MemberPointer '+('SpellEffects' if owner=='Spell' else 'AuraEffectHandler')+'[]={'+','.join('&'+owner+'::'+method for method in methods)+'};\n'
 return definition
tables=handlers(root/'src/server/game/Spells/SpellEffects.cpp','pEffect SpellEffects[','Spell')+handlers(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp','AuraEffectHandler[TOTAL_AURAS]','AuraEffect')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@LOAD@',prefix+graph+'for(auto const&[spell,entry]:Data.BySpell){'+guard+branch+tail+'Active=true;}').replace('@SETUP@',''.join(setup)).replace('@TABLES@',constants+tables)

with tempfile.TemporaryDirectory() as td:
 p=Path(td)
 for name,value in STUBS.items():file=p/name;file.parent.mkdir(parents=True,exist_ok=True);file.write_text(value)
 (p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-unused-parameter','-I'+str(p),'-I'+str(root/'src/server/coa'),'-I'+str(root/'src/server/shared/DataStores'),'-I'+str(root/'src/common'),str(p/'check.cpp'),str(root/'src/server/coa/AscensionMysticEnchantCatalog.cpp'),str(root/'src/server/shared/DataStores/ClientDBC.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check'),str(scope/'dbc/MysticEnchant.dbc')],check=True)
print('PASS real ClientDBC+native LoadCatalog against actualCloud MysticEnchant table and exact LoadConnections configuration/quality/passive gates+Thunderpaw branch+Supported: Thunderstruck3copies/Pound1/Forked1, originalPound dummy fails, missingroot/dependency/override and config/catalog controls. Other catalog handlers excluded from this scoped readiness test; no live startup claim.')
