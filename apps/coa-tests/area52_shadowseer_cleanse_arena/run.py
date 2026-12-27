from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Spell.cpp').read_text();start=s.index('    if (Player* player = m_caster->ToPlayer(); AscensionFreePick::Applies(player) && !player->HasAura(84867))');end=s.index('\n\n',start);gate=s[start:end]
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();match=block(player,'bool Player::MatchesSpellInteraction(')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@GATE@',gate).replace('@MATCH@',match)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exact native Spirit arena gate from SpellCheckCast plus whole PlayerMatchesSpellInteraction: DispelMagic527/988+Cleanse4987 and authorizedreplacement, 2v2/3v3 nonSpiritfriendlyother rejected; self/Spirit/otherarena5v5/battleground/outside/noTarget/enemy/otherrealm/nonplayer/unrelatedspell retained. Native explicit-target friendliness/range/LOS and remainderCheckCast are separate gates, actor/aura/BG origin lookup services adapted.')
