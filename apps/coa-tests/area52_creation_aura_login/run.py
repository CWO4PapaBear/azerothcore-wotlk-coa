from pathlib import Path
import subprocess,tempfile,json,os
R=Path(__file__).resolve().parents[3]
def fn(file,sig):
 s=(R/file).read_text();a=s.index(sig);b=s.index('{',a)+1;d=1
 while d:d+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
load=fn('src/server/game/Entities/Player/PlayerStorage.cpp','void Player::_LoadSpells(')
auras=fn('src/server/game/Entities/Player/PlayerStorage.cpp','void Player::_LoadAuras(')
use=fn('src/server/game/Entities/Player/Player.cpp','void Player::CastItemUseSpell(')
use=use[:use.index('    // use triggered flag')]+ '}\n'
learn=fn('src/server/game/Spells/SpellEffects.cpp','void Spell::EffectLearnSpell(')
save=fn('src/server/game/Spells/Auras/SpellAuras.cpp','bool Aura::CanBeSaved() const')
code=r'''
#include <array>
#include <cassert>
#include <cstdint>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>
#include "Area52FeaturedAura.h"
using uint32=uint32_t;using uint8=uint8_t;using uint64=uint64_t;using int32=int32_t;using SpellEffIndex=int;
#define LOG_DEBUG(...)
#define LOG_ERROR(...)
enum{SPELL_ATTR0_CU_FORCE_AURA_SAVING=1,SPELL_ATTR0_CU_AURA_CANNOT_BE_SAVED=2,SPELL_ATTR0_DO_NOT_DISPLAY=4,
SPELL_ATTR4_AURA_EXPIRES_OFFLINE=8,SPELL_AURA_MOUNTED=78,IN_MILLISECONDS=1000,CLASS_HERO=10,EQUIP_ERR_NONE=0,
TRIGGERED_NONE=0,SPELLVALUE_BASE_POINT0=0,SPELL_EFFECT_HANDLE_HIT_TARGET=1};
struct ObjectGuid{uint64 n=1;ObjectGuid(uint64 v=1):n(v){} bool operator==(ObjectGuid const&)const=default;};
struct Field{int64_t n=0;template<class T>T Get()const{return T(n);}};
struct Rows{std::vector<std::array<Field,16>> rows;unsigned i=0;Field* Fetch(){return rows[i].data();}bool NextRow(){return ++i<rows.size();}};
using PreparedQueryResult=std::shared_ptr<Rows>;
struct SpellInfo{uint32 Id=0,Stances=0,ProcCharges=0,flags=0;bool HasAttribute(int v)const{return flags&v;}
 bool IsChanneled()const{return false;}bool IsSingleTarget()const{return false;}bool IsPositive()const{return true;}
 bool HasAura(int)const{return false;}struct{uint32 TriggerSpell=0;}Effects[3];};
struct Manager{std::map<uint32,SpellInfo> values;SpellInfo const* GetSpellInfo(uint32 id){auto i=values.find(id);return i==values.end()?nullptr:&i->second;}}manager;
auto* sSpellMgr=&manager;
struct Player;struct Unit{ObjectGuid guid;ObjectGuid GetGUID()const{return guid;}bool IsPlayer(){return true;}Player* ToPlayer();Unit* ToPet(){return nullptr;}};
struct ItemTemplate{uint32 ItemId=0;struct{uint32 SpellId=0;}Spells[2];};
struct Item{ItemTemplate data;ItemTemplate const* GetTemplate()const{return &data;}};
struct SpellCastTargets{};
struct Aura{SpellInfo info;Player* owner=nullptr;ObjectGuid caster;int32 duration=0;bool applied=false,removed=false;
 SpellInfo const* GetSpellInfo()const{return &info;}bool IsPassive()const{return false;}ObjectGuid GetCasterGUID()const{return caster;}
 Unit const* GetOwner()const;bool IsSingleTarget()const{return false;}bool IsUsingCharges()const{return false;}uint32 GetCharges()const{return 0;}
 bool CanBeSaved()const;void Remove(){removed=true;applied=false;}void ApplyForTargets(){applied=true;}
 void SetLoadedState(int32,int32 remain,uint8,uint8,uint8,int32*){duration=remain;}
 void SetTriggeredByAuraSpellInfo(SpellInfo const*){}SpellInfo const* GetTriggeredByAuraSpellInfo(){return nullptr;}void UnregisterSingleTarget(){}
 static Aura* TryCreate(SpellInfo const*,uint8,Player*,void*,int32*,void*,ObjectGuid,ObjectGuid);
};
struct Player:Unit{std::set<uint32> learned;std::vector<std::unique_ptr<Aura>> buffs;uint32 scopes=0;
 void learnSpell(uint32 id){if(sSpellMgr->GetSpellInfo(id))learned.insert(id);}void addSpell(uint32 id,uint8,bool){learnSpell(id);}
 void _LoadSpells(PreparedQueryResult);void _LoadAuras(PreparedQueryResult,uint32);void CastItemUseSpell(Item*,SpellCastTargets const&,uint8,uint32);
 uint32 getClass(){return CLASS_HERO;}void SetMountBlockId(uint32){}void SendEquipError(int,Item*,void*){}
};
Player* Unit::ToPlayer(){return static_cast<Player*>(this);}Unit const* Aura::GetOwner()const{return owner;}
Aura* Aura::TryCreate(SpellInfo const* i,uint8 mask,Player* p,void*,int32*,void*,ObjectGuid caster,ObjectGuid){
 if(mask!=1)return nullptr;auto a=std::make_unique<Aura>();a->info=*i;a->owner=p;a->caster=caster;p->buffs.push_back(std::move(a));return p->buffs.back().get();}
namespace AscensionFreePick{bool Applies(Player*){return true;}bool Enabled(){return true;}struct SpellLearningScope{SpellLearningScope(Player* p,std::set<uint32> const&){++p->scopes;}};}
namespace Area52SpellSteal{bool CanRetainSource(bool,bool,SpellInfo const*,uint32){return false;}}
namespace Area52Worldforged{bool OwnsBuff(uint32,uint32){return false;}}
struct Scripts{bool OnPlayerCanCastItemUseSpell(Player*,Item*,SpellCastTargets const&,uint8,uint32){return true;}}scripts;auto* sScriptMgr=&scripts;
struct Spell{Unit* unitTarget;SpellInfo const* m_spellInfo;uint32 damage=0;int effectHandleMode=1;Item* m_CastItem=nullptr;uint8 m_cast_count=0;
 Spell(Player* p,SpellInfo const* s,int):unitTarget(p),m_spellInfo(s){}void SetSpellValue(int,uint32 n){damage=n;}
 void EffectLearnPetSpell(int){}void EffectLearnSpell(SpellEffIndex);void prepare(SpellCastTargets const*){EffectLearnSpell(0);delete this;}};
'''+save+'\n'+learn+'\n'+use+'\n'+load+'\n'+auras+r'''
int main(){
 manager.values[55884].Id=55884;
 for(auto const& entry:Area52Build::FeaturedAuras){
  manager.values[entry.Effect].Id=entry.Effect;Player p;Item item;item.data.ItemId=entry.Item;
  item.data.Spells[0].SpellId=55884;item.data.Spells[1].SpellId=entry.Effect;
  p.CastItemUseSpell(&item,{},1,0);assert(p.learned.contains(entry.Effect));
  auto spells=std::make_shared<Rows>();spells->rows.resize(1);spells->rows[0][0].n=entry.Effect;spells->rows[0][1].n=255;
  Player restored;restored._LoadSpells(spells);assert(restored.learned.contains(entry.Effect)&&restored.scopes==1);
  auto saved=std::make_shared<Rows>();saved->rows.resize(1);auto& row=saved->rows[0];row[0].n=1;row[2].n=entry.Effect;
  row[3].n=1;row[5].n=1;row[12].n=-1;row[13].n=-1;
  restored._LoadAuras(saved,86400);assert(restored.buffs.size()==1&&restored.buffs[0]->applied&&restored.buffs[0]->duration==-1);
  restored.buffs[0]->Remove();assert(!restored.buffs[0]->applied);
 }
 Player empty;empty._LoadSpells(nullptr);empty._LoadAuras(nullptr,0);assert(empty.learned.empty()&&empty.buffs.empty());
}
'''
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'fixture.cpp').write_text(code)
 subprocess.run(['g++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation','-I',str(R/'src/server/coa'),str(p/'fixture.cpp'),'-o',str(p/'fixture')],check=True)
 subprocess.run([str(p/'fixture')],check=True)
print('PASS native CastItemUseSpell learning branch, EffectLearnSpell, _LoadSpells and _LoadAuras for all configured auras; infinite duration after one-day logout, removal and empty login; adapted storage/Spell construction')
