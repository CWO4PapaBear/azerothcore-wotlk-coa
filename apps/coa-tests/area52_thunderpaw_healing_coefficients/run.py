from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];source=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
a=source.index('    float coeff = spellProto->Effects[effIndex].BonusMultiplier;',source.index('uint32 Unit::SpellDamageBonusDone('));b=source.index('    if (agilityDamage)\n        *agilityDamage *= DoneTotalMod;',a);damage=source[a:b]
a=source.index('    float coeff = spellProto->Effects[effIndex].BonusMultiplier;',source.index('uint32 Unit::SpellHealingBonusDone('));b=source.index('    for (uint8 i = 0; i < MAX_SPELL_EFFECTS;',a);healing=source[a:b]
code=(root/'apps/coa-tests/area52_dawnkeeper_coefficients/coefficient-harness.cpp').read_text();code=code[:code.index('struct Spell{Unit*m_caster;')]
code=code.replace('unsigned Calculate(SpellInfo const*spellProto){','unsigned Calculate(SpellInfo const*spellProto,unsigned effIndex,int damagetype,bool heal){')
code=code.replace('Unit*victim=this;unsigned effIndex=0,stack=1;int damagetype=0;','Unit*victim=this;unsigned stack=1,healamount=0;')
code='// No coefficient auras or battleground adjustment in these fixtures.\nfloat ApplyAscensionCoefficientMods(void const*, bool, bool, float value) { return value; }\nnamespace AscensionBattlegroundCombat {\n    float StatTermAttackPower(void const*, void const*, unsigned, int, float value) { return value; }\n}\n'+code.replace('@NATIVE@','if(heal){'+healing+'}else{'+damage+'}')
cases=[]
def f(v):return repr(float(v))+'f'
for row in json.loads(Path(__file__).with_name('coefficient-cases.json').read_text()):
 bonus=row['bonus'];dot=row['dot'];coeff=bonus[1 if dot else 0] if bonus else row['dbc'];ap=bonus[3 if dot else 2] if bonus else 0
 if not bonus and row['dmgclass']==0:coeff=ap=0
 cases.append('{SpellInfo i;i.Id='+str(row['spell'])+';i.DmgClass='+str(row['dmgclass'])+';i.Effects['+str(row['slot'])+'].BonusMultiplier='+f(row['dbc'])+';SpellBonusEntry b{'+','.join(f(v) for v in (bonus or [0]*4))+'};manager.bonus='+('&b' if bonus else 'nullptr')+';Run(i,'+str(row['slot'])+','+('2' if dot else '0')+','+str(row['heal']).lower()+','+f(coeff)+','+f(ap)+');}')
 if 'supplied_sp' in row:
  cases[-1]=cases[-1][:-1]+'Unit guardian;guardian.sp='+str(row['supplied_sp'])+';guardian.ap=0;assert(guardian.Calculate(&i,0,0,false)==unsigned(int('+str(row['supplied_sp'])+'*('+f(coeff)+'*100/100))));}'
code+=r'''
void Run(SpellInfo const&i,unsigned slot,int type,bool heal,float spCoeff,float apCoeff){Unit p;p.sp=1000;p.ap=0;assert(p.Calculate(&i,slot,type,heal)==unsigned(int(1000*(spCoeff*100/100))));p.sp=0;p.ap=1000;assert(p.Calculate(&i,slot,type,heal)==unsigned(int(1000*apCoeff)));p.sp=1000;assert(p.Calculate(&i,slot,type,heal)==unsigned(int(1000*(spCoeff*100/100))+int(1000*apCoeff)));p.coeffMod=1.2f;assert(p.Calculate(&i,slot,type,heal)==unsigned(int(1000*(spCoeff*100*1.2f/100))+int(1000*apCoeff)));}
int main(){@CASES@}
'''.replace('@CASES@','\n'.join(cases))
code=code.replace(';manager.bonus=', ';(void)b;manager.bonus=')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS'+str(len(cases))+' native damage/healing coefficient consumer cases: selected rank direct/periodic effects and explicit child records; exact pinned SQL override/DBC fallback, independent SP/AP, coefficient spellmod and integer truncation. Rankfallback resolved from pinned SQL in data preparation; base amount/targets/crit/resistance and upstream aggregate benefit/levelpenalty adapters remain separate.')
