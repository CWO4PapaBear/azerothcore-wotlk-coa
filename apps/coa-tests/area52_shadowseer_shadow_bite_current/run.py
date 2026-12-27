from pathlib import Path
import json,os,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();native=block(unit,'uint32 Unit::GetDoTsByCaster(')+'\n'+block(unit,'SpellSchoolMask RoothoundBiteSchool(')+'\n'+block(unit,'uint32 CountShadowBiteDots(')
bonus=block(unit,'            if (spellProto->SpellFamilyFlags[1] & 0x00400000 && IsPet())')
mana=block(effects,'                    else if (m_spellInfo->SpellFamilyFlags[1] & 0x400000)').replace('else if','if',1)
native+='\nfloat Unit::DamageBonus(Unit const*victim,SpellInfo const*spellProto,float DoneTotalMod){'+bonus+'return DoneTotalMod;}'
native+='\nvoid Mana(Unit*m_caster,SpellInfo const*m_spellInfo){'+mana+'}'
records=json.loads((T/'dependency-records.json').read_text());ids=[int(i) for i,v in records.items() if v['name']=='Shadow Bite'];assert ids==[54049,54050,54051,54052,54053]
for id in ids:
 f=records[str(id)]['fields'];assert f[71]==2 and f[208]==5 and f[210]&0x400000 and f[82]+f[76]==15
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@IDS@',','.join(map(str,ids)))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS legacy all5 native ShadowBite rank characterization: owner-only Shadow periodicdamage/percent/leech acrossallclasses, hybridShadow included, other schools/foreign/zero/heals excluded;0..10effects andexistingbonuses. Legacy allschool3/89 behavior preserved; unrelatedpet/wrongfamily/absentowner guards andunselectedImprovedFelhunter4/8mana retained. Native rank/twin maps and worldaura transport adapters explicit.')
