from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];here=Path(__file__).parent
s=(root/'src/server/game/Spells/Spell.cpp').read_text();a=s.index('    bool WorldObjectSpellTargetCheck::operator()(WorldObject* target)');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
method=s[a:b]
rows=json.loads((here/'missing-rank-records.json').read_text())
for id in ['23028','27127','43002','25898']:
 r=rows[id]['record'];assert r[86:88]==[56,56] and r[92:94]==[12,12]
code=r'''
#include <cassert>
enum{SPELL_CAST_OK=0,TARGET_CHECK_ENEMY=1,TARGET_CHECK_ALLY=2,TARGET_CHECK_PARTY=3,TARGET_CHECK_RAID_CLASS=4,TARGET_CHECK_RAID=5,TARGET_CHECK_CORPSE=6};
struct Unit;struct Corpse;struct WorldObject{virtual ~WorldObject()=default;virtual Unit*ToUnit(){return nullptr;}virtual Corpse*ToCorpse(){return nullptr;}};
struct Unit:WorldObject{int raid=1,party=1,cls=1;bool totem=false,guardian=false,controlled=true,friendly=true;Unit*ToUnit()override{return this;}bool IsTotem(){return totem;}bool IsGuardian(){return guardian;}bool IsControllableGuardian(){return controlled;}bool _IsValidAttackTarget(Unit*u,void const*){return !u->friendly;}bool _IsValidAssistTarget(Unit*u,void const*){return u->friendly;}bool IsInPartyWith(Unit*u){return u==this||(party&&party==u->party);}bool IsInRaidWith(Unit*u){return u==this||(raid&&raid==u->raid);}int getClass(){return cls;}bool IsFriendlyTo(Unit*u){return u->friendly;}};using Player=Unit;
struct Corpse:WorldObject{Corpse*ToCorpse()override{return this;}int GetOwnerGUID(){return 1;}};namespace ObjectAccessor{Player*found=nullptr;Player*FindPlayer(int){return found;}}
struct Info{bool valid=true;int CheckTarget(Unit*,WorldObject*,bool)const{return valid?0:1;}};struct ConditionSourceInfo{WorldObject*mConditionTargets[1];};using ConditionList=int;
struct Conditions{bool allowed=true;bool IsObjectMeetToConditions(ConditionSourceInfo&,int){return allowed;}}conditions;auto*sConditionMgr=&conditions;
namespace Acore{struct WorldObjectSpellTargetCheck{Unit*_caster,*_referer;Info const*_spellInfo;int _targetSelectionType;ConditionSourceInfo*_condSrcInfo=nullptr;ConditionList*_condList=nullptr;bool operator()(WorldObject*);};@METHOD@}
int main(){for(int id:{23028,27127,43002,25898}){(void)id;Unit caster,target;Info info;Acore::WorldObjectSpellTargetCheck check{&caster,&caster,&info,TARGET_CHECK_RAID};assert(check(&caster)&&check(&target));target.party=2;target.cls=11;assert(check(&target));target.raid=2;assert(!check(&target));target.raid=1;target.friendly=false;assert(!check(&target));target.friendly=true;target.totem=true;assert(!check(&target));target.totem=false;target.guardian=true;target.controlled=false;assert(!check(&target));target.controlled=true;assert(check(&target));info.valid=false;assert(!check(&target));info.valid=true;ConditionSourceInfo source{};int list=0;check._condSrcInfo=&source;check._condList=&list;conditions.allowed=false;assert(!check(&target));conditions.allowed=true;assert(check(&target)&&source.mConditionTargets[0]==&target);}{Unit caster,target;Info info;Acore::WorldObjectSpellTargetCheck check{&caster,&caster,&info,TARGET_CHECK_PARTY};assert(check(&caster)&&check(&target));target.party=2;assert(!check(&target));target.party=1;target.raid=2;assert(check(&target));target.friendly=false;assert(!check(&target));target.friendly=true;target.totem=true;assert(!check(&target));target.totem=false;target.guardian=true;target.controlled=false;assert(!check(&target));target.controlled=true;assert(check(&target));info.valid=false;assert(!check(&target));}}
'''.replace('#include <cassert>','#include <cassert>\n#include <initializer_list>').replace('@METHOD@',method)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native group target predicate for3Brilliance ranks/GreaterKings: exact target56 RAID on both effects, same raid across subgroups/classes, self, hostile/otherraid/totem/noncontrollableGuardian rejection, controlled pet and target/condition admission. Native world range enumeration remains shared engine behavior; exact radius12 metadata retained.')
