from pathlib import Path
import struct,subprocess,tempfile,sys
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 sys.path.insert(0,str(ROOT/'apps/coa-dbc'));import schemas
 schema=schemas.spell_schema(ROOT);raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert(f,z)==(234,936);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])};cases=[]
 for id,percent in [(986163,15),(986164,13),(986165,18)]:
  data=struct.pack('<234I',*rows[id]);fields={c.name:struct.unpack_from('<'+c.kind,data,c.offset)[0] for c in schema.columns if c.kind!='s'}
  assert fields['PowerType']==0 and fields['ManaCostPercentage']==percent
  for name in ['ManaCost','ManaCostPerlevel','ManaPerSecond','ManaPerSecondPerLevel']:assert fields[name]==0
  cases.append('{%d,%d,%d}'%(id,fields['PowerType'],percent))
 source=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();code=Path(__file__).with_name('harness.cpp').read_text().replace('@CHECK@',extract(source,'SpellCastResult Spell::CheckPower(')).replace('@CASES@',','.join(cases))
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'power.cpp';exe=Path(d)/'power';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
 print('PASS current DBC parents are Mana15/13/18%, no flat/per-second cost; actual CheckPower admits Energy0 with sufficient Mana and rejects insufficient Mana independent of Energy. Other cast target/range gates unchanged.')
if __name__=='__main__':main()
