import json
import os
from pathlib import Path
import subprocess
import tempfile


def block(text, start):
    begin = text.index('{', start)
    end = begin + 1
    depth = 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]


def function(text, signature):
    return block(text, text.index(signature))


def main():
    here = Path(__file__).resolve().parent
    root = Path(os.environ.get('AREA52_STORM_SOURCE_ROOT', here.parents[2]))
    fixture = Path(os.environ.get('AREA52_STORM_FIXTURES', here))
    records = json.loads((fixture / 'dependencies.json').read_text())
    chains = [list(map(int, line.split('\t'))) for line in
              (fixture / 'dependencies-spell_ranks.tsv').read_text().splitlines() if line]
    shields = sorted((rank, spell) for first, spell, rank in chains if first == 324)
    damage = {rank: spell for first, spell, rank in chains if first == 26364}
    assert len(shields) == 11 and set(damage) == set(range(1, 12))
    proc = {int(row[0]): row for row in
            [line.split('\t') for line in (fixture / 'dependencies-spell_proc.tsv').read_text().splitlines() if line]}
    assert len(proc[-324]) == 16 and int(proc[-324][14]) == 3500
    assert int(proc[-51525][14]) == 0
    talent_rows = [records[str(spell)]['fields'] for spell in (51525, 51526, 51527)]
    assert [row[81] + 1 for row in talent_rows] == [2, 4, 6]
    assert [row[82] + 1 for row in talent_rows] == [5, 10, 15]
    assert [row[35] for row in talent_rows] == [5, 10, 15]
    assert all(row[95:98] == [4, 107, 108] and row[111:113] == [4, 0] for row in talent_rows)
    mgr = (root / 'src/server/game/Spells/SpellMgr.cpp').read_text()
    aura = (root / 'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
    shaman = (root / 'src/server/scripts/Spells/spell_shaman.cpp').read_text()
    dispatch = function(mgr, 'SpellProcEntry const* SpellMgr::GetSpellProcEntryForActor(')
    override_start = mgr.index('    if (allowPlayerScopedOverrides && AscensionFreePick::Enabled())',
                               mgr.index('SpellProcEntry const* SpellMgr::GetSpellProcEntry(uint32'))
    override = block(mgr, override_start)
    assert 'root == 324 || root == 51525' in override
    start = shaman.index('class spell_sha_static_shock ')
    handler = function(shaman[start:], '    void HandleProc(')
    functions = '\n'.join(function(aura, signature) for signature in (
        'void Aura::SetCharges(', 'uint8 Aura::CalcMaxCharges(Unit* caster)', 'bool Aura::ModCharges('))
    setup = []
    for rank, spell in shields:
        row = records[str(spell)]['fields']
        assert row[36] == 3
        setup.append(f'mgr.info[{spell}]={{{spell},324,{rank},3,100}}; '
                     f'mgr.original[{spell}]={{Milliseconds(3500),3,100}}; '
                     f'mgr.damage[{rank}]={damage[rank]};')
    for index, row in enumerate(talent_rows):
        spell = row[0]
        setup.append(f'mgr.info[{spell}]={{{spell},51525,{index+1},0,{row[35]}}}; '
                     f'mgr.original[{spell}]={{Milliseconds(0),0,{row[35]}}};')
    header = (root / 'src/server/game/Spells/SpellMgr.h').read_text()
    enums = '\n'.join(function(header, 'enum ' + name) + ';' for name in ['ProcFlags', 'ProcFlagsSpellType', 'ProcFlagsSpellPhase', 'ProcFlagsHit', 'ProcAttributes'])
    cpp = r'''
#include <algorithm>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <map>
#include <vector>
using uint8=std::uint8_t;using uint32=std::uint32_t;using int32=std::int32_t;
using Milliseconds=std::chrono::milliseconds;
@ENUMS@
constexpr unsigned EFFECT_0=0,EFFECT_1=1,EFFECT_2=2;
constexpr unsigned SPELLMOD_CHARGES=4,SPELL_AURA_PROC_TRIGGER_SPELL=42,SPELLFAMILY_SHAMAN=11;
constexpr unsigned SPELL_SHAMAN_LIGHTNING_SHIELD_DAMAGE_R1=26364;
using AuraRemoveMode=unsigned;
struct Player;struct Aura;struct AuraEffect;
struct SpellInfo {unsigned Id=0,root=0,rank=0,ProcCharges=0,ProcChance=0;uint8 GetRank()const{return rank;}};
struct SpellProcEntry {Milliseconds Cooldown{0};unsigned Charges=0,Chance=0;float ProcsPerMinute=0;unsigned SchoolMask=0,SpellFamilyName=0,ProcFlags=0,SpellTypeMask=0,SpellPhaseMask=0,HitMask=0,AttributesMask=0,DisableEffectsMask=0;unsigned SpellFamilyMask[3]{};};
struct Cast {unsigned spell;unsigned target;unsigned chargesAtCast;};
struct Unit {
 unsigned guid=1;AuraEffect* effect=nullptr;std::vector<Cast> casts;
 virtual ~Unit()=default;
 virtual Player* ToPlayer(){return nullptr;}
 virtual Player* GetSpellModOwner(){return nullptr;}
 unsigned GetGUID()const{return guid;}
 AuraEffect const* GetAuraEffect(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned)const;
 void CastSpell(Unit*,unsigned,bool,void*,AuraEffect const*);
};
struct Player:Unit {
 bool area52=true;unsigned extraCharges=0;
 Aura const* GetAura(unsigned,unsigned)const{return nullptr;}
 Player* ToPlayer()override{return this;}Player* GetSpellModOwner()override{return this;}
 void ApplySpellMod(unsigned,unsigned op,unsigned& amount){assert(op==SPELLMOD_CHARGES);amount+=extraCharges;}
};
constexpr unsigned UNIT_AURA_TYPE=0;
namespace Area52TrickShots {bool Owns(Player const*){return false;}}
namespace Area52TrickClient {void AuraChanged(Unit*,unsigned){}}
namespace AscensionFreePick {
inline bool enabled=true;
bool Applies(Player const* p){return p&&p->area52;}
bool Enabled(){return enabled;}
}
struct SpellMgr {
 std::map<unsigned,SpellInfo> info;std::map<unsigned,SpellProcEntry> original;std::map<unsigned,unsigned> damage;
 SpellInfo const* GetSpellInfo(unsigned id)const{auto it=info.find(id);return it==info.end()?nullptr:&it->second;}
 unsigned GetSpellTwinSource(unsigned id)const{return id;}
 unsigned GetSpellTwinFor(unsigned id,unsigned)const{return id;}
 unsigned GetFirstSpellInChain(unsigned id)const{auto p=GetSpellInfo(id);return p?p->root:id;}
 unsigned GetSpellWithRank(unsigned root,unsigned rank)const{assert(root==26364);return damage.at(rank);}
 SpellProcEntry const* GetSpellProcEntryForActor(unsigned,Player const*)const;
 SpellProcEntry const* GetSpellProcEntry(unsigned spellId,bool allowPlayerScopedOverrides)const{
 OVERRIDE
 auto it=original.find(spellId);return it==original.end()?nullptr:&it->second;
 }
} mgr;
auto sSpellMgr=&mgr;
struct Aura {
 SpellInfo const* m_spellInfo;Unit* owner;uint8 m_procCharges=3;bool m_isUsingCharges=true,removed=false;unsigned updates=0;
 unsigned GetType()const{return UNIT_AURA_TYPE;}Unit* GetUnitOwner()const{return owner;}
 unsigned GetId()const{return m_spellInfo->Id;}Unit* GetCaster()const{return owner;}
 uint8 GetStackAmount()const{return 0;}uint8 GetCharges()const{return m_procCharges;}bool IsUsingCharges()const{return m_isUsingCharges;}
 void SetNeedClientUpdateForTargets(){++updates;}
 void Remove(unsigned){removed=true;m_isUsingCharges=false;}
 void SetCharges(uint8);
 uint8 CalcMaxCharges(Unit*)const;uint8 CalcMaxCharges()const{return CalcMaxCharges(GetCaster());}
 bool ModCharges(int32,AuraRemoveMode=0);bool DropCharge(){return ModCharges(-1);}
};
DISPATCH
FUNCTIONS
struct AuraEffect {Aura* aura;unsigned casterGuid;unsigned GetId()const{return aura->GetId();}Aura* GetBase()const{return aura;}};
AuraEffect const* Unit::GetAuraEffect(unsigned type,unsigned family,unsigned first,unsigned second,unsigned third,unsigned caster)const{
 assert(type==42&&family==11&&first==0x400&&!second&&!third);
 return effect&&effect->casterGuid==caster&&!effect->aura->removed?effect:nullptr;
}
void Unit::CastSpell(Unit* target,unsigned spell,bool triggered,void*,AuraEffect const*){
 assert(target&&triggered);casts.push_back({spell,target->guid,effect?unsigned(effect->aura->GetCharges()):0u});
}
struct Spell {
 std::map<unsigned,unsigned> values;
 unsigned GetScriptValue(unsigned key)const{auto it=values.find(key);return it==values.end()?0:it->second;}
 void SetScriptValue(unsigned key,unsigned value){values[key]=value;}
};
struct ProcEventInfo {
 Unit* actor;Unit* target;Spell const* cast=nullptr;
 Unit* GetActor()const{return actor;}Unit* GetActionTarget()const{return target;}
 Spell const* GetProcSpell()const{return cast;}
};
struct StaticShock {
 bool prevented=false;void PreventDefaultAction(){prevented=true;}
 HANDLER
};
int main(){
 SETUP
 Player owner;Unit enemy;enemy.guid=2;
 unsigned cases=0;
 for(auto const& [id,info]:mgr.info){
  if(info.root!=324)continue;
  Aura shield{&info,&owner};AuraEffect effect{&shield,owner.guid};owner.effect=&effect;
  for(unsigned rank=0;rank<4;++rank){
   owner.extraCharges=rank*2;
   assert(shield.CalcMaxCharges(&owner)==3+rank*2);
   assert(shield.CalcMaxCharges()==3+rank*2);
   shield.SetCharges(1);shield.ModCharges(30);assert(shield.GetCharges()==3+rank*2);
  }
  auto original=mgr.GetSpellProcEntry(id,false);assert(original&&original->Cooldown.count()==3500);
  auto adjusted=mgr.GetSpellProcEntryForActor(id,&owner);assert(adjusted&&adjusted->Cooldown.count()==3000);
  assert(adjusted->Charges==original->Charges&&adjusted->Chance==original->Chance);
  owner.area52=false;assert(mgr.GetSpellProcEntryForActor(id,&owner)->Cooldown.count()==3500);owner.area52=true;
  assert(mgr.GetSpellProcEntryForActor(id,nullptr)->Cooldown.count()==3500);
  owner.extraCharges=0;shield.SetCharges(3);owner.casts.clear();
  StaticShock script;ProcEventInfo event{&owner,&enemy};
  script.HandleProc(&effect,event);
  assert(script.prevented&&owner.casts.size()==1&&owner.casts[0].spell==mgr.damage.at(info.rank));
  assert(owner.casts[0].target==enemy.guid&&owner.casts[0].chargesAtCast==3&&shield.GetCharges()==2);
  shield.SetCharges(1);owner.casts.clear();script.HandleProc(&effect,event);
  assert(owner.casts.size()==1&&owner.casts[0].chargesAtCast==1&&shield.removed);
  for(unsigned scenario=0;scenario<5;++scenario){
   Spell cast;cast.SetScriptValue(982876,scenario==2?id+1:id);
   ProcEventInfo marked{&owner,&enemy,scenario==4?nullptr:&cast};
   shield.removed=false;shield.SetCharges(3);shield.SetCharges(scenario==1?2:1);owner.casts.clear();
   owner.area52=scenario!=3;
   script.HandleProc(&effect,marked);
   assert(owner.casts.size()==1&&owner.casts[0].spell==mgr.damage.at(info.rank));
   assert(cast.GetScriptValue(251529)==(scenario==0?id:0));
   assert(shield.removed==(scenario!=1));
   if(scenario==1)assert(shield.GetCharges()==1);
   owner.area52=true;
  }
  shield.removed=false;shield.SetCharges(3);effect.casterGuid=99;owner.casts.clear();
  script.HandleProc(&effect,event);assert(owner.casts.empty()&&shield.GetCharges()==3);
  owner.effect=nullptr;script.HandleProc(&effect,event);assert(owner.casts.empty());
  auto saved=mgr.original.at(id);mgr.original.erase(id);
  assert(!mgr.GetSpellProcEntryForActor(id,&owner));
  assert(shield.CalcMaxCharges(&owner)==3);
  mgr.original[id]=saved;
  ++cases;
 }
 for(unsigned id:{51525u,51526u,51527u}){
  auto original=mgr.GetSpellProcEntry(id,false);assert(original->Cooldown.count()==0);
  auto adjusted=mgr.GetSpellProcEntryForActor(id,&owner);assert(adjusted->Cooldown.count()==1500);
  assert(adjusted->Chance==mgr.info.at(id).ProcChance&&adjusted->Chance==5*(id-51524));
  owner.area52=false;assert(mgr.GetSpellProcEntryForActor(id,&owner)->Cooldown.count()==0);owner.area52=true;
  AscensionFreePick::enabled=false;assert(mgr.GetSpellProcEntryForActor(id,&owner)->Cooldown.count()==0);
  AscensionFreePick::enabled=true;
 }
 assert(!mgr.GetSpellProcEntryForActor(999999,&owner));
 std::cout<<"PASS shield native charge calculation/modification and Static Shock callback ranks="<<cases<<std::endl;
}
'''
    for token, value in [('OVERRIDE', override), ('DISPATCH', dispatch), ('FUNCTIONS', functions),
                         ('HANDLER', handler), ('SETUP', '\n'.join(setup))]:
        assert cpp.count(token) == 1
        cpp = cpp.replace(token, value)
    cpp = cpp.replace('@ENUMS@', enums)
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory)
        (path / 'test.cpp').write_text(cpp)
        subprocess.run(['g++', '-std=c++20', '-Wall', '-Wextra', '-Werror', str(path / 'test.cpp'),
                        '-o', str(path / 'test')], check=True)
        subprocess.run([str(path / 'test')], check=True)
    print('Limits: proc table loader/rank expansion, spell modifiers, rank/twin map, aura lookup, removal and cast dispatch are adapters. Captured SQL zero chance/charge fallback is modeled from DBC. Armed final-charge script marking and nonfinal/wrong-shield/other-realm/missing-cast exclusions execute the native callback. Actual proc admission/rolls, damage coefficients, elapsed time and modifier family-mask dispatch are not executed. DBC asserts +2/4/6 charges, +5/10/15 damage and 5/10/15 chance. The 1000ms cooldown belongs to disabled other-mode Wildcard Rune 973827, outside this Area52 selection; the live combat scheduler is not executed.')


if __name__ == '__main__':
    main()


