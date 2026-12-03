from pathlib import Path
import subprocess,tempfile,struct
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();part=source[source.index('class area52_steward_capstones'):];callback=extract(part,'void OnSpellHitResult(').replace(' override','')
 unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();bonus=extract(unit,'static float Area52GuidanceHealingCritBonus(')
 assert 'crit_chance += Area52GuidanceHealingCritBonus(this, spellProto);' in extract(unit,'float Unit::SpellTakenCritChance(')
 code=r'''
#include <algorithm>
#include <cassert>
#include <vector>
using uint8=unsigned char;using uint32=unsigned;constexpr unsigned SPELL_MISS_NONE=0,SPELL_AURA_DUMMY=4;
struct SpellInfo{unsigned Id;bool positive=false,critical=true;bool IsPositive()const{return positive;}bool IsCritCapable()const{return critical;}};
struct AuraEffect{unsigned id;int amount;unsigned GetId()const{return id;}int GetAmount()const{return amount;}};
struct Player{bool area=true,guidance=true,friendly=false,replacement=false;std::vector<unsigned>casts;std::vector<AuraEffect const*>auras;Player*ToPlayer(){return this;}bool HasAura(unsigned id){return id==31839&&guidance;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(id==900001&&root==20473&&replacement);}bool IsValidAttackTarget(Player*,SpellInfo const*){return !friendly;}bool IsFriendlyTo(Player*){return friendly;}void CastSpell(Player*,unsigned id,bool b){assert(b);casts.push_back(id);}auto const&GetAuraEffectsByType(unsigned type)const{assert(type==4);return auras;}};
using Unit=Player;namespace AscensionFreePick{bool ready=true;bool Enabled(){return ready;}bool Applies(Player*p){return p&&p->area;}}
struct Spell{Player*caster;SpellInfo info;Player*GetCaster(){return caster;}SpellInfo const*GetSpellInfo(){return &info;}};
struct Probe{@CALLBACK@};
@BONUS@
int main(){Player p,target;Spell s{&p,{25912}};Probe probe;probe.OnSpellHitResult(&s,&target,0,100,0,false);assert(p.casts==std::vector<unsigned>({831841}));
 p.friendly=true;s.info.Id=25914;s.info.positive=true;probe.OnSpellHitResult(&s,&target,0,0,100,false);assert(p.casts.back()==831842);probe.OnSpellHitResult(&s,&target,0,0,0,false);assert(p.casts.back()==831842&&p.casts.size()==3);
 s.info.Id=20473;s.info.critical=false;probe.OnSpellHitResult(&s,&target,0,0,0,false);assert(p.casts.size()==3);
 s.info.Id=900001;s.info.critical=true;probe.OnSpellHitResult(&s,&target,0,0,100,false);assert(p.casts.size()==3);p.replacement=true;probe.OnSpellHitResult(&s,&target,0,0,100,false);assert(p.casts.size()==4);
 p.guidance=false;probe.OnSpellHitResult(&s,&target,0,0,100,false);p.guidance=true;probe.OnSpellHitResult(&s,&target,1,0,100,false);p.area=false;probe.OnSpellHitResult(&s,&target,0,0,100,false);assert(p.casts.size()==4);p.area=true;
 AuraEffect a{831842,5},b{831842,5},wrong{999,100};target.auras={&a,&b,&wrong};SpellInfo heal{2061,true};assert(Area52GuidanceHealingCritBonus(&target,&heal)==5);heal.positive=false;assert(Area52GuidanceHealingCritBonus(&target,&heal)==0);heal.positive=true;target.auras={&wrong};assert(Area52GuidanceHealingCritBonus(&target,&heal)==0);target.auras={&a};AscensionFreePick::ready=false;assert(Area52GuidanceHealingCritBonus(&target,&heal)==0);AscensionFreePick::ready=true;assert(Area52GuidanceHealingCritBonus(nullptr,&heal)==0&&Area52GuidanceHealingCritBonus(&target,nullptr)==0);
}
'''.replace('@CALLBACK@',callback).replace('@BONUS@',bonus)
 raw=Path('/data/dbc/Spell.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert(f,z)==(234,936);rows={r[0]:r for r in struct.iter_unpack('<234I',raw[20:20+n*z])}
 raw=Path('/data/dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);assert(f,z)==(4,16);duration={r[0]:r for r in struct.iter_unpack('<I3i',raw[20:20+n*z])}
 for id,aura in ((831841,179),(831842,4)):assert rows[id][95]==aura and rows[id][80]+1==5 and duration[rows[id][40]][1]==20000
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native HolyGuidance afterhit dispatch: damage/heal/overheal, no parent-child duplicate, inheriteddirectspell, lower-rank/miss/mode; native healingcrit max5% nonstack positive-only with DBC20sec5%. Aura application/immunity and shared nonstack magiccrit core remain separate.')
if __name__=='__main__':main()
