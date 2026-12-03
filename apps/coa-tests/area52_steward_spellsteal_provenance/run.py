from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,start):
 a=s.index(start);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text()
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
 storage=(ROOT/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text()
 code=(Path(__file__).parent.parent/'area52_steward_spellsteal_transfer/harness.cpp').read_text().split('int main(){')[0]
 code=code.replace('struct SpellInfo{','constexpr int DISPEL_MAGIC=1,SPELL_ATTR4_CANNOT_BE_STOLEN=64;\nstruct SpellInfo{int Dispel=1;bool passive=false,positive=true,blocked=false;bool IsPassive()const{return passive;}bool IsPositive()const{return positive;}')
 code=code.replace('bool HasAttribute(int)const{return charge;}','bool HasAttribute(int flag)const{return flag==64?blocked:charge;}')
 code=code.replace('struct Unit;','struct Unit;\nstruct Player;\nnamespace AscensionFreePick{bool Enabled();bool Applies(Player const*);}\n')
 code=code.replace('bool single=false,applied=false;','SpellInfo const* m_triggeredByAuraSpellInfo=nullptr;SpellInfo const* GetTriggeredByAuraSpellInfo(){return m_triggeredByAuraSpellInfo;}void SetTriggeredByAuraSpellInfo(SpellInfo const*);bool single=false,applied=false;')
 code=code.replace('using AuraMap=','virtual ~Unit()=default;virtual Player* ToPlayer(){return nullptr;}\n using AuraMap=')
 header=ROOT/'src/server/coa/Area52SpellSteal.h'
 rules=(header if header.exists() else Path(__file__).with_name('rules.h')).read_text().replace('#include "SpellInfo.h"','')
 setup=Path(__file__).with_name('harness.cpp').read_text()
 code=code.replace('@TRANSFER@',rules+'\n'+extract(aura,'void Aura::SetTriggeredByAuraSpellInfo(')+'\n'+setup.split('@TESTS@')[0]+'\n'+extract(unit,'void Unit::RemoveAurasDueToSpellBySteal('))
 a=storage.index('        SpellInfo const* sourceAura = aura->GetTriggeredByAuraSpellInfo();');b=storage.index('        trans->Append(stmt);',a)
 save=storage[a:b]
 a=storage.index('                if (AscensionFreePick::Enabled() && getClass() == CLASS_HERO && caster_guid == GetGUID() &&') if '                if (AscensionFreePick::Enabled() && getClass() == CLASS_HERO && caster_guid == GetGUID() &&' in storage else storage.index('                if ((AscensionFreePick::Enabled() && getClass() == CLASS_HERO && caster_guid == GetGUID() &&')
 if '                bool const spellStealSource =' in storage:a=storage.index('                bool const spellStealSource =')
 b=storage.index('                aura->ApplyForTargets();',a);load=storage[a:b]
 code+='\nvoid Player::Save(Aura* aura){int index=0;Stmt* stmt=&statement;'+save+'}\n'
 code+='void Player::Load(Aura* aura,uint32 source){Field fields[16]{};fields[15].value=source;auto caster_guid=aura->GetCasterGUID();auto spellid=aura->GetId();auto spellInfo=aura->GetSpellInfo();(void)spellInfo;'+load+'}\n'
 code+=setup.split('@TESTS@')[1]
 spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text()
 assert 'm_spellAura->SetTriggeredByAuraSpellInfo(m_triggeredByAuraSpell.spellInfo);' in spell
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'provenance.cpp';exe=Path(d)/'provenance';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS actual repeated Spellsteal transfer plus native save/load source expressions and source reset setter; independent, malformed-source, other-mode and missing-source guards. Full database serialization/Spell cast dispatcher remain separate.')
if __name__=='__main__':main()
