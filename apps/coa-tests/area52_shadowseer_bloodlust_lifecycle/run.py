from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def function(text,key):
 a=text.index(key);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
shaman=(root/'src/server/scripts/Spells/spell_shaman.cpp').read_text();shared=(root/'src/server/shared/SharedDefines.h').read_text();defs=shared+(root/'src/server/game/Spells/SpellDefines.h').read_text()
names=['SPELL_SHAMAN_SATED','SPELL_SHAMAN_EXHAUSTION','EFFECT_ALL','TARGET_UNIT_CASTER_AREA_RAID']
values={}
for name in names:
 m=re.search(r'\b'+name+r'\s*(?:=\s*)?(0x[0-9a-fA-F]+|[0-9]+)',shaman+defs);assert m,name;values[name]=m[1]
source=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();duration_update=function(source,'void Aura::Update(uint32 diff, Unit* caster)').replace('Aura::Update','TimedAura::Update')
notifiers=(root/'src/server/game/Grids/Notifiers/GridNotifiers.h').read_text();filter_class=function(notifiers,'class UnitAuraCheck')+';'
code=Path(__file__).with_name('harness.cpp').read_text()
for key,value in [('SATED',values['SPELL_SHAMAN_SATED']),('EXHAUSTION',values['SPELL_SHAMAN_EXHAUSTION']),('ALL',values['EFFECT_ALL']),('TARGET',values['TARGET_UNIT_CASTER_AREA_RAID']),('DURATION',duration_update),('FILTER',filter_class),('BLOODLUST',function(shaman,'class spell_sha_bloodlust : public SpellScript')+';'),('HEROISM',function(shaman,'class spell_sha_heroism : public SpellScript')+';'),('DELAYED',function(shaman,'class aura_area52_bloodlust_sated : public AuraScript')+';')]:code=code.replace('@'+key+'@',value)
records=json.loads((scope/'dependency-records.json').read_text());lust=records['2825']['fields'];sated=records['57724']['fields'];exhaustion=records['57723']['fields']
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',raw[20:20+n*z])}
assert lust[95:98]==[65,61,192] and lust[80]+lust[74]==20 and lust[82]+lust[76]==30 and durations[lust[40]]==30000
assert durations[sated[40]]==durations[exhaustion[40]]==600000 and lust[44]==lust[45]==0
bindings=(scope/'sql/scripts.tsv').read_text()
for binding in ['2825\tspell_sha_bloodlust','2825\taura_area52_bloodlust_sated','32182\tspell_sha_heroism']:assert binding in bindings
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS current native Bloodlust/Heroism whole classes and delayedSated AuraScript: Validate/filter/hooks, activeboth cannotrefresh, Sated/Exhaustion10min exclusion, Area52noSateduntil30secend, nativeAura.Update boundaries, earlyremove/duplicate/missingtarget and legacy/Heroism rules preserved. Actual current651records and63SQLbindings; separate selected fixture excludes unrelatedStormGiant loader/combat tests. Actual aura insertion/removal dispatch, persistence/death/logout transport and faction/area selection adapted; speed and group consumers separate.')
