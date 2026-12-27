from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,start):
 a=s.index(start);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 import json,os
 records=json.loads((Path(os.environ['SHADOWSEER_SCOPE'])/'dependency-records.json').read_text())
 masks=[(i,records[str(i)]['fields'][31]) for i in [6358,7870]]
 assert masks[0][1]&2

 code=Path(__file__).with_name('harness.cpp').read_text().replace('@PET_MASKS@',','.join('{'+str(i)+','+str(m)+'}' for i,m in masks))
 for token,path,marker in [('INTERRUPT','Entities/Unit/Unit.cpp','void Unit::RemoveAurasWithInterruptFlags('),('THREAT','Combat/ThreatManager.cpp','void ThreatManager::ScaleThreat('),('REF','Combat/ThreatManager.cpp','void ThreatReference::ScaleThreat('),('EFFECT','Spells/SpellEffects.cpp','void Spell::EffectModifyThreatPercent(')]:
  code=code.replace('@'+token+'@',extract((ROOT/'src/server/game'/path).read_text(),marker))
 header=(ROOT/'src/server/game/Combat/ThreatManager.h').read_text();code=code.replace('@PCT@',extract(header,'void ModifyThreatByPercent(Unit*'))
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'actions.cpp';exe=Path(d)/'actions';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS Seduction6358andLesserInvisibility7870 actualfrozeninterruptmasks, whole native RemoveAurasWithInterruptFlags; damage-event delivery source-traced, not executed here; actual Invisibility35009 effect -> ModifyThreatByPercent -> ScaleThreat -> ThreatReference arithmetic; repeated10% reductions preserve other actor threat. Full native interrupt loop checks32612 action cancellation,66 fade flags, all4Polymorph damage break, movement preservation and except spell. Engine event delivery and fade scheduler separately traced.')
if __name__=='__main__':main()
