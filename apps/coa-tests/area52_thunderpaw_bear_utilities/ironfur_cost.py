from pathlib import Path
import json,re,subprocess,tempfile
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
raw=json.loads((here/'ironfur-cost-records.json').read_text());assert raw['760100']['fields'][42]==400
for id,index in [('58923',1),('984311',0)]:
 r=raw[id]['fields'];assert r[95+index]==108 and r[110+index]==14 and r[80+index]-2**32+r[74+index]==-50

def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();part=player[player.index('void Player::ApplyTargetedSpellModTrackingDamage('):];a=part.index('    if (op == SPELLMOD_CASTING_TIME || op == SPELLMOD_DURATION)');end=part[a:part.index('\n}',a)]
engine=(here.parent/'area52_carnage_talents/harness.cpp').read_text();engine=engine[:engine.index('int main(){')];engine='\n'.join(line for line in engine.splitlines()if not line.startswith('#include'))
engine=engine.replace('@LAMBDA@',block(part,'auto calculateSpellMod =')+';').replace('@END@','\n{\n'+end+'\n}\n')
locust=(root/'src/server/coa/Area52Locust.inc').read_text();engine=engine.replace('@ACTIVE@',block(locust,'bool Active(')).replace('@TOXIC@',block(locust,'bool Area52ToxicAmmoApplies('))
engine='namespace NativeCostMods{'+engine+'''inline Player engine;float Cost(unsigned mask,float base){switch(mask){case0:return engine.calc(14,base,{});case1:return engine.calc(14,base,{{108,-50,58923,14}});case2:return engine.calc(14,base,{{108,-50,984311,14}});default:return engine.calc(14,base,{{108,-50,58923,14},{108,-50,984311,14}});}}}'''.replace('case0:','case 0:').replace('case1:','case 1:').replace('case2:','case 2:')
source=(here/'power_cost.py').read_text();code=source[source.index("code=r'''")+9:source.index("'''.replace('@FUNCTION@'")]
code=code.replace('#include <vector>','#include <vector>\n#include <set>\n#include <cmath>\n#include <initializer_list>')
code=code.replace('SPELLMOD_COST=1,','SPELLMOD_COST=14,').replace('struct SpellInfo;struct Spell{',engine+'\nstruct SpellInfo;struct Spell{',1)
code=code.replace('struct Player;struct Unit{','struct Player;struct Unit{bool useMods=false;unsigned combination=0;')
code=code.replace('Player* GetSpellModOwner()const{return nullptr;}','Player* GetSpellModOwner()const;')
code=code.replace('struct Player:Unit{void ApplySpellMod(uint32,int,int32&,Spell*){}};','struct Player:Unit{void ApplySpellMod(uint32 id,int op,int32&value,Spell*){assert(id==760100&&op==14);value=int32(NativeCostMods::Cost(combination,float(value)));}};Player* Unit::GetSpellModOwner()const{return useMods?const_cast<Player*>(static_cast<Player const*>(this)):nullptr;}')
code=code.replace('int GetMiscValueB()const{return 0;}};','int GetMiscValueB()const{return 0;}int GetAuraType()const{return 72;}unsigned GetId()const{return 0;}};',1)
old='namespace AscensionMysticEnchant{float NonstackingCostCorrection(Unit const*,int){return 0;}}'
replacement='constexpr unsigned SPELL_AURA_MOD_POWER_COST_SCHOOL_PCT=72;namespace AscensionMysticEnchant{inline bool Active=true;struct Cache{std::set<unsigned>BySpell{};}Data;'+block((root/'src/server/coa/AscensionMysticEnchant.cpp').read_text(),'float NonstackingCostCorrection(')+'}'
assert old in code;code=code.replace(old,replacement,1)
sp=(root/'src/server/game/Spells/SpellInfo.cpp').read_text();code=code.replace('@FUNCTION@',block(sp,'int32 SpellInfo::CalcPowerCost('))
main='''int main(){Player p;p.useMods=true;SpellInfo info;info.Id=760100;info.SpellFamilyName=7;info.PowerType=1;info.ManaCost=400;for(unsigned repeat=0;repeat<3;++repeat)for(auto [mask,expected]:std::vector<std::pair<unsigned,int>>{{0,400},{1,200},{2,200},{3,0},{1,200},{3,0},{2,200},{0,400}}){p.combination=mask;assert(info.CalcPowerCost(&p,1,nullptr)==expected);}p.combination=3;p.flat=-1000;assert(info.CalcPowerCost(&p,1,nullptr)==0);}'''
code=code.replace('int main(){@CASES@}',main)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Player COST lambda/finalizer nestedinside complete native CalcPowerCost for actual Ironfur400rageunits:58923-50→200,984311-50→200,both→0,either removal→200,bothremoved→400, repeated andnegativeclamp. Actual NonstackingCostCorrection executesneutral no84561/84562 branch; modifier eligibility/lifecycle andnamedclient transport separatelyqualified. Spellmodstorage andotherstats are explicitAPIadapters; arithmetic isproduction source, notsynthetic formula.')
