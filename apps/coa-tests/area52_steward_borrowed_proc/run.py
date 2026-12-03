from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();aura=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();a=aura.index('        case SPELL_AURA_MOD_CASTING_SPEED_NOT_STACK:',aura.index('bool AuraEffect::CheckEffectProc('));b=aura.index('        case SPELL_AURA_MOD_POWER_COST_SCHOOL:',a);consume=aura[a:b]
 d=json.loads((Path(__file__).parent/'borrowed-proc-records.json').read_text())
 for rank,id in enumerate([52795,52797,52798,52799,52800]):
  r=d[str(id)]['record'];assert r[34]==16384 and r[35]==100 and r[95]==42 and r[116]==59887+rank
 for id in range(59887,59892):
  r=d[str(id)]['record'];assert r[34]==81920 and r[35]==100 and r[36]==1 and r[95]==65
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@PROC@',extract(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')).replace('@CONSUME@',consume)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native proc eligibility all5 BorrowedTime parents: Shield HIT mask+authorized replacement, wrongspell/phase rejection; child magicCAST-only and actual haste effect-consumption branch accepts casttime>0, preservesinstant/noevent and270532 exception. Exact DBC triggerchild/100%/onecharge validated; generic aura grant/charge dispatch separate.')
if __name__=='__main__':main()
