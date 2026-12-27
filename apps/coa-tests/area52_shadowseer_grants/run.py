from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
m=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text();f=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text()
base=(Path(__file__).parent.parent/'area52_mystic_grant_ownership/harness.cpp').read_text();base=base[:base.index('GRANT_FUNCTION')]
base=base.replace('auto const* FindPlayerSettings', 'std::vector<Setting> const* FindPlayerSettings')
base=base.replace('struct Player\n{','struct Player\n{\n    bool world=true;unsigned level=50;std::set<uint32> enchants;\n    bool IsInWorld()const{return world;}\n    unsigned GetLevel()const{return level;}\n    bool HasActiveSpell(unsigned id)const{return HasSpell(id);}\n    void SetTemporarySpellReplacement(unsigned,unsigned){}\n    bool HasSkill(unsigned)const{return false;}\n    void LearnDefaultSkill(unsigned,unsigned){}\n    void SetSkill(unsigned,unsigned,unsigned,unsigned){}\n    Setting GetPlayerSetting(std::string const& key,unsigned i)const {auto p=FindPlayerSettings(key);return p&&i<p->size()?p->at(i):Setting{};}')
functions=block(m,'bool GrantRequirementMet(')+'\n'+block(m,'void SetGrantedSpell(').replace('bool enabled, bool announce)', 'bool enabled, bool announce = true)')
loop=block(m,'    for (auto const& grant : SpellGrants)')
code=Path(__file__).with_name('harness.cpp').read_text().replace('@BASE@',base).replace('@MYSTIC@',functions).replace('@LOOP@',loop)
native='\n'.join(block(f,x) for x in ['std::uint32_t LinkedSpellRequiredLevel(', 'std::vector<KnownEntry> KnownEntries(', 'bool SynchronizeLinkedSpells('])
code=code.replace('@LINKED@',native)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-I'+str(ROOT/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Void Zone grant descriptors, all5 prerequisite ranks, native grant loop and durable SetGrantedSpell ownership; repeat/revoke/relearn/reload, independent ownership and logout guards. Actual Circle linked descriptor, serialized known-entry reader and whole SynchronizeLinkedSpells cover learn/missing restoration/revoke/reload/independent ownership and world/logout guards. Database transport, Player learning and unrelated talent/companion services are explicit adapters.')
