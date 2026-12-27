
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
native=block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'int32 SpellEffectInfo::CalcValue(')
headers=(root/'src/server/shared/SharedDefines.h').read_text()+(root/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();constants={name:int(re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',headers)[1],0) for name in set(re.findall(r'\bSPELL_[A-Z0-9_]+',native))}
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());ids=next(row['all_ranks'] for row in queue if row['root']==1464)+[816305];cases=[]
for spell in ids:
 r=records[str(spell)]['fields'];ppl=struct.unpack('<f',struct.pack('<I',r[77]))[0];assert r[74]==1 and r[119]==0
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
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native SpellEffectInfo::CalcValue for8Slamranks and ThunderingStrikes Agility helper acrosslevels1-80:actual level clamps/fractional truncation,dice,spellmod and nullcaster; Agility exactlyceil(level/2),1atlevel1/40at80. Battleground rank catchup and script base-value hook neutral for ordinary player context; creature-only scaling explicitly unentered. Native modifier routing and end-to-end damage remain separate gates.')
