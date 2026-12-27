from pathlib import Path
import json,subprocess,tempfile,re
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
import os,struct
scope=Path(os.environ['THUNDERPAW_SCOPE']);raw=(scope/'staged/server/Spell.dbc').read_bytes();_,n,f,z,ss=struct.unpack_from('<4s4I',raw)
selected={str(r[0]):{'fields':r} for r in struct.iter_unpack('<234I',raw[20:20+n*z]) if r[0] in [987622,987623]}
assert len(selected)==2 and all(row['fields'][208]==0 for row in selected.values())
here=root/'apps/coa-tests/area52_thunderpaw_bear_utilities'
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
weapon=block(s,'void Spell::EffectWeaponDmg(');family=block(weapon,'switch (m_spellInfo->SpellFamilyName)');weapon=weapon.replace(family,'switch(m_spellInfo->SpellFamilyName){'+block(family,'case SPELLFAMILY_GENERIC:')+'}')
prior=(here/'rend_capstone_pipeline.py').read_text();literal=prior[prior.index("code=r'''")+10:prior.index("'''\ncode=code.replace")]
header=literal[:literal.index('@STATES@;')];header=header.replace('MAX_SPELL_EFFECTS=3,','').replace('SPELLFAMILY_WARRIOR=4,','SPELLFAMILY_GENERIC=0,');header=header.replace('constexpr int MAX_SPELL_EFFECTS=3;','');header+='\nconstexpr int MAX_SPELL_EFFECTS=3;\n'
info=literal[literal.index('struct SpellImplicitTargetInfo'):literal.index('struct Config')].replace('@POSITIVE@','')
unit=block(literal,'struct Unit{')+';';unit=unit.replace('int weapon=100;','int weapon=100;bool bleeding=false;').replace('Unit*ToPlayer()', 'bool HasAuraState(unsigned)const{return bleeding;}int GetRendAndTearBonus(Unit*,unsigned){return 20;}Unit*ToPlayer()').replace('bool MatchesSpellInteraction(unsigned,unsigned)const;','bool MatchesSpellInteraction(unsigned,unsigned)const{return false;}')
unit=unit.replace('bool physical){assert(attack==0','bool physical,int count=0,void* extra=nullptr,unsigned terms=0){assert(count==0&&!extra&&terms==0);assert(attack==0')
unit=unit.replace('attack==0&&!normalized&&physical','(attack==0||attack==1)&&!normalized&&!physical').replace('return weapon;','return attack==0?weapon:weapon*3;').replace('Unit*ToPlayer()','unsigned GetDiseasesByCaster(unsigned,int)const{return 0;}Unit*ToPlayer()')
manager='struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id;}}manager;auto*sSpellMgr=&manager;'
spells=r'''
struct Spell{Unit*m_caster;Unit*unitTarget;SpellInfo*m_spellInfo;struct Targets{Unit*primary=nullptr;Unit*GetUnitTarget(){return primary;}}m_targets{};int effectHandleMode=1,m_attackType=0,m_damage=0;unsigned m_spellSchoolMask=1,combo=0;float m_scriptWeaponDamageMultiplier=1,m_area52AgilityCriticalDamage=0;std::list<TargetInfo>m_UniqueTargetInfo{{7}};int CalculateSpellDamage(unsigned i,Unit*){return m_spellInfo->Effects[i].BasePoints+m_spellInfo->Effects[i].DieSides;}SpellInfo const*GetTriggeredByAuraSpellInfo(){return nullptr;}void AddComboPointGain(Unit*,unsigned n){combo+=n;}void EffectWeaponDmg(SpellEffIndex);};
'''
preamble='struct Spell;struct Unit;using Player=Unit;struct ItemTemplate{int InventoryType=0;};struct Item{ItemTemplate info;ItemTemplate*GetTemplate(){return &info;}};struct Aura{void ModStackAmount(int){}unsigned GetStackAmount(){return 1;}};'
helper='namespace AscensionBattlegroundCombat{unsigned ActiveStatTerms(void const*,void const*,unsigned){return 0;}}namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}float AgilityAttackPower(Unit*,bool){return 0;}float AgilityWeaponDamage(Unit*,int,bool,bool){return 0;}}namespace AscensionMysticEnchant{bool DefiasGrapeShotEligible(Unit*,unsigned){return false;}}struct TargetInfo{unsigned effectMask=7;};'
cases=[]
for id,row in selected.items():
 r=row['fields'];assert r[71]==31 and r[80]+r[74]==25 and r[225] in [4,16]
 cases.append('{SpellInfo info;info.Id='+id+';info.SpellFamilyName=0;info.Effects[0].Effect=31;info.Effects[0].BasePoints=24;info.Effects[0].DieSides=1;Run(info,'+str(r[225])+');}')
run=r"""
void Run(SpellInfo&info,unsigned school)
{
    for(unsigned hand:{0u,1u})for(int weapon:{0,1,100,137})for(float done:{.5f,1.f,1.5f})for(float taken:{.5f,1.f})
    {
        Unit owner,target;owner.weapon=weapon;owner.done=done;target.taken=taken;
        Spell spell{&owner,&target,&info};spell.m_targets.primary=&target;spell.m_attackType=hand;spell.m_spellSchoolMask=school;
        spell.EffectWeaponDmg(0);
        int amount=int((hand?weapon*3:weapon)*.25f);amount=int(unsigned(amount*done)*taken);
        assert(spell.m_damage==amount&&owner.rolls==1&&owner.doneCalls==1&&target.takenCalls==1);
        spell.effectHandleMode=3;spell.EffectWeaponDmg(0);assert(owner.rolls==1);
    }
}
int main(){@CASES@}
""".replace('@CASES@',''.join(cases))
code=header+info+preamble+manager+unit+helper+spells+weapon+run
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
spell_source=(root/'src/server/game/Spells/Spell.cpp').read_text();setter=block(spell_source,'void Spell::SetScriptMeleeAttackType(')
unit_source=(root/'src/server/game/Entities/Unit/Unit.cpp').read_text();transport=block(unit_source,'SpellCastResult Unit::CastSpell(SpellCastTargets const& targets, SpellInfo const* spellInfo, CustomSpellValues const* value,')
assert transport.index('new Spell(')<transport.index('SetSpellValue(')<transport.index('spell->prepare(')
setter_code="""#include <cassert>
using int32=int;using WeaponAttackType=int;constexpr int BASE_ATTACK=0,OFF_ATTACK=1,SPELL_STATE_NULL=0,SPELL_DAMAGE_CLASS_MELEE=2;
struct SpellInfo{int DmgClass=2;};
struct Spell{int m_spellState=0,m_attackType=9,m_scriptMeleeAttackType=9;SpellInfo info;SpellInfo*m_spellInfo=&info;void SetScriptMeleeAttackType(int32);};
@SETTER@
int main(){for(int state:{0,1})for(int kind:{2,3})for(int hand:{-1,0,1,2,100}){Spell cast;cast.m_spellState=state;cast.info.DmgClass=kind;cast.SetScriptMeleeAttackType(hand);int expected=(!state&&kind==2&&(hand==0||hand==1))?hand:9;assert(cast.m_attackType==expected&&cast.m_scriptMeleeAttackType==expected);}}
""".replace('#include <cassert>','#include <cassert>'+chr(10)+'#include <initializer_list>').replace('@SETTER@',setter)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'setter.cpp').write_text(setter_code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'setter.cpp'),'-o',str(p/'setter')],check=True);subprocess.run([str(p/'setter')],check=True)
print('PASS actual EffectWeaponDmg generic/shared pipeline for both new native25percentFire/Frost helpers: distinctmain/offhand weapon inputs, one roll, nonphysical hand calculation, caster/target multiplier ordering and single delivery, wrong-stage control. Weapon/AP/form stats and external modifiers are service adapters; explicit hand override and imbue eligibility separately checked.')
