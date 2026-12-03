from pathlib import Path
import subprocess,tempfile,json,re
ROOT=Path(__file__).resolve().parents[3]
def extract(s,start):
 a=s.index(start);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 rows=json.loads(Path(__file__).with_name('final-records.json').read_text(encoding='utf-8-sig'));records={r['id']:r for r in rows};res=[r for r in rows if r['name'] in ('Resurrection','Revive')];assert len(res)==14 and all(r['effects'][0]==113 and r['attributes'][0]&0x10000000 for r in res)
 assert records[1706]['targetsA']==[57,57,57] and records[1706]['interrupts'][1]&2
 assert records[126]['misc'][0]==4277 and records[126]['miscB'][0]==65
 spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();a=spell.index('        if (reqCombat && m_caster->IsInCombat() && !m_spellInfo->CanBeUsedInCombat())');b=spell.index('\n    }',a);combat=spell[a:b]
 a=spell.index('    if (reqCombat && !m_spellInfo->CanBeUsedInCombat() &&');combat+='\n'+extract(spell,spell[a:spell.index('\n',a)])+'\n'
 a=spell.index('                case TARGET_CHECK_RAID:',spell.index('case TARGET_CHECK_RAID_CLASS:',spell.index('WorldObjectSpellTargetCheck')));b=spell.index('                case TARGET_CHECK_CORPSE:',a);raid=spell[a:b]
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@COMBAT@',combat).replace('@RAID@',raid)
 info=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text();code=code.replace('@CANCOMBAT@',extract(info,'bool SpellInfo::CanBeUsedInCombat()'))
 summon=(ROOT/'src/server/game/Entities/Creature/TemporarySummon.cpp').read_text()
 for name in ['InitStats','InitSummon','Update','RemoveFromWorld']:
  method=extract(summon,'void Puppet::'+name+'(');method=re.sub(r'LOG_INFO\([^\n]*\);','(void)p;',method);code=code.replace('@'+name+'@',method)
 health=(ROOT/'src/server/game/Entities/Creature/CreatureData.h').read_text();code=code.replace('@HEALTH@',extract(health,'uint32 GenerateHealth('))
 code=code.replace('@ATTRS@',','.join(str(r['attributes'][0])+'u' for r in res))
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'utility.cpp';exe=Path(d)/'utility';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS14actual Resurrection/Revive peaceful flags through native CanBeUsedInCombat+combat/encounter gates; actualraid target filter forLevitate1706; Eye126 nativePuppet init/possess/death/remove and nativehealth producer with current4277template0.33multiplier. Full charm movement/control engine and world population APIs adapted; existing Eye callback cleanup and Levitate movement/interrupt suites compose separately.')
if __name__=='__main__':main()
