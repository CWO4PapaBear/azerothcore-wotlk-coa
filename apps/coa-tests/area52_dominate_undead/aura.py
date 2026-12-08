from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
code=r'''
#include <cassert>
#include <cstdint>
using uint8=std::uint8_t;using int32=std::int32_t;using UnitMods=int;using SpellSchools=int;
enum{AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,AURA_EFFECT_HANDLE_REAL=4,SPELL_SCHOOL_NORMAL=0,MAX_SPELL_SCHOOL=7,SPELL_AURA_MOD_RESISTANCE_PCT=101,UNIT_MOD_RESISTANCE_START=0,TOTAL_PCT=0,UNIT_DYNAMIC_FLAGS=1,UNIT_DYNFLAG_SPECIALINFO=16};
struct Unit{float current[7]={1,1,1,1,1,1,1},multiplier=0;bool other=false,info=false;int updates=0;float GetTotalAuraMultiplierByMiscMask(int,int){return multiplier;}float GetPctModifierValue(int i,int){return current[i];}void SetStatPctModifier(int i,int,float v){current[i]=v;}bool IsPlayer(){return true;}bool IsPet(){return false;}void UpdateResistanceBuffModsMod(int){++updates;}bool HasAuraType(int){return other;}void ApplyModUInt32Value(int,int,bool v){info=v;}};
struct AuraApplication{Unit* u;Unit* GetTarget()const{return u;}};
struct AuraEffect{int GetMiscValue()const{return 1;}int GetAuraType()const{return 121;}void HandleModResistancePercent(AuraApplication const*,uint8,bool)const;void HandleAuraEmpathy(AuraApplication const*,uint8,bool)const;};
@ARMOR@
@LORE@
int main(){Unit u;AuraApplication app{&u};AuraEffect a;a.HandleModResistancePercent(&app,1,true);assert(u.current[0]==0&&u.updates==1);for(int i=1;i<7;++i)assert(u.current[i]==1);u.multiplier=1;a.HandleModResistancePercent(&app,1,false);assert(u.current[0]==1&&u.updates==2);a.HandleAuraEmpathy(&app,4,true);assert(u.info);u.other=true;a.HandleAuraEmpathy(&app,4,false);assert(u.info);u.other=false;a.HandleAuraEmpathy(&app,4,false);assert(!u.info);a.HandleAuraEmpathy(&app,0,true);assert(!u.info);}
'''.replace('@ARMOR@',block(s,'void AuraEffect::HandleModResistancePercent(')).replace('@LORE@',block(s,'void AuraEffect::HandleAuraEmpathy('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native physical resistance modifier apply/remove and Lore special-info lifecycle, including overlapping lore; amount aggregation is supplied by adapter and checked against decoded spell data separately.')
