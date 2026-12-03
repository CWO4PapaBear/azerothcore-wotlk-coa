from pathlib import Path
import subprocess,tempfile,csv
ROOT=Path(__file__).resolve().parents[3]
def main():
 rows=list(csv.DictReader(Path(__file__).with_name('portal-positions.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'));assert len(rows)==26
 objects=list(csv.DictReader(Path(__file__).with_name('portal-objects.tsv').read_text(encoding='utf-8-sig').splitlines(),delimiter='\t'));assert len(objects)==13 and all(x['type']=='22' and x['data2']=='1' for x in objects)
 seed=(ROOT/'apps/coa-tests/area52_steward_astral_recall/run.py').read_text().split("code=r'''",1)[1].split("'''",1)[0].split('int main()')[0]
 seed=seed.replace('#include <cassert>','#include <cassert>\n#include <map>\n#include <cmath>')
 seed=seed.replace('using uint32=std::uint32_t;','using uint32=std::uint32_t;using int32=std::int32_t;')
 seed=seed.replace('TARGET_DEST_HOME=9','TARGET_DEST_DB=17,SPELL_EFFECT_TELEPORT_UNITS=5,SPELL_EFFECT_BIND=11')
 seed=seed.replace('SpellDestination()=default;','SpellDestination()=default;template<class T>SpellDestination(T const& u):map(u.map){}')
 seed=seed.replace('float O,uint32 M)','float O,uint32 M=0)')
 seed=seed.replace('struct SpellInfo{int Id=556,SpellFamilyName=11;};','using WorldObject=Unit;struct SpellTargetPosition{float target_X,target_Y,target_Z,target_Orientation;uint32 target_mapId;};struct Manager{std::map<uint32,SpellTargetPosition> rows;SpellTargetPosition const* GetSpellTargetPosition(uint32 id,int){return rows.contains(id)?&rows.at(id):nullptr;}}manager;auto* sSpellMgr=&manager;struct SpellInfo{int Id=556,SpellFamilyName=11;bool HasEffect(int effect)const{return effect==5;}};')
 seed=seed.replace('Unit*GetUnitTarget(){return unit;}','Unit*GetUnitTarget(){return unit;}Unit*GetObjectTarget(){return unit;}')
 seed=seed.replace('switch(TARGET_DEST_HOME)','int effIndex=0;switch(TARGET_DEST_DB)')
 source=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();a=source.index('case TARGET_DEST_DB:');b=source.index('case TARGET_DEST_CASTER_FISHING:',a)
 seed=seed.replace('@HOME@',source[a:b])
 effects=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();a=effects.index('void Spell::EffectTeleportUnits(');b=effects.index('    // post effects for TARGET_DEST_DB',a);seed=seed.replace('@EFFECT@',effects[a:b]+'}\n')
 init='\n'.join('manager.rows['+x['ID']+']={'+','.join(str(float(x[k]))+'f' for k in ['PositionX','PositionY','PositionZ','Orientation'])+','+x['MapID']+'};' for x in rows)
 seed+='int main(){'+init+'''for(auto const& [id,pos]:manager.rows){Unit user;user.map=999;SpellInfo info;info.Id=id;Spell spell;spell.m_caster=spell.unitTarget=&user;spell.m_spellInfo=&info;spell.m_targets.unit=&user;auto dest=spell.Home();assert(dest.map==pos.target_mapId&&dest.x==pos.target_X&&dest.y==pos.target_Y&&dest.z==pos.target_Z&&dest.o==pos.target_Orientation);spell.destTarget=&dest;spell.EffectTeleportUnits(0);assert(user.far==1&&user.received.map==pos.target_mapId&&user.received.x==pos.target_X);user.map=pos.target_mapId;spell.EffectTeleportUnits(0);assert(user.near==1&&user.received.z==pos.target_Z);}}'''
 game=(ROOT/'src/server/game/Entities/GameObject/GameObject.cpp').read_text();a=game.index('        case GAMEOBJECT_TYPE_SPELLCASTER:');b=game.index('        case GAMEOBJECT_TYPE_MEETINGSTONE:',a);branch=game[a:b]
 use=Path(__file__).with_name('use.cpp').read_text().replace('@PARTY@',branch)
 ids=','.join(x['data0'] for x in objects);use=use.replace('@SPELLS@',ids)
 for name,code in [('destinations',seed),('party',use)]:
  with tempfile.TemporaryDirectory() as d:
   cpp=Path(d)/(name+'.cpp');exe=Path(d)/name;cpp.write_text(code)
   subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True)
 print('PASS26 exact native DB destinations into teleport dispatch (13selfteleports+13portalhelpers), same/crossmap;13actual portal spellcaster party gates owner/samegroup/outsider/nonplayer/noowner. DB and teleport engine APIs adapted; current createGO links pinned in portal-objects TSV and rawrecords.')
if __name__=='__main__':main()
