from pathlib import Path
import json,os,hashlib,struct
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE']);prior=Path('/mnt/c/Users/danie/Documents/Codex/2026-10-13/i-want-to-review-every-ability/feral-granted-verification-20261223')
def block(text,key):
 a=text.index(key);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
source=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();jump=block(source,'void Spell::EffectJumpDest(');branch=block(jump,'    if (sSpellMgr->GetSpellTwinSource(m_spellInfo->Id) == 49376)');jump=jump[:jump.index('    // Override, calculations are incorrect')]+branch+'\n}'
spline=(root/'src/server/game/Movement/Spline/MoveSplineInit.cpp').read_text()
functions={'charge':block(source,'void Spell::EffectCharge('),'cat_scoped_jump':jump,'jump_speeds':block(source,'void Spell::CalculateJumpSpeeds('),'spline_velocity_clamp':next(line.strip() for line in spline.splitlines() if 'args.velocity = std::min(args.velocity' in line)}
expected=json.loads((prior/'delivery-source-evidence.json').read_text())['functions'];actual={key:hashlib.sha256(value.encode()).hexdigest() for key,value in functions.items()};assert actual==expected
report=json.loads((prior/'verification/native-final-r2/report.json').read_text());assert report['status']=='passed' and report['stages']['harness']['summary']['counts']['failed']==0
raw=(scope/'staged/server/Spell.dbc').read_bytes();_,n,f,size,_=struct.unpack_from('<4s4I',raw);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*size])}
records=json.loads((prior/'cloud-mechanics-data.json').read_text())['spells'];diffs=[]
for record in records:
 old=record['fields'];current=rows[record['id']];changed=[col for col in range(234) if col not in range(136,204) and old[col]!=current[col]]
 if changed:diffs.append((record['id'],changed))
assert not diffs,diffs
print('PASS precise reuse gate: four native Feral movement/delivery functions byte-identical to previously executed qualified proof;'+str(len(records))+' relevant raw records have identical non-string fields. Prior native-final-r2 evidence retained; current Thunderpaw Bear utility and saved-plan/form gates are separate current-source evidence. This gate reuses matching native behavior evidence and is not a fresh live movement or client-rendering test.')
