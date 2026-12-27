from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];records=json.loads(Path(__file__).with_name('records.json').read_text())
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/AscensionSummonedEffects.cpp').read_text();u=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();m=s[s.index('class Area52DruidControlContracts'):]
assert all(records[str(i)]['fields'][11]==0 for i in [5211,6798,8983])
code=r'''
#include <cassert>
#include <algorithm>
#include <map>
#include <cstdint>
#include <initializer_list>
using uint32=unsigned;using int32=int;using WeaponAttackType=int;
constexpr unsigned SPELL_ATTR7_NO_ATTACK_MISS=0x02000000,SPELL_ATTR4_NO_CAST_LOG=1,SPELL_AURA_MOD_SPELL_HEALING_OF_STAT_PERCENT=1,STAT_INTELLECT=3,SPELL_AURA_MOD_MELEE_RANGED_HASTE=2,EFFECT_0=0,EFFECT_1=1,RANGED_ATTACK=2,OFF_ATTACK=1,CURRENT_MELEE_SPELL=0,SPELL_AURA_ASCENSION_MOD_OFFHAND_HIT_CHANCE=3,SPELLMOD_RESIST_MISS_CHANCE=4;
namespace AscensionFreePick{bool active=false;bool Enabled(){return active;}}namespace Area52MysticRealm{bool UsesFreePickEngine(){return true;}}
struct SpellInfo{unsigned Id=0,AttributesEx7=0,AttributesEx4=0;struct Slot{unsigned ApplyAuraName=0;int BasePoints=0,DieSides=0,MiscValue=0;}Effects[3];bool HasAttribute(unsigned n)const{return AttributesEx7&n;}};
namespace Area52StewardSpellLevels{void Apply(SpellInfo*,bool){}}
struct Manager{std::map<unsigned,SpellInfo>infos;SpellInfo const*GetSpellInfo(unsigned id){return infos.contains(id)?&infos.at(id):nullptr;}}manager;auto*sSpellMgr=&manager;
@STEWARD@
@REFRESH@
struct Metadata{@METADATA@};
struct Unit;using Player=Unit;struct Current{bool IsNextMeleeSwingSpell(){return false;}};
namespace ClassicPlusCombat{float CreatureMissChance(float n,int,unsigned){return n;}float IgnoredHitChance(float,int){return 0;}}
bool IsClassicPlusCombat(Unit const*,Unit const*){return false;}
struct Unit{bool player=true;mutable unsigned missInputs=0;float m_modRangedHitChance=0,m_modMeleeHitChance=0;Current*m_currentSpells[1]={};bool IsPlayer()const{return player;}float GetUnitMissChance(int)const{++missInputs;return 5;}bool HasOffhandWeaponForAttack()const{return false;}int GetTotalAuraModifier(unsigned)const{return 0;}unsigned getLevelForTarget(Unit const*)const{return 80;}Player*GetSpellModOwner()const{return nullptr;}void ApplySpellMod(unsigned,unsigned,float&){}float MeleeSpellMissChance(Unit const*,WeaponAttackType,int32,uint32)const;};
@MISS@
int main(){for(unsigned id:{5211u,6798u,8983u,954507u,100u})manager.infos[id].Id=id;Unit owner,target;target.player=false;Metadata metadata;
for(unsigned id:{5211u,6798u,8983u}){metadata.OnLoadSpellCustomAttr(&manager.infos[id]);assert(!manager.infos[id].AttributesEx7);assert(owner.MeleeSpellMissChance(&target,0,0,id)==5);}RefreshArea52DruidControlContracts();assert(!manager.infos[5211].AttributesEx7);AscensionFreePick::active=true;RefreshArea52DruidControlContracts();for(unsigned id:{5211u,6798u,8983u,954507u}){assert(manager.infos[id].AttributesEx7&0x02000000);auto n=target.missInputs;assert(owner.MeleeSpellMissChance(&target,0,0,id)==0&&target.missInputs==n);auto before=manager.infos[id].AttributesEx7;metadata.OnLoadSpellCustomAttr(&manager.infos[id]);RefreshArea52DruidControlContracts();assert(manager.infos[id].AttributesEx7==before);}assert(!manager.infos[100].AttributesEx7&&owner.MeleeSpellMissChance(&target,0,0,100)==5);owner.m_modMeleeHitChance=100;assert(owner.MeleeSpellMissChance(&target,0,0,100)==0);owner.m_modMeleeHitChance=-100;assert(owner.MeleeSpellMissChance(&target,0,0,100)==60);owner.m_modMeleeHitChance=0;AscensionFreePick::active=false;SpellInfo fresh;fresh.Id=5211;metadata.OnLoadSpellCustomAttr(&fresh);assert(!fresh.AttributesEx7);}
'''
for k,v in [('STEWARD',block(s,'static void ApplyArea52StewardTalentContract(')),('REFRESH',block(s,'void RefreshArea52DruidControlContracts()')),('METADATA',block(m,'void OnLoadSpellCustomAttr(').replace(' override','')),('MISS',block(u,'float Unit::MeleeSpellMissChance('))]:code=code.replace('@'+k+'@',v)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Bash3rankNO_ATTACK_MISS metadata andreadyrefresh +nativeMeleeSpellMissChance: initiallyunready5percent thenready0, sibling954507, idempotentreload, unrelatednormalhit/clamp anddisablednewrecord preserve. This doesnotsetALWAYS_HIT or alterdodge/parry/immunity. ClassicPlus/config/weaponstats/spellmodinputs are explicitadapters.')
