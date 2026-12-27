from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def rows(name):
 raw=(scope/'dbc'/(name+'.dbc')).read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);return list(struct.iter_unpack('<'+str(f)+'I',raw[20:20+n*z]))
skill=[r for r in rows('SkillLineAbility') if r[2]==53646];families=rows('CreatureFamily');spell=next(r for r in rows('Spell') if r[0]==53646);assert spell[4]&64 and spell[39]==1
source=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();native=block(source,'void SpellMgr::LoadPetLevelupSpellMap(');pet=(root/'src/server/game/Entities/Pet/Pet.cpp').read_text();learn=block(pet,'    if (PetLevelupSpellSet const* levelupSpells = GetCreatureTemplate()->family')
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;constexpr unsigned SKILL_LINE_ABILITY_LEARNED_ON_SKILL_LEARN=2;
#define LOG_INFO(...) Log(__VA_ARGS__)
template<class...T>void Log(T...){}
unsigned getMSTime(){return 0;}unsigned GetMSTimeDiffToNow(unsigned){return 0;}
struct SkillLineAbilityEntry{unsigned SkillLine,Spell,AcquireMethod;};struct CreatureFamilyEntry{unsigned ID,skillLine[2];};
struct Families{std::map<unsigned,CreatureFamilyEntry>rows;CreatureFamilyEntry const*LookupEntry(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}unsigned GetNumRows(){return rows.empty()?0:rows.rbegin()->first+1;}}sCreatureFamilyStore;
struct SpellInfo{unsigned Id=53646,SpellLevel=1;};using PetLevelupSpellSet=std::set<std::pair<unsigned,unsigned>>;
struct SpellMgr{SpellInfo info;bool exists=true;std::vector<SkillLineAbilityEntry>skills;std::map<unsigned,PetLevelupSpellSet>mPetLevelupSpellMap;SpellInfo const*GetSpellInfo(unsigned id){return id==53646&&exists?&info:nullptr;}std::vector<SkillLineAbilityEntry const*>GetSkillLineAbilitiesBySkillLine(unsigned line){std::vector<SkillLineAbilityEntry const*>out;for(auto const&r:skills)if(r.SkillLine==line)out.push_back(&r);return out;}PetLevelupSpellSet const*GetPetLevelupSpellList(unsigned family){auto i=mPetLevelupSpellMap.find(family);return i==mPetLevelupSpellMap.end()?nullptr:&i->second;}void LoadPetLevelupSpellMap();}manager,*sSpellMgr=&manager;
struct Scripts{bool CanUnlearnSpellSet(void*,unsigned,unsigned){return true;}}scripts,*sScriptMgr=&scripts;
struct CreatureTemplate{unsigned family;};struct Pet{CreatureTemplate info;std::set<unsigned>learned;CreatureTemplate const*GetCreatureTemplate(){return &info;}void learnSpell(unsigned id){learned.insert(id);}void unlearnSpell(unsigned id,bool){learned.erase(id);}void Update(unsigned level){bool const blood=false;@LEARN@}};
@NATIVE@
int main(){manager.skills={@SKILLS@};for(auto row:std::vector<CreatureFamilyEntry>{@FAMILIES@})sCreatureFamilyStore.rows[row.ID]=row;manager.LoadPetLevelupSpellMap();for(unsigned id:{15u,16u,17u,23u,29u}){assert(manager.mPetLevelupSpellMap.at(id).contains({1,53646}));for(unsigned level:{1u,4u,20u,80u}){Pet pet{{id},{}};pet.Update(level);pet.Update(level);assert(pet.learned==std::set<unsigned>{53646});pet.Update(0);assert(pet.learned.empty());}}Pet unknown{{99999},{}};unknown.Update(80);assert(unknown.learned.empty());manager.exists=false;manager.LoadPetLevelupSpellMap();assert(manager.mPetLevelupSpellMap.empty());manager.exists=true;manager.info.SpellLevel=0;manager.LoadPetLevelupSpellMap();assert(manager.mPetLevelupSpellMap.empty());}
'''.replace('@LEARN@',learn).replace('@NATIVE@',native).replace('@SKILLS@',','.join('{'+','.join(map(str,[r[1],r[2],r[9]]))+'}' for r in skill)).replace('@FAMILIES@',','.join('{'+str(r[0])+',{'+str(r[5])+','+str(r[6])+'}}' for r in families))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS actual53646 level1/passive skill rows ->whole native LoadPetLevelupSpellMap ->exact native PetInitLevelup family branch forImp/Voidwalker/Succubus/Felhunter/Felguard; levels1/4/20/80/repeat/downlevel0/unknownfamily/missingSpell/zeroLevel guards. Earlier0level passive-path assumption rejected and superseded; no gameplay acquisition defect. Petlearn/default aura application and unlearn veto transport adapted.')
