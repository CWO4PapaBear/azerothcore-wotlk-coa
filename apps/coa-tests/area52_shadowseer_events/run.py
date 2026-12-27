from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]


def main():
    source = (ROOT / "src/server/coa/Area52Shadowseer.inc").read_text()
    extra=(ROOT / "src/server/coa/Area52ShadowseerSpells.inc").read_text()
    start=extra.index('class aura_area52_backdraft');extra=extra[start:]
    native=(ROOT / "src/server/game/Entities/Player/Player.cpp").read_text();start=native.index('    auto clientMask =');end=native.index('\n    };',start)+7
    packet='flag96 Player::packetMask(SpellModifier const*candidate,unsigned family){bool const useAscensionSpellModifierLayout=layout;'+native[start:end]+';return clientMask(candidate,family);}'
    code = Path(__file__).with_name("harness.cpp").read_text().replace("CLIENTMASK_PRODUCTION",packet).replace("BACKDRAFT_PRODUCTION",extra).replace("PRODUCTION", source)
    import re
    code=code.replace('unsigned Id = 0, ProcCharges', 'unsigned ProcFlags=0,ProcChance=0,AttributesEx3=0,AttributesEx5=0;unsigned Id = 0, ProcCharges')
    code=code.replace('unsigned Effect = 6, ApplyAuraName = 42','unsigned Mechanic=0;unsigned Effect = 6, ApplyAuraName = 42')
    definitions=(ROOT/'src/server/shared/SharedDefines.h').read_text()+(ROOT/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellDefines.h').read_text()+(ROOT/'src/server/game/Spells/SpellMgr.h').read_text()
    for name in ['SPELL_AURA_MOD_DECREASE_SPEED','MECHANIC_SNARE','TARGET_DEST_TARGET_ENEMY','SPELL_ATTR5_NOT_ON_PLAYER','PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS','PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS','PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG','PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG','SPELL_ATTR3_CAN_PROC_FROM_PROCS']:
        match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',definitions);assert match,name
        code='constexpr unsigned '+name+'='+match[1]+';\n'+code
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "test.cpp").write_text(code)
        subprocess.run(["c++", "-std=c++20", "-Wall", "-Wextra", str(root / "test.cpp"),
                        "-o", str(root / "test")], check=True)
        subprocess.run([str(root / "test")], check=True)


if __name__ == "__main__":
    main()
