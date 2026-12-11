from pathlib import Path
import subprocess,tempfile,struct,os
ROOT=Path(os.environ.get('AREA52_LOCUST_MODIFIER_SOURCE_ROOT',Path(__file__).resolve().parents[3]))
def extract(s,signature):
    a=s.index(signature);b=s.index('{',a)+1;n=1
    while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
    return s[a:b]
def main():
    s=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text();s=s[s.index('void Player::ApplyTargetedSpellModTrackingDamage('):]
    a=s.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)');end=s[a:s.index('\n}',a)]
    code=Path(__file__).with_name('harness.cpp').read_text().replace('@LAMBDA@',extract(s,'auto calculateSpellMod =')+';').replace('@END@',end)
    locust=(ROOT/'src/server/coa/Area52Locust.inc').read_text()
    code=code.replace('@ACTIVE@',extract(locust,'bool Active(')).replace('@TOXIC@',extract(locust,'bool Area52ToxicAmmoApplies('))
    import json
    records=json.loads(Path(__file__).with_name('records.json').read_text())
    tests=[]
    for key,entry in records.items():
        row=entry['record'];id=int(key)
        for i in range(3):
            kind=row[95+i];op=row[110+i]
            if row[71+i]!=6 or kind not in (107,108):continue
            raw=row[80+i];amount=(raw if raw<2**31 else raw-2**32)+(row[74+i] if row[74+i]<2**31 else row[74+i]-2**32)
            base=60000 if op in (1,10,11) else 100
            expected=base+amount if kind==107 or op==7 else base*(100+amount)/100
            tests.append('assert(close(player.calc('+str(op)+','+str(base)+',{{'+str(kind)+','+str(amount)+','+str(id)+','+str(op)+'}}),'+str(expected)+'));')
            tests.append('assert(close(player.calc('+str(op)+','+str(base)+',{}),'+str(base)+'));')
    code=code.replace('@TESTS@',''.join(tests))
    with tempfile.TemporaryDirectory() as tmp:
        cpp=Path(tmp)/'test.cpp';cpp.write_text(code);exe=Path(tmp)/'test';subprocess.run(['c++','-std=c++20',str(cpp),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
    print('PASS complete native modifier arithmetic/finalizer for '+str(len(tests)//2)+' selected rank-effects plus no-modifier baseline. Retained native DBC values; source eligibility and dispatch remain separate gates.')
if __name__=='__main__':main()
