from pathlib import Path
import os,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
fixture=Path(os.environ['AREA52_OUTFIT_FIXTURE'])
source=(root/'src/server/coa/AscensionCompat.cpp').read_text()
def body(signature):
 start=source.index(signature);pos=source.index('{',start);depth=1;end=pos+1
 while depth:
  depth+=(source[end]=='{')-(source[end]=='}');end+=1
 return source[start:end]
code=(Path(__file__).parent/'harness.cpp').read_text()
code=code.replace('PRODUCTION_LOAD',body('  void LoadArchetypeOutfits('))
code=code.replace('PRODUCTION_REPAIR',body('    void LoadArchetypeEquipmentAppearances('))
with tempfile.TemporaryDirectory() as directory:
 d=Path(directory);(d/'h.cpp').write_text(code)
 subprocess.run(['g++','-std=c++20','-O1','-I',str(root/'src/server/coa'),str(d/'h.cpp'),'-o',str(d/'test')],check=True)
 subprocess.run([str(d/'test'),str(fixture)],check=True)
