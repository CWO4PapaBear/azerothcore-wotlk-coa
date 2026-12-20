from pathlib import Path
import subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/game/Spells/Spell.cpp').read_text()
t=(R/'src/server/coa/AscensionTaming.cpp').read_text()
code=r'''
#include <cassert>
#include <cstdint>
#include <list>
#include <algorithm>
using uint8=std::uint8_t;using uint32=std::uint32_t;
enum{MAX_SPELL_EFFECTS=3,EFFECT_0=0,EFFECT_2=2,SPELL_EFFECT_APPLY_AURA=6,SPELLMOD_RANGE=1,SPELL_MISS_NONE=0,SPELL_ATTR1_TRACK_TARGET_IN_CHANNEL=1};
struct Player;struct Spell;
struct AuraApplication{uint8 mask=7;uint8 GetEffectMask(){return mask;}};
struct Unit{int guid=1,removed=0;bool alive=true,area=true,player=false,inRange=true,present=true;Unit* victim=nullptr;AuraApplication app;virtual ~Unit()=default;Player const* ToPlayer()const;bool IsAlive()const{return alive;}Unit* GetVictim()const{return victim;}Player* GetSpellModOwner(){return nullptr;}int GetGUID(){return guid;}AuraApplication* GetAuraApplication(uint32,int){return present?&app:nullptr;}void RemoveAura(AuraApplication*){present=false;++removed;}bool IsWithinDistInMap(Unit*,float){return inRange;}bool IsPlayer(){return player;}void UpdateOrientation(float){}float GetAngle(Unit*){return 0;}};
struct Player:Unit{Player(){player=true;}void ApplySpellMod(uint32,int,float&,Spell*){}};
Player const* Unit::ToPlayer()const{return player?static_cast<Player const*>(this):nullptr;}
namespace AscensionFreePick{bool Applies(Player const* p){return p&&p->area;}}
namespace AscensionTaming{
@IS@
@ATTENTION@
}
Unit* enemy=nullptr;
namespace ObjectAccessor{Unit* GetUnit(Unit&,int id){return enemy&&enemy->guid==id?enemy:nullptr;}}
struct Effect{int Effect=6;void* RadiusEntry=nullptr;float CalcRadius(void*,void*){return 30;}};
struct Info{uint32 Id=891;struct Effect Effects[3];float GetMaxRange(bool){return 30;}bool IsPositive(){return false;}bool HasAttribute(int){return false;}};
struct TargetInfo{int missCondition=0;uint8 effectMask=0;int targetGUID=0;};
struct Spell{uint8 m_channelTargetEffectMask=7;Info* m_spellInfo;Unit* m_caster;int m_originalCasterGUID=1;std::list<TargetInfo> m_UniqueTargetInfo;bool IsValidDeadOrAliveTarget(Unit* u){return u->alive;}bool UpdateChanneledTargetList();};
@UPDATE@
int main(){for(uint32 id:{891u,899u,91606u,93569u})for(int mode=0;mode<6;++mode){Player p;Unit target,other;target.guid=2;target.victim=&p;target.app.mask=1;p.app.mask=6;enemy=&target;Info info;info.Id=id;Spell s;s.m_spellInfo=&info;s.m_caster=&p;s.m_UniqueTargetInfo={{0,1,2},{0,6,1}};
 if(mode==1)target.victim=&other;if(mode==2)target.alive=false;if(mode==3)p.inRange=false;if(mode==4)target.present=false;if(mode==5){p.area=false;target.victim=&other;}
 bool success=s.UpdateChanneledTargetList();assert(success==(mode==0||mode==5));if(!success)assert(!p.present&&p.removed==1);if(mode==1)assert(!target.present&&target.removed==1);
 }enemy=nullptr;}
'''.replace('@IS@',block(t,'bool IsArea52Domination(')).replace('@ATTENTION@',block(t,'bool HasDominationAttention(')).replace('@UPDATE@',block(s,'bool Spell::UpdateChanneledTargetList('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual native channel target dispatcher: attention loss, death, range loss and aura removal cancel channel and remove caster applications; all four undead/elemental channels and other-realm isolation.')
