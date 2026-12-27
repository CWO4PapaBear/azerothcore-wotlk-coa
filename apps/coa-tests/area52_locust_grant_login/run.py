from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 native=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
 base=Path(__file__).parent.parent/'area52_steward_empowerment/lifecycle.cpp';code=base.read_text().split('int main()')[0]
 code=code.replace('#include <map>','#include <algorithm>\n#include <map>\n#include <memory>\n#include <functional>\n#include <vector>')
 support=Path(__file__).with_name('harness.cpp').read_text();pre,post=support.split('@BASE@')
 code=code.replace('struct State {bool Loaded=true,DraftResolved=true;std::set<uint32> Applied;};','struct State {bool LoginSnapshot=false,Loaded=false,DraftResolved=true,Busy=false,CollectionDeferred=false;uint32 Generation=1,CollectionFallbackMs=0;std::set<uint32> Applied,Known;};')
 code=code.replace('struct Aura{','struct ItemGuid{bool empty=true;bool IsEmpty()const{return empty;}};struct Aura{bool item=false;ItemGuid GetCastItemGUID()const{return {!item};}')
 code=code.replace('template<class T>T* Get(char const*){return &state;}','template<class T>T* Get(char const*){return &state;}template<class T>T* GetDefault(char const*){return &state;}')
 code=code.replace('struct Player{','struct Player{WorldSession session;Player(){session.owner=this;}WorldSession* GetSession(){return &session;}uint32 guid=1;')
 code=code.replace('uint32 GetGUID()const{return 1;}','uint32 GetGUID()const{return guid;}')
 code=code.replace('struct Catalog{std::map<uint32,int> BySpell{{965365,0},{916821,0},{916896,0},{931122,0},{944404,0}};}Data;','struct Catalog{std::map<uint32,int> BySpell;}Data;')
 code=code.replace('std::array<uint32,5>','std::array<uint32,20>')
 code=code.replace('bool ValidateOwnedSlots(State const&,std::array<uint32,20>const&,uint32){return true;}','bool ValidateOwnedSlots(State const& state,std::array<uint32,20>const& slots,uint32){return std::all_of(slots.begin(),slots.end(),[&](uint32 id){return !id||state.Known.contains(id);});}')
 code=code.replace('DataStore CustomData;','std::set<uint32> known{2842,56641};unsigned sharedCalls=0;bool replacementsReady=false;bool HasSpell(uint32 id)const{return known.contains(id);}bool HasActiveSpell(uint32 id)const{return HasSpell(id);}std::map<uint32,uint32> replacements;void SetTemporarySpellReplacement(uint32 from,uint32 to){replacements[from]=to;}DataStore CustomData;')
 wrapper=Path(__file__).with_name('wrapper.cpp').read_text()
 code=code.replace('SYNCHRONIZE',wrapper+extract(native,'void Synchronize(Player* player)')+'\n')
 restore=extract(native,'void RestoreArea52MysticSpellsForLogin(')
 snapshot=restore.split('    if (!ValidateSlots(')[0].replace('    using namespace AscensionMysticEnchant;', '').replace('    auto const slots = ReadSlots(player);','')+'}'
 post=post.replace('@BASE_SNAPSHOT@',snapshot)
 post=post.replace('@LOAD@',extract(native,'void InitialKnown(Player* player, State& state)')+'\n'+extract(native,'void Load(Player* player)')+'\n'+extract(native,'void FinishMysticLogin(Player* player)'))

 point=code.index('struct State ');code=code[:point]+pre+code[point:]+post
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'login.cpp';exe=Path(d)/'login';cpp.write_text(code)
  subprocess.run(['c++','-I'+str(ROOT/'src/server/coa'),'-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS actual async Mystic Load -> full Synchronize wrapper for all9 Locust Ranger enchants, delayed/busy/repeated callback, missing/stale auras, empty collection, GUID/generation rejection and othermode; shared-helper dispatch follows loaded roots, grants and replacement refresh. Catalog/DB/grant ownership APIs adapted; actual grant semantics and shared cleanup separately qualified.')
if __name__=='__main__':main()
