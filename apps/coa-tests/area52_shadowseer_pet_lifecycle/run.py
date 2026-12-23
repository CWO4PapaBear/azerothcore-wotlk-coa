
from pathlib import Path
import json,os,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def rows(name):
 b=(T/'dbc'/(name+'.dbc')).read_bytes();_,n,f,z,ss=struct.unpack_from('<4s4I',b);return list(struct.iter_unpack('<'+str(z//4)+'I',b[20:20+n*z]))
families={r[0]:r for r in rows('CreatureFamily')};spells={r[0]:r for r in rows('Spell')};skills=rows('SkillLineAbility');chains={id:(root,rank) for root,id,rank in json.loads((T/'ranks-effective-shadowseer.json').read_text())}
setup=[];passives={};levels={}
for family in [15,16,17]:
 skillIds=set(families[family][5:7]);ids={row[2] for row in skills if row[1] in skillIds and row[9]==2 and row[2] in spells}
 passives[family]={id for id in ids if spells[id][4]&64 and spells[id][39]==0};levels[family]={(spells[id][39],id) for id in ids if spells[id][39]}
 setup.append('sCreatureFamilyStore.rows['+str(family)+']={'+str(family)+'};')
 for id in passives[family]:setup.append('sPetFamilySpellsStore['+str(family)+'].insert('+str(id)+');')
 for level,id in levels[family]:setup.append('mgr.levelup['+str(family)+'].insert({'+str(level)+','+str(id)+'});')
 for id in ids:
  root,rank=chains.get(id,(id,1));setup.append('mgr.spells['+str(id)+']={'+','.join(map(str,[id,spells[id][39],root,rank]))+'};')
pet=(R/'src/server/game/Entities/Pet/Pet.cpp').read_text()
functions='\n'.join(block(pet,sig) for sig in ['void Pet::InitPetCreateSpells()','void Pet::LearnPetPassives()','void Pet::InitLevelupSpellsForLevel()','void Pet::InitLevelupSpellsForLevel(bool syncBite)','void Pet::CleanupActionBar()'])
rank=block(pet,'    else if (spellInfo->IsRanked())');rank=rank[rank.index('{'):]
remove=block(pet,'bool Pet::removeSpell(');prev=block(remove,'    if (learn_prev)')
code=(Path(__file__).with_name('model.hpp').read_text()).replace('@RANKCHECK@',rank).replace('@PREV@',prev)+'\n'+functions+'\nint main(){'+''.join(setup)+r'''
 for(auto pair:std::vector<std::pair<uint32,uint32>>{{417,15},{1860,16},{1863,17}})
 {
  Pet pet;pet.entry=pair.first;pet.info.family=pair.second;bool created=false;
  for(unsigned level:{1u,10u,20u,40u,60u,80u,40u,10u,1u,80u})
  {
   pet.level=level;if(!created){pet.InitPetCreateSpells();created=true;}else pet.InitLevelupSpellsForLevel();assert(pet.aura);
   std::map<unsigned,unsigned> expected;
   for(auto const&[required,id]:mgr.levelup[pair.second])if(required<=level)
   {
    auto const*info=mgr.GetSpellInfo(id);auto old=expected.find(info->root);
    if(old==expected.end()||mgr.GetSpellInfo(old->second)->rank<info->rank)expected[info->root]=id;
   }
   for(unsigned id:sPetFamilySpellsStore[pair.second])assert(pet.HasSpell(id));
   for(auto const&[root,id]:expected)assert(pet.HasSpell(id));
   for(auto const&[required,id]:mgr.levelup[pair.second])
   {
    auto*info=mgr.GetSpellInfo(id);bool authorized=required<=level&&expected[info->root]==id;if(pet.HasSpell(id)!=authorized)std::fprintf(stderr,"entry%u level%u spell%u required%u root%u rank%u expected%u actual%u\n",pet.entry,level,id,required,info->root,info->rank,authorized,pet.HasSpell(id));assert(pet.HasSpell(id)==authorized);
   }
   pet.charm.SetActionBar(0,99999999,ACT_ENABLED);pet.CleanupActionBar();assert(pet.charm.slots[0].id==0);
   if(!expected.empty())
   {
    unsigned id=expected.begin()->second;pet.charm.SetActionBar(1,id,ACT_ENABLED);pet.CleanupActionBar();assert(pet.autocast[id]);
    pet.charm.SetActionBar(1,id,ACT_PASSIVE);pet.CleanupActionBar();assert(!pet.autocast[id]);
   }
  }
 }
 Pet missing;missing.ci=nullptr;missing.LearnPetPassives();assert(missing.m_spells.empty());
 Pet unknown;unknown.info.family=999999;unknown.LearnPetPassives();assert(unknown.m_spells.empty());
}
'''
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS five whole native pet acquisition/actionbar methods plus native addSpell rank-replacement and removeSpell previous-rank branches, actual captured family skill grants, all3demons1..80/relearn cycles, highest-rank-only, passive ownership, unknownslot cleanup, enabled/disabled autocast andmissingtemplate/family guards. DBCstore construction follows source filters; spellbook/save/packet/aura ordering transport adapted; no new grant or qualifier for standalone unselected spells.')
