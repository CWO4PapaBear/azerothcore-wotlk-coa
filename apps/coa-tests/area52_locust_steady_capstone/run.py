from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];T=Path(__file__).parent
def function(text,name):
 start=text.index(name);i=text.index('{',start)+1;depth=1
 while depth:depth+=(text[i]=='{')-(text[i]=='}');i+=1
 return text[start:i]
s=(ROOT/'src/server/scripts/Spells/spell_hunter.cpp').read_text().split('class spell_hun_area52_improved_steady_shot',1)[1].split('// -53234',1)[0]
spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text()
prepare=spell.split('SpellCastResult Spell::prepare(',1)[1].split('{',1)[1].split('\n    if (m_CastItem)',1)[0]
cast=spell.split('void Spell::cast(bool skipCheck)',1)[1].split('{',1)[1].split('\n    Player* modOwner',1)[0]
update=spell.split('    if (m_spellState == SPELL_STATE_PREPARING && m_caster->isMoving())',1)[1].split('    // check if the player',1)[0]
update='if (m_spellState == SPELL_STATE_PREPARING && m_caster->isMoving())'+update
chance=(ROOT/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text().split('    constexpr uint32 ImprovedSteadyShotCapstone = 53224;',1)[1].split('    // proc chance is reduced',1)[0]
stub=r'''
#include <cassert>
using uint32=unsigned;using int32=int;
enum{SteadyShot=56641,Capstone=53224,Empowerment=53220,SPELLVALUE_BASE_POINT2=2,PROC_FLAG_DONE_PERIODIC=1,PROC_FLAG_TAKEN_PERIODIC=2,SPELL_STATE_PREPARING=1};
struct AuraEffect{};
struct Unit{bool area=true,moving=false,authorized=true;int armor=999,casts=0;Unit* ToPlayer(){return this;}bool isMoving(){return moving;}bool MatchesSpellInteraction(unsigned spell,unsigned original){return original==56641&&(spell==56641||(spell==826679&&authorized));}void CastCustomSpell(unsigned id,int slot,int value,Unit* target,bool triggered,void*,AuraEffect const*){assert(id==53220&&slot==2&&target==this&&triggered);armor=value;++casts;}};using Player=Unit;
namespace AscensionFreePick{bool Applies(Player* p){return p&&p->area;}}
struct Spell{Unit* m_caster;int m_spellState=1;bool m_stationaryDuringCast=true;bool WasStationaryDuringCast()const{return m_stationaryDuringCast;}
'''
stub+='void Prepare(){'+prepare+'}void Cast(){'+cast+'}void Update(){'+update+'}};'
stub+=r'''
struct SpellInfo{unsigned Id=56641;};struct Damage{unsigned amount=100;unsigned GetDamage(){return amount;}};
struct ProcEventInfo{Unit* actor;SpellInfo info;Damage damage;Spell* cast;unsigned type=0;SpellInfo const* GetSpellInfo(){return &info;}Unit* GetActor(){return actor;}Damage* GetDamageInfo(){return &damage;}unsigned GetTypeMask(){return type;}Spell const* GetProcSpell(){return cast;}};
struct Harness{Unit* target;unsigned id=53224;Unit* GetTarget(){return target;}Unit* GetCaster(){return target;}unsigned GetId(){return id;}void PreventDefaultAction(){}
'''
methods='\n'.join(function(s,n) for n in ['bool CheckProc(','void HandleProc('])
methods+='float Chance(ProcEventInfo& eventInfo){constexpr uint32 ImprovedSteadyShotCapstone=53224;float chance=50;'+chance+'return chance;}'
tests=r'''
int main(){Unit u;Spell cast{&u};cast.Prepare();cast.Update();cast.Cast();Harness h{&u};ProcEventInfo event{&u,{}, {},&cast};AuraEffect effect;assert(h.CheckProc(event)&&h.Chance(event)==100);h.HandleProc(&effect,event);assert(u.armor==-30&&u.casts==1);u.moving=true;cast.m_spellState=2;cast.Update();assert(cast.WasStationaryDuringCast());cast.m_spellState=1;cast.Prepare();u.moving=false;cast.Cast();assert(!cast.WasStationaryDuringCast()&&h.Chance(event)==50);h.HandleProc(&effect,event);assert(u.armor==0);cast.Prepare();u.moving=true;cast.Update();u.moving=false;cast.Cast();assert(!cast.WasStationaryDuringCast());cast.Prepare();cast.Cast();h.id=53222;assert(h.Chance(event)==50);h.HandleProc(&effect,event);assert(u.armor==0);h.id=53224;event.info.Id=826679;assert(h.CheckProc(event));u.authorized=false;assert(!h.CheckProc(event));event.info.Id=75;assert(!h.CheckProc(event));event.info.Id=56641;event.damage.amount=0;assert(!h.CheckProc(event));event.damage.amount=100;event.type=1;assert(!h.CheckProc(event));event.type=0;event.cast=nullptr;assert(h.Chance(event)==50);u.area=false;event.cast=&cast;assert(h.Chance(event)==50);}
'''
with tempfile.TemporaryDirectory() as root:
 p=Path(root);(p/'test.cpp').write_text(stub+methods+'};'+tests)
 subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS extracted cast movement sampling, actual Improved Steady check/proc/chance fragments: stationary capstone, moving/start-stop, post-launch movement, lower ranks, misses/periodic/auto-shot rejection and authorized replacement. Movement sampling is server-update based; native armor modifier and complete script registration remain separate gates.')
