from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();assert source.count('new area52_shadowseer_periodic();')==1;catalog=(root/'src/server/coa/AscensionMysticEnchantCatalog.cpp').read_text()
prefix=(root/'apps/coa-tests/area52_shadowseer_events/harness.cpp').read_text().split('PRODUCTION')[0]
prefix=prefix.replace('namespace Area52MysticRealm { bool UsesFreePickEngine() { return AscensionFreePick::enabled; } }','')
prefix=prefix.replace('unsigned Effect = 6, ApplyAuraName = 42','unsigned Effect = 0, ApplyAuraName = 0').replace('bool IsAura(unsigned type) const','bool IsEffect() const { return Effect != 0; }\n    bool IsAura(unsigned type) const')
prefix=prefix.replace('unsigned Id = 0, ProcCharges','unsigned Attributes = 0; bool IsPassive() const { return Attributes & 0x40; }\n    unsigned Id = 0, ProcCharges')
prefix=prefix.replace('struct AuraEffect {','struct AuraEffect { void HandleNULL() {} void HandleUnused() {} void HandleSupported() {}')
prefix=prefix.replace('struct Spell {','struct Spell { void EffectNULL() {} void EffectUnused() {} void EffectSupported() {}')
prefix=prefix.replace('unsigned GetNextSpellInChain(unsigned id) { return next[id]; }','unsigned GetNextSpellInChain(unsigned id) { return next[id]; }\n    void const* GetSpellProcEntry(unsigned id) { return procs.contains(id)?this:nullptr; }\n    std::set<unsigned> procs;')
reader=(root/'src/server/shared/DataStores/ClientDBC.h').read_text();impl=(root/'src/server/shared/DataStores/ClientDBC.cpp').read_text()
reader='\n'.join(l for l in reader.splitlines() if not l.startswith('#include "'));impl='\n'.join(l for l in impl.splitlines() if not l.startswith('#include "'))
constants='''
constexpr unsigned SPELL_EFFECT_DUMMY=3,SPELL_EFFECT_SCRIPT_EFFECT=77,SPELL_EFFECT_APPLY_AURA=6,SPELL_EFFECT_TRIGGER_MISSILE=32;
constexpr unsigned SPELL_AURA_PERIODIC_DUMMY=226,SPELL_AURA_PROC_TRIGGER_SPELL_WITH_VALUE=231,SPELL_AURA_PROC_TRIGGER_DAMAGE=43,SPELL_AURA_PROC_TRIGGER_SPELL=42,SPELL_AURA_PERIODIC_TRIGGER_SPELL=23,SPELL_ATTR0_CU_FORCE_AURA_SAVING=2;
'''
arrays=[]
for file,name,owner,unsupported in [('src/server/game/Spells/SpellEffects.cpp','SpellEffects','Spell',('EffectNULL','EffectUnused')),('src/server/game/Spells/Auras/SpellAuraEffects.cpp','AuraEffectHandler','AuraEffect',('HandleNULL','HandleUnused'))]:
 text=(root/file).read_text();text=text[text.index(name+'['):];text=text[text.index('{')+1:text.index('};')]
 handlers=re.findall(r'&'+owner+r'::(\w+)',text);assert len(handlers)>150
 arrays.append('constexpr unsigned '+('TOTAL_SPELL_EFFECTS' if owner=='Spell' else 'TOTAL_AURAS')+'='+str(len(handlers))+';\nvoid ('+owner+'::*'+name+'[])()={'+','.join('&'+owner+'::'+(h if h in unsupported else ('EffectSupported' if owner=='Spell' else 'HandleSupported')) for h in handlers)+'};')
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for key,record in records.items():
 r=record['fields'];id=int(key);setup.append('{auto& s=manager.info['+key+'];s.Id='+key+';s.Attributes='+str(r[4])+'u;s.StackAmount='+str(r[49])+';s.MaxAffectedTargets='+str(r[212])+';s.family='+str(r[208])+';s.SpellFamilyName='+str(r[208])+';')
 for i in range(3):setup.append('s.Effects['+str(i)+'].Effect='+str(r[71+i])+';s.Effects['+str(i)+'].ApplyAuraName='+str(r[95+i])+';s.Effects['+str(i)+'].TriggerSpell='+str(r[116+i])+';')
 setup.append('}')
for line in (scope/'sql/proc.tsv').read_text().splitlines():setup.append('manager.procs.insert('+str(abs(int(line.split('\t')[0])))+');')
native='\n'.join(block(catalog,k) for k in ['bool LoadCatalog(','bool ResolveNative('])
graph=block(source,'void LoadConnections(');a=graph.index('    for (auto const& grant : SpellGrants)');b=graph.index('    while (!pending.empty())',a);graph=graph[:a]+graph[b:]
a=graph.index('        if (spell == 92556)');b=graph.index('        if (!ResolveNative(spell, graph))',a);graph=graph[:a]+graph[b:]
crash=(root/'src/server/coa/AscensionShadowfuryShadowCrash.cpp').read_text();crash=block(crash,'enum ShadowCrashSpells')+';\n'+block(crash,'bool Area52Shadowfury(')+'\n'+block(crash,'bool ShadowCrashTrigger(')+'\n'+block(crash,'class shadowfury_shadow_crash_metadata')+';'
startup=block(source[source.index('class MysticWorld'):],'void OnStartup(').replace(' override','')
head='''#include "AscensionMysticEnchantCatalog.h"
#include "Area52MysticTestAccess.h"
#include <boost/property_tree/json_parser.hpp>
#include <bit>
#include <cstring>
#include <fstream>
#include <sstream>
#include <string_view>
#include <type_traits>
using uint64=std::uint64_t;
template<class T>void EndianConvert(T&){}
#define ASSERT(value,...) assert(value)
#define LOG_INFO(...) do{}while(false)
#define LOG_ERROR(...) do{}while(false)
'''
glue='''
struct Config {bool enabled=true,access=true,coa=true;unsigned mask=0;std::string file,model="hero",realm="live",modes;template<class T>T GetOption(std::string const&key,T fallback)const{if constexpr(std::is_same_v<T,bool>)return key=="CoA.Enable"?coa:key.ends_with("VerifiedTestAccess")?access:enabled;else if constexpr(std::is_same_v<T,std::uint32_t>)return mask;else return key=="CoA.ClassModel"?model:key=="CoA.RealmType"?realm:key=="CoAChallenges.GameModes.Realm"?modes:key.ends_with("VerificationFile")?file:fallback;}}config,*sConfigMgr=&config;
std::string GetClientDBCPath(char const*){return "/data/dbc/MysticEnchant.dbc";}
struct CreatureTemplate {unsigned ScriptID=1;};struct Objects {bool present=true,binding=true,registered=true;CreatureTemplate creature;std::multimap<unsigned,unsigned> bindings{{92560,2}};CreatureTemplate const*GetCreatureTemplate(unsigned){return present?&creature:nullptr;}std::map<std::string,unsigned>names;unsigned GetScriptId(std::string const&name){auto[it,added]=names.try_emplace(name,names.size()+1);return it->second;}auto GetSpellScriptsBounds(unsigned id){return binding?bindings.equal_range(id):bindings.equal_range(0);}}objects,*sObjectMgr=&objects;
struct SpellScriptLoader{};template<class T>struct ScriptRegistry{static void*GetScriptById(unsigned id){return id&&objects.registered?&objects:nullptr;}};
namespace AscensionSummonedEffects{bool descriptor=true;bool Find(unsigned id,unsigned creature,bool moving){return descriptor&&id==92560&&creature==80624&&!moving;}}
namespace Area52TrickClient{void InitializeCatalog(){}}namespace Area52TrickShots{void RefreshMetadata(){}}
'''
realm=block((root/'src/server/coa/Area52MysticRealm.h').read_text(),'inline bool UsesFreePickEngine(')
wildcard=block((root/'src/server/coa/AscensionWildcard.cpp').read_text(),'bool PlaysWildcard(std::string_view realmModes)')
tokenizer=r'''namespace Acore{std::vector<std::string_view>Tokenize(std::string_view data,char separator,bool){std::vector<std::string_view>out;while(!data.empty()){auto i=data.find(separator);out.push_back(data.substr(0,i));if(i==data.npos)break;data.remove_prefix(i+1);}return out;}namespace String{std::string Trim(std::string value){auto a=value.find_first_not_of(" \t\r\n"),b=value.find_last_not_of(" \t\r\n");return a==value.npos?"":value.substr(a,b-a+1);}}}'''
early='namespace AscensionFreePick{constexpr std::uint32_t QualityMode=0x400;}'+tokenizer+'namespace AscensionWildcard{'+wildcard+'}namespace Area52MysticRealm{'+realm+'}'

dawnsetup=[]
for key,record in records.items():dawnsetup.append('manager.info['+key+'].ProcCharges='+str(record['fields'][36])+';')
dawnsetup.append('manager.procs.clear();')
for id in json.loads((scope/'procs-effective-dawnkeeper.json').read_text()):dawnsetup.append('manager.procs.insert('+str(id)+');')
bindings=[line.split('\t') for line in (scope/'sql/scripts.tsv').read_text().splitlines()]
bindings.extend([['979202','aura_area52_glimmer_of_light'],['53563','spell_pal_beacon_of_light'],['20216','spell_dummysystem_healing_divine_favor_spent']])
chains=json.loads((scope/'ranks-effective-dawnkeeper.json').read_text())
for id,name in bindings:
 for spell in ([int(id)] if int(id)>0 else [spell for first,spell,rank in chains if first==abs(int(id))]):dawnsetup.append('objects.bindings.emplace('+str(spell)+',objects.GetScriptId("'+name+'"));')
healing=(root/'src/server/coa/AscensionDummySystemHealing.cpp').read_text();a=healing.index('        case 854149:');b=healing.index('        case 86438:',a)
early+='void ApplyDawn(SpellInfo*spellInfo){switch(spellInfo->Id){'+healing[a:b]+'default:break;}}\n'

code=prefix+head+reader+'\n'+impl+'\n'+constants+'\n'+'\n'.join(arrays)+'\n'+glue+'\n'+early+'\n'+(root/'src/server/coa/Area52Shadowseer.inc').read_text()+'\n'+crash
code+='namespace AscensionMysticEnchant {Catalog Data;std::map<uint32,uint32> Connected;bool Active=false;std::set<uint32>TestAccess,TestAccessExcludedAccounts;\n'+native+'\n'+graph+'\n'+block(source,'void RefreshTestAccess(')+'\n'+startup+'\n}\n'
code+=r'''
int main(){using namespace AscensionMysticEnchant;
 @SETUP@
 @DAWNSETUP@
 assert(LoadCatalog(Data,"/data/dbc/MysticEnchant.dbc"));
 std::set<unsigned> selected{81520,979164,979202,986084,920237,920359,916266,947509,965385};
 assert(Data.BySpell.size()==9);
 AscensionFreePick::enabled=false;assert(Area52MysticRealm::UsesFreePickEngine());
 ApplyDawn(&manager.info.at(854149));
 config.file="/results/status.before.json";OnStartup();assert(!Active&&Connected.empty());
 AscensionFreePick::enabled=true;OnStartup();
 for(unsigned id:selected)if(!Connected.contains(id))std::fprintf(stderr,"missing connection%u passive%u\n",id,manager.info[id].IsPassive());
 assert(Active&&Connected.size()==9);
 for(unsigned id:selected)assert(Connected.at(id)==((id==920237||id==920359||id==916266||id==947509||id==965385)?3u:1u));
 assert(TestAccess==std::set<unsigned>({947509,965385}));auto stable=Connected;OnStartup();assert(Connected==stable);
 for(unsigned id:{53563u,977990u,986035u,270665u,854149u,54149u,979200u,979201u,979203u,986085u,986087u,20216u})
 {
  auto saved=manager.info.extract(id);OnStartup();assert(Connected.size()<9);manager.info.insert(std::move(saved));OnStartup();assert(Connected==stable);
 }
 for(unsigned id:{81520u,53651u,53576u,979202u,986084u})
 {
  manager.procs.erase(id);OnStartup();assert(Connected.size()<9);manager.procs.insert(id);OnStartup();assert(Connected==stable);
 }
 for(unsigned id:{81520u,53651u,53576u,979202u,53563u,986084u,986085u,20216u})
 {
  auto original=objects.bindings;objects.bindings.erase(id);OnStartup();assert(Connected.size()<9);objects.bindings=original;OnStartup();assert(Connected==stable);
 }
 objects.registered=false;OnStartup();for(unsigned id:{81520u,979164u,979202u,986084u})assert(!Connected.contains(id));objects.registered=true;
 auto&helper=manager.info.at(854149);helper.Effects[0].ApplyAuraName=0;OnStartup();assert(!Connected.contains(979164));ApplyDawn(&helper);OnStartup();assert(Connected==stable);
 config.enabled=false;OnStartup();assert(!Active&&Connected.empty()&&TestAccess.empty());config.enabled=true;
 AscensionFreePick::enabled=false;OnStartup();assert(!Active&&Connected.empty());AscensionFreePick::enabled=true;OnStartup();assert(Connected==stable);
 config.access=false;OnStartup();assert(TestAccess.empty()&&Connected==stable);config.access=true;
 config.model="coa";OnStartup();for(unsigned id:{81520u,979164u,979202u,986084u})assert(!Connected.contains(id));config.model="hero";OnStartup();assert(Connected==stable);
}
'''.replace('@SETUP@','\n'.join(setup)).replace('@DAWNSETUP@','\n'.join(dawnsetup))

native_end='    catalog = std::move(loaded);'
idx=code.index('bool LoadCatalog(');end=code.index('bool ResolveNative(',idx)
part=code[idx:end];pos=part.rfind(native_end);assert pos>=0
part=part[:pos]+'''    for(auto it=loaded.BySpell.begin();it!=loaded.BySpell.end();)if(!std::set<unsigned>{81520,979164,979202,986084,920237,920359,916266,947509,965385}.contains(it->first))it=loaded.BySpell.erase(it);else ++it;
'''+part[pos:];code=code[:idx]+part+code[end:]
code=code.replace('unsigned Attributes = 0;', 'unsigned ProcFlags=0,ProcChance=0,AttributesEx3=0,AttributesEx5=0;unsigned Attributes = 0;')
code='constexpr unsigned PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS=32,PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS=512,PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG=8192,PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG=131072,SPELL_ATTR3_CAN_PROC_FROM_PROCS=0x04000000;'+chr(10)+code
code=code.replace('unsigned Effect = 0, ApplyAuraName = 0','unsigned Mechanic=0;unsigned Effect = 0, ApplyAuraName = 0')
code='constexpr unsigned SPELL_AURA_MOD_DECREASE_SPEED=33,MECHANIC_SNARE=11;'+chr(10)+code
shared=(root/'src/server/shared/SharedDefines.h').read_text()
for name in ['TARGET_DEST_TARGET_ENEMY','SPELL_ATTR5_NOT_ON_PLAYER']:
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',shared);assert match,name
 code='constexpr unsigned '+name+'='+match[1]+';\n'+code

code=code.replace('struct flag96 {','struct flag96 {bool operator==(flag96 const&)const=default;')
code=code.replace('unsigned value; SpellImplicitTargetInfo','unsigned GetTarget()const{return value;} unsigned value; SpellImplicitTargetInfo')
code='constexpr unsigned SPELL_AURA_313=313;\n'+code

code='using SpellGroup=unsigned;constexpr unsigned SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST=4;\n'+code
code=code.replace('std::set<unsigned> procs;', 'std::set<unsigned> procs;bool growingGroup=true;unsigned growingRule=4;bool IsSpellMemberOfSpellGroup(unsigned id,unsigned group){return id==977990&&group==1095&&growingGroup;}unsigned GetSpellGroupStackRule(unsigned group){return group==1095?growingRule:0;}')
pos=code.rfind('\n}');assert pos>=0
code=code[:pos]+'manager.growingGroup=false;OnStartup();assert(!Connected.contains(81520));manager.growingGroup=true;manager.growingRule=0;OnStartup();assert(!Connected.contains(81520));manager.growingRule=4;OnStartup();assert(Connected==stable);'+code[pos:]
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual ClientDBC catalog/ResolveNative and selected native LoadConnections paths plus whole OnStartup/RefreshTestAccess: cold-unready->ready, all9selected caps, missinghelper/proc/binding/registry/repairedmetadata/Growinggroup1095+rule4, repeatedrefresh/disabledprofile/missingaccess controls. Current mounted records and procIDreceipt used. Unselected catalog/grant/connection paths omitted at fixture boundary; registry/object/transport stores adapted. No promotion.')
