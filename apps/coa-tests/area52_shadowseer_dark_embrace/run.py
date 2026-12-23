from pathlib import Path
import json
import os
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
    source = (ROOT / "src/server/coa/AscensionDummyFixWarlock.cpp").read_text()
    fields = block(source, "struct TargetAuraBonus") + ";"
    first = source.index("constexpr uint32 WARLOCK_CORRUPTION_FLAG")
    end = source.index("bool TargetHasFamilyAura(", first)
    production = fields + source[first:end]
    production += block(source, "bool TargetHasFamilyAura(")
    production += block(source, "int32 TargetAuraBonusPct(")
    assert "if (int32 const pct = TargetAuraBonusPct(target, attacker, info, false))" in source
    assert "new dummyfix_warlock_unit_hooks();" in source
    code = Path(__file__).with_name("harness.cpp").read_text().replace("PRODUCTION", production)
    scope = Path(os.environ['SHADOWSEER_SCOPE'])
    records = json.loads((scope/'dependency-records.json').read_text())
    queue = json.loads((scope/'queue.json').read_text())
    chains = json.loads((scope/'ranks-effective-shadowseer.json').read_text())
    roots = {id:first for first,id,rank in chains}
    targets = {id for entry in queue if entry['kind']=='ability' for id in entry['all_ranks']}
    targets.update(id for first,id,rank in chains if first == 6353)
    tests = []
    for id in sorted(targets):
        r = records[str(id)]['fields']
        expected = roots.get(id,id) in {686,8092,17877,6353}
        test = '{SpellInfo actual;actual.SpellFamilyName='+str(r[208])+';actual.SpellFamilyFlags={'
        test += ','.join(str(value)+'u' for value in r[209:212])+'};'
        test += 'for(int copies=0;copies<=3;++copies){owner.effect.amount=copies*2;'
        test += 'assert(TargetAuraBonusPct(&victim,&owner,&actual,false)=='
        test += ('copies*2' if expected else '0')+');'
        test += 'assert(TargetAuraBonusPct(&victim,&owner,&actual,true)==0);}}'
        tests.append(test)
    insertion = '    owner.equipped=true;corruption.aura.caster=owner.guid;victim.auras[172]=&corruption;'
    insertion += ''.join(tests)
    code = code.replace('    std::puts(', insertion+'\n    std::puts(')
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "test.cpp").write_text(code)
        subprocess.run(["c++", "-std=c++20", "-Wall", "-Wextra", str(root / "test.cpp"),
                        "-o", str(root / "test")], check=True)
        subprocess.run([str(root / "test")], check=True)


if __name__ == "__main__":
    main()
