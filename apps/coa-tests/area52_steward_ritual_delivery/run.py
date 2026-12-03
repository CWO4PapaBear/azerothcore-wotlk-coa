from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def method(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/Spell.cpp').read_text()
a=s.index('case SPELL_EFFECT_SUMMON_PLAYER:',s.index('void Spell::SelectEffectTypeImplicitTargets('));b=s.index('default:',a);select=s[a:b]
a=s.index('case SPELL_EFFECT_SUMMON_PLAYER:',s.index('SpellCastResult Spell::CheckCast('));b=s.index('// RETURN HERE',a);check=s[a:b]
a=s.index('    if ((m_spellInfo->Id == 698 ||');b=s.index('    constexpr uint32 DivineIntervention',a);risk=s[a:b]
effect=method((root/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectSummonPlayer(')
s=(root/'src/server/game/Entities/GameObject/GameObject.cpp').read_text();a=s.index('case GAMEOBJECT_TYPE_MEETINGSTONE:',s.index('void GameObject::Use('));b=s.index('case GAMEOBJECT_TYPE_FLAGSTAND:',a);meeting=s[a:b]
rows={x['spell']:x['record'] for x in json.loads(Path(__file__).with_name('ritual-records.json').read_text())};assert rows[23598][116]==59782 and rows[59782][110]==179944 and rows[7720][71]==85
code=r'''
#include <cassert>
#include <cstdint>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using SpellEffIndex=int;using Difficulty=int;
constexpr int SPELL_EFFECT_SUMMON_PLAYER=85,GAMEOBJECT_TYPE_MEETINGSTONE=23,SPELL_EFFECT_HANDLE_HIT_TARGET=1,SPELL_FAILED_BAD_TARGETS=1,SPELL_FAILED_SUMMON_PENDING=2,SPELL_FAILED_TARGET_NOT_IN_INSTANCE=3,SPELL_FAILED_NOT_HERE=4,SPELL_FAILED_AFFECTING_COMBAT=5,SMSG_SUMMON_REQUEST=1,MAX_PLAYER_SUMMON_DELAY=120,IN_MILLISECONDS=1000;
struct ObjectGuid{int value=0;static ObjectGuid Empty;};ObjectGuid ObjectGuid::Empty;
struct WorldPacket{std::vector<int>v;WorldPacket(int,int){}WorldPacket&operator<<(ObjectGuid g){v.push_back(g.value);return *this;}WorldPacket&operator<<(uint32 n){v.push_back(n);return *this;}};
struct Map{int GetId(){return 1;}int GetDifficulty(){return 0;}};
struct Unit{bool player=true,risk=false,evil=false,combat=false,area=true,access=true;int target=2,raid=1,level=80,pending=0,requests=0,summons=0;ObjectGuid guid{1},summoner;Map map;std::vector<int>packet;Unit*ToPlayer(){return player?this:nullptr;}Unit*ToUnit(){return this;}bool IsPlayer(){return player;}int GetTarget(){return target;}bool IsInSameRaidWith(Unit*u){return raid==u->raid;}int GetSummonExpireTimer(){return pending;}int GetMapId(){return 1;}Map*GetMap(){return &map;}bool Satisfy(void*,int){return access;}int GetLevel(){return level;}bool HasAura(int id){return id==1004019?risk:id==23445?evil:false;}bool IsInCombat(){return combat;}void GetPosition(float&x,float&y,float&z){x=11;y=22;z=33;}ObjectGuid GetGUID(){return guid;}int GetZoneId(){return 44;}void SetSummonPoint(int m,float x,float y,float z,int,bool,ObjectGuid g){assert(m==1&&x==11&&y==22&&z==33);++summons;summoner=g;}void SendDirectMessage(WorldPacket*p){++requests;packet=p->v;}};using Player=Unit;using WorldObject=Unit;
namespace ObjectAccessor{Player*found=nullptr;Player*FindPlayer(int){return found;}}namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}namespace GameTime{struct Time{int count(){return 100;}};Time GetGameTime(){return {};}}
struct MapEntry{bool dungeon=false;bool IsDungeon()const{return dungeon;}};struct Store{MapEntry entry;MapEntry const*LookupEntry(int){return &entry;}}sMapStore;
struct InstanceTemplate{};struct Manager{bool present=true;InstanceTemplate instance;InstanceTemplate const*GetInstanceTemplate(int){return present?&instance:nullptr;}void*GetAccessRequirement(int,int){return nullptr;}}manager;auto*sObjectMgr=&manager;
struct SpellImplicitTargetInfo{};struct Info{int Id=7720;};
struct Spell{Unit*m_caster,*unitTarget=nullptr,*selected=nullptr;Info*m_spellInfo;int effectHandleMode=1;void EffectSummonPlayer(int);int traceStanceCast(int n,int){return n;}int Check(){switch(SPELL_EFFECT_SUMMON_PLAYER){@CHECK@}return 0;}int Risk(){@RISK@ return 0;}void CallScriptObjectTargetSelectHandlers(WorldObject*&,int,SpellImplicitTargetInfo){}void AddUnitTarget(Unit*u,int mask,bool){assert(mask==1);selected=u;}void Select(){int effIndex=0;switch(SPELL_EFFECT_SUMMON_PLAYER){@SELECT@ default:break;}}};
struct GameObjectTemplate{struct Meeting{int minLevel=1;}meetingstone;};struct GameObject{GameObjectTemplate info;GameObjectTemplate const*GetGOInfo(){return &info;}int spellId=0;void Use(Unit*user){switch(GAMEOBJECT_TYPE_MEETINGSTONE){@MEETING@}}};
@EFFECT@
int main(){Unit caster,target;target.guid={2};ObjectAccessor::found=&target;Info info;Spell spell{&caster,nullptr,nullptr,&info};GameObject portal;portal.Use(&caster);assert(portal.spellId==23598);target.raid=2;portal.spellId=0;portal.Use(&caster);assert(portal.spellId==0&&spell.Check()==SPELL_FAILED_BAD_TARGETS);target.raid=1;target.level=0;portal.Use(&caster);assert(portal.spellId==0);target.level=80;assert(spell.Check()==0);target.pending=101;assert(spell.Check()==SPELL_FAILED_SUMMON_PENDING);target.pending=0;sMapStore.entry.dungeon=true;manager.present=false;assert(spell.Check()==SPELL_FAILED_TARGET_NOT_IN_INSTANCE);manager.present=true;target.access=false;assert(spell.Check()==SPELL_FAILED_BAD_TARGETS);target.access=true;sMapStore.entry.dungeon=false;spell.Select();assert(spell.selected==&target);spell.unitTarget=spell.selected;spell.EffectSummonPlayer(0);assert(target.requests==1&&target.summons==1&&target.summoner.value==1&&target.packet==std::vector<int>({1,44,120000}));target.risk=true;spell.EffectSummonPlayer(0);target.risk=false;caster.risk=true;spell.EffectSummonPlayer(0);assert(target.requests==1&&spell.Risk()==SPELL_FAILED_NOT_HERE);caster.risk=false;caster.combat=true;assert(spell.Risk()==SPELL_FAILED_AFFECTING_COMBAT);caster.combat=false;target.evil=true;spell.EffectSummonPlayer(0);target.evil=false;spell.effectHandleMode=0;spell.EffectSummonPlayer(0);assert(target.requests==1);spell.effectHandleMode=1;spell.unitTarget=nullptr;spell.EffectSummonPlayer(0);ObjectAccessor::found=nullptr;spell.selected=nullptr;spell.Select();assert(!spell.selected);}
'''.replace('@CHECK@',check).replace('@RISK@',risk).replace('@SELECT@',select).replace('@MEETING@',meeting).replace('@EFFECT@',effect)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Ritual meetingstone selected-raid target/level admission, effect85 selected player resolution, pending/dungeon/access guards, HighRisk/combat gate and actual summon request position/owner/120second packet. Exact graph23598->59782->GO179944(two participants)->7720; initial3participant ritual separately tested. Player acceptance teleport remains generic unchanged infrastructure.')
