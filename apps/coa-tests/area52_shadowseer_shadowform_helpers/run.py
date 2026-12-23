from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());r=records['15473']['fields'];assert r[71]==6 and r[95]==36 and r[110]==28 and r[96]==79 and r[81]+1==10 and r[111]==32
assert r[73]==0
for row in json.loads((scope/'queue.json').read_text()):
 if row['kind']=='talent':
  for id in row['all_ranks']:assert not(records[str(id)]['fields'][12]&(1<<27))
source=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();fn=block(source,'void AuraEffect::HandleShapeshiftBoosts(');a=fn.index('        case FORM_SHADOW:');b=fn.index('        case FORM_GHOSTWOLF:',a);shadow=fn[a:b];a=fn.index('    if (spellId)\n');b=fn.index('    Player* player',a);twin=fn[a:b]
apply='\n'.join(block(fn,key) for key in ['        if (spellId)\n        {','        if (spellId2)\n        {']);a=fn.index('        if (spellId)\n            target->RemoveOwnedAura(spellId);');b=fn.index('        // Improved Barkskin',a);remove=fn[a:b]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@SHADOW@',shadow).replace('@TWIN@',twin).replace('@APPLY@',apply).replace('@REMOVE@',remove)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exact native Shadowform28 branch plus twin resolution/cast-helper and owned-removal dispatch fragments: both49868crit/71167haste, originalcaster/sourceAura, cooldownreset, repeat/reapply/removal, unrelated/foreign auras retained, nonplayer, otherform noShadowhelpers. All selected talent records have no Shadowstance-mask passive, so unselected stance/talent/glyph branches excluded. Generic full shapeshift visual/model/packet and aura insertion transport source-traced/adapted; helper effects execute separate native suites.')
