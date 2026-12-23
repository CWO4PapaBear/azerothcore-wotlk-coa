from pathlib import Path
import os,json,re,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();u=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();native='\n'.join(block(s,'void AuraEffect::'+n+'(') for n in ['HandleModInvisibility','HandleModStealthDetect','HandleModMeleeSpeedPct','HandleAuraModStun','HandleBreakableCCAuraProc'])+'\n'+block(u,'void Unit::ApplyAttackTimePercentMod(')
r=json.loads((T/'dependency-records.json').read_text());kiss=[(int(i),v['fields']) for i,v in r.items() if v['name']=='Soothing Kiss'];assert len(kiss)==5
cases=[]
for id,f in kiss:
 assert f[72]==6 and f[96]==138
 amount=(f[81]^0x80000000)-0x80000000+f[75];assert amount==-10;cases.append('Slow('+str(id)+','+str(amount)+');')
f=r['7870']['fields'];assert f[95]==18;invis=(f[80]^0x80000000)-0x80000000+f[74];assert invis>0
f=r['6358']['fields'];assert f[95]==12 and f[31]&2
f=r['54501']['fields'];assert f[95]==17 and f[80]+1==40 and f[110]==0
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@SLOW@',''.join(cases)).replace('@INVIS@',str(invis))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS native LesserInvisibility and ConsumeShadows stealthdetect apply/remove, overlappingtypes and visibility notifications; all5SoothingKiss slow ranks whole meleehaste handler plus native attacktimer arithmetic/main+offhand restoration; Seduction stun handler/control dispatch+breakableCC positive damage depletion. Aura stores/control backend/threat suppression/visibility packet and field access adapters. SoothingKiss duration remains decision-pending; no duration qualification.')
