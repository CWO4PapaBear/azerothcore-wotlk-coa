
from pathlib import Path
import os,json,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
def clean(text):return '\n'.join(line for line in text.splitlines() if not line.startswith('#include "'))
source=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();start=source.index('    void IsSummonedBy(');end=source.index('    void Act(',start);initial=source[start:end]
schedule='events.ScheduleEvent(EVENT_ACT, Milliseconds(row->Milliseconds));';assert initial.count(schedule)>=1
records=json.loads((scope/'dependency-records.json').read_text());ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text());ids=[spell for first,spell,rank in ranks if first==954518];assert len(ids)==8
payload=records['954519']['fields'];dur=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',dur);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',dur[20:20+n*z])};duration=durations[payload[40]];assert duration>0
cases=[]
for spell in ids:
 r=records[str(spell)]['fields'];cases.append(f'Check({spell},{r[110]});')
code=r'''
#include <cassert>
#include <cstdint>
#include <algorithm>
#include <map>
#include <vector>
#include "AscensionSummonedEffects.h"
using namespace AscensionSummonedEffects;using uint8=std::uint8_t;using uint16=std::uint16_t;using uint32=std::uint32_t;using int32=std::int32_t;
@DURATION@
Milliseconds randtime(Milliseconds low,Milliseconds){return low;}
@EVENT_HEADER@
@EVENT_SOURCE@
constexpr int EVENT_ACT=1,TEMPSUMMON_MANUAL_DESPAWN=1;constexpr uint32 PAYLOAD_GRACE_MS=500;
struct AuraEffect{};
struct Unit{bool temp=true;int casts=0,despawn=0,manual=0;uint32 spell=0,original=0;Unit* ToTempSummon(){return temp?this:nullptr;}float GetPositionX(){return 1;}float GetPositionY(){return 2;}float GetPositionZ(){return 3;}uint32 GetGUID(){return 17;}void CastSpell(float x,float y,float z,uint32 id,bool,void*,AuraEffect const*,uint32 guid){assert(x==1&&y==2&&z==3);++casts;spell=id;original=guid;}void CastSpell(Unit*,uint32,bool,void*,void*,uint32){assert(false);}void SetTempSummonType(int mode){manual=mode;}void DespawnOrUnsummon(Milliseconds ms){despawn=ms.count();}};using Creature=Unit;using TempSummon=Unit;
struct SpellInfo{int GetMaxDuration()const{return @PAYLOAD_DURATION@;}};
struct Manager{SpellInfo info;SpellInfo const* GetSpellInfo(uint32 id){assert(id==954519);return &info;}}manager,*sSpellMgr=&manager;
@CAST@
@OUTLIVE@
struct AI{Creature* me;Summon const* row;uint32 ownerGuid=17;EventMap events;void Heal(Unit*){assert(false);}void Attack(Unit*){assert(false);}void Turret(Unit*){assert(false);}void Mine(Unit*){assert(false);}void Ravager(Unit*){assert(false);}
@ACT@
void Start(){@SCHEDULE@}
void Advance(uint32 diff,Unit* owner){events.Update(diff);while(uint32 id=events.ExecuteEvent()){assert(id==EVENT_ACT);Act(owner);}}
};
void Check(uint32 spell,uint32 creature){auto const* row=Find(spell,creature,false);assert(row&&row->Payload==954519&&row->Milliseconds==2000&&row->Kind==Behaviour::Delay);Unit anchor,owner;AI ai{&anchor,row,17,{}};ai.Start();ai.Advance(0,&owner);assert(anchor.casts==0);ai.Advance(1999,&owner);assert(anchor.casts==0);ai.Advance(1,&owner);assert(anchor.casts==1&&anchor.spell==954519&&anchor.original==17&&anchor.despawn==@PAYLOAD_DURATION@+500&&anchor.manual==TEMPSUMMON_MANUAL_DESPAWN);ai.Advance(10000,&owner);assert(anchor.casts==1);}
int main(){@CASES@ Unit source;CastAt(&source,954519,nullptr);assert(source.casts==0);CastAt(&source,0,&source);assert(source.casts==0);source.temp=false;Outlive(&source,954519);assert(source.despawn==0);}
'''
values={'DURATION':(root/'src/common/Utilities/Duration.h').read_text(),'EVENT_HEADER':clean((root/'src/common/Utilities/EventMap.h').read_text()),'EVENT_SOURCE':clean((root/'src/common/Utilities/EventMap.cpp').read_text()),'CAST':block(source,'void CastAt('),'OUTLIVE':block(source,'void Outlive('),'ACT':block(source,'void Act(Unit* owner)'),'SCHEDULE':schedule,'PAYLOAD_DURATION':str(duration),'CASES':''.join(cases)}
for key,value in values.items():code=code.replace('@'+key+'@',value)

effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();start=effects.index('                case SUMMON_TYPE_LIGHTWELL:');end=effects.index('                case SUMMON_TYPE_MINIPET:',start);totem_case=effects[start:end]
raw=(scope/'dbc/SummonProperties.dbc').read_bytes();_,count,fields,size,_=struct.unpack_from('<4s4I',raw);assert(fields,size)==(6,24);properties={r[0]:r for r in struct.iter_unpack('<6I',raw[20:20+count*size])}
for spell in ids:
 r=records[str(spell)]['fields'];assert r[80]+r[74]==5 and properties[r[113]][3]==4
code=code.replace('struct Unit{','struct NativeMap;\nstruct Unit{NativeMap* map=nullptr;int maxHealth=0,health=0;bool totem=true;NativeMap* GetMap(){return map;}bool IsTotem(){return totem;}void SetMaxHealth(int n){maxHealth=n;}void SetHealth(int n){health=n;}int CountPctFromMaxHealth(int){assert(false);return 0;}')
code=code.replace('struct SpellInfo{','struct SpellInfo{uint32 Id=954519;')
code=code.replace('struct Manager{','struct Manager{uint32 GetSpellTwinSource(uint32 id){return id;}')
new=r"""
constexpr int SUMMON_TYPE_LIGHTWELL=6,SUMMON_TYPE_TOTEM=4;struct Properties{int Type=4;};
struct NativeMap{Unit* result=nullptr;uint32 expected=0;Unit* owner=nullptr;int calls=0;Unit* SummonCreature(uint32 entry,int,Properties const*,int,Unit* original,uint32 id,int,bool){assert(entry==expected&&original==owner&&id);++calls;return result;}};
struct SummonSpell{Unit* m_caster;Unit* m_originalCaster;SpellInfo const* m_spellInfo;Properties const* properties;uint32 entry;int damage=5,duration=6000,destination=0;int* destTarget=&destination;bool personalSpawn=false;Unit* summon=nullptr;
void Execute(){switch(properties->Type){@TOTEM_CASE@ default:break;}}
};
void Health(uint32 id,uint32 entry){Unit caster,owner,totem;NativeMap map;map.expected=entry;map.owner=&owner;map.result=&totem;caster.map=&map;Properties property;SpellInfo info;info.Id=id;SummonSpell spell{&caster,&owner,&info,&property,entry};spell.Execute();assert(totem.maxHealth==5&&totem.health==5&&map.calls==1);totem.maxHealth=totem.health=0;totem.totem=false;spell.Execute();assert(totem.maxHealth==0&&totem.health==0);map.result=nullptr;spell.Execute();assert(map.calls==3);}
""".replace('@TOTEM_CASE@',totem_case)
pos=code.index('int main()');code=code[:pos]+new+code[pos:];pos=code.rfind('}');checks=''.join(f'Health({spell},{records[str(spell)]["fields"][110]});' for spell in ids);code=code[:pos]+checks+code[pos:]

with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native EventMap, summoned-effect Act, CastAt and Outlive for all8Capacitor ranks:0/1999/2000ms exact detonation, onecast/no reschedule, originalowner GUID, payloadduration+500ms cleanup and nullsource-helper exclusions. Delay schedule extracted from native IsSummonedBy; full summon initialization/UpdateAI owner-liveness routing and actual engine cast transport remain separate gates.')

print('PASS actual mounted SummonProperties type4(Totem) and native EffectSummonType Totem case:all8ranks5health/fullhealth, owner/entry transport and failed/nonTotem guards. Map summon allocation is adapted; ordinary Totem lifecycle continues separately.')
