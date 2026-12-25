from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_paladin.cpp').read_text();dawn=block(s,'class spell_area52_light_of_dawn :');records=json.loads((scope/'dependency-records.json').read_text());ranks=[id for first,id,rank in json.loads((scope/'ranks-effective-dawnkeeper.json').read_text()) if first==760106];assert len(ranks)==9
for id in ranks:assert records[str(id)]['fields'][71]==10 and records[str(id)]['fields'][86]==59 and records[str(id)]['fields'][212]==5
code=r"""
#include <cassert>
#include <list>
struct Unit;struct WorldObject{Unit*unit=nullptr;Unit*ToUnit(){return unit;}};struct Unit:WorldObject{bool realm=true,player=true,alive=true,full=false;Unit(){unit=this;}Unit*ToPlayer(){return player?this:nullptr;}bool IsAlive(){return alive;}bool IsFullHealth(){return full;}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->realm;}}
struct Script{Unit*caster;Unit*GetCaster(){return caster;}@METHODS@};
int main(){Unit caster,a,b,dead,full;dead.alive=false;full.full=true;WorldObject object;Script script{&caster};assert(script.Load());std::list<WorldObject*>targets{&a,&dead,&full,&b,&object};script.FilterTargets(targets);assert(targets==std::list<WorldObject*>({&a,&b}));caster.realm=false;assert(!script.Load());caster.realm=true;caster.player=false;assert(!script.Load());script.caster=nullptr;assert(!script.Load());}
""".replace('@METHODS@',block(dawn,'bool Load()').replace(' override','')+'\n'+block(dawn,'void FilterTargets('))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native LightOfDawn filter9rank binding/data contract: all living injured units retained, full-health/dead/nonunit removed, null/NPC/otherrealm Load disabled. Existing cone geometry/ally validity and max5 selection follow after filter; native direct-heal/scaling/resolution separate.')
s=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();tick=block(block(s,'class aura_ascension_summoned_effect_tick :'),'void Tick(');init=block(block(s,'struct npc_ascension_summoned_effect :'),'void IsSummonedBy(').replace(' override','');methods='\n'.join(block(s,k) for k in ['Summon const* RowOf(','Unit* OwnerOf(','void CastAt(']);raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);dur={x[0]:x[1] for x in struct.iter_unpack('<4i',raw[20:20+n*z])}
templates=json.loads((scope/'hammer-templates-and-bindings.json').read_text());template={dict(zip(templates['columns'],r))['entry']:dict(zip(templates['columns'],r)) for r in templates['rows']};bindings={tuple(r) for r in templates['scripts']};cases=[]
for summon,creature,helper,damage,heal in [(954802,105939,954847,954848,954849)]+[(954909+i,105941+i,954915+i,954921+i,954927+i) for i in range(6)]:
 assert template[creature]['ScriptName']=='npc_ascension_summoned_effect' and (helper,'aura_ascension_summoned_effect_tick') in bindings and (heal,'spell_ascension_summoned_effect_ally_area') in bindings
 assert dur[records[str(summon)]['fields'][40]]==10000 and records[str(helper)]['fields'][98]==2000 and dur[records[str(helper)]['fields'][40]]==10000 and records[str(heal)]['fields'][212]==5
 cases.append('{Creature anchor;anchor.created='+str(summon)+';anchor.entry='+str(creature)+';anchor.summoner=&owner;AI ai;ai.me=&anchor;ai.IsSummonedBy(&owner);assert(ai.row&&ai.row->Helper=='+str(helper)+'&&anchor.last=='+str(helper)+'&&anchor.owner==owner.guid&&anchor.faction==owner.faction&&anchor.level==owner.level);anchor.calls.clear();Tick script{&anchor,'+str(helper)+'};script.TickFn(&effect);assert(anchor.calls==std::vector<unsigned>({'+str(damage)+','+str(heal)+'})&&anchor.original==owner.guid);script.id=0;script.TickFn(&effect);assert(anchor.calls.size()==2);anchor.summoner=nullptr;script.id='+str(helper)+';script.TickFn(&effect);assert(anchor.calls.size()==2);}')
code=Path(__file__).with_name('hammer.cpp').read_text().replace('@METHODS@',methods).replace('@INIT@',init).replace('@TICK@',tick.replace('void Tick(','void TickFn(')).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native Hammer AI IsSummonedBy/RowOf/OwnerOf/CastAt/periodic Tick on all7actual rank-creature-helper-payload maps, current effective DB AI/tick/heal bindings,10sec/2sec data, owner faction/level/GUID, missing-owner/wrong-helper negatives and original owner payload credit. World summon/position/events transport adapted; finite scheduler and heal/damage endpoints separately exercised.')
