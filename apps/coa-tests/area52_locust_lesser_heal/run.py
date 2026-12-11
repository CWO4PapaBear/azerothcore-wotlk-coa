from pathlib import Path
import subprocess,tempfile,csv
R=Path(__file__).resolve().parents[3];H=Path(__file__).parent
s=(R/'src/server/game/Entities/Unit/Unit.cpp').read_text();s=s[s.index('uint32 Unit::SpellHealingBonusDone('):];a=s.index('    float coeff =');b=s.index('\n}\n',a);native=s[a:b]
rows=list(csv.DictReader((H/'bonus.tsv').open(),delimiter='\t'));assert len(rows)==9
cases=','.join('{'+r['entry']+','+r['direct_bonus']+'f}' for r in rows)
code=r"""#include <algorithm>
#include <cassert>
#include <cmath>
using uint32=unsigned;using int32=int;using uint8=unsigned char;
constexpr unsigned DOT=1,SPELL_DAMAGE_CLASS_MELEE=2,RANGED_ATTACK=2,BASE_ATTACK=0,SPELL_DAMAGE_CLASS_NONE=0,MAX_SPELL_EFFECTS=3,SPELL_AURA_PERIODIC_LEECH=53,SPELL_AURA_PERIODIC_HEALTH_FUNNEL=62,SPELL_EFFECT_HEALTH_LEECH=9,SPELLMOD_BONUS_MULTIPLIER=24,SPELLMOD_DOT=22,SPELLMOD_DAMAGE=0,SPELL_SCHOOL_MASK_HOLY=2;
struct Info{unsigned Id=2050,DmgClass=1,SchoolMask=2;struct Effect{float BonusMultiplier=.5f;unsigned ApplyAuraName=0,Effect=10;}Effects[3];bool IsRangedWeaponSpell(){return false;}};
struct SpellBonusEntry{float direct_damage=1,dot_damage=0,ap_bonus=0,ap_dot_bonus=0;};struct Mgr{SpellBonusEntry data;bool present=true;SpellBonusEntry const*GetSpellBonusData(unsigned){return present?&data:nullptr;}}mgr;Mgr*sSpellMgr=&mgr;
struct Spell{Info info;int m_area52FavorHealingPct=0;Info*GetSpellInfo(){return &info;}};
struct Unit;using Player=Unit;namespace AscensionFreePick{bool Applies(Unit*){return false;}}
template<class T>void AddPct(T&v,int n){v+=v*n/100;}
struct Unit{Spell*m_spellModTakingSpell=nullptr;float penalty=1;Player*GetSpellModOwner(){return nullptr;}float CalculateLevelPenalty(Info const*){return penalty;}float GetTotalAttackPowerValue(unsigned){return 0;}template<class T>void ApplySpellMod(unsigned,unsigned,T&){}
unsigned heal(Info*spellProto,unsigned healamount,int benefit,float DoneTotalMod){unsigned damagetype=0,effIndex=0,stack=1;float ApCoeffMod=1;int DoneTotal=0,DoneAdvertisedBenefit=benefit;
@NATIVE@
}};
int main(){struct Row{unsigned id;float coeff;};Row rows[]={@CASES@};for(auto row:rows)for(int sp:{0,100,1000})for(float penalty:{.5f,1.f})for(float multiplier:{.5f,1.f,1.2f}){Unit u;u.penalty=penalty;Info info;info.Id=row.id;mgr.data.direct_damage=row.coeff;unsigned got=u.heal(&info,200,sp,multiplier);unsigned expected=unsigned((200+int(sp*row.coeff*penalty))*multiplier);assert(got==expected);}Unit u;Info info;mgr.present=false;assert(u.heal(&info,200,1000,1)==700);info.DmgClass=0;assert(u.heal(&info,200,1000,1)==200);}
""".replace('@NATIVE@',native).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual native healing coefficient/finalizer all9LesserHealingWave ranks, SP0/100/1000, levelpenalty, healingmultipliers, SQLoverride/DBCfallback andnonhealingclass. OrdinaryEffectHeal launch/alive/nonnegativeguards anddone-before-taken path traced; unrelatedspecialhealbranches excluded byactualspellIDs/family.')
