from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
s=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();a=s.index('if (!onReapply)');b=s.index('    // mods at aura apply',a);native=s[a:b]
rows=[line.split('\t') for line in (scope/'sql/linked.tsv').read_text().splitlines()];assert [(int(x[1]),int(x[2])) for x in rows if int(x[0])==47585]==[(60069,2),(63230,2)]
records=json.loads((scope/'dependency-records.json').read_text());assert records['47585']['fields'][97]==60
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS exact native linked-aura apply/reapply/removal block using captured47585->60069/63230. Own-caster provenance, foreign helper preservation, missing caster, all removal modes, idempotent absent cleanup and stack synchronization checked. Aura insertion, world and packet services adapted; no claim of non-aura trigger execution or movement immunity qualification.')
