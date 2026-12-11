from pathlib import Path
import subprocess,tempfile,os
r=Path(os.environ.get('AREA52_LOCUST_SURVIVAL_SOURCE_ROOT',Path(__file__).resolve().parents[3]))
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(Path(os.environ.get('AREA52_LOCUST_ROGUE_SOURCE_ROOT',r))/'src/server/scripts/Spells/spell_rogue.cpp').read_text();s=s[s.index('class spell_rog_cheat_death'):];rogue=block(s,'void Absorb(')
s=(r/'src/server/scripts/Spells/spell_paladin.cpp').read_text();s=s[s.index('class spell_pal_ardent_defender'):];paladin=block(s,'void Absorb(')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ROGUE@',rogue).replace('@PALADIN@',paladin)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual native Cheat Death and Ardent Defender comparison: lethal boundaries, 10/15 percent health/cap edges, extreme damage, healing cap, rank chances, shared cooldowns, capstone Vanish ownership and other-mode isolation. Matching capped rescue rule; distinct healing and reduction effects retained.')
