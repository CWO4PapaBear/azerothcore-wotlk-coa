from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();needle='    if ((spellId == 16880 || spellId == 61345 || spellId == 61346)';lookup=extract(mgr,needle) if needle in mgr else ''
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@LOOKUP@',lookup).replace('@ACTORLOOKUP@',extract(mgr,'SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(')).replace('@PROC@',extract(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent('))
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native NatureGrace proc admission all3ranks:33/66/100 metadata, directDruid damage/heal criticalHIT only, noCAST duplicate/normalhit/utility/periodic, authorizedreplacement and otherDruid spells, wrongfamily, coldunready and enabledrealm otheractor fallback. Existing rank3 secondarytrigger preserved; random roll implementation separate.')
if __name__=='__main__':main()
