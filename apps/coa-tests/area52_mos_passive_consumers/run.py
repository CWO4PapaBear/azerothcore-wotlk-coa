from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
names=['HandleAuraTrackCreatures','HandleAuraUntrackable','HandleAuraModAttackPowerPercent','HandleModMeleeSpeedPct','HandleAuraModIncreaseSpeed']
methods='\n'.join(extract(s,'void AuraEffect::'+n+'(') for n in names)
unit=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=unit.index('int32 Unit::CalcSpellDuration(');b=unit.index('    if (spellProto->Id == 86395',a);duration=unit[a:b]+'    return duration;\n}'
code=r"""
#include <cassert>
#include <cmath>
#include <cstdint>
#include <vector>
using uint32=unsigned;using int32=int;using uint8=unsigned char;
constexpr int AURA_EFFECT_HANDLE_SEND_FOR_CLIENT_MASK=1,AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=2,AURA_EFFECT_HANDLE_STAT=4,PLAYER_TRACK_CREATURES=1,UNIT_FIELD_BYTES_1=2,UNIT_BYTES_1_OFFSET_VIS_FLAG=0,UNIT_STAND_FLAGS_UNTRACKABLE=4,UNIT_MOD_ATTACK_POWER=1,TOTAL_PCT=1,SPELL_AURA_MOD_ATTACK_POWER_PCT=166,SPELL_AURA_MOD_MELEE_HASTE=138,BASE_ATTACK=0,OFF_ATTACK=1,MOVE_RUN=1;
struct AuraEffect;struct SpellInfo{int min=6000,max=21000;int GetDuration()const{return min;}int GetMaxDuration()const{return max;}};
struct Unit{bool player=true,otherAura=false;unsigned flags=0,bytes=0;int cp=0,exclusive=0,speed=0;float ap=1,mult=1.05;std::vector<float> haste[2];
bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}void SetFlag(int,unsigned n){flags|=n;}void RemoveFlag(int,unsigned n){flags&=~n;}void SetByteFlag(int,int,unsigned n){bytes|=n;}void RemoveByteFlag(int,int,unsigned n){bytes&=~n;}bool HasAuraType(int){return otherAura;}float GetTotalAuraMultiplier(int){return mult;}void SetStatPctModifier(int,int,float n){ap=n;}int GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,int){return exclusive;}void ApplyAttackTimePercentMod(int hand,float n,bool apply){haste[hand].push_back(apply?n:-n);}void UpdateSpeed(int,bool){++speed;}int GetComboPoints(){return cp;}int CalcSpellDuration(SpellInfo const*);};using Player=Unit;
struct Scripts{int ack=0;void AnticheatSetUnderACKmount(Player*){++ack;}}scripts;auto sScriptMgr=&scripts;
struct AuraApplication{Unit*u;Unit*GetTarget()const{return u;}};
struct AuraEffect{int amount=10,misc=7;int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetAuraType()const{return 120;}
DECLS
};
METHODS
DURATION
int main(){Unit u;AuraApplication app{&u};AuraEffect e;
e.HandleAuraTrackCreatures(&app,1,true);assert(u.flags==64);u.flags|=2;e.HandleAuraTrackCreatures(&app,1,false);assert(u.flags==2);u.player=false;e.HandleAuraTrackCreatures(&app,1,true);assert(u.flags==2);u.player=true;e.HandleAuraTrackCreatures(&app,0,true);assert(u.flags==2);
e.HandleAuraUntrackable(&app,1,true);assert(u.bytes==4);u.otherAura=true;e.HandleAuraUntrackable(&app,1,false);assert(u.bytes==4);u.otherAura=false;e.HandleAuraUntrackable(&app,1,false);assert(u.bytes==0);
e.HandleAuraModAttackPowerPercent(&app,2,true);assert(u.ap==1.05f);u.mult=1;e.HandleAuraModAttackPowerPercent(&app,2,false);assert(u.ap==1);
for(int amount:{10,20}){e.amount=amount;u.haste[0].clear();u.haste[1].clear();e.HandleModMeleeSpeedPct(&app,2,true);e.HandleModMeleeSpeedPct(&app,2,false);for(int hand:{0,1})assert(u.haste[hand]==std::vector<float>({float(amount),float(-amount)}));u.exclusive=amount;e.HandleModMeleeSpeedPct(&app,2,true);assert(u.haste[0].size()==2);u.exclusive=0;}
e.HandleAuraModIncreaseSpeed(&app,2,true);e.HandleAuraModIncreaseSpeed(&app,2,false);assert(u.speed==2&&scripts.ack==2);
SpellInfo info;for(int cp=0;cp<=5;++cp){u.cp=cp;assert(u.CalcSpellDuration(&info)==6000+3000*cp);}info.min=9000;info.max=24000;for(int cp=0;cp<=5;++cp){u.cp=cp;assert(u.CalcSpellDuration(&info)==9000+3000*cp);}
}
"""
code=code.replace('DECLS','\n'.join('void '+n+'(AuraApplication const*,uint8,bool)const;' for n in names)).replace('METHODS',methods).replace('DURATION',duration)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)/'test.cpp';exe=Path(d)/'test';p.write_text(code);subprocess.run(['c++','-std=c++17',str(p),'-o',str(exe)],check=True);subprocess.run([str(exe)],check=True)
print('PASS native tracking bit, untrackable independent aura preservation, AP multiplier update, both melee hands haste apply/remove/exclusion, run-speed update, CP duration prefix 0-5; unrelated duration branches excluded explicitly. Standard stat aggregation and geometry are adapters.')
