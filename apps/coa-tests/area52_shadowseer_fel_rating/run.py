from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id in [28176,28189,47892,47893]:
 r=records[str(id)]['fields'];assert r[71]==6 and r[95]==220 and r[80]+1==5 and r[113]==4
 assert r[110]==(224 if id==28176 else 128)
 cases.append('Check('+str(id)+','+str(r[110])+');')
unit=(root/'src/server/game/Entities/Unit/Unit.h').read_text();enums=block(unit,'enum CombatRating')+';'
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();update=(root/'src/server/game/Entities/Player/PlayerUpdates.cpp').read_text();stats=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text()
functions='\n'.join([block(effects,'void AuraEffect::HandleModRatingFromStat('),block(update,'void Player::UpdateRating(')])
functions+='\n'+'\n'.join(block(stats,k) for k in ['void Player::UpdateMeleeHitChances(','void Player::UpdateRangedHitChances(','void Player::UpdateSpellHitChances('])
a=stats.index('    uint32 mask = 0;',stats.index('// Update ratings in exist SPELL_AURA_MOD_RATING_FROM_STAT'));b=stats.index('    AuraEffectList const& statFromStat',a)
stat_update=stats[a:b]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUM@',enums).replace('@FUNCTIONS@',functions).replace('@STATUPDATE@',stat_update).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS all4native FelArmor rank Spirit5% to rating through whole HandleModRatingFromStat->UpdateRating->native melee/ranged/spellhit consumers and actual UpdateStats affected-rating fragment; Spirit0/1/19/20/100/1000, fractional truncation, sourceSpirit change/otherstat/negativeclamp/removal/nonplayer/mode guards/independentbase. Root addsall3hit ratings, higherranks spellrating only asnative data. RatingToPercent1:1 fixture factor and unrelatedrating consumers adapted; no percentage-point claim.')
