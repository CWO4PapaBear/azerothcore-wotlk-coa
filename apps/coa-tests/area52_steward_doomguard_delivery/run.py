from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,start):
 a=s.index(start);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();native=extract(effects,'void Spell::EffectSummonType(')
 prefix=native[:native.index('    switch (properties->Category)')]
 start=native.index('                        float radius = m_spellInfo->Effects[effIndex].CalcRadius();');end=native.index('            }//switch',start)
 branch=native[start:end];branch=branch[:branch.rfind('                    }')]

 method=prefix+'assert(properties->Id==1221&&properties->Category==0&&properties->Type==0&&!(properties->Flags&512));\n'+branch+'}\n'
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@SUMMON@',method)
 code=code.replace('@FORWARD@',extract((ROOT/'src/server/game/Entities/Object/Object.cpp').read_text(),'TempSummon* WorldObject::SummonCreature(uint32 entry, Position const&'))
 warlock=(ROOT/'src/server/scripts/Spells/spell_warlock.cpp').read_text().split('class spell_warl_curse_of_doom :')[1];code=code.replace('@CALLBACK@',extract(warlock,'void OnRemove('))
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'doom.cpp';exe=Path(d)/'doom';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS Doom native death/expiry/XP callback into exact18662 wild-summon branch and actual WorldObject->Map forwarding: one11859 at corpse destination,15s timed, original player summoner, ordinary visibility, no allied ownership, missingentry/properties/caster/map/create guards. Map creature allocation/AI engine adapted; current template spells and summon properties read separately.')
if __name__=='__main__':main()
