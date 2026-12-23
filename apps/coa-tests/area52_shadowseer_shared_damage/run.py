from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[3]


def block(source, signature):
    start = source.index(signature)
    end = source.index("{", start) + 1
    depth = 1
    while depth:
        depth += (source[end] == "{") - (source[end] == "}")
        end += 1
    return source[start:end]


def main():
    source = (ROOT / "src/server/game/Spells/SpellEffects.cpp").read_text()
    function = block(source, "int32 Area52ShadowCrashSharedDamage(")
    routing = block(source, "void Spell::EffectSchoolDMG(")
    assert "if (!area52ShadowCrash && m_spellInfo->HasAttribute(SPELL_ATTR0_CU_SHARE_DAMAGE))" in routing
    outgoing = routing.index("damage = m_originalCaster->SpellDamageBonusDone(")
    shared = routing.index("damage = Area52ShadowCrashSharedDamage(")
    incoming = routing.index("damage = unitTarget->SpellDamageBonusTaken(m_originalCaster, m_spellInfo")
    assert outgoing < shared < incoming
    assert "m_spellInfo->Id == 977714 || m_spellInfo->Id == 273455" in routing
    code = Path(__file__).with_name("harness.cpp").read_text().replace("PRODUCTION", function)
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "test.cpp").write_text(code)
        subprocess.run(["c++", "-std=c++20", "-Wall", "-Wextra", str(root / "test.cpp"),
                        "-o", str(root / "test")], check=True)
        subprocess.run([str(root / "test")], check=True)


if __name__ == "__main__":
    main()
