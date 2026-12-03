from pathlib import Path
import subprocess,tempfile,json
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Entities/Unit/StatSystem.cpp').read_text();a=s.index('void Player::UpdateManaRegen()');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
rows=json.loads(Path(__file__).with_name('rank-chains.json').read_text());shield=next(x['chain'] for x in rows if x['name']=='Water Shield');armor=next(x['chain'][0]['data']['record'] for x in rows if x['name']=='Mage Armor');assert armor[96]==134;amount=armor[81]+1
cases=''.join('Check('+str(x['data']['record'][81]+1)+');' for x in shield)
drinks=[x for x in json.loads(Path(__file__).with_name('item-use-records.json').read_text()) if x['spell'] in {430,431,432,1133,1135,1137,22734,34291,27089}]
assert len(drinks)==9
cases+=''.join('Check('+str(x['record'][81]+1)+');' for x in drinks)
spring=[x for x in json.loads(Path(__file__).with_name('group-aura-records.json').read_text()) if x['spell'] in {5677,10491,10493,10494,25569,58775,58776,58777}]
assert len(spring)==8 and all(x['record'][95]==85 for x in spring)
cases+=''.join('Check('+str(x['record'][80]+1)+');' for x in spring)
code=r'''
#include <cassert>
#include <cmath>
#include <cstdint>
#include <vector>
using int32=std::int32_t;using Stats=int;
constexpr int SPELL_AURA_PREVENT_REGENERATE_POWER=1,POWER_MANA=0,UNIT_FIELD_POWER_REGEN_INTERRUPTED_FLAT_MODIFIER=0,UNIT_FIELD_POWER_REGEN_FLAT_MODIFIER=1,STAT_INTELLECT=3,SPELL_AURA_MOD_POWER_REGEN_PERCENT=21,SPELL_AURA_MOD_POWER_REGEN=85,SPELL_AURA_MOD_MANA_REGEN_FROM_STAT=219,SPELL_AURA_MOD_MANA_REGEN_INTERRUPT=134;
template<class T>int AsUnderlyingType(T n){return int(n);}template<class T,class V>auto CalculatePct(T a,V b){return a*b/100;}
struct AuraEffect{int GetMiscValue()const{return 3;}int GetAmount()const{return 0;}};using AuraEffectList=std::vector<AuraEffect const*>;
struct Player{bool prevented=false;int interrupt=@ARMOR@,flat=0,m_baseManaRegen=0;float fields[2]={};AuraEffectList empty;
 bool HasAuraTypeWithMiscvalue(int,int){return prevented;}void SetStatFloatValue(int field,float value){fields[field]=value;}float GetStat(int){return 100;}float OCTRegenMPPerSpirit(){return 10;}float GetTotalAuraMultiplierByMiscValue(int,int){return 1;}int GetTotalAuraModifierByMiscValue(int,int){return flat;}AuraEffectList const& GetAuraEffectsByType(int){return empty;}int GetTotalAuraModifier(int){return interrupt;}void UpdateManaRegen();};
struct Scripts{bool allowed=true;bool OnPlayerCanRegenerate(Player*,int){return allowed;}}scripts;auto*sScriptMgr=&scripts;
@FUNC@
void Check(int mp5){Player p;p.flat=mp5;p.UpdateManaRegen();assert(std::abs(p.fields[0]-(mp5/5.f+@ARMOR@))<.0001f);assert(std::abs(p.fields[1]-(mp5/5.f+100))<.0001f);p.interrupt=0;p.UpdateManaRegen();assert(std::abs(p.fields[0]-mp5/5.f)<.0001f);p.interrupt=150;p.UpdateManaRegen();assert(std::abs(p.fields[0]-(mp5/5.f+100))<.0001f);p.prevented=true;p.UpdateManaRegen();assert(p.fields[0]==0&&p.fields[1]==0);p.prevented=false;scripts.allowed=false;p.UpdateManaRegen();assert(p.fields[0]==0&&p.fields[1]==0);scripts.allowed=true;}
int main(){@CASES@}
'''.replace('@ARMOR@',str(amount)).replace('@FUNC@',s[a:b]).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print(f'PASS full native UpdateManaRegen: MageArmor{amount}% casting spirit regen plus all9 WaterShield flatMP5 values, unlearn effect baseline,100%cap and disabledregen. Aura aggregation and base Spirit coefficient inputs explicit adapters; damage reduction/WaterShield proc mana separate.')
