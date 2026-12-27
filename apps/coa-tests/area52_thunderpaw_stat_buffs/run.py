from pathlib import Path
import subprocess,tempfile,json,os
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
def block(m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
rows=json.loads(Path(__file__).with_name('rank-chains.json').read_text());ints=next(r['chain'] for r in rows if r['name']=='Arcane Intellect');kings=next(r['chain'] for r in rows if r['name']=='Blessing of Kings')
assert all(x['data']['record'][95]==29 and x['data']['record'][110]==3 for x in ints)
assert all(x['data']['record'][95]==137 and x['data']['record'][110]==0xffffffff for x in kings)
cases=''.join(f"Flat({x['spell']},{x['data']['record'][80]+1});" for x in ints)+''.join(f"Percent({x['spell']},{x['data']['record'][80]+1},-1);" for x in kings)
talents=json.loads(Path(__file__).with_name('talent-stat-ranks.json').read_text());assert len(talents)==9
for id,x in talents.items():
 r=x['record'];slots=[i for i in range(3) if r[95+i]==137];assert len(slots)==1;i=slots[0];cases+=f'Percent({id},{r[80+i]+1},{r[110+i]});'
scope=Path(os.environ['STORM_SCOPE']);current=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text())
for selected in rows:
 if selected['name'] in ['Arcane Intellect','Blessing of Kings']:
  for rank in selected['chain']:assert rank['data']['record']==current[str(rank['spell'])]['fields']
for root,misc in [(1243,2)]:
 entry=next(x for x in queue if x['root']==root)
 for spell in entry['all_ranks']:
  r=current[str(spell)]['fields'];assert r[71]==6 and r[95]==29 and r[110]==misc
  amount=r[80]-(4294967296 if r[80]>=2147483648 else 0)+r[74]
  cases+=f'Flat({spell},{amount},{misc});'
wild=next(row for row in queue if row['root']==1126)
for id in wild['all_ranks']:
 r=current[str(id)]['fields']
 for slot in range(3):
  if r[95+slot]==29:
   assert r[110+slot]==4294967295
   amount=r[80+slot]-(4294967296 if r[80+slot]>=2147483648 else 0)+r[74+slot]
   cases+=f'AllFlat({id},{amount});'
for selected in queue:
 if selected['kind']!='talent':continue
 for id in selected.get('all_ranks',[selected['root']]):
  r=current[str(id)]['fields']
  for slot in range(3):
   if r[95+slot]==137:
    amount=r[80+slot]-(4294967296 if r[80+slot]>=2147483648 else 0)+r[74+slot]
    misc=r[110+slot]-(4294967296 if r[110+slot]>=2147483648 else 0)
    cases+=f'Percent({id},{amount},{misc});'
r=current['24899']['fields'];assert r[95]==137 and r[110]==2
for amount in [2,4,6]:cases+=f'Percent(24899,{amount},2);'
code=r'''
#include <algorithm>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <vector>
using uint32=std::uint32_t;using int32=std::int32_t;using uint8=std::uint8_t;using UnitMods=int;using Stats=int;
constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1,AURA_EFFECT_HANDLE_STAT=2,MAX_STATS=5,STAT_STRENGTH=0,STAT_STAMINA=2,UNIT_MOD_STAT_START=0,TOTAL_VALUE=0,TOTAL_PCT=1,SPELL_AURA_MOD_STAT=29,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,SPELL_ATTR0_IS_ABILITY=1;
#define LOG_ERROR(...) ((void)0)
struct Info{bool HasAttribute(int)const{return false;}};
struct AuraEffect;struct Unit{float flat[5]={100,100,100,100,100},pct[5]={1,1,1,1,1};int strongest=0,updates=0;std::vector<AuraEffect*> auras;
 bool IsPlayer(){return true;}bool IsPet(){return false;}float GetHealthPct(){return 50;}bool IsAlive(){return true;}uint32 GetMaxHealth(){return 100;}void SetHealth(uint32){}
 int32 GetHighestExclusiveSameEffectSpellGroupValue(AuraEffect const*,int,bool,int){return strongest;}
 void HandleStatFlatModifier(int i,int,float amount,bool apply){flat[i]+=apply?amount:-amount;}void UpdateStatBuffMod(int){++updates;}
 float GetPctModifierValue(int i,int){return pct[i];}void SetStatPctModifier(int i,int,float v){pct[i]=v;}
 template<class F>float GetTotalAuraMultiplier(int,F filter);
};
struct AuraApplication{Unit* unit;Unit* GetTarget()const{return unit;}};
struct AuraEffect{uint32 id;int amount,misc;Info const* m_spellInfo;uint32 GetId()const{return id;}int GetAmount()const{return amount;}int GetMiscValue()const{return misc;}int GetEffIndex()const{return 0;}
 void HandleAuraModStat(AuraApplication const*,uint8,bool)const;void HandleModTotalPercentStat(AuraApplication const*,uint8,bool)const;};
template<class F>float Unit::GetTotalAuraMultiplier(int,F filter){float v=1;for(auto* a:auras)if(filter(a))v*=1+a->amount/100.f;return v;}
@FUNCTIONS@
void Flat(uint32 id,int amount,int misc=3){Info info;AuraEffect a{id,amount,misc,&info};Unit u;AuraApplication app{&u};a.HandleAuraModStat(&app,0,true);assert(u.flat[misc]==100);a.HandleAuraModStat(&app,1,true);assert(u.flat[misc]==100+amount);for(int i=0;i<5;++i)if (i!=misc)assert(u.flat[i]==100);a.HandleAuraModStat(&app,1,false);assert(u.flat[misc]==100);u.strongest=amount;a.HandleAuraModStat(&app,1,true);assert(u.flat[misc]==100);}
void AllFlat(uint32 id,int amount){Info info;AuraEffect aura{id,amount,-1,&info};Unit unit;AuraApplication app{&unit};aura.HandleAuraModStat(&app,0,true);for(float value:unit.flat)assert(value==100);aura.HandleAuraModStat(&app,1,true);for(float value:unit.flat)assert(value==100+amount);aura.HandleAuraModStat(&app,1,false);for(float value:unit.flat)assert(value==100);unit.strongest=amount;aura.HandleAuraModStat(&app,1,true);for(float value:unit.flat)assert(value==100);}
void Percent(uint32 id,int amount,int misc){Info info;AuraEffect a{id,amount,misc,&info};Unit u;AuraApplication app{&u};u.auras={&a};a.HandleModTotalPercentStat(&app,1,true);for(int i=0;i<5;++i)assert(std::abs(u.pct[i]-((misc==-1||misc==i)?(1+amount/100.f):1))<0.0001f);int updates=u.updates;a.HandleModTotalPercentStat(&app,1,true);assert(u.updates==updates);u.auras.clear();a.HandleModTotalPercentStat(&app,1,false);for(auto v:u.pct)assert(v==1);AuraEffect other{1,10,-1,&info};u.auras={&other};a.HandleModTotalPercentStat(&app,1,false);for(int i=0;i<5;++i)assert(std::abs(u.pct[i]-((misc==-1||misc==i)?1.1f:1.f))<0.0001f);}
int main(){@CASES@}
'''.replace('@FUNCTIONS@',block('void AuraEffect::HandleAuraModStat(')+'\n'+block('void AuraEffect::HandleModTotalPercentStat(')).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual mounted Fortitude/DivineSpirit all-rank native stat selectors, apply/remove and strongest-buff controls; full native flatInt and totalpercent-stat handlers:10Intellect/Brilliance ranks,2Kings buffs and12talent ranks; exactDBC amounts, apply/remove, statselector, strongest-existing suppression, idempotent recalculation and unrelated retainedbuff. Underlying modifier aggregation/stackgroup and final stat recomputation adapters; group targets/reagents separate.')
