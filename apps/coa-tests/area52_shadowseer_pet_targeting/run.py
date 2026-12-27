
from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
src=(R/'src/server/game/AI/CoreAI/PetAI.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
methods='\n'.join(block(src,name).replace('PetAI::','') for name in ['Unit* PetAI::SelectNextTarget(', 'bool PetAI::CanAttack('])
code=r"""
#include <cassert>
#include <vector>
#define LOG_INFO(...) do{}while(false)
constexpr int REACT_PASSIVE=0,SPELL_AURA_MOD_TAUNT=11,SPELL_AURA_MOD_DETAUNT=270,MAX_AGGRO_RADIUS=45,UNIT_STATE_LOST_CONTROL=1,UNIT_FLAG_STUNNED=1,SPELL_ATTR4_DAMAGE_DOESNT_BREAK_AURAS=1,COMMAND_STAY=0,COMMAND_FOLLOW=1;
struct Unit;using Player=Unit;
struct AuraEffect{Unit*caster;Unit*GetCaster(){return caster;}};
struct CharmInfo
{
    bool returning=false,following=false,atStay=false,attack=false,follow=false;int command=1;
    bool IsReturning(){return returning;}bool IsFollowing(){return following;}bool IsAtStay(){return atStay;}
    bool IsCommandAttack(){return attack;}bool IsCommandFollow(){return follow;}
    bool HasCommandState(int n){return command==n;}
};
struct Unit
{
    using AuraEffectList=std::vector<AuraEffect*>;
    int id=0;bool player=false,pvp=false,alive=true,lost=false,stun=false,passive=false,cc=false,valid=true,taunt=false,detaunt=false,combat=false,melee=false,hasCharm=true;
    Unit*attacker=nullptr;Unit*owner=nullptr;Unit*victim=nullptr;Unit*nearest=nullptr;Unit*selected=nullptr;
    AuraEffectList auras;CharmInfo charm;
    bool HasReactState(int n){assert(n==0);return passive;}
    Unit*getAttackerForHelper(){return attacker;}
    bool HasBreakableByDamageCrowdControlAura(){return cc;}
    bool CanCreatureAttack(Unit*u){return u&&u->valid;}
    bool HasTauntAura(){return taunt;}
    AuraEffectList const&GetAuraEffectsByType(int n){assert(n==11);return auras;}
    bool HasAuraTypeWithCaster(int n,int){assert(n==270);return detaunt;}
    int GetGUID(){return id;}
    Unit*GetCharmerOrOwner(){return owner;}
    Unit*GetVictim(){return victim;}
    bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}
    bool IsInCombatWith(Unit*){return combat;}bool IsPvP(){return pvp;}
    CharmInfo*GetCharmInfo(){return hasCharm?&charm:nullptr;}
    Unit*ToCreature(){return this;}
    Unit*SelectNearestTargetInAttackDistance(int n){assert(n==45);return nearest;}
    bool IsAlive(){return alive;}
    bool HasUnitState(int n){assert(n==1);return lost;}
    bool HasUnitFlag(int n){assert(n==1);return stun;}
    bool IsWithinMeleeRange(Unit*){return melee;}
    Unit*GetSelectedUnit(){return selected;}
};
struct SpellInfo
{
    bool noBreak=false,taunt=false;
    bool HasAttribute(int n)const{assert(n==1);return noBreak;}
    bool HasAura(int n)const{assert(n==11);return taunt;}
};
struct PetAI
{
    Unit*me;
@METHODS@
};
int main()
{
    Unit pet,owner,target,other;pet.owner=&owner;owner.player=true;target.id=1;other.id=2;PetAI ai{&pet};
    assert(!ai.SelectNextTarget(false));
    pet.attacker=&target;owner.attacker=&other;assert(ai.SelectNextTarget(false)==&target);
    target.cc=true;assert(ai.SelectNextTarget(false)==&other);target.cc=false;target.valid=false;assert(ai.SelectNextTarget(false)==&other);
    target.valid=true;pet.passive=true;assert(!ai.SelectNextTarget(true));pet.passive=false;
    pet.attacker=nullptr;owner.attacker=nullptr;pet.taunt=true;AuraEffect first{&target},last{&other};pet.auras={&first,&last};
    assert(ai.SelectNextTarget(false)==&other);other.detaunt=true;assert(ai.SelectNextTarget(false)==&target);target.valid=false;assert(!ai.SelectNextTarget(false));
    pet.taunt=false;target.valid=true;other.detaunt=false;owner.victim=&target;
    assert(!ai.SelectNextTarget(false));owner.combat=true;assert(ai.SelectNextTarget(false)==&target);
    owner.combat=false;owner.player=false;assert(ai.SelectNextTarget(false)==&target);owner.player=true;owner.victim=nullptr;
    pet.nearest=&target;assert(!ai.SelectNextTarget(false));assert(ai.SelectNextTarget(true)==&target);
    target.player=true;target.pvp=true;assert(!ai.SelectNextTarget(true));owner.pvp=true;assert(ai.SelectNextTarget(true)==&target);
    pet.charm.returning=true;assert(!ai.SelectNextTarget(true));pet.charm.following=true;assert(ai.SelectNextTarget(true)==&target);pet.charm.following=false;pet.charm.atStay=true;assert(ai.SelectNextTarget(true)==&target);
    pet.owner=nullptr;assert(!ai.SelectNextTarget(true));pet.owner=&owner;pet.charm={};
    assert(!ai.CanAttack(nullptr,nullptr));target.alive=false;assert(!ai.CanAttack(&target,nullptr));target.alive=true;
    pet.lost=true;assert(!ai.CanAttack(&target,nullptr));pet.lost=false;pet.stun=true;assert(!ai.CanAttack(&target,nullptr));pet.stun=false;
    pet.hasCharm=false;assert(!ai.CanAttack(&target,nullptr));pet.hasCharm=true;
    pet.passive=true;assert(!ai.CanAttack(&target,nullptr));pet.charm.attack=true;assert(ai.CanAttack(&target,nullptr));pet.passive=false;pet.charm.attack=false;
    target.cc=true;assert(!ai.CanAttack(&target,nullptr));SpellInfo harmless{true,false};assert(ai.CanAttack(&target,&harmless));pet.charm.attack=true;assert(ai.CanAttack(&target,nullptr));target.cc=false;pet.charm.attack=false;
    pet.charm.returning=true;assert(ai.CanAttack(&target,nullptr));pet.charm.follow=true;assert(!ai.CanAttack(&target,nullptr));pet.charm={};
    pet.charm.command=0;assert(!ai.CanAttack(&target,nullptr));pet.melee=true;assert(ai.CanAttack(&target,nullptr));pet.melee=false;pet.charm.attack=true;assert(ai.CanAttack(&target,nullptr));pet.charm={};
    pet.victim=&other;SpellInfo taunt{false,true};assert(ai.CanAttack(&target,&taunt));
    owner.selected=&target;pet.charm.attack=true;assert(ai.CanAttack(&target,nullptr));owner.selected=&other;assert(!ai.CanAttack(&target,nullptr));
    pet.charm={};pet.victim=nullptr;assert(ai.CanAttack(&target,nullptr));pet.charm.returning=true;pet.charm.follow=true;assert(!ai.CanAttack(&target,nullptr));
}
""".replace('@METHODS@',methods)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS whole native PetAI target-selection and attack-permission methods: passive/command, attacker priority, taunt/detaunt, CC, owner combat, nearest-target PvP, returning/follow/stay, dead/stunned/lost-control/missing charm and selected-target switch. World validity, movement, actual AI update loop and combat dispatcher adapted; full summon AI qualification remains separate.')
