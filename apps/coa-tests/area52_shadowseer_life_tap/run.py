from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
source=(root/'src/server/scripts/Spells/spell_warlock.cpp').read_text();unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
handler=extract(source,'class spell_warl_life_tap').replace('class spell_warl_life_tap','struct spell_warl_life_tap')+';'
multiplier=extract(unit,'float Unit::GetTotalAuraMultiplier(AuraType auraType, std::function')
records=json.loads((scope/'dependency-records.json').read_text());row=records['85059']['fields']
assert row[71]==6 and row[95]==319 and ((row[80]^0x80000000)-0x80000000)+row[74]==-10 and row[49]==5
duration=(scope/'dbc/SpellDuration.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',duration)
assert fields==4 and size==16
durations={r[0]:r[1:] for r in struct.iter_unpack('<4i',duration[20:20+count*size])}
assert durations[row[40]]==(10000,0,10000)
for id,target in [(31818,1),(32553,5)]:
 r=records[str(id)]['fields'];assert r[71]==30 and r[86]==target and r[110]==0
assert '1454\tspell_warl_life_tap' in (scope/'sql/scripts.tsv').read_text()
assert not any(line.split('\t')[1]=='85059' for line in (scope/'sql/groups.tsv').read_text().splitlines())
healing=extract(unit,'uint32 Unit::SpellHealingBonusTaken(')
line='    TakenTotalMod *= GetTotalAuraMultiplier(SPELL_AURA_ASCENSION_MOD_HEALING_RECEIVED_PCT);'
assert line in healing
code=Path(__file__).with_name('harness.cpp').read_text().replace('@HANDLER@',handler).replace('@MULTIPLIER@',multiplier).replace('@HEALING@',line)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native LifeTap Load/Validate/CheckCast/HandleDummy: single actual rank binding,6%highermaximum, healthcost equality/one-above/nonlethal and check→hit resource drift, SPignored onArea52, native mana/penalty/helper destinations and optional talent paths; legacy behavior controls. Native healing-received multiplier and actual SpellHealingBonusTaken hook gives10..50%penalty across5stacks/removal; item/actor/spell-cast transport and other incoming-heal terms adapted. Native penalty amount/stack scaling and lifecycle/timers separately recorded.')
