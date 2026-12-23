
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
native=block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellEffectInfo::CalcValue(')
headers=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();constants={name:int(re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',headers)[1],0) for name in set(re.findall(r'\bSPELL_[A-Z0-9_]+',native))}
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ids=[spell for row in queue if row['root'] in [6673,469,1160] for spell in row['all_ranks']];cases=[]
for spell in ids:
 r=list(records[str(spell)]['fields']);r[80]=r[80]-(4294967296 if r[80]>=2147483648 else 0);ppl=struct.unpack('<f',struct.pack('<I',r[77]))[0];assert r[74]==1 and r[119]==0
 values=[]
 for level in range(1,81):
  effective=min(level,r[37]) if r[37]>0 and level>r[37] else max(level,r[38]);delta=effective-max(r[38],r[39]);values.append(r[80]+1+int(delta*ppl))
 if spell==816305:assert values==[(level+1)//2 for level in range(1,81)]
 cases.append('Run('+','.join(map(str,[spell,r[37],r[38],r[39],r[80],r[71],r[95],r[4]]))+','+repr(ppl)+'f,{'+','.join(map(str,values))+'});')
code=r'''
#include <cassert>
#include <cstdint>
#include <array>
#include <algorithm>
#include <initializer_list>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;
@CONSTANTS@
struct SpellInfo;struct Unit;
struct CreatureTemplate{unsigned expansion=0;};struct CreatureBaseStats{float BaseDamage[4]{1,1,1,1};};
struct Unit{unsigned level=1;float all=1;unsigned GetLevel()const{return level;}uint8 GetComboPoints()const{return 0;}float ApplyEffectModifiers(SpellInfo const*,int,float value)const{return value*all;}bool IsControlledByPlayer()const{return true;}Unit const* ToCreature()const{assert(false);return this;}CreatureTemplate const* GetCreatureTemplate()const{assert(false);return nullptr;}int getClass()const{return 1;}};
struct SpellInfo{uint32 Id=0,MaxLevel=0,BaseLevel=0,SpellLevel=0;std::array<struct Trigger,3>* unused=nullptr;struct Effect{uint32 TriggerSpell=0;}Effects[3];bool HasAttribute(uint32)const{return false;}};
struct SpellEffectInfo{SpellInfo const* _spellInfo=nullptr;float RealPointsPerLevel=0,PointsPerComboPoint=0;int32 BasePoints=0,DieSides=1;uint32 EffectIndex=0,Effect=0,ApplyAuraName=0;int32 CalcValue(Unit const*,int32 const*,Unit const*)const;};
int irand(int low,int){return low;}
namespace AscensionBattlegroundCombat{int32 RankCatchUpBasePoints(Unit const*,SpellInfo const*,uint32,int32 amount){return amount;}}
struct Scripts{void ModifySpellEffectBaseValue(Unit const*,SpellInfo const*,uint32,float&){} }scripts,*sScriptMgr=&scripts;
struct Manager{SpellInfo const* GetSpellInfo(uint32){return nullptr;}}manager,*sSpellMgr=&manager;
struct Objects{CreatureBaseStats const* GetCreatureBaseStats(uint32,int){assert(false);return nullptr;}}objects,*sObjectMgr=&objects;
@NATIVE@
void Run(uint32 id,uint32 maxLevel,uint32 baseLevel,uint32 spellLevel,int32 base,uint32 effect,uint32 aura,uint32,float ppl,std::array<int,80> expected){SpellInfo info;info.Id=id;info.MaxLevel=maxLevel;info.BaseLevel=baseLevel;info.SpellLevel=spellLevel;SpellEffectInfo value{&info,ppl,0,base,1,0,effect,aura};Unit player;
for(unsigned level=1;level<=80;++level){player.level=level;assert(value.CalcValue(&player,nullptr,nullptr)==expected[level-1]);int32 same=base;assert(value.CalcValue(&player,&same,nullptr)==expected[level-1]);player.all=1.25f;assert(value.CalcValue(&player,nullptr,nullptr)==int(expected[level-1]*1.25f));player.all=1;}
assert(value.CalcValue(nullptr,nullptr,nullptr)==base+1);
}
int main(){@CASES@}
'''.replace('@CONSTANTS@',''.join('constexpr uint32 '+name+'='+str(value)+'u;\n' for name,value in constants.items())).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))

auras=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
handlers='\n'.join(block(auras,name) for name in ['void AuraEffect::HandleAuraModStat(', 'void AuraEffect::HandleAuraModIncreaseMaxHealth(', 'void AuraEffect::HandleAuraModAttackPower(', 'void AuraEffect::HandleAuraModRangedAttackPower(', 'void AuraEffect::HandleAscensionModAttackPowerFlat('])
declarations=r"""
using UnitMods=int;using Stats=int;
constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,MAX_STATS=5,STAT_STRENGTH=0,STAT_STAMINA=2,UNIT_MOD_STAT_START=0,TOTAL_VALUE=0,UNIT_MOD_HEALTH=5,UNIT_MOD_ATTACK_POWER=6,UNIT_MOD_ATTACK_POWER_RANGED=7,CLASSMASK_WAND_USERS=8,SPELL_AURA_MOD_STAT=29;
#define LOG_ERROR(...) ((void)0)
struct AuraEffect;
"""
pos=code.index('struct SpellInfo;struct Unit;');code=code[:pos]+declarations+code[pos:]
code=code.replace('struct Unit{unsigned level=1;',r"""struct Unit{
 float modifiers[8]{100,100,100,100,100,1000,1000,1000};uint32 health=370,mask=0;int strongest=0,updates=0;
 bool IsPlayer()const{return true;}bool IsPet()const{return false;}bool IsAlive()const{return health>0;}uint32 GetHealth()const{return health;}uint32 GetMaxHealth()const{return uint32(modifiers[UNIT_MOD_HEALTH]);}void SetHealth(uint32 value){health=value;}uint32 getClassMask()const{return mask;}
 int GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,int,bool,int){return strongest;}
 void HandleStatFlatModifier(int index,int,float amount,bool apply){modifiers[index]+=apply?amount:-amount;}void UpdateStatBuffMod(int){++updates;}
 unsigned level=1;""")
helper=r"""
struct AuraApplication{Unit*target;Unit*GetTarget()const{return target;}};
struct AuraEffect{uint32 id;int amount,misc;SpellInfo const*m_spellInfo;uint32 GetId()const{return id;}int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetEffIndex()const{return 0;}
 void HandleAuraModStat(AuraApplication const*,uint8,bool)const;void HandleAuraModIncreaseMaxHealth(AuraApplication const*,uint8,bool)const;void HandleAuraModAttackPower(AuraApplication const*,uint8,bool)const;void HandleAuraModRangedAttackPower(AuraApplication const*,uint8,bool)const;void HandleAscensionModAttackPowerFlat(AuraApplication const*,uint8,bool)const;
};
@HANDLERS@
void Shout(uint32 id,int amount,uint32 aura){
 SpellInfo info;info.Id=id;
 if(aura==29){
  Unit unit;AuraApplication app{&unit};AuraEffect strength{id,amount,0,&info},agility{id,amount,1,&info};strength.HandleAuraModStat(&app,0,true);assert(unit.modifiers[0]==100);strength.HandleAuraModStat(&app,1,true);agility.HandleAuraModStat(&app,1,true);assert(unit.modifiers[0]==100+amount&&unit.modifiers[1]==100+amount);for(int i:{2,3,4})assert(unit.modifiers[i]==100);strength.HandleAuraModStat(&app,1,false);agility.HandleAuraModStat(&app,1,false);assert(unit.modifiers[0]==100&&unit.modifiers[1]==100);unit.strongest=amount;strength.HandleAuraModStat(&app,1,true);agility.HandleAuraModStat(&app,1,true);assert(unit.modifiers[0]==100&&unit.modifiers[1]==100);
 }else if(aura==230){
  for(uint32 health:{0u,1u,370u,1000u}){Unit unit;unit.health=health;AuraApplication app{&unit};AuraEffect effect{id,amount,0,&info};effect.HandleAuraModIncreaseMaxHealth(&app,0,true);assert(unit.GetMaxHealth()==1000&&unit.health==health);effect.HandleAuraModIncreaseMaxHealth(&app,1,true);uint32 increased=health?uint32(std::ceil((1000.+amount)*health/1000.)):0;assert(unit.GetMaxHealth()==uint32(1000+amount)&&unit.health==increased);effect.HandleAuraModIncreaseMaxHealth(&app,1,false);assert(unit.GetMaxHealth()==1000);assert(unit.health==(increased?uint32(std::ceil(1000.*increased/(1000.+amount))):0));}
 }else{
  assert(aura==344&&amount<0);for(uint32 mask:{0u,uint32(CLASSMASK_WAND_USERS)}){Unit unit;unit.mask=mask;AuraApplication app{&unit};AuraEffect effect{id,amount,0,&info};effect.HandleAscensionModAttackPowerFlat(&app,0,true);assert(unit.modifiers[6]==1000&&unit.modifiers[7]==1000);effect.HandleAscensionModAttackPowerFlat(&app,1,true);assert(unit.modifiers[6]==1000+amount&&unit.modifiers[7]==1000+(mask?0:amount));effect.HandleAscensionModAttackPowerFlat(&app,1,false);assert(unit.modifiers[6]==1000&&unit.modifiers[7]==1000);}
 }
}
""".replace('@HANDLERS@',handlers)
pos=code.index('void Run(');code=code[:pos]+helper+code[pos:]
code=code.replace('assert(value.CalcValue(&player,nullptr,nullptr)==expected[level-1]);','assert(value.CalcValue(&player,nullptr,nullptr)==expected[level-1]);Shout(id,value.CalcValue(&player,nullptr,nullptr),aura);')
code=code.replace('#include <array>','#include <array>\n#include <cmath>')

with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native CalcValue levels1..80/allselectedranksof3Shouts connected to native stat/health/AP handlers: Strength+Agility only, suppressed weaker stats, maxhealth percentage/death/1HP/fullHP retention, flat melee/ranged AP with wand exclusion and removal. Level clamping/amount modifiers tested; stat accumulator/health fields/strongest-group lookup adapters. Target geometry/group membership, native group priority and duration separately traced; no gameplay environment.')
