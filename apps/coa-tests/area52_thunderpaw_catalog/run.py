from pathlib import Path
import json, subprocess, tempfile, re, os
ROOT=Path(__file__).resolve().parents[3]
scope=Path(os.environ['THUNDERPAW_SCOPE'])
def extract(s,signature):
    a=s.index(signature);b=s.index('{',a)+1;n=1
    while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
    return s[a:b]
def main():
    header=(ROOT/'src/server/coa/AscensionFreePick.h').read_text()
    rules=(ROOT/'src/server/coa/AscensionFreePickRules.cpp').read_text()
    types='\n'.join(extract(header,'struct '+n+'\n{')+';' for n in ('Entry','Budget','Catalog','Result'))
    funcs='\n'.join(extract(rules,n) for n in ('std::uint32_t PackedUInt32(', 'Result Refuse(', 'Result::operator bool()', 'bool LoadCatalog(', 'Result PlanMasteryRemoval(', 'std::vector<KnownEntry> IncludeMemberMasteries(', 'Result Validate('))
    protocol=(ROOT/'src/server/coa/Area52BuildProtocol.h').read_text()
    selection=(ROOT/'src/server/coa/Area52BuildSelection.h').read_text()
    selections=json.loads(Path(__file__).with_name('selections.json').read_text())
    reader=(ROOT/'src/server/shared/DataStores/ClientDBC.h').read_text();reader='\n'.join(l for l in reader.splitlines() if not l.startswith('#include '+chr(34)))
    impl=(ROOT/'src/server/shared/DataStores/ClientDBC.cpp').read_text();impl='\n'.join(l for l in impl.splitlines() if not l.startswith('#include '+chr(34)))
    code=Path(__file__).with_name('harness.cpp').read_text().replace('NATIVE_READER',reader+'\n'+impl).replace('TYPES',types).replace('FUNCTIONS',funcs).replace('SELECTIONS',','.join('{%d,%d}'%(x['Spell'],x['Level']) for x in selections))
    protocol_types='\n'.join(extract(protocol,'struct '+name+'\n{')+';' for name in ('Spell','Enchant','EquipmentType','Entry'))
    code=code.replace('PROTOCOL_FIELDS',protocol_types).replace('SELECT_FUNCTION',selection[selection.index('inline AscensionFreePick::Result Select('):selection.rfind('\n}')])
    with tempfile.TemporaryDirectory() as tmp:
        cpp=Path(tmp)/'test.cpp';cpp.write_text(code);exe=Path(tmp)/'test'
        subprocess.run(['c++','-std=c++20',str(cpp),'-o',str(exe)],check=True)
        subprocess.run([str(exe)],check=True,env=dict(__import__('os').environ,AREA52_DBC_DIR=str(scope/'dbc'),AREA52_PLAN_RESULT='/out/thunderpaw-native-build-plan.json'))
if __name__=='__main__':main()
