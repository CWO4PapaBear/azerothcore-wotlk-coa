#include <cstdio>
#include <map>
#include <set>
#include <vector>
#include <algorithm>
#include <cassert>
#include <cstdint>
using uint8=uint8_t;using uint32=uint32_t;using int32=int32_t;
enum ActiveStates{ACT_DECIDE,ACT_PASSIVE,ACT_ENABLED};
constexpr int PETSPELL_NEW=0,PETSPELL_FAMILY=1,PETSPELL_REMOVED=2,HUNTER_PET=1,MAX_UNIT_ACTION_BAR_INDEX=10;
struct SpellInfo{uint32 Id=0,SpellLevel=0,root=0,rank=1;bool IsRanked()const{return root!=0;}bool IsDifferentRankOf(SpellInfo const*other)const{return root&&root==other->root&&Id!=other->Id;}bool IsHighRankOf(SpellInfo const*other)const{return rank>other->rank;}};struct CreatureTemplate{uint32 family=0,PetSpellDataId=0;};struct CreatureFamilyEntry{uint32 ID;};
struct FamilyStore{std::map<uint32,CreatureFamilyEntry> rows;CreatureFamilyEntry const* LookupEntry(uint32 id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}sCreatureFamilyStore;
using PetFamilySpellsStore=std::map<uint32,std::set<uint32>>;PetFamilySpellsStore sPetFamilySpellsStore;
using PetLevelupSpellSet=std::set<std::pair<uint32,uint32>>;struct PetDefaultSpellsEntry{std::vector<uint32> spellid;};
struct Manager{std::map<uint32,SpellInfo> spells;std::map<uint32,PetLevelupSpellSet> levelup;std::map<int32,PetDefaultSpellsEntry> defaults;uint32 GetPrevSpellInChain(uint32 id){auto*current=GetSpellInfo(id);if(!current||current->rank<2)return 0;for(auto const&[sid,info]:spells)if(info.root==current->root&&info.rank+1==current->rank)return sid;return 0;}SpellInfo const* GetSpellInfo(uint32 id){auto i=spells.find(id);return i==spells.end()?nullptr:&i->second;}PetLevelupSpellSet const* GetPetLevelupSpellList(uint32 id){auto i=levelup.find(id);return i==levelup.end()?nullptr:&i->second;}PetDefaultSpellsEntry const* GetPetDefaultSpellsEntry(int32 id){auto i=defaults.find(id);return i==defaults.end()?nullptr:&i->second;}}mgr,*sSpellMgr=&mgr;
struct Scripts{bool CanUnlearnSpellSet(void*,uint32,uint32){return true;}bool CanUnlearnSpellDefault(void*,SpellInfo const*){return true;}}scripts,*sScriptMgr=&scripts;
struct UnitActionBarEntry{uint32 id=0;ActiveStates type=ACT_PASSIVE;bool IsActionBarForSpell()const{return true;}uint32 GetAction()const{return id;}ActiveStates GetType()const{return type;}};
struct Charm{UnitActionBarEntry slots[10];void InitPetActionBar(){for(auto& s:slots)s={};}UnitActionBarEntry const* GetActionBarEntry(uint8 i){return &slots[i];}void SetActionBar(uint8 i,uint32 id,ActiveStates t){slots[i]={id,t};}void SetSpellAutocast(SpellInfo const*,bool){}};
struct Owner{Owner*ToPlayer(){return this;}};namespace AscensionFreePick{bool Applies(Owner*){return false;}}
struct Pet{Owner*GetOwner(){return nullptr;}struct Known{ActiveStates active;int state=0;};std::map<uint32,Known> m_spells;Charm charm,*m_charmInfo=&charm;CreatureTemplate info,*ci=&info;uint32 entry=417,level=80;std::vector<uint32> learned;std::map<uint32,bool> autocast;bool aura=false;uint32 GetLevel(){return level;}uint32 GetEntry(){return entry;}int getPetType(){return 0;}CreatureTemplate* GetCreatureTemplate(){return ci;}bool HasSpell(uint32 id){return m_spells.count(id);}void addSpell(uint32 id,ActiveStates a,int,int){learnSpell(id,a);}bool learnSpell(uint32 spellId,ActiveStates a=ACT_DECIDE){auto*spellInfo=sSpellMgr->GetSpellInfo(spellId);if(!spellInfo||m_spells.contains(spellId))return false;Known newspell{a,0};if(spellInfo->IsRanked())@RANKCHECK@ learned.push_back(spellId);m_spells[spellId]=newspell;return true;}void unlearnSpell(uint32 spell_id,bool learn_prev,bool=false){if(!m_spells.erase(spell_id))return;@PREV@}void ToggleAutocast(SpellInfo const* s,bool b){assert(s);autocast[s->Id]=b;}void CastPetAuras(bool current){assert(!current);aura=true;}void InitPetCreateSpells();void LearnPetPassives();void InitLevelupSpellsForLevel();void InitLevelupSpellsForLevel(bool);void CleanupActionBar();};
