from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Spells/Spell.cpp').read_text()
a=s.index('SpellCastResult Spell::CanOpenLock(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
func=s[a:b]
code=r'''
#include <cassert>
#include <cstdint>
#include <map>
using uint32=std::uint32_t;using int32=std::int32_t;using SkillType=int;using LockType=int;using SpellCastResult=int;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_BAD_TARGETS=1,SPELL_FAILED_LOW_CASTLEVEL=2,MAX_LOCK_CASE=8,LOCK_KEY_ITEM=1,LOCK_KEY_SKILL=2,LOCK_KEY_SPELL=3,SKILL_NONE=0,SKILL_LOCKPICKING=633,TARGET_GAMEOBJECT_ITEM_TARGET=26;
SkillType SkillByLockType(LockType type){return type==1?SKILL_LOCKPICKING:SKILL_NONE;}
struct LockEntry{uint32 Type[8]={},Index[8]={},Skill[8]={};};struct Store{std::map<uint32,LockEntry> rows;LockEntry const* LookupEntry(uint32 i){return rows.contains(i)?&rows.at(i):nullptr;}}sLockStore;
struct Unit{bool player=true;int skill=0;bool IsPlayer(){return player;}Unit* ToPlayer(){return this;}int GetSkillValue(int){return skill;}};
struct Item{uint32 entry=0;uint32 GetEntry(){return entry;}};
struct Target{int value=TARGET_GAMEOBJECT_ITEM_TARGET;int GetTarget()const{return value;}};
struct SpellEffectInfo{int MiscValue=1,bonus=100;Target TargetA,TargetB;int CalcValue(Unit*)const{return bonus;}};
struct Info{uint32 Id=1804;SpellEffectInfo Effects[3];bool IsAbilityOfSkillType(int)const{return true;}};
struct Spell{Unit* m_caster;Item* m_CastItem=nullptr;Info* m_spellInfo;SpellCastResult CanOpenLock(uint32,uint32,SkillType&,int32&,int32&);};
@FUNC@
int main(){Unit caster;Info info;Spell spell{&caster,nullptr,&info};SkillType skill=0;int32 req=0,value=0;
 assert(spell.CanOpenLock(0,0,skill,req,value)==SPELL_CAST_OK);
 assert(spell.CanOpenLock(0,99,skill,req,value)==SPELL_FAILED_BAD_TARGETS);
 LockEntry lock;lock.Type[0]=LOCK_KEY_SKILL;lock.Index[0]=1;lock.Skill[0]=100;sLockStore.rows[1]=lock;
 caster.skill=99;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_FAILED_LOW_CASTLEVEL&&value==99&&req==100);
 caster.skill=100;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_CAST_OK&&value==100);
 caster.skill=101;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_CAST_OK);
 info.Effects[0].MiscValue=2;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_FAILED_BAD_TARGETS);info.Effects[0].MiscValue=1;
 caster.player=false;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_FAILED_LOW_CASTLEVEL);caster.player=true;
 Item key{42};spell.m_CastItem=&key;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_FAILED_LOW_CASTLEVEL);
 sLockStore.rows[1].Type[0]=LOCK_KEY_ITEM;sLockStore.rows[1].Index[0]=42;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_CAST_OK);
 key.entry=43;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_FAILED_BAD_TARGETS);
 spell.m_CastItem=nullptr;sLockStore.rows[1].Type[0]=LOCK_KEY_SPELL;sLockStore.rows[1].Index[0]=1804;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_CAST_OK);
 sLockStore.rows[1].Index[0]=1805;assert(spell.CanOpenLock(0,1,skill,req,value)==SPELL_FAILED_BAD_TARGETS);
}
'''.replace('@FUNC@',func)
assert 'SpellCastResult res = CanOpenLock(i, lockId, skillId, reqSkillValue, skillValue);' in s
assert 'SpellCastResult res = CanOpenLock(effIndex, lockId, skillId, reqSkillValue, skillValue);' in (root/'src/server/game/Spells/SpellEffects.cpp').read_text()
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS native Pick Lock CanOpenLock skill boundaries, wrong locktype/missing lock/nonplayer/key/spell cases, ordinary picklock ignores additive effect bonus. Target resolution, actual lock DB entries, loot and unlock persistence remain separate.')
