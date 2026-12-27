from pathlib import Path
import json, subprocess, tempfile

root = Path(__file__).resolve().parents[3]
task = Path(__file__).resolve().parent
def function(text, signature):
    start=text.index(signature);end=text.index('{',start)+1;depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}');end+=1
    return text[start:end]

rows = json.loads((task / 'records.json').read_text())
records = []
for key in ['978236', '978822', '978816', '978821', '909012', '983771', '978823', '979073', '979074', '979075', '979076', '979077', '979078', '979079', '978840', '979913', '979914', '979915', '979916', '979917', '979918', '979919'] + [str(n) for n in [978826,978992,978993,978994,978995,978996,978997,978998]]:
    row = rows[key]['fields']
    records.append('{ auto& i=manager.rows['+key+'];i.Id='+key+';i.StackAmount='+str(row[49])+';i.ProcCharges='+str(row[36])+';')
    for slot in range(3):
        records.append(f'i.Effects[{slot}].Effect={row[71+slot]};i.Effects[{slot}].ApplyAuraName={row[95+slot]};i.Effects[{slot}].TriggerSpell={row[116+slot]};')
    records.append('}')
native = (root / 'src/server/coa/Area52ThunderSlam.inc').read_text()
air_native = (root/'src/server/coa/Area52AirAscendance.inc').read_text()
code = (task / 'harness.cpp').read_text().replace('@NATIVE@',native).replace('@AIR@',air_native).replace('@RECORDS@','\n'.join(records))
wire=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
mystic=wire[wire.index('class MysticPlayer final'):]
events='\n'.join(function(mystic,signature).replace(' override','') for signature in ['void OnPlayerEquip(', 'void OnPlayerUnequip(', 'void OnPlayerUpdate('])
code=code.replace('@LIFECYCLE@',events)
code=code.replace('@NATIVE@',native).replace('@AIR@',air_native)
code=code.replace(events, 'namespace Area52Carnage {void Synchronize(Player*) {}}\nnamespace Area52Ursoc {void Synchronize(Player*) {}}\n'+events)

import os
scope=Path(os.environ['STORM_SCOPE']);captured=json.loads((scope/'dependency-records.json').read_text());nature=captured['2304844']['fields'];assert nature[225]==8 and nature[213]==1
native_bonus=(root/'src/server/coa/Area52AirAscendanceDamage.inc').read_text();wire=(root/'src/server/coa/AscensionHeroShaman.cpp').read_text();assert wire.count('new area52_air_ascendance_damage();')==1 and '#include "Area52AirAscendanceDamage.inc"' in wire
code=code.replace('using uint32 =','using uint16=std::uint16_t;\nconstexpr int STAT_SPIRIT=4,SPELL_SCHOOL_MASK_NATURE=8,SPELL_DIRECT_DAMAGE=1;\nusing uint32 =').replace('#include <cstdint>','#include <cstdint>\n#include <climits>')
code=code.replace('struct SpellInfo { uint32 Id=0,','struct SpellInfo { uint32 school=1;uint32 GetSchoolMask()const{return school;} uint32 Id=0,')
code=code.replace('struct Player;','struct SpellNonMeleeDamage;struct Player;')
code=code.replace('    bool pvp=false;',r"""    bool pvp=false,alive=true,immune=false;double taken=1;uint32 absorb=0,resist=0,dealt=0,logs=0;std::vector<int>trace;
    bool IsAlive()const{return alive;}bool IsImmunedToDamage(int school)const{assert(school==8);return immune;}
    uint32 SpellDamageBonusTaken(Unit*,SpellInfo const*info,uint32 amount,int type){assert(info->Id==2304844&&info->school==8&&type==1);trace.push_back(1);return uint32(std::min(double(UINT_MAX),double(amount)*taken));}
    static void DealDamageMods(Unit*,uint32&,uint32*);
    void CalculateSpellDamageTaken(SpellNonMeleeDamage*,int32,SpellInfo const*);void SendSpellNonMeleeDamageLog(SpellNonMeleeDamage*);void DealSpellDamage(SpellNonMeleeDamage*,bool);
""")
code=code.replace('    Item main, off;','    float spirit=100;float GetStat(int stat)const{assert(stat==STAT_SPIRIT);return spirit;}\n    Item main, off;')
services=r"""
struct SpellNonMeleeDamage{Unit*attacker;Unit*target;SpellInfo const*spellInfo;uint32 schoolMask,damage=0,absorb=0;SpellNonMeleeDamage(Unit*a,Unit*t,SpellInfo const*i,uint32 school):attacker(a),target(t),spellInfo(i),schoolMask(school){assert(i->Id==2304844&&school==8);}};
void Unit::CalculateSpellDamageTaken(SpellNonMeleeDamage*hit,int32 amount,SpellInfo const*info){assert(amount>=0&&info==hit->spellInfo&&hit->schoolMask==8);auto*t=hit->target;t->trace.push_back(2);hit->damage=uint32(amount)-std::min(uint32(amount),t->resist);hit->absorb=std::min(hit->damage,t->absorb);hit->damage-=hit->absorb;}
void Unit::DealDamageMods(Unit*target,uint32&,uint32*){target->trace.push_back(3);}
void Unit::SendSpellNonMeleeDamageLog(SpellNonMeleeDamage*hit){hit->target->trace.push_back(4);++hit->target->logs;}
void Unit::DealSpellDamage(SpellNonMeleeDamage*hit,bool durability){assert(durability&&hit->attacker==this&&hit->schoolMask==8);hit->target->trace.push_back(5);hit->target->dealt+=hit->damage;}
"""
pos=code.index('namespace AscensionFreePick');code=code[:pos]+services+code[pos:]
pos=code.index('void ProcessReorderRequest');code=code[:pos]+native_bonus+'\n'+code[pos:]
ranks=json.loads((scope/('ranks-effective-'+os.environ['STORM_REALM']+'.json')).read_text());parents=[spell for first,spell,rank in ranks if first in [17364,978823]];assert len(parents)==16
tests=r"""
{
 manager.rows[2304844].Id=2304844;manager.rows[2304844].school=8;area52_air_ascendance_damage bonus;
 for(uint32 id:{@PARENTS@})for(float spirit:{0.f,1.f,3.f,4.f,7.f,100.f,101.f,399.f,400.f,1000.f,2001.f,1.e20f}){
  Player player;Unit target;player.spirit=spirit;player.auras[{954831,1}]={};player.origins[id]={17364};Spell spell;spell.caster=&player;spell.info.Id=id;
  uint32 expected=uint32(std::clamp(double(spirit)*.25,0.,double(INT_MAX)));
  bonus.OnSpellHitResult(&spell,&target,0,0,0,false);assert(target.dealt==expected&&target.logs==uint32(expected>0));if(expected)assert(target.trace==std::vector<int>({1,2,3,4,5}));
  bonus.OnSpellHitResult(&spell,&target,0,0,0,true);assert(target.dealt==expected&&target.logs==uint32(expected>0));
 }
 for(int test=0;test<17;++test){
  Player player;Unit target;player.auras[{954831,1}]={};Spell spell;spell.caster=&player;spell.info.Id=17364;
  if(test==0){player.auras.clear();}if(test==1){player.auras.clear();player.auras[{954831,2}]={};}if(test==2){player.realm=false;}if(test==3){player.inworld=false;}if(test==4){spell.triggered=true;}if(test==5){target.alive=false;}if(test==6){target.immune=true;}if(test==7){spell.info.Id=403;}if(test==8){spell.info.Id=32175;}if(test==9){spell.info.Id=978840;}if(test==10){spell.info.Id=1999999;}if(test==11){manager.rows.erase(2304844);}if(test==12){manager.rows[2304844].school=1;}if(test==13){spell.caster=nullptr;}
  bonus.OnSpellHitResult(test==14?nullptr:&spell,test==15?nullptr:&target,test==16?1:0,100,0,false);assert(target.logs==0&&target.dealt==0);manager.rows[2304844].Id=2304844;manager.rows[2304844].school=8;
 }
 Player dynamic;dynamic.auras[{954831,1}]={};Unit target;target.taken=1.2;target.absorb=3;target.resist=2;
 for(float spirit:{100.f,400.f}){dynamic.spirit=spirit;Spell spell;spell.caster=&dynamic;spell.info.Id=17364;uint32 before=target.dealt;bonus.OnSpellHitResult(&spell,&target,0,0,0,false);assert(target.dealt-before==uint32(spirit*.25f*1.2f)-5);}
 target.taken=1;target.absorb=1000;Spell absorbed;absorbed.caster=&dynamic;absorbed.info.Id=17364;uint32 before=target.dealt;bonus.OnSpellHitResult(&absorbed,&target,0,0,0,false);bonus.OnSpellHitResult(&absorbed,&target,0,0,0,false);assert(target.dealt==before&&absorbed.GetScriptValue(954831)==1);
 for(bool bonusFirst:{false,true}){Player player;player.auras[{Enchant,1}]={};player.auras[{954831,1}]={};player.origins[Blade]={17364};player.cooldown[6343]=6000;player.auras[{Charges,1}]={2};Spell parent;parent.caster=&player;parent.info.Id=Blade;hooks.OnSpellBeforeEffects(&parent,&player,&parent.info);assert(player.GetAura(Charges,1)->stacks==1&&player.cooldown[6343]==4000);Unit victim;
  if(bonusFirst){bonus.OnSpellHitResult(&parent,&victim,0,0,0,false);}hooks.OnSpellHitResult(&parent,&victim,0,0,0,false);if(!bonusFirst){bonus.OnSpellHitResult(&parent,&victim,0,0,0,false);}bonus.OnSpellHitResult(&parent,&victim,0,0,0,false);assert(victim.dealt==25&&victim.logs==1&&player.GetAura(Charges,1)->stacks==1&&player.cooldown[6343]==4000);
 }
}
""".replace('@PARENTS@',','.join(str(value)+'u' for value in parents))
pos=code.rfind('}');code=code[:pos]+tests+code[pos:]

with tempfile.TemporaryDirectory() as folder:
    path = Path(folder)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS Air Ascendance/Thunder Slam combined cast in both handler orders, isolated cooldowns and no duplicate charges; production Thunder Slam hooks and metadata with captured records: four charges, once-per-cast spend, requirements, owned PvE/PvP Thunder Clap, 13% admission, persistent five-stack Veins, cooldown, replacement identity adapter and lifecycle cleanup. Engine cast/aura/damage dispatch, native coefficients and grants require separate qualification.')

def extract(text, signature):
    start=text.index(signature)
    end=text.index('{',start)+1
    depth=1
    while depth:
        depth+=(text[end]=='{')-(text[end]=='}')
        end+=1
    return text[start:end]

wire=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text()
native='\n'.join([extract(wire,'void SetGrantedSpell('),extract(player,'std::vector<uint32> Player::GetSpellInteractionOrigins('),extract(player,'bool Player::MatchesSpellInteraction(')])
native=native.replace('bool announce)','bool announce = false)')
native+='\n'+extract(wire,'bool GrantRequirementMet(')
sync=extract(wire,'void Synchronize(Player* player)')
start=sync.index('    for (auto const& grant : SpellGrants)')
end=sync.index('    for (auto const& retired : RetiredSpellGrants)',start)
native+='\nvoid Reconcile(Player* player) { State* state=&stateValue;\n'+sync[start:end]+'\n}\n'
restore=wire[wire.index('void RestoreArea52MysticSpellsForLogin('):]
start=restore.index('    for (auto const& grant : SpellGrants)')
end=restore.index('    constexpr std::array',start)
native+='\nvoid Restore(Player* player) { std::array<uint32,1> slots={978236};\n'+restore[start:end]+'\n}\n'
levels='\n'.join('manager.info['+key+'].SpellLevel='+str(rows[key]['fields'][39])+';' for key in ['978823','978826','978992','978993','978994','978995','978996','978997','978998'])
eligibility=levels+r'''
    for(auto const& grant:SpellGrants)
    {
        if(grant.Enchant!=978236) continue;
        for(uint32 level:{1u,29u,30u,38u,46u,54u,60u,69u,74u,79u,80u})
        {
            Player fresh;fresh.level=level;
            Reconcile(&fresh);assert(!fresh.HasSpell(grant.Spell));
            fresh.learnSpell(grant.Requires,false,false,false);
            manager.roots.erase(grant.Requires);
            Reconcile(&fresh);
            bool expected=manager.info[grant.Spell].SpellLevel<=level;
            assert(fresh.HasSpell(grant.Spell)==expected);
            fresh.removeSpell(grant.Spell,3,false);
            Restore(&fresh);assert(fresh.HasSpell(grant.Spell)==expected);
            fresh.removeSpell(grant.Requires,3,false);
            Reconcile(&fresh);assert(!fresh.HasSpell(grant.Spell));
            fresh.learnSpell(grant.Requires,false,false,false);
            Reconcile(&fresh);assert(fresh.HasSpell(grant.Spell)==expected);
            fresh.owned=false;Reconcile(&fresh);assert(!fresh.HasSpell(grant.Spell));
        }
    }
'''
code=(task/'lifecycle.cpp').read_text().replace('@NATIVE@',native).replace('@AIR@',air_native).replace('@ELIGIBILITY@',eligibility)
with tempfile.TemporaryDirectory() as folder:
    path=Path(folder)
    (path/'test.cpp').write_text(code)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(path/'test.cpp'),'-o',str(path/'test')],check=True)
    subprocess.run([str(path/'test')],check=True)
print('PASS actual SetGrantedSpell and Player interaction-origin functions for nine grants: learn/remove/relearn, missing spell restoration, independent ownership, multiple grant owners, other realm/logout rejection and original Slam/Stormstrike inheritance. Database loading and grant eligibility are separate gates.')

subprocess.run(['python3','-B',str(task/'coefficients.py')],check=True)
subprocess.run(['python3','-B',str(task/'startup.py')],check=True)

print('PASS full native Air Spirit bonus callback:16Stormstrike/ThunderSlamparents x12Spiritvalues, floor25%currentSpirit/int32saturation, 17negativeowner/realm/miss/trigger/child/immunity/death/null/dataguards, onceperparent evenabsorbed, changingSpirit, targetmodifier->mitigation->log->damage order and bothThunderSlamhandlerorders preserving charges/CDR. Existing nativeNatureidentity2304844data validated, no cast of its unrelated effect2. Native CalculateSpellDamageTaken/DealSpellDamage compile in worldserver; fixture adapts those engines/targetmodifiers/log/storage and ownership. Actual native damage delivery qualification separate; no gameplay environment.')
