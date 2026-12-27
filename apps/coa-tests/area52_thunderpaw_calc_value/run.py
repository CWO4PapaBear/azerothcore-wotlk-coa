
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
native=block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellEffectInfo::CalcValue(')
headers=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();constants={name:int(re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',headers)[1],0) for name in set(re.findall(r'\bSPELL_[A-Z0-9_]+',native))}
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());
selected=[(id,slot) for id in [8034,8037,10458,16352,16353,965999,58797,58798,58799] for slot in range(3) if records[str(id)]['fields'][71+slot]==2]
selected += [(id,1) for id in range(965990,965999)]
selected += [(830822,0),(840822,0),(816913,0)]
cases=[]
for spell,slot in selected:
 r=records[str(spell)]['fields'];ppl=struct.unpack('<f',struct.pack('<I',r[77+slot]))[0];assert r[74+slot]==1 and r[119+slot]==0
 signed=lambda x:x if x<2147483648 else x-4294967296
 values=[]
 for level in range(1,81):
  effective=min(level,r[37]) if r[37]>0 and level>r[37] else max(level,r[38]);delta=effective-max(r[38],r[39]);values.append(signed(r[80+slot])+1+int(delta*ppl))
 cases.append('Run('+','.join(map(str,[spell,r[37],r[38],r[39],signed(r[80+slot]),r[71+slot],r[95+slot],r[4],slot]))+','+repr(ppl)+'f,{'+','.join(map(str,values))+'});')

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
void Run(uint32 id,uint32 maxLevel,uint32 baseLevel,uint32 spellLevel,int32 base,uint32 effect,uint32 aura,uint32,uint32 slot,float ppl,std::array<int,80> expected){SpellInfo info;info.Id=id;info.MaxLevel=maxLevel;info.BaseLevel=baseLevel;info.SpellLevel=spellLevel;SpellEffectInfo value{&info,ppl,0,base,1,slot,effect,aura};Unit player;
for(unsigned level=1;level<=80;++level){player.level=level;assert(value.CalcValue(&player,nullptr,nullptr)==expected[level-1]);int32 same=base;assert(value.CalcValue(&player,&same,nullptr)==expected[level-1]);player.all=1.25f;assert(value.CalcValue(&player,nullptr,nullptr)==int(expected[level-1]*1.25f));player.all=1;}
assert(value.CalcValue(nullptr,nullptr,nullptr)==base+1);
}
int main(){@CASES@}
'''.replace('@CONSTANTS@',''.join('constexpr uint32 '+name+'='+str(value)+'u;\n' for name,value in constants.items())).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native SpellEffectInfo::CalcValue for9Frostbrand damage ranks,9flatFrostSPhelpers, MentalQuickness10/5 and Vengeance8 acrosslevels1..80; levelclamps, fractionaltruncation, dice, modifiers and nullcaster. Playercontext rankcatchup/script hooks neutral; creature-only scaling unentered.')
