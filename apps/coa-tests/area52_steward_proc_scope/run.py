from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 native=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text();auras=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();mystic=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
 base=Path(__file__).parent.parent/'area52_steward_connected/harness.cpp';code=base.read_text().split('int main()')[0]
 code=code.replace('bool enabled=false;', '''using uint8=std::uint8_t;struct Player;struct Unit{virtual ~Unit()=default;virtual Player* ToPlayer(){return nullptr;}virtual Player* GetSpellModOwner(){return nullptr;}};struct Player:Unit{bool area=true;Player* ToPlayer()override{return this;}template<class T>void ApplySpellMod(uint32,int,T&) {}};bool enabled=false;''')
 code=code.replace('bool Enabled(){return enabled;}','bool Enabled(){return enabled;}bool Applies(Player const* p){return enabled&&p&&p->area;}')
 code=code.replace('struct SpellInfo{','struct SpellInfo{uint32 ProcCharges=0;')
 code=code.replace('float Chance=0;','uint32 Charges=0;float Chance=0;')
 code=code.replace('struct SpellMgr{','using SpellProcMap=std::map<uint32,SpellProcEntry>;struct SpellMgr{SpellProcMap mSpellProcMap;mutable bool lastScope=false;SpellProcEntry const* GetSpellProcEntryForActor(uint32,Player const*)const;')
 code=code.replace('GetSpellProcEntry(uint32 spellId,[[maybe_unused]] bool allowPlayerScopedOverrides=true)const{','GetSpellProcEntry(uint32 spellId,[[maybe_unused]] bool allowPlayerScopedOverrides=true)const{lastScope=allowPlayerScopedOverrides;')
 full=extract(native,'SpellProcEntry const* SpellMgr::GetSpellProcEntry(');tail=full[full.index('    SpellProcMap::const_iterator itr'):].rsplit('}',1)[0]
 code=code.replace(' return nullptr;}}manager;',tail+'}}manager;')
 code=code.replace('@PROC@',extract(native,'    if ((spellId == 44404 || spellId == 54486 || spellId == 54488 || spellId == 81389 || spellId == 986164)')).replace('@GATE@',extract(mystic,'        if (spell == 986162 || spell == 81389 || spell == 944401)'))
 wrapper='SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(uint32 spellId,Player const* actor)const{(void)actor;return GetSpellProcEntry(spellId);}'
 if 'SpellMgr::GetSpellProcEntryForActor(' in native:wrapper=extract(native,'SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(')
 code+=wrapper+'\n'+Path(__file__).with_name('harness.cpp').read_text().replace('@CHARGES@',extract(auras,'uint8 Aura::CalcMaxCharges('))
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'scope.cpp';exe=Path(d)/'scope';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS current native override branch plus original proc-map fallback and actor wrapper: enabled realm non-FreePick/null actor gets exact stored entry, FreePick gets scoped metadata, explicit-caster construction preserves context; baseline proxy reproduces existing unscoped lookup')
if __name__=='__main__':main()
