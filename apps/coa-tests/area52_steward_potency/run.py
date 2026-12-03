from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 mgr=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();lookup=''
 needle='    if ((spellId == 57529 || spellId == 57531)'
 if needle in mgr:lookup=extract(mgr,needle)
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();section=aura[aura.index('uint8 Aura::GetProcEffectMask('):];trigger=extract(section,'    if (Spell const* spell = eventInfo.GetProcSpell())')
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@LOOKUP@',lookup).replace('@ACTORLOOKUP@',extract(mgr,'SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(')).replace('@PROC@',extract(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')).replace('@PREPARE@',extract(aura,'void Aura::PrepareProcToTrigger(')).replace('@CONSUME@',extract(aura,'void Aura::ConsumeProcCharges(')).replace('@TRIGGER@',trigger)
 spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();a=spell.index('if (m_originalCaster && !IsTriggered())');b=spell.index('// Okay, everything is prepared.',a)
 assert 'PROC_SPELL_PHASE_CAST' in spell[a:b]
 assert spell.index('HandleLaunchPhase();')<a and a<spell.index('handle_immediate()',a)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS full native CanSpellTriggerProcOnEvent with dynamic Potency lookup branch: both ranks, all six spell event classes, damage/heal/utility, four families, CAST-only, autoattack/periodic/taken rejection, readiness toggle. Caller nontriggered/launch-before-cast-before-hit ordering structural only; charge decrement and fresh buff generation remain separate.')
if __name__=='__main__':main()
