from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
code=Path(__file__).with_name('harness.cpp').read_text().replace('@PROC@',block(effects,'void AuraEffect::HandleRaidProcFromChargeWithValueAuraProc(')).replace('@SELECT@',block((root/'src/server/game/Grids/Notifiers/GridNotifiers.h').read_text(),'    class MostHPMissingGroupInRange')+';').replace('@AURA@','\n'.join(block(auras,k) for k in ['void Aura::PrepareProcToTrigger(','void Aura::TriggerProcOnEvent(','void Aura::ConsumeProcCharges(']))
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
for id in [41635,48110,48111]:
 r=records[str(id)]['fields'];assert r[36]==5 and r[95]==225;cases.append('Check('+str(id)+');')
code=code.replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native PrayerMending aura charge prepare/dispatch/consume and heal/jump handler, native MostHPMissingGroupInRange selector: all3rankauras5charges, snapshot payload+originalcaster across jumps,5heals/finalexpiry, greatestmissingHP group/range/alive/hostility/player/pet controls; no-nexttarget/orphanCaster and SayYourPrayers100%chargepreservation/lastcharge control. World iterator/casts/aura storage/cooldown clock adapted; heal scaling and SQLproc admission separate.')
