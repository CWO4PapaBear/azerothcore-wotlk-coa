
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
source=(root/'src/server/coa/AscensionBulwark.cpp').read_text();start=source.index('class aura_area52_avatar_movement');end=source.index('class aura_area52_tank_stance',start);aura=source[start:end]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();start=unit.index('    if (mtype == MOVE_RUN && AscensionFreePick::Applies(ToPlayer()))');end=unit.index('\n    SetSpeed(mtype, speed, forced);',start);speed=unit[start:end]
defs=(root/'src/server/shared/SharedDefines.h').read_text();mechanic=int(re.search(r'\bMECHANIC_ROOT\s*=\s*(\d+)',defs)[1]);assert mechanic<64
record=json.loads((scope/'dependency-records.json').read_text())['86380']['fields'];assert record[71:74]==[6,6,6] and record[95:98]==[79,87,305] and record[80]+record[74]==15 and record[81]-4294967296+record[75]==-20 and record[82]+record[76]==80
assert '86380\taura_area52_avatar_movement' in (scope/('sql-'+os.environ['STORM_REALM'])/'scripts.tsv').read_text()
assert '86380\t74996' in (scope/('sql-'+os.environ['STORM_REALM'])/'linked.tsv').read_text()
code=r'''
#include <cassert>
#include <cstdint>
#include <cmath>
#include <map>
using uint32=std::uint32_t;using uint64=std::uint64_t;using AuraEffectHandleModes=int;
constexpr int IMMUNITY_MECHANIC=0,MECHANIC_ROOT=@ROOT@,EFFECT_2=2,SPELL_AURA_MOD_MINIMUM_SPEED=305,AURA_EFFECT_HANDLE_REAL=1,MOVE_RUN=1;
#define PrepareAuraScript(...) public:
#define AuraEffectApplyFn(...) 0
#define AuraEffectRemoveFn(...) 0
struct Hook{void operator+=(int){}};
struct AuraEffect{int amount=80;int GetAmount()const{return amount;}};
struct Unit{bool player=true,realm=true,avatar=true;int removedRoots=0;uint64 removedMask=0;std::map<uint32,bool> immunity;AuraEffect effect;Unit* ToPlayer(){return player?this:nullptr;}AuraEffect const* GetAuraEffect(int id,int index){assert(id==86380&&index==2);return avatar?&effect:nullptr;}void ApplySpellImmune(uint32 source,int kind,int mechanic,bool apply){assert(kind==IMMUNITY_MECHANIC&&mechanic==MECHANIC_ROOT);immunity[source]=apply;}void RemoveAurasWithMechanic(uint64 mask){++removedRoots;removedMask=mask;}};
namespace AscensionFreePick{bool Applies(Unit* p){return p&&p->realm;}}
bool Applies(Unit* p){return AscensionFreePick::Applies(p?p->ToPlayer():nullptr);}
struct AuraScript{virtual ~AuraScript()=default;virtual bool Load(){return true;}virtual void Register(){}Unit* target=nullptr;uint32 id=86380;Hook AfterEffectApply,AfterEffectRemove;Unit* GetTarget(){return target;}Unit* GetUnitOwner(){return target;}uint32 GetId(){return id;}};
@AURA@
struct Movement:Unit{float FinalSpeed(float speed,int mtype){@SPEED@ return speed;}};
int main(){Movement player;AuraEffect effect;aura_area52_avatar_movement aura;aura.target=&player;assert(aura.Load());aura.Apply(&effect,1);assert(player.immunity[86380]&&player.removedRoots==1&&player.removedMask==(1ULL<<MECHANIC_ROOT));
player.immunity[777]=true;aura.Remove(&effect,1);assert(!player.immunity[86380]&&player.immunity[777]);aura.Apply(&effect,1);assert(player.immunity[86380]);
for(float incoming:{0.f,.1f,.79f,.8f,1.f,1.5f,3.f}){assert(std::abs(player.FinalSpeed(incoming,MOVE_RUN)-.8f)<.00001f);assert(player.FinalSpeed(incoming,0)==incoming);player.avatar=false;assert(player.FinalSpeed(incoming,MOVE_RUN)==incoming);player.avatar=true;player.realm=false;assert(player.FinalSpeed(incoming,MOVE_RUN)==incoming);player.realm=true;player.player=false;assert(player.FinalSpeed(incoming,MOVE_RUN)==incoming);player.player=true;}
player.realm=false;assert(!aura.Load());player.realm=true;player.player=false;assert(!aura.Load());aura.target=nullptr;assert(!aura.Load());
}
'''.replace('@ROOT@',str(mechanic)).replace('@AURA@',aura).replace('@SPEED@',speed)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native Avatar movement aura Load/Apply/Remove and registration compilation, per-source root immunity/removal, actual final UpdateSpeed Area52 branch fixes running at80%under incoming slows/haste and excludes unrelatedrealm/NPC/nonrun/noaura. Mounted15%physicaldamage/-20%all-damage/80%speed and growth linked74996 checked. Earlier speed calculation/root storage/event transport and size consumer remain adapters or separate gates.')
