from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();fn=extract(unit,'float Unit::SpellDoneCritChance(')
 spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();needle='    if (AscensionFreePick::Applies(caster->ToPlayer()) && targetInfo.damage < 0 &&\n        m_spellInfo->DmgClass == SPELL_DAMAGE_CLASS_MAGIC';mixed=spell[spell.index(needle):spell.index('    sScriptMgr->OnSpellCritChance(this, unit, critChance);',spell.index(needle))] if needle in spell else ''
 code=r'''
#include <algorithm>
#include <cassert>
#include <functional>
#include <set>
#include <vector>
using uint16=unsigned short;using uint32=unsigned;using SpellSchoolMask=unsigned;using WeaponAttackType=unsigned;
constexpr unsigned SPELL_ATTR2_CANT_CRIT=1,SPELL_DAMAGE_CLASS_NONE=0,SPELL_DAMAGE_CLASS_MAGIC=1,SPELL_DAMAGE_CLASS_MELEE=2,SPELL_DAMAGE_CLASS_RANGED=3,SPELL_SCHOOL_MASK_NORMAL=1,PLAYER_SPELL_CRIT_PERCENTAGE1=10,PLAYER_CRIT_PERCENTAGE=20,PLAYER_OFFHAND_CRIT_PERCENTAGE=21,PLAYER_RANGED_CRIT_PERCENTAGE=22,BASE_ATTACK=0,OFF_ATTACK=1,RANGED_ATTACK=2,MAX_ATTACK=3,SPELL_AURA_MOD_SPELL_CRIT_CHANCE=57,SPELL_AURA_MOD_SPELL_CRIT_CHANCE_SCHOOL=71,SPELL_AURA_MOD_WEAPON_CRIT_PERCENT=52,SPELL_AURA_MOD_CRIT_PCT=290,SPELL_AURA_ASCENSION_MOD_CRIT_CHANCE=400,SPELLMOD_CRITICAL_CHANCE=7;
unsigned GetFirstSchoolInMask(unsigned){return 1;}
struct SpellInfo{unsigned Id=1,DmgClass=1;bool damaging=true,capable=true,cant=false;bool HasAttribute(unsigned)const{return cant;}bool IsCritCapable()const{return capable;}};
namespace Area52Holy{bool DamagingSpell(SpellInfo const*p){return p->damaging;}}
struct Aura{};struct AuraEffect{unsigned id;int amount;unsigned type=57;Aura aura;unsigned GetId()const{return id;}int GetAmount()const{return amount;}unsigned GetMiscValue()const{return 127;}Aura const*GetBase()const{return &aura;}};
struct Spell{std::set<Aura const*>m_appliedMods;};
struct Unit;using Player=Unit;namespace AscensionFreePick{bool Applies(Unit const*);}
struct Unit{using AuraEffectList=std::vector<AuraEffect const*>;bool area=true,player=true,creature=false;float field=20,m_baseSpellCritChance=5;Spell*m_spellModTakingSpell=nullptr;AuraEffectList effects;
 bool IsCreature()const{return creature;}bool IsPlayer()const{return player;}Unit*GetSpellModOwner()const{return player?const_cast<Unit*>(this):nullptr;}Unit const*ToPlayer()const{return player?this:nullptr;}float GetFloatValue(unsigned)const{return field;}AuraEffectList GetAuraEffectsByType(unsigned t)const{AuraEffectList out;for(auto e:effects)if(e->type==t)out.push_back(e);return out;}int GetTotalAuraModifierByMiscMask(unsigned,unsigned)const{return 0;}int GetTotalAuraModifier(unsigned)const{return 0;}int GetTotalAuraModifier(unsigned t,std::function<bool(AuraEffect const*)>pred)const{int v=0;for(auto e:effects)if(e->type==t&&pred(e))v+=e->amount;return v;}void ApplySpellMod(unsigned,unsigned,float&){}float SpellDoneCritChance(Unit const*,SpellInfo const*,SpellSchoolMask,WeaponAttackType,bool)const;};
namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}}
@FN@
float TargetCrit(Unit* caster,SpellInfo const*m_spellInfo,int amount){struct TargetInfo{int damage;}targetInfo{amount};float critChance=caster->SpellDoneCritChance(nullptr,m_spellInfo,64,0,false);@MIXED@ return critChance;}
int main(){for(unsigned id:{57529u,57531u}){int bonus=id==57529?15:30;AuraEffect potency{id,bonus},unrelated{999,7};Unit p;p.effects={&potency,&unrelated};p.field=5+bonus+7;SpellInfo damage,heal;heal.damaging=false;Spell cast;p.m_spellModTakingSpell=&cast;
assert(p.SpellDoneCritChance(nullptr,&damage,64,0,false)==12+bonus);assert(cast.m_appliedMods.contains(&potency.aura));assert(p.SpellDoneCritChance(nullptr,&heal,2,0,false)==12);assert(TargetCrit(&p,&damage,-100)==12);assert(TargetCrit(&p,&damage,100)==12+bonus);
p.area=false;assert(p.SpellDoneCritChance(nullptr,&heal,2,0,false)==12+bonus);p.area=true;damage.cant=true;assert(p.SpellDoneCritChance(nullptr,&damage,64,0,false)==0);damage.cant=false;damage.capable=false;assert(p.SpellDoneCritChance(nullptr,&damage,64,0,false)==0);damage.capable=true;
float snap=p.SpellDoneCritChance(nullptr,&damage,64,0,false);p.effects={&unrelated};p.field=12;assert(snap==12+bonus);assert(p.SpellDoneCritChance(nullptr,&damage,64,0,false)==12);assert(p.SpellDoneCritChance(nullptr,&heal,2,0,false)==12);
}}
'''.replace('@FN@',fn).replace('@MIXED@',mixed)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS full native SpellDoneCritChance plus mixed-target correction: both Potency ranks damage bonus, pure/mixed healing excluded, unrelated crit preserved, cannotcrit and capability gates, othermode, removal and saved crit snapshot. Aura aggregation/classifier adapters; target engine snapshot ordering separately traced.')
if __name__=='__main__':main()
