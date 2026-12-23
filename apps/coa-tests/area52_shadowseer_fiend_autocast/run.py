from pathlib import Path
import subprocess, tempfile, sys, json

import os,re
root=Path(__file__).resolve().parents[3]
fields=json.loads((Path(os.environ['SHADOWSEER_SCOPE'])/'dependency-records.json').read_text())['63619']['fields']
assert fields[71:74]==[64,6,0] and fields[86:89]==[6,1,0] and fields[89:92]==[0,0,0]
source=(root/'src/server/game/Spells/SpellInfo.cpp').read_text()
row=next(line for line in source.splitlines() if '// 6 TARGET_UNIT_TARGET_ENEMY' in line)
assert 'TARGET_OBJECT_TYPE_UNIT' in row and 'TARGET_REFERENCE_TYPE_TARGET' in row
raw={'Id':63619,'Attributes':fields[4],'AttributesEx':fields[5],'ExplicitTargetMask':2}
assert raw['Id']==63619
defs=(root/'src/server/game/Spells/SpellInfo.h').read_text()
assert re.search(r'TARGET_FLAG_UNIT\s*=\s*0x00000002',defs)
def extract(path, signature):
    s=path.read_text(); a=s.index(signature); b=s.index('{',a); n=1; e=b+1
    while n:
        n+=(s[e]=='{')-(s[e]=='}'); e+=1
    return s[a:e]
p=root/'src/server/game'
ch=p/'Entities/Unit/CharmInfo.cpp'; si=p/'Spells/SpellInfo.cpp'
methods='\n'.join(extract(ch,'void CharmInfo::'+name+'(') for name in ['InitCharmCreateSpells','ToggleCreatureAutocast'])
methods+='\n'+'\n'.join(extract(si,'bool SpellInfo::'+name+'(') for name in ['IsPassive','IsAutocastable','NeedsExplicitUnitTarget'])
code=r'''
#include <cassert>
#include <cstdint>
#include <iostream>
using uint32=uint32_t;
constexpr int MAX_SPELL_CHARM=4;
constexpr uint32 SPELL_ATTR0_PASSIVE=0x40, SPELL_ATTR1_NO_AUTOCAST_AI=0x20000, TARGET_FLAG_UNIT_MASK=2|4|8|128|256|1024|65536|1048576;
enum ActiveStates {ACT_DISABLED,ACT_ENABLED,ACT_PASSIVE};
struct SpellInfo {uint32 Id=63619,a=0,b=0,mask=0; bool HasAttribute(uint32 x) const{return x==SPELL_ATTR0_PASSIVE?(a&x):(b&x);} uint32 GetExplicitTargetMask()const{return mask;} bool IsPassive()const;bool IsAutocastable()const;bool NeedsExplicitUnitTarget()const;};
struct Manager {SpellInfo info;const SpellInfo* GetSpellInfo(uint32 id){return id==info.Id?&info:nullptr;}} manager; auto sSpellMgr=&manager;
struct Entry {uint32 action=0;ActiveStates type=ACT_DISABLED;void SetActionAndType(uint32 a,ActiveStates t){action=a;type=t;}void SetType(ActiveStates t){type=t;}uint32 GetAction()const{return action;}};
struct Unit {uint32 m_spells[4]={63619};bool IsPlayer(){return false;}Unit* ToCreature(){return this;}void CastSpell(Unit*,const SpellInfo*,bool){}};
struct CharmInfo {Unit* _unit;Entry _charmspells[4];ActiveStates bar=ACT_DISABLED;void InitPetActionBar(){}void AddSpellToActionBar(const SpellInfo*,ActiveStates s){bar=s;}void InitCharmCreateSpells();void ToggleCreatureAutocast(const SpellInfo*,bool);};
'''+methods+f'''
int main(){{manager.info.a={int(raw['Attributes'])}u;manager.info.b={int(raw['AttributesEx'])}u;manager.info.mask={int(raw['ExplicitTargetMask'])}u;
Unit u;CharmInfo c{{&u}};c.InitCharmCreateSpells();assert(c._charmspells[0].GetAction()==63619);assert(c._charmspells[0].type==ACT_ENABLED);assert(c.bar==ACT_ENABLED);c.ToggleCreatureAutocast(&manager.info,false);assert(c._charmspells[0].type==ACT_DISABLED);std::cout<<"native CharmInfo 63619 enable/disable passed\\n";}}
'''
with tempfile.TemporaryDirectory() as td:
    d=Path(td);(d/'fixture.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20',str(d/'fixture.cpp'),'-o',str(d/'fixture')],check=True)
    subprocess.run([str(d/'fixture')],check=True)
