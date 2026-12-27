from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();player=player[player.index('void Player::ApplyTargetedSpellModTrackingDamage('):];a=player.index('    if (shadowReach > similarRange)');end=player[a:player.index('\n}',a)]
prefix=(root/'apps/coa-tests/area52_shadowseer_talent_modifiers/harness.cpp').read_text().split('int main()')[0];prefix='\n'.join(line for line in prefix.splitlines() if not line.startswith('#include'));prefix=prefix.replace('@LAMBDA@',block(player,'auto calculateSpellMod =')+';').replace('@END@',end)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@MODIFIER@',prefix);aura=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();code=code.replace('@CHANCE@',block(aura,'float Aura::CalcProcChance(')).replace('@HEAL@',block(effects,'void Spell::EffectAscensionRestoreBaseHealthPct('))
r=json.loads((scope/'dependency-records.json').read_text())['47238']['fields'];assert r[72]==6 and r[96]==107 and r[111]==18 and r[81]+r[75]==100
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-I'+str(root/'src/server/coa'),str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native AuraCalcProcChance ->petGetSpellModOwner->owner whole nativePlayer modifier lambda/finalizer: rawzero53646chance becomes100 onlyrank3viaactualflat100op18; rank0/1/2/removal/noowner stay0. Native modifier eligibility/data separately checked. Existing FelArmor/Benediction controls retained. Owner lookup/modifier enumeration adapters explicitly routeonlyqualified53646op18.')
