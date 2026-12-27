from pathlib import Path
import subprocess,tempfile,struct
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();a=s.index('void Spell::EffectResurrectNew(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
func=s[a:b]
import json
records=json.loads(Path(__file__).with_name('records.json').read_text());ids={50769,50768,50767,50766,50765,50764,50763};rows=[r['fields'] for id,r in records.items() if int(id) in ids];assert len(rows)==7 and all(r[71]==113 for r in rows)
fixtures=''.join('Check('+str(r[0])+','+str(r[80]+1)+','+str(r[110])+');' for r in rows)
code=r'''
#include <cassert>
#include <cstdint>
using uint32=std::uint32_t;using SpellEffIndex=int;constexpr int SPELL_EFFECT_HANDLE_HIT_TARGET=1;
struct Place{uint32 map=5;float x=6,y=7,z=8;uint32 GetMapId(){return map;}float GetPositionX(){return x;}float GetPositionY(){return y;}float GetPositionZ(){return z;}};
using Corpse=Place;struct Player;
struct Unit:Place{bool alive=false,world=true,player=true;bool IsAlive(){return alive;}bool IsPlayer(){return player;}bool IsInWorld(){return world;}Player* ToPlayer();uint32 GetGUID(){return 123;}};
struct Player:Unit{bool requested=false;Corpse* corpse=nullptr;uint32 health=0,mana=0,from=0,dest=0;float dx=0,dy=0,dz=0;bool isResurrectRequested(){return requested;}Corpse* GetCorpse(){return corpse;}void setResurrectRequestData(uint32 f,uint32 m,float x,float y,float z,uint32 h,uint32 p){requested=true;from=f;dest=m;dx=x;dy=y;dz=z;health=h;mana=p;}};
Player* Unit::ToPlayer(){return player?static_cast<Player*>(this):nullptr;}
struct Effect{uint32 MiscValue=0;};struct Info{uint32 Id=0;Effect Effects[3];};
struct Spell{int effectHandleMode=1;Unit* unitTarget=nullptr;Unit* m_caster=nullptr;Info* m_spellInfo=nullptr;uint32 damage=0;int sent=0;void ExecuteLogEffectResurrect(int,Player*){}void SendResurrectRequest(Player*){++sent;}void EffectResurrectNew(SpellEffIndex);};
@FUNC@
void Check(uint32 id,uint32 hp,uint32 mana){Player caster,target;Info info;info.Id=id;info.Effects[0].MiscValue=mana;Spell spell;spell.unitTarget=&target;spell.m_caster=&caster;spell.m_spellInfo=&info;spell.damage=hp;
 spell.EffectResurrectNew(0);assert(spell.sent==1&&target.health==hp&&target.mana==mana&&target.from==123&&target.dest==5&&target.dx==6&&target.dy==7&&target.dz==8);
 spell.EffectResurrectNew(0);assert(spell.sent==1);
 target.requested=false;target.alive=true;spell.EffectResurrectNew(0);assert(spell.sent==1);target.alive=false;
 target.world=false;spell.EffectResurrectNew(0);assert(spell.sent==1);target.world=true;
 target.player=false;spell.EffectResurrectNew(0);assert(spell.sent==1);target.player=true;
 spell.effectHandleMode=0;spell.EffectResurrectNew(0);assert(spell.sent==1);spell.effectHandleMode=1;
 Corpse corpse;corpse.map=9;corpse.x=10;corpse.y=11;corpse.z=12;target.corpse=&corpse;spell.EffectResurrectNew(0);assert(spell.sent==2&&target.dest==5&&target.dx==6&&target.dy==7&&target.dz==8);
 spell.unitTarget=nullptr;spell.EffectResurrectNew(0);assert(spell.sent==2);
}
int main(){@CASES@}
'''.replace('@FUNC@',func).replace('@CASES@',fixtures)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native EffectResurrectNew for7 actual Cloud Revive ranks; exact health/mana offers, dead/player/world/phase/already-requested controls, owner-approved caster destination with and without a distinct corpse, and caster GUID. Combat/reagent checks and accepting/persisting resurrection remain separate.')
