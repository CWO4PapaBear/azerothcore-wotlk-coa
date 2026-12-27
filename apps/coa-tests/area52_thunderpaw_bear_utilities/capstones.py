from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
here=Path(__file__).resolve().parent
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_priest.cpp').read_text();p=s[s.index('class spell_pri_vampiric_embrace'):]
d=(root/'src/server/scripts/Spells/spell_druid.cpp').read_text();survival=d[d.index('class spell_dru_survival_instincts :'):];aura=d[d.index('class spell_dru_survival_instincts_aura'):];berserk=d[d.index('class spell_dru_berserk'):]
code=r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <climits>
#include <set>
#include <vector>
using uint64=uint64_t;using uint32=unsigned;using int32=int;using AuraEffectHandleModes=int;using SpellCastResult=int;
constexpr unsigned SPELL_PRIEST_VAMPIRIC_EMBRACE_HEAL=15290,SPELL_DRUID_SURVIVAL_INSTINCTS=50322,SPELL_FAILED_ONLY_SHAPESHIFT=1,SPELL_CAST_OK=0,SPELLFAMILY_PRIEST=6,SPELL_SCHOOL_MASK_SHADOW=32,PROC_FLAG_DONE_PERIODIC=16,MECHANIC_BLEED=15;
struct Unit{bool area=true,player=true,feral=true,grant=false;unsigned health=1000,casts=0,last=0;int party=0,self=0;std::set<unsigned>auras;std::vector<unsigned>removed,cooldowns;unsigned GetGUID(){return 1;}Unit*GetAura(unsigned id,unsigned caster){return caster==1&&auras.contains(id)?this:nullptr;}Unit*ToPlayer(){return player?this:nullptr;}bool IsPlayer(){return player;}bool IsInFeralForm(){return feral;}unsigned GetMaxHealth(){return health;}int CountPctFromMaxHealth(int n){return health*n/100;}void CastCustomSpell(Unit*,unsigned id,int*p,int*s,void*,bool,void* =nullptr,void const* =nullptr){++casts;last=id;party=p?*p:0;self=s?*s:0;auras.insert(id);}void RemoveAurasDueToSpell(unsigned id){removed.push_back(id);auras.erase(id);}void RemoveSpellCooldown(unsigned id,bool){cooldowns.push_back(id);}};
using Player=Unit;namespace AscensionMysticEnchant{bool GrantsActive(Unit*u,unsigned id){return u&&id==84471&&u->grant;}}
namespace AscensionFreePick{bool Applies(Unit*u){return u&&u->area;}}
struct AuraEffect{int amount=10;int GetAmount()const{return amount;}};
struct flag96{unsigned words[3];flag96(unsigned a=0,unsigned b=0,unsigned c=0):words{a,b,c}{}unsigned&operator[](unsigned i){return words[i];}unsigned operator[](unsigned i)const{return words[i];}explicit operator bool()const{return words[0]||words[1]||words[2];}bool operator&(flag96 const&r)const{return (words[0]&r.words[0])||(words[1]&r.words[1])||(words[2]&r.words[2]);}};
struct SpellInfo{uint32 SpellFamilyName=6;flag96 SpellFamilyFlags{16,0,0};uint64 mechanics=0;bool IsAffected(uint32,flag96 const&)const;uint64 GetAllEffectsMechanicMask()const{return mechanics;}};@AFFECTED@
struct DamageInfo{unsigned damage=1000,school=32;unsigned GetDamage()const{return damage;}unsigned GetSchoolMask()const{return school;}};
struct ProcEventInfo{SpellInfo*info;DamageInfo*damage;Unit*actor=nullptr;unsigned type=0;SpellInfo const*GetSpellInfo(){return info;}DamageInfo*GetDamageInfo(){return damage;}Unit*GetActor(){return actor;}unsigned GetTypeMask(){return type;}};
struct Embrace{Unit*owner;unsigned prevented=0,caster=1;unsigned GetCasterGUID(){return caster;}Unit*GetTarget(){return owner;}void PreventDefaultAction(){++prevented;}@CHECK@ @HEAL@};
struct Survival{Unit*owner;Unit*GetCaster(){return owner;}Unit*GetTarget(){return owner;}@CAST@};
struct SurvivalAura{Unit*owner;Unit*GetTarget(){return owner;}@APPLY@ @REMOVE@};
struct Berserk{Unit*owner;Unit*GetCaster(){return owner;}@BERSERK@};
int main(){Unit u;AuraEffect effect;SpellInfo info;DamageInfo damage;ProcEventInfo event{&info,&damage,&u};Embrace e{&u};assert(e.CheckProc(event));event.actor=nullptr;assert(!e.CheckProc(event));event.actor=&u;damage.school=1;assert(!e.CheckProc(event));info.mechanics=uint64(1)<<15;event.type=16;u.auras.insert(84471);u.grant=true;assert(e.CheckProc(event));e.caster=2;assert(!e.CheckProc(event));e.caster=1;u.grant=false;assert(!e.CheckProc(event));u.auras.erase(84471);info.mechanics=0;event.type=0;damage.school=32;e.HandleProc(&effect,event);assert(u.last==15290&&u.self==50&&u.party==20);damage.damage=100000;e.HandleProc(&effect,event);assert(u.self==50&&u.party==50);damage.damage=1;e.HandleProc(&effect,event);assert(u.self==0&&u.party==0);effect.amount=-5;e.HandleProc(&effect,event);assert(u.self==0&&u.party==0);effect.amount=10;damage.damage=100000;u.area=false;e.HandleProc(&effect,event);assert(u.self==10000&&u.party==2000);u.area=true;info.SpellFamilyFlags[1]=0x80000;assert(!e.CheckProc(event));info.SpellFamilyFlags[1]=0;event.info=nullptr;assert(!e.CheckProc(event));unsigned casts=u.casts;event.damage=nullptr;e.HandleProc(&effect,event);assert(u.casts==casts);event.damage=&damage;damage.damage=0;e.HandleProc(&effect,event);assert(u.casts==casts);
Survival s{&u};assert(s.CheckCast()==0);u.feral=false;assert(s.CheckCast()==1);SurvivalAura a{&u};effect.amount=20;a.AfterApply(&effect,1);assert(u.last==50322&&u.party==200&&u.auras.contains(50322));a.AfterRemove(&effect,1);assert(!u.auras.contains(50322));a.AfterApply(&effect,1);assert(u.party==200);a.AfterRemove(&effect,1);
Berserk b{&u};b.HandleAfterCast();assert(u.removed.size()>=6&&u.cooldowns.size()==6);for(unsigned id:{5217u,6793u,9845u,9846u,50212u,50213u})assert(std::find(u.removed.begin(),u.removed.end(),id)!=u.removed.end());for(unsigned id:{33878u,33986u,33987u,48563u,48564u})assert(std::find(u.cooldowns.begin(),u.cooldowns.end(),id)!=u.cooldowns.end());u.player=false;auto n=u.cooldowns.size();b.HandleAfterCast();assert(u.cooldowns.size()==n);
}
'''
for k,v in [('CHECK',block(p,'bool CheckProc(')),('AFFECTED',block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected(uint32 familyName, flag96 const& familyFlags) const')),('HEAL',block(p,'void HandleProc(')),('CAST',block(survival,'SpellCastResult CheckCast(')),('APPLY',block(aura,'void AfterApply(')),('REMOVE',block(aura,'void AfterRemove(')),('BERSERK',block(berserk,'void HandleAfterCast('))]:code=code.replace('@'+k+'@',v)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS extracted VampiricEmbrace CheckProc/HandleProc: positive/null/MindSear/zero/negative/rounding/high damage self+party independent5percent cap and stock realm. Survival native form gate and health-helper apply/remove/relearn. Berserk actual AfterCast all TigerFury removal and Mangle rank cooldown clears, nonplayer guard. SQL proc school/family targeting, actual heal delivery, stat application, cooldown admission and doubled absorb are separate gates.')
