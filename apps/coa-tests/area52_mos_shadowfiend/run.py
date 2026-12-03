from pathlib import Path
import struct, subprocess, tempfile, json

root=Path(__file__).resolve().parents[3]
src=root/'src/server'
def method(text, key):
    start = text.index(key)
    end = text.index('{', start) + 1
    depth = 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]

def record(table, key):
    return tuple(json.loads((Path(__file__).parent/'records.json').read_text())[table][str(key)])

assert record('CharacterAdvancement',2997)[5]==34433
assert record('CharacterAdvancement',3637)[5]==59672
summon=record('Spell',34433);assert summon[71]==28 and summon[110]==19668 and record('SpellDuration',summon[40])[1]==15000
heal=record('Spell',34650);pct=heal[80]+heal[74];assert pct==30

r=root
s=method((src/'game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectEnergizePct(')
proc=(src/'scripts/Spells/spell_priest.cpp').read_text().split('class spell_pri_mana_leech :',1)[1].split('private:',1)[0]
assert 'DoCheckProc += AuraCheckProcFn(spell_pri_mana_leech::CheckProc)' in proc
assert 'OnEffectProc += AuraEffectProcFn(spell_pri_mana_leech::HandleProc, EFFECT_0, SPELL_AURA_DUMMY)' in proc
cpp="""#include <cassert>
using uint32=unsigned; using int8=signed char;using Powers=int;using SpellEffIndex=int;
enum {SPELL_EFFECT_HANDLE_HIT_TARGET=1,UNIT_STATE_ISOLATED,MAX_POWERS=7,POWER_MANA=0,SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED};
int CalculatePct(int n,int p){return n*p/100;}
struct Info{unsigned Id=34650;struct E{int MiscValue=0;}Effects[1];bool HasAttribute(int){return false;}};
struct Unit{Unit* owner=nullptr;unsigned entry=19668;bool a52=true,alive=true;int result=0;
Unit* GetOwner(){return owner;} unsigned GetEntry(){return entry;} Unit* ToPlayer(){return this;}
bool IsAlive(){return alive;}bool IsPlayer(){return true;}bool HasUnitState(int){return false;}
bool CanReceivePowerFromSpell(int){return true;}int GetMaxPower(int){return 4000;}int GetCreateMana(){return 1000;}
void SendSpellDamageImmune(Unit*,int){}void EnergizeBySpell(Unit* u,int,int gain,int){u->result+=gain;}
void CastSpell(Unit*,int,bool,void*,void const*);};
namespace AscensionFreePick{bool Applies(Unit* u){return u&&u->a52;}}
struct Spell{Unit* unitTarget;Unit* m_caster;Info* m_spellInfo;int damage;int effectHandleMode=1;Info* GetSpellInfo(){return m_spellInfo;}void EffectEnergizePct(int);};
"""+s+"""
void Unit::CastSpell(Unit* target,int id,bool,void*,void const*){Info info; info.Id=id;Spell{target,this,&info,PCT}.EffectEnergizePct(0);}
using ProcEventInfo=int;using AuraEffect=int;enum{SPELL_PRIEST_MANA_LEECH_PROC=34650};
struct Aura{Unit* pet; Unit* _procTarget=nullptr;bool prevented=false;Unit* GetTarget(){return pet;}void PreventDefaultAction(){prevented=true;}
"""+method(proc,'bool CheckProc(')+method(proc,'void HandleProc(')+"""};
int main(){Unit p,f;Aura a{&f};int e=0;assert(!a.CheckProc(e));f.owner=&p;assert(a.CheckProc(e));a.HandleProc(nullptr,e);assert(a.prevented&&p.result==300);
a.HandleProc(nullptr,e);assert(p.result==600);p.a52=false;a.HandleProc(nullptr,e);assert(p.result==1800);p.a52=true;f.entry=1;a.HandleProc(nullptr,e);assert(p.result==3000);
f.entry=19668;p.alive=false;a.HandleProc(nullptr,e);assert(p.result==3000);}
"""
with tempfile.TemporaryDirectory() as tmp:
    f=Path(tmp)/'test.cpp';f.write_text(cpp.replace('PCT',str(pct)))
    subprocess.run(['g++',str(f),'-o',tmp+'/test'],check=True);subprocess.run([tmp+'/test'],check=True)
print('PASS summon selection, duration, proc callbacks and 30% base mana, repeated hits, owner and realm controls')

unit=(src/'game/Entities/Unit/Unit.cpp').read_text()
temp=(src/'game/Entities/Creature/TemporarySummon.cpp').read_text()
effects=(src/'game/Spells/SpellEffects.cpp').read_text()
anchor=effects.index('((m_spellInfo->Id == 34433 && entry == 19668)')
start=effects.rfind('        if (AscensionFreePick::Applies',0,anchor)
block=method(effects[start:],'        if (AscensionFreePick::Applies')
fixture=Path(__file__).with_name('coexist.in').read_text()
slot=temp.split('if (uint32 slot = m_Properties->Slot)',1)[1].split('    if (m_Properties->Faction)',1)[0].strip()
fixture=fixture.replace('/*SLOT*/','if (uint32 slot = m_Properties->Slot)'+slot[:slot.rfind('}')])
fixture=fixture.replace('/*MINIONS*/',method(unit,'void Unit::GetAllMinionsByEntry(')).replace('/*GUARDIAN*/',method(temp,'bool Minion::IsGuardianPet() const')).replace('/*LIMIT*/',block)
with tempfile.TemporaryDirectory() as tmp:
 f=Path(tmp)/'coexist.cpp';f.write_text(fixture)
 subprocess.run(['g++','-std=c++20',str(f),'-o',tmp+'/coexist'],check=True)
 subprocess.run([tmp+'/coexist'],check=True)
print('PASS native minion ownership and one-per-caster replacement in both orders, primary pet, fire totem, skeleton coexistence, failed summons and removal. Not a gameplay AI test.')

assert record('Spell',34433)[113]==713 and not(record('Spell',34433)[5]&1)
assert record('Spell',46585)[113]==713 and not(record('Spell',46585)[5]&1)
assert record('SummonProperties',713)==(713,1,0,2,0,514)
assert record('Spell',28305)[34:37]==(4,100,0)
assert record('Spell',28305)[95]==4
assert record('Spell',32233)[95:97]==(310,229)
assert record('Spell',32233)[80]==(2**32-91)
print('PASS mounted records: slotless property713, no dismiss-pet flag, melee-hit mana proc100%, native -90%creatureAoE avoidance record. Scaling amounts retained; live combat rendering not claimed.')
