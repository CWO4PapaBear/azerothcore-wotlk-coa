from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]

def function(text, signature):
    start = text.index(signature)
    end = text.index('{', start)+1
    depth = 1
    while depth:
        depth += (text[end] == '{')-(text[end] == '}')
        end += 1
    return text[start:end]

header = (root / 'src/server/game/Spells/SpellMgr.h').read_text()
enums = '\n'.join(function(header, 'enum '+name)+';' for name in
                  ['ProcFlags', 'ProcFlagsSpellType', 'ProcFlagsSpellPhase', 'ProcFlagsHit'])
native = function((root / 'src/server/game/Spells/SpellMgr.cpp').read_text(),
                  'bool SpellMgr::CanSpellTriggerProcOnEvent(')
flags = native[native.index('    if (!(eventInfo.GetTypeMask() & procEntry.ProcFlags))'):native.index('    // check XP')]
phase = native[native.index('    // check spell type mask'):native.rindex('}')]
code = r'''
#include <cassert>
#include <initializer_list>
using uint32 = unsigned;
@ENUMS@
struct Event {
    uint32 flags=0,type=1,phase=2,hit=1;
    uint32 GetTypeMask(){return flags;} uint32 GetSpellTypeMask(){return type;}
    uint32 GetSpellPhaseMask(){return phase;} uint32 GetHitMask(){return hit;}
};
struct Entry { uint32 ProcFlags,SpellTypeMask,SpellPhaseMask,HitMask; };
bool eligible(Entry const& procEntry, Event& eventInfo) { @FLAGS@ @PHASE@ }
int main() {
    Entry discharge{139944,1,2,3}; Event event;
    for (uint32 flag : {PROC_FLAG_TAKEN_MELEE_AUTO_ATTACK, PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS,
         PROC_FLAG_TAKEN_RANGED_AUTO_ATTACK, PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS,
         PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG, PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG}) {
        event.flags=flag;
        for (uint32 hit : {PROC_HIT_NORMAL, PROC_HIT_CRITICAL}) {
            event.hit=hit; assert(eligible(discharge,event));
        }
        for (uint32 hit : {PROC_HIT_MISS, PROC_HIT_IMMUNE, PROC_HIT_DODGE, PROC_HIT_ABSORB}) {
            event.hit=hit; assert(!eligible(discharge,event));
        }
        event.hit=PROC_HIT_NORMAL;
    }
    for (uint32 flag : {PROC_FLAG_DONE_MELEE_AUTO_ATTACK, PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG,
         PROC_FLAG_TAKEN_PERIODIC, PROC_FLAG_DONE_PERIODIC}) {
        event.flags=flag; assert(!eligible(discharge,event));
    }
    event.flags=PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG;
    event.type=PROC_SPELL_TYPE_HEAL; assert(!eligible(discharge,event));
    event.type=PROC_SPELL_TYPE_DAMAGE; event.phase=PROC_SPELL_PHASE_CAST;
    assert(eligible(discharge,event)); event.phase=PROC_SPELL_PHASE_HIT;
    Entry shock{12582932,1,2,0};
    for (uint32 flag : {PROC_FLAG_DONE_MELEE_AUTO_ATTACK,PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS}) {
        event.flags=flag; assert(eligible(shock,event));
    }
    event.flags=PROC_FLAG_DONE_SPELL_MELEE_DMG_CLASS; event.phase=PROC_SPELL_PHASE_CAST;
    assert(!eligible(shock,event)); event.phase=PROC_SPELL_PHASE_HIT;
    for (uint32 flag : {PROC_FLAG_DONE_RANGED_AUTO_ATTACK,PROC_FLAG_DONE_SPELL_RANGED_DMG_CLASS,
         PROC_FLAG_DONE_SPELL_MAGIC_DMG_CLASS_NEG,PROC_FLAG_DONE_PERIODIC}) {
        event.flags=flag; assert(!eligible(shock,event));
    }
}
'''.replace('@ENUMS@', enums).replace('@FLAGS@', flags).replace('@PHASE@', phase)
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'test.cpp').write_text(code)
    subprocess.run(['c++', '-std=c++20', str(path / 'test.cpp'), '-o', str(path / 'test')], check=True)
    subprocess.run([str(path / 'test')], check=True)
print('PASS native proc flag/type/phase/hit gates with actual enums and selected rows. Native phase filtering applies to outgoing spell events; incoming discharge instead requires actual DamageInfo in its separately tested AuraScript check. School/family masks are zero. RNG, clock passage and engine dispatch are not simulated here.')
