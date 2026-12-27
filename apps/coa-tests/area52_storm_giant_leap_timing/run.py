
from pathlib import Path
import json,os,re,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE'])
def block(text,signature):
 start=text.index(signature);end=text.index('{',start)+1;depth=1
 while depth:depth+=(text[end]=='{')-(text[end]=='}');end+=1
 return text[start:end]
effects=(root/'src/server/game/Spells/SpellEffects.cpp').read_text();native=block(effects,'void Spell::CalculateJumpSpeeds(');unit=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text()
arrays='\n'.join(block(unit,marker)+';' for marker in ['float baseMoveSpeed[','float playerBaseMoveSpeed['])
gravity_source=(root/'src/server/game/Movement/Spline/MovementUtil.cpp').read_text();gravity=re.search(r'double gravity\s*=\s*[0-9.]+;',gravity_source)[0]
records=json.loads((scope/'dependency-records.json').read_text());row=records['86358']['fields'];assert row[71:74]==[42,32,64] and row[116:119]==[0,86359,86360]
raw=(scope/'dbc/SpellRange.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);entry=next(raw[20+i*z:20+(i+1)*z] for i in range(n) if struct.unpack_from('<I',raw,20+i*z)[0]==row[46]);_,minimum,friendly_min,maximum,friendly_max=struct.unpack_from('<I4f',entry);assert(minimum,maximum)==(8,30) and minimum==friendly_min and maximum==friendly_max
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',raw[20:20+n*z])};assert durations[records['86360']['fields'][40]]==2000
multiplier=struct.unpack('<f',struct.pack('<I',row[101]))[0];assert multiplier==0 and row[110]==20 and row[113]==50
code=r'''
#include <cassert>
#include <cmath>
#include <cstdint>
#include <algorithm>
#include <initializer_list>
using uint8=std::uint8_t;constexpr int MAX_MOVE_TYPE=9,MOVE_RUN=1;
@ARRAYS@
namespace Movement{@GRAVITY@}
struct Template{float speed_run=1;};
struct Unit{float currentSpeed=7;bool controlled=true,creature=false;Template info;bool IsControlledByPlayer(){return controlled;}Unit* ToCreature(){return creature?this:nullptr;}Template const* GetCreatureTemplate(){return &info;}float GetSpeed(int){return currentSpeed;}};using Creature=Unit;
struct SpellInfo{struct Effect{float ValueMultiplier=0;int MiscValue=20,MiscValueB=50;}Effects[3];};struct Spell{Unit* m_caster;SpellInfo const* m_spellInfo;void CalculateJumpSpeeds(uint8,float,float&,float&);};
@NATIVE@
int main(){Unit caster;SpellInfo info;Spell spell{&caster,&info};for(float current:{.1f,1.f,5.6f,7.f,14.f,35.f})for(int yard=8;yard<=30;++yard){caster.currentSpeed=current;float xy=0,z=0;spell.CalculateJumpSpeeds(0,float(yard),xy,z);assert(std::abs(xy-21)<.0001f&&std::isfinite(z)&&z>0);float flight=yard/xy;assert(flight<2);float height=z*z/(2*Movement::gravity);assert(height>=2-.0001f&&height<=5+.0001f);}
info.Effects[0].ValueMultiplier=1;float xy=0,z=0;spell.CalculateJumpSpeeds(0,30,xy,z);assert(std::abs(xy-21)<.0001f);info.Effects[0].ValueMultiplier=-1;spell.CalculateJumpSpeeds(0,30,xy,z);assert(std::abs(xy-21)<.0001f);
}
'''.replace('@ARRAYS@',arrays).replace('@GRAVITY@',gravity).replace('@NATIVE@',native)

metadata=block((root/'src/server/coa/Area52WindTalents.inc').read_text(),'if (Area52WindMetadataEnabled && info->Id == 86358)')
delay=block((root/'src/server/game/Spells/Spell.cpp').read_text(),'uint64 Spell::CalculateDelayMomentForDst() const')
code=code.replace('using uint8=std::uint8_t;','using uint64=std::uint64_t;using uint32=std::uint32_t;using uint8=std::uint8_t;')
code=code.replace('struct Unit{','struct Position{float x=30,y=0,z=0;};\nstruct Unit{float GetExactDist(Position const& p)const{return std::sqrt(p.x*p.x+p.y*p.y+p.z*p.z);}')
code=code.replace('struct SpellInfo{','struct SpellInfo{uint32 Id=86358;float Speed=30;')
targets='struct Targets{Position dst;bool hasDst=true,trajectory=false;float xy=30;bool HasDst()const{return hasDst;}bool HasTraj()const{return trajectory;}float GetSpeedXY()const{return xy;}float GetDist2d()const{return std::sqrt(dst.x*dst.x+dst.y*dst.y);}Position const* GetDstPos()const{return &dst;}};\n'
code=code.replace('struct Spell{',targets+'struct Spell{Targets m_targets;uint64 CalculateDelayMomentForDst()const;')
code=code.replace('Spell spell{&caster,&info};','Spell spell{{},&caster,&info};')
pos=code.index('int main()');new='bool Area52WindMetadataEnabled=true;namespace Area52MysticRealm{bool UsesFreePickEngine(){return Area52WindMetadataEnabled;}}\nvoid Metadata(SpellInfo* info){'+metadata+'}\n'+delay+'\n';code=code[:pos]+new+code[pos:]
tests=r"""
info.Speed=30;Area52WindMetadataEnabled=false;Metadata(&info);assert(info.Speed==30);Area52WindMetadataEnabled=true;Metadata(&info);assert(info.Speed==21);
for(bool trajectory:{false,true})for(float supplied:{1.f,21.f,30.f,70.f})for(int yard:{8,15,30})for(float altitude:{-5.f,0.f,5.f}){spell.m_targets.dst={float(yard),0,altitude};spell.m_targets.trajectory=trajectory;spell.m_targets.xy=supplied;float sx=0,sz=0;spell.CalculateJumpSpeeds(0,float(yard),sx,sz);uint64 expected=uint64(std::floor(caster.GetExactDist(spell.m_targets.dst)/sx*1000.f));assert(spell.CalculateDelayMomentForDst()==expected);}
spell.m_targets.hasDst=false;assert(spell.CalculateDelayMomentForDst()==0);spell.m_targets.hasDst=true;spell.m_targets.dst={30,0,0};spell.m_targets.trajectory=false;Area52WindMetadataEnabled=false;info.Speed=30;assert(spell.CalculateDelayMomentForDst()==1000);spell.m_targets.trajectory=true;spell.m_targets.xy=15;assert(spell.CalculateDelayMomentForDst()==2000);
Area52WindMetadataEnabled=true;info.Id=403;info.Speed=30;spell.m_targets.trajectory=false;assert(spell.CalculateDelayMomentForDst()==1000);spell.m_targets.trajectory=true;assert(spell.CalculateDelayMomentForDst()==2000);
"""
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS complete native CalculateJumpSpeeds with actual native base-speed arrays/gravity and HeroicLeap data:8-30yd,21yd/sec horizontal speed despite current slows/haste,2-5ydheight bounds and maximum1.429sec nominaltravel covered by2sec helper. Native MoveJump spline/landing timing, missile destination clock and full EffectJumpDest guards remain separate gates; no gameplay server/client run.')

print('PASS complete native destination-delay function and scoped metadataSpeed21:Leapdelay equals nativejump-distance/speed for8/15/30yd,vertical offsets,with/without clienttrajectory values; server uses ownedspell speed; unrelatedspell/otherrealm/no-destination controls retained. Native full metadata positive case+all14metadata consumers checked in leap-impact-shared. Actual spline finalization/clientrender clock remain separate.')
