from pathlib import Path
import subprocess,tempfile
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(r/'src/server/game/Entities/Unit/Unit.cpp').read_text();mark=block(s,'static void MarkArea52SoulLeechCast(');assert 'MarkArea52SoulLeechCast(attacker, victim, damage, damagetype, damageSchoolMask);' in s
s=(r/'src/server/game/Spells/Spell.cpp').read_text();b=s.index('        critChance += GetScriptValue(AscensionFreePick::SoulLeechCriticalCastKey);')+len('        critChance += GetScriptValue(AscensionFreePick::SoulLeechCriticalCastKey);');a=s.rfind('    if (caster == m_caster',0,b);crit=s[a:b]
code=r'''#include <cassert>
#include <map>
#include <vector>
using uint32=unsigned;using DamageEffectType=unsigned;using SpellSchoolMask=unsigned;
constexpr unsigned SPELL_SCHOOL_MASK_NORMAL=1,DIRECT_DAMAGE=0,SPELL_DIRECT_DAMAGE=1,CURRENT_GENERIC_SPELL=0,SPELL_STATE_PREPARING=1,SPELLFAMILY_WARLOCK=5,SPELL_ATTR2_CANT_CRIT=1,SPELL_DAMAGE_CLASS_NONE=0;
struct flag96{unsigned a,b,c;flag96(unsigned x,unsigned y,unsigned z):a(x),b(y),c(z){}};
struct SpellInfo{unsigned Id=686,DmgClass=1,family=5,mask=1;bool positive=false,area=false,crit=true,cant=false;bool IsAffected(unsigned f,flag96 const&m)const{return family==f&&(mask&m.a);}bool IsPositive()const{return positive;}bool IsAffectingArea()const{return area;}bool IsCritCapable()const{return crit;}bool HasAttribute(unsigned)const{return cant;}};
struct Unit;using Player=Unit;struct Spell;
namespace AscensionFreePick{constexpr unsigned SoulLeechCriticalCastKey=830299;bool Applies(Unit const*);}
struct Unit{bool area=true,cap=true;Spell*current=nullptr;std::vector<unsigned>origins;Unit*ToPlayer(){return this;}bool HasAura(unsigned n){return cap&&n==30296;}Spell*GetCurrentSpell(unsigned){return current;}std::vector<unsigned>GetSpellInteractionOrigins(unsigned){return origins;}};
namespace AscensionFreePick{bool Applies(Unit const*u){return u&&u->area;}}
struct Spell{SpellInfo info;bool triggered=false;unsigned state=1,value=0;bool IsTriggered(){return triggered;}unsigned getState(){return state;}SpellInfo const*GetSpellInfo(){return &info;}void SetScriptValue(unsigned,unsigned n){value=n;}unsigned GetScriptValue(unsigned){return value;}float Crit(Unit*m_caster,Unit*caster,int amount){auto*m_spellInfo=&info;struct Target{int damage;}targetInfo{amount};float critChance=10;@CRIT@ return critChance;}};
struct Manager{std::map<unsigned,SpellInfo>rows;SpellInfo const*GetSpellInfo(unsigned id){auto i=rows.find(id);return i==rows.end()?nullptr:&i->second;}}manager;auto*sSpellMgr=&manager;
@MARK@
int main(){Unit attacker,owner;Spell cast;owner.current=&cast;MarkArea52SoulLeechCast(&attacker,&owner,100,0,1);assert(cast.value==30&&cast.Crit(&owner,&owner,1)==40);MarkArea52SoulLeechCast(&attacker,&owner,100,1,1);assert(cast.value==30);owner.cap=false;assert(cast.Crit(&owner,&owner,1)==10);owner.cap=true;assert(cast.Crit(&owner,&owner,-1)==10);cast.info.cant=true;assert(cast.Crit(&owner,&owner,1)==10);cast.info.cant=false;cast.info.crit=false;assert(cast.Crit(&owner,&owner,1)==10);cast.info.crit=true;cast.info.DmgClass=0;assert(cast.Crit(&owner,&owner,1)==10);cast.info.DmgClass=1;assert(cast.Crit(&owner,&attacker,1)==10);
for(unsigned n=0;n<11;++n){cast={};owner={};owner.current=&cast;unsigned damage=100,type=0,school=1;Unit*source=&attacker;if(n==0)damage=0;if(n==1)source=&owner;if(n==2)source=nullptr;if(n==3)owner.area=false;if(n==4)owner.cap=false;if(n==5)type=2;if(n==6)school=4;if(n==7)cast.triggered=true;if(n==8)cast.state=2;if(n==9)cast.info.area=true;if(n==10)cast.info.positive=true;MarkArea52SoulLeechCast(source,&owner,damage,type,school);assert(cast.value==0);}
owner={};cast={};owner.current=&cast;cast.info.family=8;MarkArea52SoulLeechCast(&attacker,&owner,100,0,1);assert(cast.value==0);manager.rows[686]={};owner.origins={686};MarkArea52SoulLeechCast(&attacker,&owner,100,0,1);assert(cast.value==30);Spell next;owner.current=&next;assert(next.Crit(&owner,&owner,1)==10);owner.current=nullptr;MarkArea52SoulLeechCast(&attacker,&owner,100,0,1);}
'''.replace('@MARK@',mark).replace('@CRIT@',crit)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS production SoulLeech samecast marking+critfragment:directphysicalhit,highesttalent,preparinguntriggered/negative/singletarget,authorizedreplacementorigin,repeatnotstacked,cancel/newcastnolossleak,heal/cantcrit/noncapable/othercasterexcluded.')
