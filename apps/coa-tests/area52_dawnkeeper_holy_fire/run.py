from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();header=(root/'src/server/coa/Area52Dawnkeeper.h').read_text()
hot=block(unit,'    if (damagetype == DOT)\n    {\n        if (Area52Dawnkeeper::HolyFireActive(this))')
absorb=block(effects,'    if (amount > 0 && GetBase()->GetType() == UNIT_AURA_TYPE &&')
records=json.loads((scope/'dependency-records.json').read_text());setup=[];ids=[]
for first,id,rank in json.loads((scope/'ranks-effective-dawnkeeper.json').read_text()):
 if first!=14914:continue
 r=records[str(id)]['fields'];assert r[71:74]==[2,6,0] and r[96]==3;ids.append(id);setup.append('manager.rows['+str(id)+']={'+str(id)+',14914};')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@HOLYFIRE@',block(header,'inline bool HolyFireActive(')+'\n'+block(header,'inline float ModifiedAbsorbAmount(')).replace('@HOT@',hot).replace('@ABSORB@',absorb).replace('@SETUP@','\n'.join(setup)).replace('@IDS@',','.join(str(id)+'u' for id in ids))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole HolyFire active-aura predicate and exact native periodic-healing/complete-absorb adjustment blocks: everycaptured rank,10HProunding boundaries, single/multiplecasters do not multiply30%debuff, nonburning/directheal/otherDOT/realm/null/removal controls. Existing independentHoT and aura317 absorb modifiers preserved; AbsorbType69/97 only and nonpositive/noUnitAura controls. Aura enumeration/stat calculation endpoints adapted; base healing/damage/scaling lifecycle separate.')
