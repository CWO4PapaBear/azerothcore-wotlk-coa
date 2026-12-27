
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
#include <cstdio>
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
struct AuraEffect{int GetAmount()const{return 0;}int GetMiscValue()const{return 0;}int GetMiscValueB()const{return 0;}SpellInfo const*GetSpellInfo()const{return nullptr;}};
struct Effect{uint32 Effect=0,ApplyAuraName=0;int32 BasePoints=0;float BonusMultiplier=0;};
struct SpellInfo{uint32 Id=0,SpellFamilyName=4,category=0,school=1,BaseLevel=0;int DmgClass=3,EquippedItemClass=-1;uint32 EquippedItemInventoryTypeMask=0,SpellLevel=0,MaxLevel=0;bool IgnoreSpellLevelPenalty=false;std::array<uint32,3>SpellFamilyFlags{};std::array<Effect,3>Effects{};SpellInfo const*first=nullptr;bool UseRangedAttackPowerForDamage=false;bool IsRangedWeaponSpell()const{return false;}SpellInfo const*GetFirstRankSpell()const{return first?first:this;}uint32 GetCategory()const{return category;}uint32 GetSchoolMask()const{return school;}};
struct SpellBonusEntry{float direct_damage=0,dot_damage=0,ap_bonus=0,ap_dot_bonus=0;};
struct Manager{using SpellBonusMap=std::map<uint32,SpellBonusEntry>;SpellBonusMap mSpellBonusMap;std::map<uint32,uint32>roots;uint32 GetFirstSpellInChain(uint32 id)const{auto i=roots.find(id);return i==roots.end()?id:i->second;}SpellBonusEntry const*GetSpellBonusData(uint32)const;}manager,*sSpellMgr=&manager;
struct Unit;using Player=Unit;namespace AscensionFreePick{bool Applies(Unit const*);bool Enabled(){return true;}float AgilityAttackPower(Unit const*,bool){return 0;}}
namespace AscensionBattlegroundCombat{float factor=1;float StatTermAttackPower(void const*,void const*,unsigned,int,float value){return value*factor;}}
float ApplyAscensionCoefficientMods(void const*,bool,bool,float value){return value;}float GetSpellAttackPowerCoefficientFlatBonus(SpellInfo const*){return 0;}
float& AddPct(float& value,float pct){value*=1+pct/100.f;return value;}
float CalculatePct(float value,int pct){return value*pct/100.f;}void ApplyPct(int32& value,float pct){value=int32(value*pct/100.f);}
struct ItemTemplate{uint32 InventoryType=17;};struct Item{ItemTemplate info;ItemTemplate const*GetTemplate()const{return &info;}};
struct Unit{
 using AuraEffectList=std::vector<AuraEffect const*>;AuraEffectList empty;bool area=true,player=true,hasMain=true;uint32 level=80;float ap=0,rap=0,sp=0,coefficientScale=1;int victimAPBonus=0;Item weapon;
 bool MatchesSpellInteraction(uint32 id,uint32 original)const{return original==6343&&(manager.GetFirstSpellInChain(id)==6343||manager.GetFirstSpellInChain(id)==92806);}Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer()const{return player;}uint32 GetLevel()const{return level;}
 int GetTotalAuraModifier(int type)const{return type==SPELL_AURA_MELEE_ATTACK_POWER_ATTACKER_BONUS?victimAPBonus:0;}template<class F>int GetTotalAuraModifier(int,F const&)const{return 0;}
 AuraEffectList const&GetAuraEffectsByType(int)const{return empty;}int GetTotalAuraModifierByMiscMask(int,uint32)const{return 0;}
 float GetTotalAttackPowerValue(int type)const{return type==RANGED_ATTACK?rap:ap;}bool HasAura(uint32)const{return false;}bool HasAuraOrTwin(uint32)const{return false;}AuraEffect const*GetAuraEffect(uint32,int)const{return nullptr;}
 int GetBaseSpellPowerBonus()const{return int(sp);}int GetBaseSpellDamageBonus()const{return 0;}int GetStat(Stats)const{return 0;}
 uint32 GetShieldBlockValue(uint32 low,uint32)const{return low;}float ApplyEffectModifiers(SpellInfo const*,int,float value)const{return value;}int32 CalculateSpellDamage(Unit*,SpellInfo const* info,int index)const{return info->Effects[index].BasePoints+1;}
 Item*GetWeaponForAttack(int,bool){return hasMain?&weapon:nullptr;}
 int32 SpellBaseDamageBonusDone(SpellSchoolMask);float CalculateLevelPenalty(SpellInfo const*)const;
 float ApplyAscensionCoefficientMods(SpellInfo const*,bool,bool attackPower,float value)const{return attackPower?value*coefficientScale:value;}
 int Damage(SpellInfo const*spellProto,int pdamage,int damagetype=SPELL_DIRECT_DAMAGE,uint8 effIndex=0){SpellBonusEntry const*bonus=sSpellMgr->GetSpellBonusData(spellProto->Id);float coeff=spellProto->Effects[effIndex].BonusMultiplier,apCoeff=0,ApCoeffMod=1,area52CoefficientScale=1;int DoneTotal=0;uint32 stack=1;float*agilityDamage=nullptr;Unit*victim=this;float DoneTotalMod=1;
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
import sqlite3
task=Path(os.environ['THUNDERPAW_SCOPE']);sql=(task/'staged/server/shockwave-coefficients.apply.sql').read_text();rollback=(task/'staged/server/shockwave-coefficients.rollback.sql').read_text()
db=sqlite3.connect(':memory:');db.execute('CREATE TABLE spell_bonus_data(entry INTEGER PRIMARY KEY,direct_bonus REAL,dot_bonus REAL,ap_bonus REAL,ap_dot_bonus REAL,comments TEXT)')
base=[]
for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines():
 cols=line.split(chr(9),5);base.append((int(cols[0]),*map(float,cols[1:5]),cols[5] if len(cols)>5 else None))
db.executemany('INSERT INTO spell_bonus_data VALUES(?,?,?,?,?,?)',base);before=db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall();db.executescript(sql);after=db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall();assert len(after)==len(before)+2
assert [row for row in after if row[0] not in [846968,846969]]==before
db.executescript(sql);assert db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall()==after
db.executescript(rollback);assert db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall()==before
db.executescript(sql)
for row in db.execute('SELECT entry,direct_bonus,dot_bonus,ap_bonus,ap_dot_bonus FROM spell_bonus_data WHERE entry IN (846968,846969) ORDER BY entry'):
 bonuses.append('manager.mSpellBonusMap['+str(row[0])+']={'+','.join(str(float(value))+'f' for value in row[1:])+'};')
sql2=(task/'staged/server/storm-smash-coefficients.apply.sql').read_text();rollback2=(task/'staged/server/storm-smash-coefficients.rollback.sql').read_text()
before2=db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall();db.executescript(sql2);after2=db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall()
assert len(after2)==len(before2)+1 and [row for row in after2 if row[0]!=92806]==before2
db.executescript(sql2);assert db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall()==after2
db.executescript(rollback2);assert db.execute('SELECT * FROM spell_bonus_data ORDER BY entry').fetchall()==before2
db.executescript(sql2)
row=db.execute('SELECT direct_bonus,dot_bonus,ap_bonus,ap_dot_bonus FROM spell_bonus_data WHERE entry=92806').fetchone()
assert row==(0,0,.12,0);bonuses.append('manager.mSpellBonusMap[92806]={'+','.join(str(float(value))+'f' for value in row)+'};')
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
  cases.append(setup+'}');count+=1
for id in [846968,846969]:
 r=records[str(id)]['fields'];assert r[71:74]==[6,2,3] and r[208]==4 and r[80+1]+r[74+1]==4294967296
 assert r[95]==12 and r[75]==1 and r[76]==1
 assert not any(line.split('\t')[0] in [str(id),'46968'] for line in (scope/('sql-'+os.environ['STORM_REALM'])/'bonus.tsv').read_text().splitlines())
 pct=r[82]+r[76];assert pct==48
 setup=f'{{SpellInfo info;info.Id={id};info.SpellFamilyName={r[208]};info.DmgClass={r[213]};info.school={r[225]};info.SpellFamilyFlags={{{r[209]}u,{r[210]}u,{r[211]}u}};info.Effects[2].BasePoints={r[82]};'
 setup+=r"auto saved=manager.mSpellBonusMap.at(info.Id);manager.mSpellBonusMap.erase(info.Id);{Unit caster;caster.ap=1000;SchoolSpell spell{&caster,&info};assert(spell.Preprocess(0)==0&&caster.Damage(&info,0,SPELL_DIRECT_DAMAGE,1)==0);}manager.mSpellBonusMap[info.Id]=saved;for(bool area:{false,true})for(float ap:{0.f,1.f,25.f,100.f,1000.f,3333.f})for(float sp:{0.f,1000.f})for(float factor:{.7f,1.f,1.2f})for(float modifier:{1.f,1.25f})for(int victimBonus:{0,100}){Unit caster;caster.area=area;caster.ap=ap;caster.rap=10000;caster.sp=sp;caster.victimAPBonus=victimBonus;caster.coefficientScale=modifier;AscensionBattlegroundCombat::factor=factor;SchoolSpell spell{&caster,&info};int base=spell.Preprocess(0);assert(base==0);int result=caster.Damage(&info,base,SPELL_DIRECT_DAMAGE,1);float coefficient=(@PCT@/100.f)*modifier;int expected=int(coefficient*(ap*factor+victimBonus));assert(result==expected);}AscensionBattlegroundCombat::factor=1;{Unit caster;caster.ap=1000;info.Id=46968;SchoolSpell stock{&caster,&info};int base=stock.Preprocess(0);assert(base==480&&caster.Damage(&info,base,SPELL_DIRECT_DAMAGE,1)==480);} }".replace('@PCT@',str(pct))
 cases.append(setup)
for original in [6343,92806]:
 ids=next(row['all_ranks'] for row in queue if row['root']==6343) if original==6343 else list(range(92806,92815))
 for id in ids:
  r=records[str(id)]['fields'];assert r[208]==4 and r[69]==0 and not(r[4]&2)
  setup=f'{{SpellInfo first;first.Id={original};SpellInfo info;info.Id={id};info.first=&first;info.SpellFamilyName=4;info.DmgClass={r[213]};info.school={r[225]};'
  setup+=r'''for(bool area:{false,true})for(unsigned inventory:{13u,17u})for(bool equipped:{false,true})for(float ap:{0.f,100.f,1000.f}){Unit caster;caster.area=area;caster.ap=ap;caster.sp=0;caster.weapon.info.InventoryType=inventory;caster.hasMain=equipped;int base=int(ap*.12f);int expected=int(base*(area&&equipped&&inventory==17?1.6f:1.f));if(caster.Damage(&info,0)!=expected){fprintf(stderr,"inheritance id=%u area=%d inventory=%u equipped=%d ap=%f actual=%d expected=%d\n",info.Id,area,inventory,equipped,ap,caster.Damage(&info,0),expected);assert(false);}} }'''
  cases.append(setup)
natureSql=(task/'staged/server/empowered-nature.apply.sql').read_text()
assert "(965987, 0.04, 0, 0.0125, 0," in natureSql
bonuses.append('manager.mSpellBonusMap[965987]={.04f,0.f,.0125f,0.f};')
r=records['965987']['fields']
assert r[71]==2 and r[225]==8 and r[213]==2 and r[229]==0
setup=f'{{SpellInfo info;info.Id=965987;info.SpellFamilyName={r[208]};info.DmgClass={r[213]};info.school=8;info.SpellLevel={r[39]};info.MaxLevel={r[37]};'
setup+=r"auto const*natureBonus=manager.GetSpellBonusData(965987);assert(natureBonus&&natureBonus->direct_damage==.04f&&natureBonus->ap_bonus==.0125f);for(float ap:{0.f,1.f,79.f,80.f,1000.f,3333.f})for(float sp:{0.f,1.f,24.f,25.f,1000.f,3333.f})for(float factor:{.7f,1.f,1.2f})for(float modifier:{1.f,1.25f})for(unsigned level:{1u,20u,80u}){Unit caster;caster.ap=ap;caster.rap=99999;caster.sp=sp;caster.level=level;caster.coefficientScale=modifier;AscensionBattlegroundCombat::factor=factor;float apCoefficient=.0125f*modifier;int expected=int(apCoefficient*(ap*factor))+int(sp*.04f*caster.CalculateLevelPenalty(&info));assert(caster.Damage(&info,0)==expected);}AscensionBattlegroundCombat::factor=1;manager.mSpellBonusMap.erase(965987);Unit caster;caster.ap=1000;caster.sp=1000;assert(caster.Damage(&info,0)==0);manager.mSpellBonusMap[965987]={.04f,0.f,.0125f,0.f};}"
cases.append(setup)
code=code.replace('@BONUSES@','\n'.join(bonuses)).replace('@ROOTS@',roots).replace('@RECORDS@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
subprocess.run([__import__('sys').executable,str(root/'apps/coa-tests/area52_thunderpaw_forked_lightning/run.py')],check=True)
print('PASS Nature auto helper native AP/SP coefficient lookup/rounding/BG AP transport and no duplicate base term; native Shockwave normal/Seismic48percentAP coefficient records; ordinary46968 unchanged; SP/RAP independence, per-victimAP, coefficientmods and BGstat transport; guardedSQL idempotence/rollback preserve all baseline rows; current branch damage delegate retains all8normal ChainLightning jump assertions. Existing SQL/rank coefficient lookup, AP/SP contribution, full SpellBaseDamageBonusDone and full CalculateLevelPenalty: ',count,' direct magic ranks across levels1..80/player/ignore controls and AP independence; actual Chain Lightning three-target 0.6 jump damage consumer. Aura/BG/coefficient modifiers neutral; target selection, mitigation, hit/crit/log services separate source-traced services.')
