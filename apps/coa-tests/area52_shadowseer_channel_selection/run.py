
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
spell=(R/'src/server/game/Spells/Spell.cpp').read_text();priest=(R/'src/server/scripts/Spells/spell_priest.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();grid=(R/'src/server/game/Grids/Notifiers/GridNotifiers.h').read_text();defs=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/SpellInfo.h').read_text()+(R/'src/server/game/Spells/SpellDefines.h').read_text()+(R/'src/server/game/Entities/Unit/UnitDefines.h').read_text()
updatefields=(R/'src/server/game/Entities/Object/Updates/UpdateFields.h').read_text();defs+=updatefields+(R/'src/server/game/Entities/Unit/Unit.h').read_text()
selector=block(spell,'void Spell::SelectImplicitChannelTargets(');get=block(spell,'WorldObject* SpellCastTargets::GetObjectTargetChannel(');has=block(spell,'bool SpellCastTargets::HasDstChannel(');setdst=block(spell,'void SpellCastTargets::SetDstChannel(')
filter=block(block(priest,'class spell_pri_mind_sear'),'    void FilterTargets(');guidcheck=block(grid,'class ObjectGUIDCheck')+';';radius=block(info,'float SpellEffectInfo::CalcRadius(')
objectfields=block(updatefields,'enum EObjectFields')+';'
names=set(re.findall(r'\b(?:TARGET|CURRENT|UNIT_FIELD|SPELLMOD)_[A-Z0-9_]+',selector+filter+radius));constants=[objectfields]
for name in names:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs)
 if m:constants.append('constexpr unsigned '+name+'='+m[1]+';')
 else:
  body=next((match.group(0)+';' for match in re.finditer(r'\benum(?: class)?\s+\w+(?:\s*:\s*\w+)?\s*\{[^}]*\}',defs) if re.search(r'\b'+name+r'\b',match.group(0))),None);assert body,name
  if body not in constants:constants.append(body)
records=json.loads((T/'dependency-records.json').read_text());q=json.loads((T/'queue.json').read_text());row=next(r for r in q if r['key']=='ability:354')
b=(T/'dbc/SpellRadius.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);radii={r[0]:[struct.unpack('<f',struct.pack('<I',v))[0] for v in r[1:4]] for r in struct.iter_unpack('<4I',b[20:20+n*z])};cases=[]
for parent in row['all_ranks']:
 child=records[str(parent)]['fields'][116];r=records[str(child)]['fields'];assert r[86]==76 and r[89]==16
 values=radii[r[92]];assert values[1]==0 and values[0]==values[2]
 cases.append('Radius('+str(child)+','+','.join(str(v)+'f' for v in values)+');')
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <initializer_list>
#include <list>
#include <map>
using uint32=unsigned;using SpellEffIndex=int;using ObjectGuid=int;
@CONSTANTS@
#define ASSERT(x) assert(x)
#define LOG_DEBUG(...)
struct Unit;struct Spell;
struct Position{float x=0,y=0,z=0;float GetExactDist(float a,float b,float c)const{return std::sqrt((x-a)*(x-a)+(y-b)*(y-b)+(z-c)*(z-c));}};
struct WorldObject{int guid=2;Position pos;virtual~WorldObject()=default;virtual Unit*ToUnit(){return nullptr;}int GetGUID()const{return guid;}};
struct Unit:WorldObject{Spell*channel=nullptr;unsigned level=1;Unit*ToUnit()override{return this;}unsigned GetLevel(){return level;}Unit*GetSpellModOwner(){return nullptr;}void ApplySpellMod(unsigned,int,float&,Spell*){}Spell*GetCurrentSpell(unsigned){return channel;}int GetGuidValue(unsigned){return 2;}};
using Player=Unit;struct SpellDestination{Position _position;};
namespace ObjectAccessor{std::map<int,WorldObject*>objects;WorldObject*GetWorldObject(Unit&,int guid){auto i=objects.find(guid);return i==objects.end()?nullptr:i->second;}}
struct SpellCastTargets{SpellDestination m_dstChannel,dst;int m_objectTargetGUIDChannel=0;Unit*unit=nullptr;bool selected=false;void SetDstChannel(SpellDestination const&);bool HasDstChannel()const;WorldObject*GetObjectTargetChannel(Unit*)const;SpellDestination const*GetDstChannel()const{return &m_dstChannel;}void SetDst(SpellDestination const&v){dst=v;selected=true;}void SetDst(WorldObject const&v){dst._position=v.pos;selected=true;}Unit*GetUnitTarget(){return unit;}};
@GET@
@HAS@
@SET@
struct SpellImplicitTargetInfo{unsigned id;unsigned GetReferenceType()const{return TARGET_REFERENCE_TYPE_CASTER;}unsigned GetTarget()const{return id;}};
struct SpellInfo{unsigned Id=49821;};
struct Spell{SpellInfo info,*m_spellInfo=&info;Unit*m_caster,*m_originalCaster;SpellCastTargets m_targets;Unit*selected=nullptr;bool reject=false;Unit*GetOriginalCaster(){return m_originalCaster;}void CallScriptObjectTargetSelectHandlers(WorldObject*&target,int,SpellImplicitTargetInfo const&){if(reject)target=nullptr;}void AddUnitTarget(Unit*u,int mask){assert(mask==1);selected=u;}void SelectImplicitChannelTargets(int,SpellImplicitTargetInfo const&);};
@SELECTOR@
namespace Acore{@GUIDCHECK@}
struct Filter{Unit*caster;Unit*GetCaster(){return caster;}@FILTER@};
struct RadiusEntry{float RadiusMin,RadiusPerLevel,RadiusMax;};
struct SpellEffectInfo{::RadiusEntry*RadiusEntry=nullptr;SpellInfo const*_spellInfo;bool HasRadius()const{return RadiusEntry!=nullptr;}float CalcRadius(Unit*,Spell*)const;};
@RADIUS@
void Radius(unsigned id,float min,float per,float max){RadiusEntry entry{min,per,max};SpellInfo info;info.Id=id;SpellEffectInfo effect{&entry,&info};for(unsigned level:{1u,40u,80u}){Unit caster;caster.level=level;assert(effect.CalcRadius(&caster,nullptr)==min);}assert(effect.CalcRadius(nullptr,nullptr)==min);effect.RadiusEntry=nullptr;assert(effect.CalcRadius(nullptr,nullptr)==0);}
int main(){Unit caster,target,near1,near2;caster.guid=1;caster.pos.x=10;target.guid=2;target.pos.x=50;near1.guid=3;near2.guid=4;ObjectAccessor::objects={{2,&target}};Spell spell;spell.m_caster=spell.m_originalCaster=&caster;spell.m_targets.m_objectTargetGUIDChannel=2;spell.SelectImplicitChannelTargets(0,{76});assert(spell.m_targets.selected&&spell.m_targets.dst._position.x==50);target.pos.x=60;spell.SelectImplicitChannelTargets(0,{76});assert(spell.m_targets.dst._position.x==60);
spell.SelectImplicitChannelTargets(0,{77});assert(spell.selected==&target);spell.reject=true;spell.selected=nullptr;spell.SelectImplicitChannelTargets(0,{77});assert(!spell.selected);spell.reject=false;
SpellDestination saved;saved._position.x=99;spell.m_targets.SetDstChannel(saved);assert(spell.m_targets.HasDstChannel());spell.SelectImplicitChannelTargets(0,{76});assert(spell.m_targets.dst._position.x==99);saved._position.x=0;spell.m_targets.SetDstChannel(saved);assert(!spell.m_targets.HasDstChannel());
ObjectAccessor::objects.clear();Spell parent;parent.m_targets.unit=&target;caster.channel=&parent;spell.SelectImplicitChannelTargets(0,{76});assert(spell.m_targets.dst._position.x==60);caster.channel=nullptr;spell.m_targets.selected=false;spell.SelectImplicitChannelTargets(0,{76});assert(!spell.m_targets.selected);spell.SelectImplicitChannelTargets(0,{TARGET_DEST_CHANNEL_CASTER});assert(spell.m_targets.dst._position.x==10);
std::list<WorldObject*>targets={&target,&near1,&target,&near2};Filter filter{&caster};filter.FilterTargets(targets);assert((targets==std::list<WorldObject*>{&near1,&near2}));targets.clear();filter.FilterTargets(targets);assert(targets.empty());
@CASES@
}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@GET@',get).replace('@HAS@',has).replace('@SET@',setdst).replace('@SELECTOR@',selector).replace('@GUIDCHECK@',guidcheck).replace('@FILTER@',filter).replace('@RADIUS@',radius).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native SelectImplicitChannelTargets/GetObjectTargetChannel/HasDstChannel/SetDstChannel: normalMindSear no-saved-destination tracks currentenemy position, explicitsaved destination preserved, missingtarget/currentchannel fallback andMFunit-selector/hookrejection. All7actual child radius records throughnativeCalcRadius; fullMindSearFilterTargets+ObjectGUIDCheck remove main channel target, retain surrounding candidates. Objectlookup/positions/target metadata/hostilegrid enumeration/packet transport adapted.')
