from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/scripts/Spells/spell_druid.cpp').read_text();s=s[s.index('class spell_dru_leader_of_the_pack'):];records=json.loads(Path(__file__).with_name('records.json').read_text());assert records['24932']['fields'][81]==4294967295
code=r'''
#include <cassert>
#include <initializer_list>
using int32=int;using uint32=unsigned;constexpr unsigned SPELL_DRUID_LEADER_OF_THE_PACK_HEAL=34299,SPELL_DRUID_LEADER_OF_THE_PACK_MANA=68285,SPELLVALUE_BASE_POINT0=0,POWER_MANA=0,IN_MILLISECONDS=1000;
template<class T>unsigned CalculatePct(T v,int p){return unsigned(v*p/100);}
struct AuraEffect{int amount=0;unsigned caster=1;int GetAmount()const{return amount;}unsigned GetCasterGUID()const{return caster;}};struct ProcEventInfo{};
struct Unit{bool player=true,cooldown=false;unsigned guid=1,health=10000,mana=5000,heals=0,lastHeal=0,energizes=0,lastMana=0,cdAdds=0,cdMs=0;bool IsPlayer(){return player;}Unit*ToPlayer(){return player?this:nullptr;}bool HasSpellCooldown(unsigned id){assert(id==34299);return cooldown;}unsigned CountPctFromMaxHealth(int n){return health*n/100;}void CastCustomSpell(unsigned id,unsigned key,int bp,Unit*t,bool trigger,void*,AuraEffect const*){assert(id==34299&&key==0&&t==this&&trigger);++heals;lastHeal=bp;}void AddSpellCooldown(unsigned id,unsigned item,unsigned ms){assert(id==34299&&!item);++cdAdds;cdMs=ms;cooldown=true;}unsigned GetGUID(){return guid;}unsigned GetMaxPower(unsigned p){assert(p==0);return mana;}void EnergizeBySpell(Unit*t,unsigned id,unsigned n,unsigned p){assert(t==this&&id==68285&&!p);++energizes;lastMana=n;}};
struct Script{Unit*target;unsigned prevents=0;Unit*GetTarget(){return target;}void PreventDefaultAction(){++prevents;}@METHOD@};
int main(){ProcEventInfo event;for(bool player:{false,true})for(unsigned caster:{1u,99u})for(int amount:{-1,0,2,4}){Unit u;u.player=player;AuraEffect aura{amount,caster};Script script{&u};script.HandleProc(&aura,event);if(amount<=0){assert(!u.heals&&!u.energizes&&!u.cdAdds);continue;}assert(u.heals==1&&u.lastHeal==unsigned(amount*100)&&u.cdAdds==unsigned(player));assert(u.energizes==unsigned(caster==1));if(caster==1)assert(u.lastMana==unsigned(amount*100));if(player){assert(u.cdMs==6000);script.HandleProc(&aura,event);assert(u.heals==1);u.cooldown=false;script.HandleProc(&aura,event);assert(u.heals==2);}assert(script.prevents>=1);}}
'''.replace('@METHOD@',block(s,'void HandleProc('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual bound24932 Leader HandleProc: baseCloudE1zero gives noheal/mana, positiveamounts healthpercent andselfcastermana2x, partycaster noMana,6sPlayerICD/reentry/removal boundary,NPCpreserved,defaultactionprevented. DBscript/proc binding andnativecallbackregistration traced; crit admission/native energize/healthdelivery/cooldownclock are separate API boundaries, not claimed bycallback receipt.')
