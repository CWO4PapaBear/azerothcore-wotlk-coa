from pathlib import Path
import json
import os
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]
hero=(root/'src/server/coa/AscensionHeroWarrior.cpp').read_text().split('class spell_hero_warrior_victory_rush',1)[1]
heal=(root/'src/server/coa/AscensionVictoryRush.cpp').read_text()
warrior=(root/'src/server/scripts/Spells/spell_warrior.cpp').read_text().split('class spell_warr_victory_rush',1)[1]
effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
parts={'LOAD':function(hero,'    bool Load(').replace(' override',''),
       'HEAL':function(heal,'    void Heal('),
       'KNOWS':function(heal,'    bool KnowsVictoryRush('),
       'CAST':function(warrior,'    void HandleCast('),
       'PCT':function(effects,'void Spell::EffectHealPct(')}
bonuses=[x.split('\t') for x in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines()]
row=next(x for x in bonuses if x[0]=='34428');assert float(row[1])==.45 and float(row[3])==.45
records=json.loads((scope/'dependency-records.json').read_text());assert records['965439']['fields'][71]==136
bindings=[x.split('\t') for x in (scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text().splitlines()]
for name in ['spell_area52_victory_rush_heal','spell_hero_warrior_victory_rush','spell_warr_victory_rush']:assert ['34428',name] in bindings
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text()
gate=function(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')
parts['KILL']=gate[gate.index('    // proc type doesn'):gate.index('    // check school mask')]
start=mgr.index('        if (procFlags & PROC_FLAG_KILL)')
parts['GEN']=mgr[start:mgr.index(';',start)+1]
parts['SKILL']=function((root/'src/server/game/Entities/Player/Player.cpp').read_text(),'void Player::learnSkillRewardedSpells(')
data=(scope/'dbc/SkillLineAbility.dbc').read_bytes()
import struct
_,n,f,z,_=struct.unpack_from('<4s4I',data)
skills=[struct.unpack_from('<'+str(f)+'I',data,20+i*z) for i in range(n)]
reward=next(r for r in skills if r[2]==32215)
assert reward[1]==95 and reward[4]==512 and reward[9]==2
parts['REWARD']='reward={'+','.join(str(v) for v in [reward[2],reward[9],reward[3],reward[4],reward[7],reward[8]])+'};'
passive=records['32215']['fields'];assert passive[34]==2 and passive[35]==100 and passive[116]==32216
code=Path(__file__).with_name('harness.cpp').read_text()
for name,value in parts.items():code=code.replace('@'+name+'@',value)
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS Victory Rush native duplicate-handler Load exclusion, native10%NPC/8%player self-heal callback and EffectHealPct, maxhealth not currenthealth, heal modifiers/dead/wrongphase/null controls, victorious-known-spell predicate and native kill-state cleanup, disabled/other-class/other-realm controls. SQL45%AP+45%SP pinned; native skill-reward grant and XP/honor kill admission execute too; complete coefficient/stat pipeline, aura installation and kill event producer routing remain separate gates.')
