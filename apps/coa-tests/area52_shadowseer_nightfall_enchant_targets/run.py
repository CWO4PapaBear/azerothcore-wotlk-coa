from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());chains=json.loads((scope/'ranks-effective-shadowseer.json').read_text());setup=[];roots={int(id):int(first) for first,id,rank in chains}
raw_controls=(scope/'dbc/Spell.dbc').read_bytes();_,cn,cf,cz,_=struct.unpack_from('<4s4I',raw_controls);control_rows={r[0]:r for r in struct.iter_unpack('<234I',raw_controls[20:20+cn*cz])}
for id in [284347,979750]:
 records[str(id)]={'fields':list(control_rows[id])};roots[id]=id

for id,record in records.items():
 r=record['fields'];setup.append('{auto& s=manager.rows['+id+'];s.Id='+id+';s.SpellFamilyName='+str(r[208])+';s.SpellFamilyFlags={'+','.join(str(x)+'u' for x in r[209:212])+'};s.AttributesEx3='+str(r[7])+'u;')
 for i in range(3):setup.append('s.Effects['+str(i)+']={'+','.join(str(x)+'u' for x in [r[71+i],r[95+i],r[116+i]])+',{'+','.join(str(x)+'u' for x in r[122+3*i:125+3*i])+'},'+str(r[110+i])+'};')
 setup.append('}')
metadata=(root/'src/server/coa/Area52Shadowseer.inc').read_text()
start=metadata.index('        if (info->Id == 917778');repair=metadata[start:metadata.index(';',start)+1]
setup.append('{auto* info=&manager.rows.at(917778);'+repair+'}')
dependency=(root/'src/server/coa/Area52Dependencies.inc').read_text()
start=dependency.index('            case 34936:');end=dependency.index('                break;',start)
setup.append('{auto* info=&manager.rows.at(34936);'+dependency[start:end].split(':',1)[1]+'}')
start=dependency.index('            case 30289:');end=dependency.index('                break;',start)
setup.append('{auto* info=&manager.rows.at(30289);'+dependency[start:end].split(':',1)[1]+'}')
for id,first in roots.items():setup.append('manager.roots['+str(id)+']='+str(first)+';')
raw=(scope/'dbc/SpellAffect.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert f==3
affect=[r for r in struct.iter_unpack('<3I',raw[20:20+n*z]) if r[1] in {34936,965910,917778,977715,414497,414494,32519,32520,32521,781504,918094}]
for r in affect:setup.append('affects.push_back({'+str(r[1])+'u,'+str(r[2])+'u});')
paladinRoots={roots.get(int(id),int(id)) for id,row in records.items() if row['fields'][208]==10}
cases=[]
for id,slot,expected in [(47238,1,{53646}),(965738,1,{8092}),(918094,0,{18094,18095}),(20101,0,paladinRoots),(20102,0,paladinRoots),(20103,0,paladinRoots),(31584,1,{91234,1191234}),(31585,1,{91234,1191234}),(31586,1,{91234,1191234}),(12501,2,{86397,86401,1436397,1436401}),(830288,0,{954806}),(830289,0,{954806}),(830290,0,{954806}),(17778,2,{30283,1949,5740,5857,22703,42223}),(17779,2,{30283,1949,5740,5857,22703,42223}),(17780,2,{30283,1949,5740,5857,22703,42223}),(30288,0,{686,17877,50796,30283,6353,954611,29722,47897}),(30289,0,{686,17877,50796,30283,6353,954611,29722,47897}),(30290,0,{686,17877,50796,30283,6353,954611,29722,47897}),(30288,2,{47897}),(30289,2,{47897}),(30290,2,{47897}),(17788,0,{686,50796,348,954611,6353,47897}),(17788,2,{686,50796,348,954611,6353,47897}),(17789,0,{686,50796,348,954611,6353,47897}),(17789,2,{686,50796,348,954611,6353,47897}),(17790,0,{686,50796,348,954611,6353,47897}),(17790,2,{686,50796,348,954611,6353,47897}),(17778,1,{30283,1949,5740,954611,5857,22703,42223}),(17779,1,{30283,1949,5740,954611,5857,22703,42223}),(17780,1,{30283,1949,5740,954611,5857,22703,42223}),(17793,1,{686}),(17796,1,{686}),(17801,1,{686}),(17802,1,{686}),(17803,1,{686}),(33186,0,{32375}),(33190,0,{32375}),(17810,0,{172}),(17811,0,{172}),(17812,0,{172}),(17810,1,{27285}),(17811,1,{27285}),(17812,1,{27285}),(34936,0,{686,29722}),(34936,1,{686,29722}),(47245,1,{348}),(47246,1,{348}),(71162,0,{686,29722,6353,954611}),(71165,0,{686,29722,6353,954611}),(71162,1,{686,6353,954611}),(71165,1,{686,6353,954611}),(71162,2,{29722}),(71165,2,{29722}),(410605,0,{8092}),(410605,1,{8092}),(965910,1,{686}),(977715,2,{686}),(414497,0,{17877}),(414494,1,{17877}),(917778,0,{30283,1949,5740,954611,5857,22703,42223}),(917778,1,{30283,1949,5740,5857,42223}),(32519,0,{30283}),(32520,0,{30283}),(32521,0,{30283})]:
 r=records[str(id)]['fields'];mask=r[122+3*slot:125+3*slot];op=r[110+slot];tests=[]
 for row in queue:
  if row['kind']!='ability':continue
  for spell in row['all_ranks']:
   if not isinstance(spell,int):raise AssertionError(type(spell))
   tests.append('check('+str(spell)+'u,'+('true' if roots.get(spell,spell) in expected else 'false')+');')
 for spell,first in roots.items():
  if first not in {86397,86401,1436397,1436401,954806,50796,32375,27285,348,29722,1122,1949,5740,954611,5857,22703,42223,6353}:continue
  tests.append('check('+str(spell)+'u,'+('true' if first in expected else 'false')+');')
 for target in [91234,1191234,982873,982874,991234,1191235,18094,18095,284347,979750,53646]:
  tests.append('check('+str(target)+'u,'+('true' if target in expected else 'false')+');')
 cases.append('{SpellModifier mod;mod.spellId='+str(id)+';mod.op='+str(op)+';mod.mask=manager.rows.at('+str(id)+').Effects['+str(slot)+'].SpellClassMask;auto check=[&](unsigned id,bool expected){assert(manager.rows.contains(id));bool actual=manager.rows.at(id).IsAffectedBySpellMod(&mod);if(actual!=expected)std::fprintf(stderr,"modifier%u target%u expected%u actual%u\\n",mod.spellId,id,expected,actual);assert(actual==expected);};'+''.join(tests)+'}')
import re
native_shared=(root/'src/server/shared/SharedDefines.h').read_text();native_auras=(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
names=['SPELL_EFFECT_SCHOOL_DAMAGE','SPELL_EFFECT_WEAPON_DAMAGE','SPELL_EFFECT_WEAPON_DAMAGE_NOSCHOOL','SPELL_EFFECT_NORMALIZED_WEAPON_DMG','SPELL_EFFECT_HEALTH_LEECH','SPELL_AURA_PERIODIC_DAMAGE','SPELL_AURA_PERIODIC_DAMAGE_PERCENT','SPELL_AURA_PERIODIC_LEECH']
constants=[]
for name in names:
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',native_shared+'\n'+native_auras);assert match;constants.append('constexpr unsigned '+name+'='+match[1]+';')
code=r'''
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <map>
#include <optional>
#include <unordered_map>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using int64=std::int64_t;
enum{EFFECT_0=0,EFFECT_1=1,SPELL_AURA_ADD_PCT_MODIFIER=108,SPELLMOD_DOT=22,SPELLMOD_DAMAGE=0,SPELLMOD_DURATION=1,SPELLMOD_EFFECT1=3,SPELLMOD_CRITICAL_CHANCE=7,SPELLMOD_ALL_EFFECTS=8,SPELLMOD_CASTING_TIME=10,SPELLMOD_EFFECT2=12,SPELLMOD_COST=14,SPELLMOD_JUMP_TARGETS=17,SPELLMOD_COOLDOWN=11,SPELLMOD_BONUS_MULTIPLIER=24,SPELLMOD_FLAT=107,SPELLMOD_PCT=108,SPELL_SCHOOL_MASK_HOLY=2,SPELL_AURA_PERIODIC_TRIGGER_SPELL=23,SPELL_ATTR3_IGNORE_CASTER_MODIFIERS=0x20000000};
struct flag96 {uint32 a=0,b=0,c=0;flag96()=default;flag96(uint32 x,uint32 y,uint32 z):a(x),b(y),c(z){}bool operator==(flag96 const&)const=default;explicit operator bool()const{return a||b||c;}uint32& operator[](unsigned i){return i==0?a:i==1?b:c;}flag96 operator&(flag96 const&o)const{return {a&o.a,b&o.b,c&o.c};}};
struct Unit {bool area=true;Unit const*ToPlayer()const{return this;}bool HasAura(unsigned)const{return false;}};
struct Aura {Unit const*unit=nullptr;Unit const*GetUnitOwner()const{return unit;}};
struct SpellModifier {unsigned spellId=0,op=0,targetSpellId=0,type=108;int value=0;flag96 mask;Aura* ownerAura=nullptr;};
struct SpellInfo {unsigned Id=0,SpellFamilyName=0,AttributesEx3=0,SchoolMask=0;flag96 SpellFamilyFlags;struct Effect{unsigned Effect=0,ApplyAuraName=0,TriggerSpell=0;flag96 SpellClassMask;int MiscValue=0;bool IsAura(unsigned type)const{return Effect==6&&ApplyAuraName==type;}};std::array<Effect,3>Effects;struct TimeEntry{int CastTime=0;}*CastTimeEntry=nullptr;auto const&GetEffects()const{return Effects;}bool IsChanneled()const{return false;}bool IsAffected(uint32,flag96 const&)const;bool IsAffectedBySpellMods()const;bool IsAffectedBySpellMod(SpellModifier const*)const;};
using SpellEffectInfo=SpellInfo::Effect;struct Manager {std::map<unsigned,SpellInfo>rows;std::map<unsigned,unsigned>roots;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}unsigned GetFirstSpellInChain(unsigned id){return roots.contains(id)?roots[id]:id;}}manager,*sSpellMgr=&manager;
struct Scripts {bool OnIsAffectedBySpellModCheck(SpellInfo const*,SpellInfo const*,SpellModifier const*){return true;}void OnSpellModFamilyMask(SpellInfo const*,SpellInfo const*,SpellModifier const*,bool&){}}scripts,*sScriptMgr=&scripts;
struct SpellAffectEntry {unsigned ModifierSpellID,AffectedSpellID;};std::vector<SpellAffectEntry>affects;std::vector<SpellAffectEntry const*>sSpellAffectStore;
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}bool Applies(Unit const* p){return p&&p->area;}}
namespace Area52Bulwark{inline constexpr std::array<unsigned,0>TankStances{};}
namespace AscensionReach{bool IsReachModifier(SpellModifier const*){return false;}inline constexpr std::array<unsigned,0>CastTimeSpells{};}
namespace Area52Holy{bool HealingSpell(SpellInfo const*){return false;}bool DamagingSpell(SpellInfo const*){return false;}}
namespace Area52CrusaderAbility{bool IsHaloDistanceTarget(unsigned){return false;}}
bool DealsDamage(SpellInfo const*);
std::optional<bool>AscensionMageTalentTarget(unsigned,unsigned){return {};}
@CONSTANTS@
@DAMAGEFUNCTION@
@FUNCTIONS@
int main(){@SETUP@ for(auto const&row:affects)sSpellAffectStore.push_back(&row);@CASES@

 Unit owner;Aura aura{&owner};
 for(unsigned id:{55172u,55176u,55180u,55189u,55191u,55195u}){
  SpellModifier mod;mod.spellId=id;mod.op=SPELLMOD_DOT;mod.type=SPELLMOD_PCT;mod.mask=manager.rows.at(id).Effects[0].SpellClassMask;mod.ownerAura=&aura;
  for(unsigned target:{172u,589u,34914u,58381u,49821u,47960u,689u}){bool affected=manager.rows.at(target).IsAffectedBySpellMod(&mod);if(!affected)std::fprintf(stderr,"Spellstone%u rejects damage target%u\n",id,target);assert(affected);}
  for(unsigned target:{755u,1459u,1243u,1454u})assert(!manager.rows.at(target).IsAffectedBySpellMod(&mod));
  owner.area=false;assert(!manager.rows.at(589).IsAffectedBySpellMod(&mod));assert(manager.rows.at(172).IsAffectedBySpellMod(&mod));owner.area=true;
  mod.ownerAura=nullptr;assert(!manager.rows.at(589).IsAffectedBySpellMod(&mod));
 }
 SpellModifier missing;missing.spellId=999999;assert(!manager.rows.at(686).IsAffectedBySpellMod(&missing));
 SpellModifier precise;precise.spellId=965910;precise.mask={1,0,0};precise.targetSpellId=999999;assert(!manager.rows.at(686).IsAffectedBySpellMod(&precise));
 auto modified=manager.rows.at(686);modified.AttributesEx3|=SPELL_ATTR3_IGNORE_CASTER_MODIFIERS;precise.targetSpellId=0;assert(!modified.IsAffectedBySpellMod(&precise));
}
'''.replace('@FUNCTIONS@','\n'.join(block(source,key) for key in ['std::unordered_map<uint32, std::vector<int32>> const& SpellAffectTargets()','bool SpellInfo::IsAffected(','bool SpellInfo::IsAffectedBySpellMods(','bool SpellInfo::IsAffectedBySpellMod('])).replace('@CONSTANTS@','\n'.join(constants)).replace('@DAMAGEFUNCTION@',block(source,'    bool DealsDamage(')).replace('@SETUP@','\n'.join(setup)).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual SpellAffect reader and whole IsAffectedBySpellMod/family predicates: all selected native ability ranks positive/negative for Improved Shadow Bolt, Pure NPC Shadow Bolt, Dusk damage/casttime, Cataclysm and all Fury of the Void duration ranks. Missing source/explicit wrongtarget/ignore modifiers rejected. Unrelated custom script hooks neutral; copies/arithmetic and PvE modifier selection separately qualified.')
