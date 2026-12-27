from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
spell=(root/'src/server/game/Spells/Spell.cpp').read_text();marker='    if (Player* player = m_caster->ToPlayer(); AscensionFreePick::Applies(player) &&\n        !IsTriggered() && player->MatchesSpellInteraction(m_spellInfo->Id, 8092)'
snapshot=block(spell,marker) if marker in spell else ''
source=(root/'src/server/coa/Area52Shadowseer.inc').read_text();source=source[source.index('class area52_shadowseer_casts'):];hit=block(source,'    void OnSpellCalculatedTarget(').replace(' override','')
legacy=(root/'src/server/coa/AscensionDummyFixPriest.cpp').read_text();a=legacy.index('else if (IsPriestSpell(info, 0, PRIEST_MIND_BLAST_FLAG0)');b=legacy.index(';',a)+1;legacy=legacy[a:b].replace('else if','if',1)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@SNAPSHOT@',snapshot).replace('@HIT@',hit).replace('@LEGACY@',legacy)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native cast snapshot fragment -> exact OnSpellCalculatedTarget callback with buff already consumed: allMindBlast ranks/authorizedreplacement retain30percent hit/beforetaken/agilitydamage once; absent/foreign/triggered/unrelated/realm/null/zero guards. Exact legacy MindShock damage branch remains onlyotherrealm, preventsdouble30percent. Native charge/cost/cooldown/load gates separate; world, family lookup and event transport adapted.')
