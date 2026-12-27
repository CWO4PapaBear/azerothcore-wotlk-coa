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
 lookup=''
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();section=aura[aura.index('uint8 Aura::GetProcEffectMask('):];trigger=extract(section,'    if (Spell const* spell = eventInfo.GetProcSpell())')
 effects=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();start=effects.index('case SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT:');cost=extract(effects[start:],'        {').replace('            break;','')
 start=aura.index('    bool const area52Clearcasting =');end=aura.index('\n    }',start)+6;modgate=aura[start:end]
 player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text()
 extra=extract(aura,'void Aura::SetCharges(')+'\n'+extract(player,'void Player::ApplyModToSpell(')
 header=(ROOT/'src/server/game/Spells/SpellMgr.h').read_text()
 enums='\n'.join(extract(header,'enum '+name)+';' for name in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE_PROC_ENUMS@',enums).replace('@EXTRA@',extra).replace('@MODGATE@',modgate).replace('@COST@',cost).replace('@LOOKUP@',lookup).replace('@ACTORLOOKUP@','SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(uint32 spellId,Player const* actor) const {'+extract(mgr,'    if (AscensionFreePick::Applies(actor) && (spellId == 54274')+' return GetSpellProcEntry(spellId);}').replace('@PROC@',extract(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')).replace('@PREPARE@',extract(aura,'void Aura::PrepareProcToTrigger(')).replace('@CONSUME@',extract(aura,'void Aura::ConsumeProcCharges(')).replace('@TRIGGER@',trigger)
 spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();a=spell.index('if (m_originalCaster && !IsTriggered())');b=spell.index('// Okay, everything is prepared.',a)
 assert 'PROC_SPELL_PHASE_CAST' in spell[a:b]
 assert spell.index('HandleLaunchPhase();')<a and a<spell.index('handle_immediate()',a)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS Backdraft native3charge tracking/require-applied-mod gate, triggered exclusion, consume3to0, refresh-after-prepare retains3new charges, failed preparation and resource-exempt controls; also Darkness native event admission and one-charge cast consumption, all hit outcomes, periodic/HIT/wrong-family/wrong-spell/triggered exclusions, failed preparation and resource exemption. SQL hydration, chance generation, cooldown reset and actor-scoped lookup remain separate gates; lookup here is an explicit unchanged-ID adapter.')
if __name__=='__main__':main()
