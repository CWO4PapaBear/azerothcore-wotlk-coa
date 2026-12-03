from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();eff=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();code=Path(__file__).with_name('harness.cpp').read_text().replace('@PROC@',extract(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')).replace('@RANK@',extract(eff,'void ModifyAscensionRankCooldown(')).replace('@CHAIN@',extract(eff,'void ModifyAscensionCooldown(')).replace('@EFFECT@',extract(eff,'void Spell::EffectAscensionModifyCooldown('))
 d=json.loads((Path(__file__).parent/'starweaver-records.json').read_text());r=d['984419']['record'];assert r[97]==42 and r[118]==984420
 r=d['984420']['record'];assert r[71]==165 and r[74]==0 and r[80]==2**32-3000 and r[110]==48505 and r[118]==984431
 r=d['984431']['record'];assert r[71:74]==[165]*3 and r[74:77]==[0]*3 and r[80:83]==[2**32-3000]*3 and r[110:113]==[284650,284677,284664]
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native Starweaver StarsurgeCAST proc admission/replacement and full EffectAscensionModifyCooldown→rank chain subtraction:3s across activeStarfall ranks,zero/exhaustion,no negativecooldown,temporaryreplacement,helper variants,targetfallback/mode/null. Exact parenthelper/effectdata; proc grant dispatcher separate.')
if __name__=='__main__':main()
