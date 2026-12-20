
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def function(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
raw=(scope/'dbc/Spell.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',raw);assert(fields,size)==(234,936)
rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+count*size])}
duration=(scope/'dbc/SpellDuration.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',duration);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',duration[20:20+count*size])}
for spell,school in [(863375,8),(863376,4),(863377,16)]:
 r=rows[spell];assert r[71]==6 and r[95]==79 and r[110]==school and r[80]+r[74]==5 and durations[r[40]]==12000
source=(root/'src/server/coa/Area52FollowupProcs.inc').read_text();native=source[:source.index('class spell_area52_shared_might')]
defs=(root/'src/server/game/Spells/SpellMgr.h').read_text()+(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/SpellDefines.h').read_text()
constants={name:int(re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)[1],0) for name in ['PROC_FLAG_DONE_PERIODIC','PROC_HIT_CRITICAL']}
cases=[]
records=json.loads((scope/'dependency-records.json').read_text());ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text())
for first,spell,rank in ranks:
 if first in [8042,8050,8056]:cases.append(f'Run({spell},{first},{dict([(8042,863375),(8050,863376),(8056,863377)])[first]});')
assert len(cases)>20
code=r'''
#include <cassert>
#include <cstdint>
#include <initializer_list>
#include <map>
#include <vector>
#include <algorithm>
using uint32=std::uint32_t;using int32=std::int32_t;
constexpr int EFFECT_0=0,EFFECT_1=1,EFFECT_ALL=3,SPELL_AURA_PROC_TRIGGER_SPELL=42,MINUTE=60,IN_MILLISECONDS=1000;
constexpr uint32 PROC_FLAG_DONE_PERIODIC=@PERIODIC@,PROC_HIT_CRITICAL=@CRITICAL@;
#define PrepareAuraScript(...) public:
#define AuraCheckProcFn(...) 0
#define AuraEffectProcFn(...) 0
struct Hook{void operator+=(int){}};
struct Info{uint32 Id=0;Info const* root=nullptr;Info const* GetFirstRankSpell()const{return root?root:this;}};using SpellInfo=Info;
struct Manager{std::map<uint32,Info> rows;Info const* GetSpellInfo(uint32 id){auto it=rows.find(id);return it==rows.end()?nullptr:&it->second;}} manager;auto* sSpellMgr=&manager;
struct Aura{uint32 stacks=0;int duration=0,maxDuration=0;uint32 GetStackAmount(){return stacks;}void SetMaxDuration(int n){maxDuration=n;}void SetDuration(int n){duration=n;}int GetMaxDuration(){return maxDuration;}};
struct AuraEffect{int index=0;int GetEffIndex()const{return index;}};
struct Player;
struct Unit{bool player=true,area52=true;std::vector<uint32> casts;std::map<uint32,Aura> auras;Player* ToPlayer();bool HasAura(uint32 id){return auras.count(id);}Aura* GetAura(uint32 id,uint32=0){auto it=auras.find(id);return it==auras.end()?nullptr:&it->second;}uint32 GetGUID(){return 17;}uint32 GetLevel(){return 80;}void CastSpell(Unit* target,uint32 id,bool,void*,AuraEffect const*){assert(target==this);casts.push_back(id);}void CastCustomSpell(Unit*,uint32,int32*,int32*,int32*,bool,void*,AuraEffect const*){assert(false);}};
struct Player:Unit{std::vector<uint32> GetSpellInteractionOrigins(uint32){return {};}};Player* Unit::ToPlayer(){return player?static_cast<Player*>(this):nullptr;}
namespace AscensionFreePick{bool Applies(Player* p){return p&&p->area52;}}
struct Damage{uint32 amount=1;uint32 GetDamage(){return amount;}};
struct ProcEventInfo{Unit* actor=nullptr;Unit* target=nullptr;Info const* info=nullptr;Damage* damage=nullptr;bool healing=false;uint32 type=0,hit=0;Unit* GetActor(){return actor;}Unit* GetActionTarget(){return target;}Info const* GetSpellInfo(){return info;}Damage* GetDamageInfo(){return damage;}void* GetHealInfo(){return healing?this:nullptr;}uint32 GetTypeMask(){return type;}uint32 GetHitMask(){return hit;}};
struct AuraScript{virtual ~AuraScript()=default;virtual bool Validate(SpellInfo const*){return true;}virtual void Register(){}Unit* target=nullptr;uint32 id=863372;bool prevented=false;Hook DoCheckProc,OnEffectProc;uint32 GetId(){return id;}Unit* GetTarget(){return target;}void PreventDefaultAction(){prevented=true;}bool ValidateSpellInfo(std::initializer_list<uint32> ids){for(auto id:ids)if(!manager.GetSpellInfo(id))return false;return true;}};
#include "Area52FollowupProcRules.h"
@NATIVE@
void Run(uint32 id,uint32 root,uint32 expected){
 Info first{root,nullptr},info{id,&first};Player owner,other;Damage damage;AuraEffect effect;spell_area52_followup_proc script;script.target=&owner;ProcEventInfo event{&owner,&other,&info,&damage,false,0,0};
 assert(script.CheckProc(event));script.HandleProc(&effect,event);assert(script.prevented&&owner.casts==std::vector<uint32>{expected});
 owner.casts.clear();event.type=PROC_FLAG_DONE_PERIODIC;assert(!script.CheckProc(event));event.type=0;
 damage.amount=0;assert(!script.CheckProc(event));damage.amount=1;
 event.damage=nullptr;event.healing=true;assert(!script.CheckProc(event));event.damage=&damage;event.healing=false;
 event.actor=&other;assert(!script.CheckProc(event));event.actor=&owner;
 owner.area52=false;assert(!script.CheckProc(event));owner.area52=true;
 owner.player=false;assert(!script.CheckProc(event));owner.player=true;
 event.info=nullptr;assert(!script.CheckProc(event));event.info=&info;
 for(uint32 wrong:{403u,421u,51505u,954807u,863375u}){Info unrelated{wrong,nullptr};event.info=&unrelated;assert(!script.CheckProc(event));}
}
int main(){@CASES@ spell_area52_followup_proc script;@VALIDATE@ assert(script.Validate(nullptr));manager.rows.erase(863376);assert(!script.Validate(nullptr));}
'''.replace('@PERIODIC@',str(constants['PROC_FLAG_DONE_PERIODIC'])).replace('@CRITICAL@',str(constants['PROC_HIT_CRITICAL'])).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
validate=function(native,'bool Validate(');ids=re.findall(r'\b\d{4,}\b',validate);code=code.replace('@VALIDATE@',''.join('manager.rows['+i+']=Info{'+i+',nullptr};' for i in ids))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native Booming Echoes Validate/Facts/CheckProc/HandleProc and registration compilation: all Shock ranks, matching school helper, owner/realm/player/periodic/positive-damage/heal/null/unrelated rejection, missing-helper cold validation; all three mounted helpers grant5%matching-school damage for12seconds. Proc transport, aura installation/duration clock and final damage consumer remain separate gates.')
