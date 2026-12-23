from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/SpellDefines.h').read_text();constants=[]
for name in ['AURA_INTERRUPT_FLAG_TAKE_DAMAGE','AURA_INTERRUPT_FLAG_MOVE','AURA_INTERRUPT_FLAG_TURNING','SPELL_ATTR2_DO_NOT_RESET_COMBAT_TIMERS']:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());cases=[]
for row in queue:
 if row['kind']!='ability':continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields']
  if row['id'] in [2669,2773]:assert all(r[86+i]==57 for i in range(3) if r[71+i]);cases.append('Buff('+str(id)+','+str(r[32])+');')
  if r[5]&0x44:cases.append('Channel('+str(id)+','+str(r[33])+');')
source=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();fn=block(source,'void Unit::RemoveAurasWithInterruptFlags(')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@FUNCTION@',fn).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native RemoveAurasWithInterruptFlags for actual Levitate/SlowFall flags and allselected channelnative ranks; damage/move/turn actualnative flags, normal channel cancellation, mobile-channel movement exemption with unrelatedbuff interruption, exactspell exception, auto-repeat preservation/byspell permission, maskshortcircuit/noncasting/nochannel/nullcontrols, targetraid57identity. Aura storage/RemoveAura and InterruptNonMeleeSpells delivery adapted; movement packet/parser and full channel cancel transport separate.')
