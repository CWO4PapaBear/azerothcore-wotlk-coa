from pathlib import Path
import subprocess,tempfile,struct
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionSummonedEffects.cpp').read_text();apply=extract(source,'static void ApplyArea52StewardTalentContract(');refresh=extract(source,'void RefreshArea52StewardTalentContracts(')
 fp=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();init=extract(fp,'void Initialize(bool enabled)');assert init.index('Active = enabled && LoadCatalog(Data)')<init.index('RefreshArea52StewardTalentContracts();')
 assert 'ApplyArea52StewardTalentContract(info);' in extract(source[source.index('class Area52DruidControlContracts'):],'void OnLoadSpellCustomAttr(')
 code=r'''
#include <cassert>
#include <map>
using uint32=unsigned;constexpr unsigned EFFECT_1=1,SPELL_AURA_MOD_SPELL_HEALING_OF_STAT_PERCENT=175,SPELL_AURA_MOD_MELEE_RANGED_HASTE=192,STAT_INTELLECT=3;
struct Effect{int ApplyAuraName=0,MiscValue=0,BasePoints=0,DieSides=0;bool operator==(Effect const&)const=default;};struct SpellInfo{unsigned Id;Effect Effects[3];bool operator==(SpellInfo const&)const=default;};
namespace AscensionFreePick{bool ready=false;bool Enabled(){return ready;}}
struct Manager{std::map<unsigned,SpellInfo> rows;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager;auto sSpellMgr=&manager;
@APPLY@
@REFRESH@
int main(){
 for(unsigned id:{31837u,31838u,31839u})manager.rows[id]={id,{{174,2,3,1},{175,2,3,1},{}}};
 manager.rows[16886]={16886,{{65,0,19,1},{31,0,-1,1},{108,10,-1,1}}};
 auto before=manager.rows;RefreshArea52StewardTalentContracts();assert(manager.rows==before);
 AscensionFreePick::ready=true;RefreshArea52StewardTalentContracts();for(unsigned id:{31837u,31838u,31839u}){assert(manager.rows[id].Effects[1].MiscValue==3);assert(manager.rows[id].Effects[0]==before[id].Effects[0]);}
 assert(manager.rows[16886].Effects[1].ApplyAuraName==192&&manager.rows[16886].Effects[1].BasePoints==19&&manager.rows[16886].Effects[1].DieSides==1);assert(manager.rows[16886].Effects[0]==before[16886].Effects[0]);
 auto after=manager.rows;RefreshArea52StewardTalentContracts();assert(manager.rows==after);
 manager.rows=before;for(auto&[id,row]:manager.rows)ApplyArea52StewardTalentContract(&row);assert(manager.rows==after);
 ApplyArea52StewardTalentContract(nullptr);manager.rows.clear();RefreshArea52StewardTalentContracts();assert(manager.rows.empty());
 SpellInfo unrelated{999,{{},{175,2,3,1},{}}};auto original=unrelated;ApplyArea52StewardTalentContract(&unrelated);assert(unrelated==original);
 SpellInfo wrong{31837,{{},{4,2,3,1},{}}};auto wrongBefore=wrong;ApplyArea52StewardTalentContract(&wrong);assert(wrong==wrongBefore);
 AscensionFreePick::ready=false;for(auto&[id,row]:before)ApplyArea52StewardTalentContract(&row);assert(before.at(31837).Effects[1].MiscValue==2);
}
'''.replace('@APPLY@',apply).replace('@REFRESH@',refresh)
 raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert(f,z)==(234,936);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
 for id,chance in ((16880,33),(61345,66),(61346,100)):assert rows[id][35]==chance and rows[id][116]==16886
 duration=Path('/data/dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',duration);assert(f,z)==(4,16);dur={r[0]:r for r in struct.iter_unpack('<I3i',duration[20:20+n*z])};assert dur[rows[16886][40]][1]==4000
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native metadata unready->catalogready correction, allHolyGuidanceranks/NatureGrace, repeatedrefresh/reload, missingrecords, otherrealm and unrelatedeffect isolation; DBC33/66/100% and4secbuff. Startup caller order asserted, process startup not launched.')
if __name__=='__main__':main()
