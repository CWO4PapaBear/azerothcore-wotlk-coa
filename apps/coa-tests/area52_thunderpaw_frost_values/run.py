
from pathlib import Path
import json,os,re,subprocess,tempfile,struct
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();start=unit.index('    SpellBonusEntry consecratedGroundBonus{};');end=unit.index('    if (bonus)',start);a=unit.index('    if (apCoeff > 0)',end)
ap=unit[end:a]+block(unit,'    if (apCoeff > 0)')
sp=unit[unit.index('        float contribution = DoneAdvertisedBenefit * coeff * factorMod;',a):unit.index('        DoneTotal += int32(contribution);',a)+len('        DoneTotal += int32(contribution);')]
a=unit.index('    if (AscensionFreePick::Applies(ToPlayer()) && ToPlayer()->MatchesSpellInteraction(spellProto->Id, 6343))');b=unit.index('\n\n',a);twohand=unit[a:b]
effects=block((root/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectSchoolDMG(')
a=effects.index('case SPELLFAMILY_WARRIOR:');b=effects.index('case SPELLFAMILY_WARLOCK:',a);warrior=effects[a:b]
hero=(root/'src/server/coa/AscensionHeroWarrior.cpp').read_text();contracts=block(hero,'void ApplyAscensionHeroWarriorContracts(')
lookup=block((root/'src/server/game/Spells/SpellMgr.cpp').read_text(),'SpellBonusEntry const* SpellMgr::GetSpellBonusData(').replace('SpellMgr::','Manager::')
power=block(unit,'int32 Unit::SpellBaseDamageBonusDone(')
penalty=block(unit,'float Unit::CalculateLevelPenalty(')
defs=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text()
names=set(re.findall(r'\b(?:SPELL_AURA|SPELL_EFFECT|SPELLFAMILY|INVTYPE)_[A-Z0-9_]+',power+contracts+warrior+twohand+ap+sp))
constants=[]
for name in sorted(names):
 match=re.search(r'\b'+name+r'\s*=\s*(\d+)',defs)
 if not match:
  item=(root/'src/server/game/Entities/Item/ItemTemplate.h').read_text();match=re.search(r'\b'+name+r'\s*=\s*(\d+)',item)
 assert match,name
 constants.append('constexpr uint32 '+name+'='+match[1]+';')
code=r"""
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <initializer_list>
#include <limits>
#include <map>
#include <string>
#include <type_traits>
#include <vector>
using uint32=std::uint32_t;using uint8=std::uint8_t;using int32=std::int32_t;using int64=std::int64_t;using WeaponAttackType=int;using SpellSchoolMask=uint32;using Stats=int;
constexpr int DOT=1,SPELL_DIRECT_DAMAGE=2,EFFECT_0=0,BASE_ATTACK=0,RANGED_ATTACK=2,SPELL_DAMAGE_CLASS_MELEE=2;
constexpr uint32 SPELL_SCHOOL_MASK_NATURE=8,SPELL_SCHOOL_MASK_FIRE=4;
@CONSTANTS@
struct SpellInfo;
struct AuraEffect{int amount=0,misc=0,stat=0;int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetMiscValueB()const{return stat;}SpellInfo const*info=nullptr;SpellInfo const*GetSpellInfo()const{return info;}};
struct Effect{uint32 Effect=0,ApplyAuraName=0;int32 BasePoints=0;float BonusMultiplier=0;};
struct SpellInfo{uint32 Id=0,SpellFamilyName=4,category=0,school=1,BaseLevel=0;int DmgClass=3,EquippedItemClass=-1;uint32 EquippedItemInventoryTypeMask=0,SpellLevel=0,MaxLevel=0;bool IgnoreSpellLevelPenalty=false;std::array<uint32,3>SpellFamilyFlags{};std::array<Effect,3>Effects{};SpellInfo const*first=nullptr;bool UseRangedAttackPowerForDamage=false;bool IsRangedWeaponSpell()const{return false;}SpellInfo const*GetFirstRankSpell()const{return first?first:this;}uint32 GetCategory()const{return category;}uint32 GetSchoolMask()const{return school;}};
struct SpellBonusEntry{float direct_damage=0,dot_damage=0,ap_bonus=0,ap_dot_bonus=0;};
struct Manager{using SpellBonusMap=std::map<uint32,SpellBonusEntry>;SpellBonusMap mSpellBonusMap;std::map<uint32,uint32>roots;uint32 GetFirstSpellInChain(uint32 id)const{auto i=roots.find(id);return i==roots.end()?id:i->second;}SpellBonusEntry const*GetSpellBonusData(uint32)const;}manager,*sSpellMgr=&manager;
struct Unit;using Player=Unit;namespace AscensionFreePick{bool Applies(Unit const*);bool Enabled(){return true;}float AgilityAttackPower(Unit const*,bool){return 0;}}
namespace AscensionBattlegroundCombat{float StatTermAttackPower(void const*,void const*,unsigned,int,float value){return value;}}
float ApplyAscensionCoefficientMods(void const*,bool,bool,float value){return value;}float GetSpellAttackPowerCoefficientFlatBonus(SpellInfo const*){return 0;}
float& AddPct(float& value,float pct){value*=1+pct/100.f;return value;}
float CalculatePct(float value,int pct){return value*pct/100.f;}void ApplyPct(int32& value,float pct){value=int32(value*pct/100.f);}
struct ItemTemplate{uint32 InventoryType=17;};struct Item{ItemTemplate info;ItemTemplate const*GetTemplate()const{return &info;}};
struct Unit{
 using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList empty;bool area=true,player=true,hasMain=true;uint32 level=80;float ap=0,sp=0;Item weapon;unsigned primary=0;std::map<unsigned,AuraEffect> talents;float intellect=0;AuraEffectList intellectEffects,flatSpellEffects;
 bool MatchesSpellInteraction(uint32 id,uint32 original)const{return original==6343&&(manager.GetFirstSpellInChain(id)==6343||manager.GetFirstSpellInChain(id)==92806);}Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}uint32 GetLevel()const{return level;}
 int GetTotalAuraModifier(int)const{return 0;}template<class F>int GetTotalAuraModifier(int type,F const&filter)const{int sum=0;if(type==13)for(auto*a:flatSpellEffects)if(filter(a))sum+=a->GetAmount();return sum;}
 AuraEffectList const&GetAuraEffectsByType(int type)const{return type==174?intellectEffects:empty;}int GetTotalAuraModifierByMiscMask(int,uint32)const{return 0;}
 float GetTotalAttackPowerValue(int)const{return ap;}bool HasAura(uint32 id)const{return primary==id;}bool HasAuraOrTwin(uint32)const{return false;}AuraEffect const*GetAuraEffect(uint32 id,int)const{auto i=talents.find(id);return i==talents.end()?nullptr:&i->second;}
 int GetBaseSpellPowerBonus()const{return int(sp);}int GetBaseSpellDamageBonus()const{return 0;}int GetStat(Stats stat)const{return stat==3?int(intellect):0;}
 uint32 GetShieldBlockValue(uint32 low,uint32)const{return low;}float ApplyEffectModifiers(SpellInfo const*,int,float value)const{return value;}int32 CalculateSpellDamage(Unit*,SpellInfo const*,int)const{return 0;}
 Item*GetWeaponForAttack(int,bool){return hasMain?&weapon:nullptr;}
 int32 SpellBaseDamageBonusDone(SpellSchoolMask);float CalculateLevelPenalty(SpellInfo const*)const;
 int Damage(SpellInfo const*spellProto,int pdamage,int damagetype=SPELL_DIRECT_DAMAGE){uint8 effIndex=0;SpellBonusEntry const*bonus=sSpellMgr->GetSpellBonusData(spellProto->Id);float coeff=spellProto->Effects[0].BonusMultiplier,apCoeff=0,ApCoeffMod=1,area52CoefficientScale=1;int DoneTotal=0;uint32 stack=1;float*agilityDamage=nullptr;Unit*victim=this;float DoneTotalMod=1;
 @TWOHAND@
 @AP@
 float DoneAdvertisedBenefit=SpellBaseDamageBonusDone(spellProto->GetSchoolMask()),factorMod=CalculateLevelPenalty(spellProto);
 @SP@
 float tmpDamage=(float(pdamage)+DoneTotal)*DoneTotalMod;return uint32(std::max(tmpDamage,0.0f));
 }
};
namespace AscensionFreePick{bool Applies(Unit const* p){return p&&p->area;}}
@POWER@
@PENALTY@
@LOOKUP@
constexpr int32 VICTORY_RUSH_STOCK_PERCENT=45;constexpr uint32 VICTORY_RUSH=34428;
@CONTRACTS@
struct Config{bool area=true;template<class T>T GetOption(std::string const& key,T){if constexpr(std::is_same_v<T,bool>){assert(key=="CoA.Enable");return area;}else if constexpr(std::is_same_v<T,uint32>){assert(key=="CoA.GameModeMask");return 0;}else{return key=="CoA.ClassModel"?(area?"hero":"coa"):"live";}}}config,*sConfigMgr=&config;
struct SchoolSpell{Unit*m_caster;SpellInfo const*m_spellInfo;int Preprocess(int damage){Unit*unitTarget=m_caster;int effIndex=0;bool trackAgility=false;Unit*agilityPlayer=m_caster;float agilityDamage=0;switch(m_spellInfo->SpellFamilyName){@WARRIOR@ default:break;}return damage;}};
int main(){
 @BONUSES@
 @ROOTS@
 @RECORDS@
}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@TWOHAND@',twohand).replace('@AP@',ap).replace('@SP@',sp).replace('@POWER@',power).replace('@PENALTY@',penalty).replace('@LOOKUP@',lookup).replace('@CONTRACTS@',contracts).replace('@WARRIOR@',warrior)
bonuses=[]
for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines():
 row=line.split('\t');bonuses.append('manager.mSpellBonusMap['+row[0]+']={'+','.join(str(float(v))+'f' for v in row[1:5])+'};')
rank_rows=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text());roots='\n'.join(f'manager.roots[{id}]={first};' for first,id,rank in rank_rows)
records=json.loads((scope/'dependency-records.json').read_text());cases=[]
queue=json.loads((scope/'queue.json').read_text())
expected={403:[.125,.317,.561]+[.714]*11,421:[.571]*8,8042:[.154,.212,.299]+[.3858]*7}
count=0
for entry in queue:
 if entry['root'] not in [403,421,8042,954807,51490]:continue
 for rank,id in enumerate(entry['all_ranks']):
  r=records[str(id)]['fields'];index=1 if entry['root']==8042 else 0
  assert r[71+index]==2
  coeff=struct.unpack('<f',struct.pack('<I',r[229+index]))[0]
  value=expected[entry['root']][rank] if entry['root'] in expected else coeff
  setup=f"{{SpellInfo info;info.Id={id};info.SpellFamilyName={r[208]};info.DmgClass={r[213]};info.school={r[225]};info.SpellLevel={r[39]};info.MaxLevel={r[37]};info.Effects[0].BonusMultiplier={coeff}f;"
  setup+=f"auto* bonus=manager.GetSpellBonusData(info.Id);float coefficient=bonus?bonus->direct_damage:info.Effects[0].BonusMultiplier;assert(std::abs(coefficient-{value}f)<.000001f);assert(!bonus||(!bonus->ap_bonus&&!bonus->ap_dot_bonus));"
  setup+=r"for(unsigned level=1;level<=80;++level)for(bool player:{false,true})for(bool ignore:{false,true}){Unit caster;caster.level=level;caster.player=player;info.IgnoreSpellLevelPenalty=ignore;double penalty=1;if(player&&!ignore&&info.SpellLevel&&info.SpellLevel<info.MaxLevel)penalty=std::min(1.,(info.SpellLevel+6.)/level)*(1-(info.SpellLevel<20?(20-info.SpellLevel)*.0375:0));assert(std::abs(caster.CalculateLevelPenalty(&info)-penalty)<.000001);for(float sp:{0.f,1.f,100.f,1000.f,5000.f})for(float ap:{0.f,1000.f}){caster.sp=sp;caster.ap=ap;int base=100;int expected=base+int((player?sp:0)*coefficient*caster.CalculateLevelPenalty(&info));assert(caster.Damage(&info,base)==expected);}}"
  if entry['root']==421:
   amplitude=struct.unpack('<f',struct.pack('<I',r[216]))[0]
   assert abs(amplitude-.6)<.000001 and r[104]==3
   setup+=f"{{float multiplier[1]={{{amplitude}f}},m_damageMultipliers[1]={{1.f}};unsigned i=0;int m_damage=1000;float m_area52AgilityCriticalDamage=0;for(int hop=0;hop<3;++hop){{m_damage=1000;@CHAIN@ assert(std::abs(m_damage-int(1000*std::pow(.6,hop)))<=1);}}}}"
  cases.append(setup+'}');count+=1
spell=(root/'src/server/game/Spells/Spell.cpp').read_text()
marker='                m_area52AgilityCriticalDamage *= m_damageMultipliers[i];'
extra=''
if marker in spell:
 start=spell.index(marker);end=spell.index('                m_damageMultipliers[i] *= multiplier[i];',start)+len('                m_damageMultipliers[i] *= multiplier[i];')
 chain=spell[start:end]
 start=chain.index('                if (Player* player');end=chain.index('                m_damageMultipliers[i] *= multiplier[i];',start)
 chain=chain[:start]+chain[end:]
else:
 start=spell.index('                float const damageMultiplier = Area52Thunderpaw::ForkedMultiplier(',spell.index('void Spell::DoAllEffectOnLaunchTarget('));end=spell.index('                    m_damageMultipliers[i] *= multiplier[i];',start)+len('                    m_damageMultipliers[i] *= multiplier[i];')
 chain=spell[start:end]
 start=chain.index('                if (Player* player');end=chain.index('                if (area52ForkedLightningDepths.empty())',start)
 chain=chain[:start]+chain[end:]
 chain=chain.replace('(this, targetInfo.targetGUID,','(&chainSpell, targetInfo.targetGUID,').replace('if (area52ForkedLightningDepths.empty())','if (chainSpell.area52ForkedLightningDepths.empty())')
 native=block((root/'src/server/coa/Area52Thunderpaw.inc').read_text(),'float ForkedMultiplier(')
 extra='using ObjectGuid=unsigned;struct Spell{std::map<ObjectGuid,unsigned> area52ForkedLightningDepths;};namespace Area52Thunderpaw{'+native+'}\n'
 code=code.replace('struct SchoolSpell{',extra+'struct SchoolSpell{')
 cases=[case.replace('unsigned i=0;int m_damage=1000;', 'Spell chainSpell;struct{unsigned targetGUID=1;}targetInfo;unsigned i=0;int m_damage=1000;') for case in cases]
cases=[case.replace('@CHAIN@',chain+'\n') for case in cases]


mental=next(r for r in json.loads((scope/'queue.json').read_text()) if r['root']==30812)
assert mental['all_ranks']==[30812,30813,30814,830815,830816]
for rank,id in enumerate(mental['all_ranks'],1):
 r=records[str(id)]['fields'];assert r[95]==4 and r[80]+r[74]==rank*15
 cases.append(r"""{SpellInfo info;info.Id=900000;info.SpellLevel=80;info.MaxLevel=80;for(unsigned school:{1u,2u,4u,8u,16u,32u,64u})for(unsigned primary:{0u,84864u,84865u,84866u})for(bool realm:{false,true})for(bool player:{false,true})for(int kind:{DOT,SPELL_DIRECT_DAMAGE})for(float coeff:{0.f,.25f,1.f})for(float power:{0.f,100.f,1000.f}){Unit caster;caster.primary=primary;caster.area=realm;caster.player=player;caster.sp=power;caster.talents[@ID@].amount=@PCT@;info.school=school;info.Effects[0].BonusMultiplier=coeff;float sp=player?power:0;if(realm&&player&&primary==84866u)sp*=2;float bonus=sp*coeff;if(realm&&player&&(primary==84864u||primary==84865u))bonus*=1+@PCT@/100.f;assert(caster.Damage(&info,100,kind)==100+int(bonus));}}""".replace('@ID@',str(id)).replace('@PCT@',str(rank*15)))
cases.append(r"""{SpellInfo info;info.Id=900000;info.Effects[0].BonusMultiplier=1;Unit caster;caster.primary=84864;caster.sp=100;for(auto [id,pct]:std::vector<std::pair<unsigned,int>>{{30812,15},{30813,30},{30814,45},{830815,60},{830816,75}})caster.talents[id].amount=pct;assert(caster.Damage(&info,100)==275);caster.talents.clear();assert(caster.Damage(&info,100)==200);}""")


for id,slot in [(933589,0),(33589,0),(33590,0),(33591,0),(31584,0),(31585,0),(31586,0)]:
 r=records[str(id)]['fields'];assert r[71+slot]==6 and r[95+slot]==174 and r[110+slot]==127 and r[113+slot]==3
 amount=r[80+slot]+r[74+slot]
 copies=range(4) if id==933589 else [1]
 for copy in copies:
  cases.append(r"""{for(float stat:{0.f,1.f,100.f,1234.f})for(unsigned school:{1u,2u,4u,8u,16u,32u,64u}){Unit caster;caster.intellect=stat;AuraEffect aura;aura.amount=@AMOUNT@;aura.misc=127;aura.stat=3;caster.intellectEffects={&aura};int expected=int(stat*@AMOUNT@/100);assert(caster.SpellBaseDamageBonusDone(school)==expected);caster.intellectEffects.clear();assert(caster.SpellBaseDamageBonusDone(school)==0);}}""".replace('@AMOUNT@',str(amount*copy)))
cases.append(r"""{Unit caster;caster.intellect=1234;AuraEffect talent,mastery,enchant;talent.amount=9;mastery.amount=9;enchant.amount=9;for(auto*a:{&talent,&mastery,&enchant}){a->misc=127;a->stat=3;}caster.intellectEffects={&talent,&mastery,&enchant};assert(caster.SpellBaseDamageBonusDone(8)==3*int(1234*.09f));caster.intellectEffects.pop_back();assert(caster.SpellBaseDamageBonusDone(8)==2*int(1234*.09f));}""")


for rank,id in enumerate([8034,8037,10458,16352,16353,965999,58797,58798,58799]):
 r=records[str(id)]['fields'];slot=next(i for i in range(3) if r[71+i]==2);rawcoeff=struct.unpack('<f',struct.pack('<I',r[229+slot]))[0]
 helper=records[str(965990+rank)]['fields'];assert helper[72]==6 and helper[96]==13 and helper[111]==16
 flat=helper[81]+helper[75]
 cases.append(r"""{SpellInfo info;info.Id=@ID@;info.school=16;info.SpellFamilyName=11;info.SpellLevel=@LEVEL@;info.MaxLevel=@MAX@;info.Effects[0].BonusMultiplier=@COEFF@f;auto*bonus=manager.GetSpellBonusData(info.Id);float coeff=bonus?bonus->direct_damage:info.Effects[0].BonusMultiplier;assert(std::abs(coeff-@EXPECTED@f)<.000001f);SpellInfo auraInfo;AuraEffect aura;aura.info=&auraInfo;aura.misc=16;aura.amount=@FLAT@;for(float basePower:{0.f,100.f,1234.f}){Unit caster;caster.sp=basePower;caster.flatSpellEffects={&aura};for(unsigned school:{1u,2u,4u,8u,16u,32u,64u})assert(caster.SpellBaseDamageBonusDone(school)==int(basePower)+(school==16?@FLAT@:0));int expected=100+int((basePower+@FLAT@)*@EXPECTED@f*caster.CalculateLevelPenalty(&info));assert(caster.Damage(&info,100)==expected);caster.flatSpellEffects.clear();assert(caster.SpellBaseDamageBonusDone(16)==int(basePower));}}""".replace('@EXPECTED@',str(.12 if id==965999 else .1)).replace('@ID@',str(id)).replace('@LEVEL@',str(r[39])).replace('@MAX@',str(r[37])).replace('@COEFF@',str(rawcoeff)).replace('@FLAT@',str(flat)))

code=code.replace('@BONUSES@','\n'.join(bonuses)).replace('@ROOTS@',roots).replace('@RECORDS@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS native Frostbrand9rank Frost-only flatSP and attack contribution, actualSQL/ranklookup and raw12%SPcustomrank6 versus10%other ranks retained; prior selected stat/quickness cases retained. External aura storage/modifiers are explicit adapters.')
