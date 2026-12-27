
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
native=block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellEffectInfo::CalcValue(')
headers=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();constants={name:int(re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',headers)[1],0) for name in set(re.findall(r'\bSPELL_[A-Z0-9_]+',native))}
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ids=[id for row in queue if row['root'] in [403,421,8042,954807,51490] for id in row['all_ranks']];cases=[]
for spell in ids:
 r=records[str(spell)]['fields'];index=1 if spell in next(row['all_ranks'] for row in queue if row['root']==8042) else 0
 ppl=struct.unpack('<f',struct.pack('<I',r[77+index]))[0];dice=r[74+index];assert r[71+index]==2 and r[119+index]==0 and dice>=0
 low=[];high=[]
 for level in range(1,81):
  effective=min(level,r[37]) if r[37]>0 and level>r[37] else max(level,r[38]);delta=effective-max(r[38],r[39]);base=r[80+index]+int(struct.unpack('<f',struct.pack('<f',delta*ppl))[0])
  low.append(base+(1 if dice else 0));high.append(base+dice)
 cases.append('Run('+','.join(map(str,[spell,r[37],r[38],r[39],r[80+index],r[71+index],r[95+index],r[4],index,dice]))+','+repr(ppl)+'f,{'+','.join(map(str,low))+'},{'+','.join(map(str,high))+'});')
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
bool highRoll=false;int irand(int low,int high){return highRoll?high:low;}
namespace AscensionBattlegroundCombat{int32 RankCatchUpBasePoints(Unit const*,SpellInfo const*,uint32,int32 amount){return amount;}}
struct Scripts{void ModifySpellEffectBaseValue(Unit const*,SpellInfo const*,uint32,float&){} }scripts,*sScriptMgr=&scripts;
struct Manager{SpellInfo const* GetSpellInfo(uint32){return nullptr;}}manager,*sSpellMgr=&manager;
struct Objects{CreatureBaseStats const* GetCreatureBaseStats(uint32,int){assert(false);return nullptr;}}objects,*sObjectMgr=&objects;
@NATIVE@
void Run(uint32 id,uint32 maxLevel,uint32 baseLevel,uint32 spellLevel,int32 base,uint32 effect,uint32 aura,uint32,uint32 index,int32 dice,float ppl,std::array<int,80> low,std::array<int,80> high){SpellInfo info;info.Id=id;info.MaxLevel=maxLevel;info.BaseLevel=baseLevel;info.SpellLevel=spellLevel;SpellEffectInfo value{&info,ppl,0,base,dice,index,effect,aura};Unit player;
for(unsigned level=1;level<=80;++level)for(bool roll:{false,true}){player.level=level;highRoll=roll;int expected=(roll?high:low)[level-1];assert(value.CalcValue(&player,nullptr,nullptr)==expected);int32 same=base;assert(value.CalcValue(&player,&same,nullptr)==expected);player.all=1.25f;assert(value.CalcValue(&player,nullptr,nullptr)==int(expected*1.25f));player.all=1;}
highRoll=false;assert(value.CalcValue(nullptr,nullptr,nullptr)==base+(dice?1:0));highRoll=true;assert(value.CalcValue(nullptr,nullptr,nullptr)==base+dice);
}
int main(){@CASES@}
'''.replace('@CONSTANTS@',''.join('constexpr uint32 '+name+'='+str(value)+'u;\n' for name,value in constants.items())).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native CalcValue for42selected magic damage ranks, all80levels, both random endpoints, actual effect index/dice/levelclamps/fractional truncation/spellmod/nullcaster and base override. Creature scaling/BG catchup/script override neutral adapters. No gameplay changes.')
