from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/scripts/Spells/spell_dk.cpp').read_text()
def block(text,key):
 a=text.index(key);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
proc=s[s.index('class spell_dk_improved_blood_presence_triggered'):];presence=s[s.index('class spell_dk_presence'):]
records=json.loads(Path(__file__).with_name('blood-presence-records.json').read_text());r=records['63611'];setup=''
for j in range(3):setup+='manager.info.Effects['+str(j)+'].ApplyAuraName='+str(r[95+j])+';'
signed=lambda n:n-2**32 if n>=2**31 else n
slot=next(j for j in range(3) if r[71+j]==6 and r[95+j]==42);amount=signed(r[80+slot])+signed(r[74+slot])
code=r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <set>
using uint8=std::uint8_t;using int32=int;using uint32=unsigned;using AuraEffectHandleModes=int;
enum SpellValueMod{SPELLVALUE_BASE_POINT0=0,SPELLVALUE_BASE_POINT1=1};constexpr unsigned MAX_SPELL_EFFECTS=3,SPELL_AURA_PROC_TRIGGER_SPELL=42,EFFECT_0=0,SPELL_DK_BLOOD_PRESENCE=48266,SPELL_DK_IMPROVED_BLOOD_PRESENCE_R1=50365,SPELL_DK_IMPROVED_BLOOD_PRESENCE_TRIGGERED=63611,SPELL_DK_IMPROVED_BLOOD_PRESENCE_HEAL=50475,SPELL_DK_IMPROVED_UNHOLY_PRESENCE_TRIGGERED=63612,SPELL_DK_FROST_PRESENCE_TRIGGERED=61261,SPELL_DK_UNHOLY_PRESENCE_TRIGGERED=49772;constexpr int BLOOD_PRESENCE_HEAL_MAX_HEALTH_PCT=5;
template<class A,class B>int CalculatePct(A a,B b){return int(a*b/100);}
struct AuraEffect{int amount;int GetAmount()const{return amount;}};
struct Unit{bool player=true,area=true;unsigned maxhealth=1000,casts=0,last=0;int amount=0;std::set<unsigned>auras;AuraEffect*talent=nullptr;Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}unsigned CountPctFromMaxHealth(unsigned p){return maxhealth*p/100;}void CastCustomSpell(unsigned id,SpellValueMod,int n,Unit*,bool,void*,AuraEffect const*){++casts;last=id;amount=n;}void CastSpell(Unit*,unsigned id,bool){++casts;last=id;auras.insert(id);}AuraEffect const*GetAuraEffectOfRankedSpell(unsigned,unsigned){return talent;}bool HasAura(unsigned id){return auras.contains(id);}void RemoveAura(unsigned id){auras.erase(id);}};
namespace AscensionFreePick{bool Applies(Unit*p){return p&&p->area;}}
struct DamageInfo{unsigned damage=100;unsigned GetDamage(){return damage;}};struct ProcEventInfo{Unit*actor;DamageInfo*damage;Unit*GetActor(){return actor;}DamageInfo*GetDamageInfo(){return damage;}};
struct SpellInfo{struct Effect{unsigned ApplyAuraName=0;}Effects[3];};struct Manager{SpellInfo info;bool present=true;SpellInfo const*GetSpellInfo(unsigned){return present?&info:nullptr;}}manager;auto*sSpellMgr=&manager;
@MOD@
struct Proc{unsigned prevented=0;void PreventDefaultAction(){++prevented;}@CHECK@ @PROC@};struct Presence{Unit*target;unsigned id=48266;Unit*GetTarget(){return target;}unsigned GetId(){return id;}@APPLY@ @REMOVE@};
int main(){@SETUP@ assert(ImprovedBloodPresenceAmountMod()==SpellValueMod(@SLOT@));Unit owner;AuraEffect effect{@AMOUNT@};DamageInfo damage{200000};ProcEventInfo event{&owner,&damage};Proc p;assert(p.CheckProc(event));p.HandleProc(&effect,event);assert(owner.last==50475&&owner.amount==200000*@AMOUNT@/100&&owner.amount>50);owner.area=false;p.HandleProc(&effect,event);assert(owner.amount==50);damage.damage=100;p.HandleProc(&effect,event);assert(owner.amount==@AMOUNT@);owner.player=false;assert(!p.CheckProc(event));owner.player=true;unsigned calls=owner.casts;event.damage=nullptr;p.HandleProc(&effect,event);assert(owner.casts==calls);owner.area=true;Presence presence{&owner};presence.HandleImprovedBloodPresence(&effect,1);assert(owner.HasAura(63611));presence.id=48263;owner.talent=&effect;calls=owner.casts;presence.HandleImprovedBloodPresence(&effect,1);assert(owner.casts==calls);owner.auras={63611,63612,61261,49772};presence.HandleEffectRemove(&effect,1);assert(owner.auras.empty());presence.HandleImprovedBloodPresence(&effect,1);assert(owner.last==63611&&owner.amount==@AMOUNT@);manager.present=false;assert(ImprovedBloodPresenceAmountMod()==SPELLVALUE_BASE_POINT1);}
"""
for key,val in [('MOD',block(s,'SpellValueMod ImprovedBloodPresenceAmountMod()')),('CHECK',block(proc,'bool CheckProc(')),('PROC',block(proc,'void HandleProc(')),('APPLY',block(presence,'void HandleImprovedBloodPresence(')),('REMOVE',block(presence,'void HandleEffectRemove(')),('SETUP',setup),('SLOT',str(slot)),('AMOUNT',str(amount))]:code=code.replace('@'+key+'@',val)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Blood Presence native amount-slot selection, player gate, Area52 uncapped damage-percent heal and stock5percentHPcap isolation, null damage, helper apply/duplicate prevention/removal and retained talent routing. CloudDBC helper aura slot+amount used; hit/proc eligibility, heal delivery and exclusivity remain separate.')
