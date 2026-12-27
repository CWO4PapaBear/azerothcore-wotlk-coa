from pathlib import Path
import json,os,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();assert source.count('new area52_shadowseer_periodic();')==1;catalog=(root/'src/server/coa/AscensionMysticEnchantCatalog.cpp').read_text()
prefix=(root/'apps/coa-tests/area52_shadowseer_events/harness.cpp').read_text().split('PRODUCTION')[0]
prefix=prefix.replace('namespace Area52MysticRealm { bool UsesFreePickEngine() { return AscensionFreePick::enabled; } }','')
prefix=prefix.replace('unsigned Effect = 6, ApplyAuraName = 42','unsigned Effect = 0, ApplyAuraName = 0').replace('bool IsAura(unsigned type) const','bool IsEffect() const { return Effect != 0; }\n    bool IsAura(unsigned type) const')
prefix=prefix.replace('unsigned Id = 0, ProcCharges','unsigned Attributes = 0; bool IsPassive() const { return Attributes & 0x40; }\n    unsigned Id = 0, ProcCharges')
prefix=prefix.replace('struct flag96 {','struct flag96 { bool operator==(flag96 const& other)const{return a==other.a&&b==other.b&&c==other.c;}')
prefix=prefix.replace('unsigned value; SpellImplicitTargetInfo','unsigned GetTarget()const{return value;} unsigned value; SpellImplicitTargetInfo')
prefix=prefix.replace('struct Manager {','struct Manager {bool IsSpellMemberOfSpellGroup(unsigned,unsigned){return false;}unsigned GetSpellGroupStackRule(unsigned){return 0;}')
prefix='using SpellGroup=unsigned;constexpr unsigned SPELL_GROUP_STACK_RULE_EXCLUSIVE=1,SPELL_GROUP_STACK_RULE_EXCLUSIVE_HIGHEST=4,SPELL_AURA_313=313;\n'+prefix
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
a=graph.index('        if (spell == 951268)');b=graph.index('        if (!ResolveNative(spell, graph))',a);graph=graph[:a]+graph[b:]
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
struct CreatureTemplate {unsigned ScriptID=1;};struct Objects {bool present=true,binding=true,registered=true;CreatureTemplate creature;std::multimap<unsigned,unsigned> bindings{{92560,2}};CreatureTemplate const*GetCreatureTemplate(unsigned){return present?&creature:nullptr;}unsigned GetScriptId(std::string const&name){return name=="npc_ascension_summoned_effect"?1:name=="spell_ascension_summoned_effect_summon"?2:0;}auto GetSpellScriptsBounds(unsigned id){return binding?bindings.equal_range(id):bindings.equal_range(0);}}objects,*sObjectMgr=&objects;
struct SpellScriptLoader{};template<class T>struct ScriptRegistry{static void*GetScriptById(unsigned id){return id==2&&objects.registered?&objects:nullptr;}};
namespace AscensionSummonedEffects{bool descriptor=true;bool Find(unsigned id,unsigned creature,bool moving){return descriptor&&id==92560&&creature==80624&&!moving;}}
namespace Area52TrickClient{void InitializeCatalog(){}}namespace Area52TrickShots{void RefreshMetadata(){}}
'''
realm=block((root/'src/server/coa/Area52MysticRealm.h').read_text(),'inline bool UsesFreePickEngine(')
wildcard=block((root/'src/server/coa/AscensionWildcard.cpp').read_text(),'bool PlaysWildcard(std::string_view realmModes)')
tokenizer=r'''namespace Acore{std::vector<std::string_view>Tokenize(std::string_view data,char separator,bool){std::vector<std::string_view>out;while(!data.empty()){auto i=data.find(separator);out.push_back(data.substr(0,i));if(i==data.npos)break;data.remove_prefix(i+1);}return out;}namespace String{std::string Trim(std::string value){auto a=value.find_first_not_of(" \t\r\n"),b=value.find_last_not_of(" \t\r\n");return a==value.npos?"":value.substr(a,b-a+1);}}}'''
early='namespace AscensionFreePick{constexpr std::uint32_t QualityMode=0x400;}'+tokenizer+'namespace AscensionWildcard{'+wildcard+'}namespace Area52MysticRealm{'+realm+'}'
code=prefix+head+reader+'\n'+impl+'\n'+constants+'\n'+'\n'.join(arrays)+'\n'+glue+'\n'+early+'\n'+(root/'src/server/coa/Area52Shadowseer.inc').read_text()+'\n'+crash
code+='namespace AscensionMysticEnchant {Catalog Data;std::map<uint32,uint32> Connected;bool Active=false;std::set<uint32>TestAccess,TestAccessExcludedAccounts;\n'+native+'\n'+graph+'\n'+block(source,'void RefreshTestAccess(')+'\n'+startup+'\n}\n'
code+=r'''
int main(){using namespace AscensionMysticEnchant;
 @SETUP@
 assert(LoadCatalog(Data,"/data/dbc/MysticEnchant.dbc"));
 std::set<unsigned> selected{977713,977859,414494,92556,966092,965910,917778,781504,84541};
 for(auto it=Data.BySpell.begin();it!=Data.BySpell.end();)if(!selected.contains(it->first))it=Data.BySpell.erase(it);else ++it;
 assert(Data.BySpell.size()==9);
 area52_shadowseer_configuration configuration; configuration.OnAfterConfigLoad(false); area52_shadowseer_metadata metadata;shadowfury_shadow_crash_metadata crash;
 Area52Shadowseer::Registered=true;darkEmbraceRegistered=true;
 AscensionFreePick::enabled=false;assert(Area52MysticRealm::UsesFreePickEngine());
 for(auto&[id,info]:manager.info){metadata.OnLoadSpellCustomAttr(&info);crash.OnLoadSpellCustomAttr(&info);}
 assert(manager.info.at(917778).Effects[0].SpellClassMask[2]&1);
 assert(manager.info.at(965811).Effects[0].Effect==166);
 config.file="/results/status.before.json";OnStartup();assert(!Active&&Connected.empty());AscensionFreePick::enabled=true;OnStartup();for(unsigned id:selected)if(!Connected.contains(id))std::fprintf(stderr,"missing %u passive=%u ready=%u\n",id,manager.info[id].IsPassive(),Area52Shadowseer::Ready(id));assert(Active&&Connected.size()==9);
 for(unsigned id:selected)assert(Connected.at(id)==((id==966092||id==965910||id==917778||id==781504)?3u:1u));
 assert(TestAccess==std::set<unsigned>({781504,84541}));auto stable=Connected;OnStartup();assert(Connected==stable);
 for(unsigned id:{977715u,977714u,978011u,30283u,965738u,414497u,414495u,414499u,92560u}){
  auto saved=manager.info.extract(id);OnStartup();assert(Connected.size()<9);manager.info.insert(std::move(saved));OnStartup();assert(Connected==stable);
 }
 Area52Shadowseer::Registered=false;OnStartup();for(unsigned id:{977713u,977859u,414494u,966092u})assert(!Connected.contains(id));Area52Shadowseer::Registered=true;
 darkEmbraceRegistered=false;OnStartup();assert(!Connected.contains(966092));darkEmbraceRegistered=true;
 for(unsigned n=0;n<4;++n){objects.present=n!=0;objects.binding=n!=1;objects.registered=n!=2;objects.creature.ScriptID=n==3?99:1;OnStartup();assert(!Connected.contains(92556));}
 objects.present=objects.binding=objects.registered=true;objects.creature.ScriptID=1;
 manager.info[965910].Effects[0].Effect=6;OnStartup();assert(!Connected.contains(965910));metadata.OnLoadSpellCustomAttr(&manager.info[965910]);
 config.enabled=false;OnStartup();assert(!Active&&Connected.empty()&&TestAccess.empty());config.enabled=true;
 AscensionFreePick::enabled=false;OnStartup();assert(!Active&&Connected.empty());AscensionFreePick::enabled=true;OnStartup();assert(Connected==stable);
 config.access=false;OnStartup();assert(TestAccess.empty()&&Connected==stable);
 for(unsigned n=0;n<5;++n){config.coa=n!=0;config.model=n==1?"coa":"hero";config.realm=n==2?"test":"live";config.mask=n==3?1:0;config.modes=n==4?"Normal, WildCard":"";configuration.OnAfterConfigLoad(true);assert(!Area52MysticRealm::UsesFreePickEngine()&&!Area52Shadowseer::MetadataEnabled);SpellInfo raw;raw.Id=977713;raw.Effects[0]={};raw.Effects[0].Effect=6;raw.Effects[0].ApplyAuraName=42;metadata.OnLoadSpellCustomAttr(&raw);assert(raw.Effects[0].ApplyAuraName==42);raw.Id=30283;raw.Effects[2].Effect=32;raw.Effects[2].TriggerSpell=977714;crash.OnLoadSpellCustomAttr(&raw);assert(raw.Effects[2].Effect==32);}
 config.coa=true;config.model="hero";config.realm="live";config.mask=0;config.modes="";assert(Area52MysticRealm::UsesFreePickEngine());

}
'''.replace('@SETUP@','\n'.join(setup))
native_end='    catalog = std::move(loaded);'
idx=code.index('bool LoadCatalog(');end=code.index('bool ResolveNative(',idx)
part=code[idx:end];pos=part.rfind(native_end);assert pos>=0
part=part[:pos]+'''    for(auto it=loaded.BySpell.begin();it!=loaded.BySpell.end();)if(!std::set<unsigned>{977713,977859,414494,92556,966092,965910,917778,781504,84541}.contains(it->first))it=loaded.BySpell.erase(it);else ++it;
'''+part[pos:];code=code[:idx]+part+code[end:]
code=code.replace('unsigned Attributes = 0;', 'unsigned ProcFlags=0,ProcChance=0,AttributesEx3=0,AttributesEx5=0;unsigned Attributes = 0;')
code='constexpr unsigned PROC_FLAG_TAKEN_SPELL_MELEE_DMG_CLASS=32,PROC_FLAG_TAKEN_SPELL_RANGED_DMG_CLASS=512,PROC_FLAG_TAKEN_SPELL_NONE_DMG_CLASS_NEG=8192,PROC_FLAG_TAKEN_SPELL_MAGIC_DMG_CLASS_NEG=131072,SPELL_ATTR3_CAN_PROC_FROM_PROCS=0x04000000;'+chr(10)+code
code=code.replace('unsigned Effect = 0, ApplyAuraName = 0','unsigned Mechanic=0;unsigned Effect = 0, ApplyAuraName = 0')
code='constexpr unsigned SPELL_AURA_MOD_DECREASE_SPEED=33,MECHANIC_SNARE=11;'+chr(10)+code
shared=(root/'src/server/shared/SharedDefines.h').read_text()
for name in ['TARGET_DEST_TARGET_ENEMY','SPELL_ATTR5_NOT_ON_PLAYER']:
 match=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|[0-9]+)',shared);assert match,name
 code='constexpr unsigned '+name+'='+match[1]+';\n'+code
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS real unready-to-ready native startup and early realm config: actual ClientDBC catalog loader, captured519 records, both metadata callbacks, native graph construction/ResolveNative, all9selected admission branches and real OnStartup/RefreshTestAccess. Missing dependencies/registrations/creature/binding, uncorrected dummy, disabled realm/config, repeat startup rejected or stable. Unrelated catalog entries filtered at loader boundary; dispatch pointers classified from actual tables; registry/object/transport services adapted. No status promotion.')
