#include <algorithm>
#include <cassert>
#include <map>
#include <cstdint>
using SpellEffIndex=unsigned;using uint8=unsigned char;using uint32=unsigned;using uint64=uint64_t;using int32=int;using int64=int64_t;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1,UNIT_STATE_ISOLATED=1,POWER_MANA=0,SPELL_ATTR7_ONLY_IN_SPELLBOOK_UNTIL_LEARNED=1;
struct Info{unsigned Id=0,MaxLevel=0,BaseLevel=1,SpellLevel=1;bool book=false;bool HasAttribute(unsigned)const{return book;}};
struct Unit{unsigned level=1,combo=0,baseMana=400,maxMana=2000,mana=0;bool alive=true,isolated=false,manaActive=true;mutable unsigned modifiedIndex=99;unsigned GetLevel()const{return level;}unsigned GetComboPoints()const{return combo;}float ApplyEffectModifiers(Info const*,unsigned i,float v)const{modifiedIndex=i;return v;}bool IsAlive(){return alive;}bool HasUnitState(int){return isolated;}bool IsPlayer(){return true;}bool HasActivePowerType(int){return manaActive;}unsigned GetCreateMana(){return baseMana;}void SendSpellDamageImmune(Unit*,unsigned){}void EnergizeBySpell(Unit*t,unsigned,unsigned gain,unsigned){t->mana=std::min(t->maxMana,t->mana+gain);}};
struct Scripts{void ModifySpellEffectBaseValue(Unit const*,Info const*,unsigned,float&){}}scripts;Scripts*sScriptMgr=&scripts;
int irand(int a,int){return a;}
struct SpellEffectInfo{float RealPointsPerLevel=0,PointsPerComboPoint=0;int BasePoints=0,DieSides=1;unsigned EffectIndex=0;Info const*_spellInfo;int CalcValue(Unit const*,int const*,Unit const*)const;};
@CALC@
unsigned CalculatePct(unsigned base,int pct){return base*pct/100;}
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget,*m_caster;Info*m_spellInfo;int damage=25;Info*GetSpellInfo(){return m_spellInfo;}void EffectAscensionRestoreBaseManaPct(unsigned);};
@MANA@
struct Player{std::map<unsigned,unsigned>cooldowns;unsigned GetSpellCooldownDelay(unsigned id){return cooldowns[id];}void ModifySpellCooldown(unsigned id,int d){cooldowns[id]+=d;}};
void ResetAscensionCooldown(Player*p,unsigned id,bool){p->cooldowns[id]=0;}
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id;}unsigned GetNextSpellInChain(unsigned id){return id==53209?900001:0;}}mgr;Manager*sSpellMgr=&mgr;
@RANK@
@CHAIN@
int main(){Info info;Unit player;SpellEffectInfo tick{.55f,0,0,1,1,&info},burst{5.7f,0,0,1,0,&info};for(unsigned level=1;level<=80;++level){player.level=level;assert(tick.CalcValue(&player,nullptr,nullptr)==1+int((level-1)*.55f));assert(player.modifiedIndex==1);assert(burst.CalcValue(&player,nullptr,nullptr)==1+int((level-1)*5.7f));assert(player.modifiedIndex==0);}player.level=0;assert(tick.CalcValue(&player,nullptr,nullptr)==1);info.MaxLevel=60;player.level=80;assert(tick.CalcValue(&player,nullptr,nullptr)==33);info.MaxLevel=0;player.level=1;int custom=20;assert(tick.CalcValue(&player,&custom,nullptr)==21);
Info toxicInfo;toxicInfo.Id=984674;toxicInfo.BaseLevel=20;toxicInfo.SpellLevel=20;toxicInfo.MaxLevel=0;SpellEffectInfo toxic{2.0f,0,7,1,0,&toxicInfo};for(unsigned level=1;level<=80;++level){player.level=level;assert(toxic.CalcValue(&player,nullptr,nullptr)==8+2*int(level>20?level-20:0));assert(player.modifiedIndex==0);}
Spell mana{1,&player,&player,&info,25};mana.EffectAscensionRestoreBaseManaPct(0);assert(player.mana==100);player.maxMana=4000;mana.EffectAscensionRestoreBaseManaPct(0);assert(player.mana==200);player.manaActive=false;mana.EffectAscensionRestoreBaseManaPct(0);assert(player.mana==200);player.manaActive=true;player.isolated=true;mana.EffectAscensionRestoreBaseManaPct(0);assert(player.mana==200);player.isolated=false;player.alive=false;mana.EffectAscensionRestoreBaseManaPct(0);assert(player.mana==200);
Player p;for(unsigned n:{0u,1u,3999u,4000u,4001u,20000u}){p.cooldowns[979114]=n;ModifyAscensionCooldown(&p,979114,-4000,false);assert(p.cooldowns[979114]==(n>4000?n-4000:0));}p.cooldowns={{53209,45000},{900001,12000}};ModifyAscensionCooldown(&p,53209,0,false);assert(p.cooldowns[53209]==0&&p.cooldowns[900001]==0);p.cooldowns[53209]=1500;ModifyAscensionCooldown(&p,53209,-2000,false);assert(p.cooldowns[53209]==0);}
