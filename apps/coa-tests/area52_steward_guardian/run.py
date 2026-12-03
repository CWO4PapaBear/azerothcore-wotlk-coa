from pathlib import Path
import subprocess,tempfile,json
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/scripts/Spells/spell_priest.cpp').read_text();part=source[source.index('class spell_pri_guardian_spirit'):];methods='\n'.join(extract(part,s).replace(' override','') for s in ['bool Load()','void CalculateAmount(','void Absorb(','void HandleRemove('])
 r=json.loads((Path(__file__).parent/'guardian-record.json').read_text())['record'];assert r[96]==69 and r[81]+1==25 and r[74+1]==1
 core=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=core.index('int32 currentAbsorb = absorbAurEff->GetAmount();');b=core.index('CallScriptEffectAbsorbHandlers',a);assert 'if (currentAbsorb < 0)' in core[a:b] and 'currentAbsorb = 0;' in core[a:b]
 code=r'''
#include <algorithm>
#include <cassert>
#include <vector>
using uint32=unsigned;using int32=int;using AuraEffectHandleModes=unsigned;constexpr unsigned EFFECT_1=1,EFFECT_0=0,AURA_REMOVE_BY_ENEMY_SPELL=1,AURA_REMOVE_BY_EXPIRE=2,SPELL_PRIEST_GUARDIAN_SPIRIT_HEAL=48153,SPELL_PRIEST_GLYPH_OF_GUARDIAN_SPIRIT=63231,IN_MILLISECONDS=1000;
struct AuraEffect{int value=60;int GetAmount()const{return value;}};struct SpellInfo{struct Effect{int CalcValue(){return 25;}}Effects[3];};
struct Unit{unsigned hp=100,max=1000;bool aura=true,glyph=false,player=true;unsigned heals=0,lastHeal=0,cd=0;AuraEffect effect;Unit*ToPlayer(){return player?this:nullptr;}unsigned GetHealth(){return hp;}unsigned CountPctFromMaxHealth(unsigned p){return max*p/100;}void CastCustomSpell(Unit*target,unsigned id,int*amount,void*,void*,bool triggered){assert(target==this&&id==48153&&triggered&&!aura);lastHeal=*amount;++heals;hp=std::min(max,hp+unsigned(*amount));}AuraEffect const*GetAuraEffectOfRankedSpellOrTwin(unsigned,unsigned){return glyph?&effect:nullptr;}void AddSpellCooldown(unsigned id,unsigned item,unsigned millis,bool force){assert(id==47788&&!item&&force);cd=millis;}};using Player=Unit;
struct DamageInfo{unsigned damage;unsigned GetDamage(){return damage;}};struct AuraApplication{unsigned mode=0;unsigned GetRemoveMode(){return mode;}};
struct Probe{unsigned healPct=0;Unit target,caster;bool casterPresent=true;SpellInfo info;AuraApplication app;Unit*GetTarget(){return &target;}Unit*GetCaster(){return casterPresent?&caster:nullptr;}SpellInfo*GetSpellInfo(){return &info;}unsigned GetId(){return 47788;}AuraApplication*GetTargetApplication(){return &app;}void Remove(unsigned mode){assert(mode==1);target.aura=false;app.mode=mode;}@METHODS@};
int main(){for(unsigned hp:{1u,100u,1000u})for(unsigned damage:{0u,1u,99u,100u,1000u,1000000u}){Probe p;p.target.hp=hp;assert(p.Load());int amount=123;bool recalc=true;p.CalculateAmount(nullptr,amount,recalc);assert(amount==-1);unsigned absorbed=amount<0?0:amount;DamageInfo hit{damage};p.Absorb(nullptr,hit,absorbed);if(damage>=hp){assert(absorbed==damage&&!p.target.aura&&p.target.lastHeal==250&&p.target.heals==1);}else{assert(absorbed==0&&p.target.aura&&p.target.heals==0);}p.HandleRemove(nullptr,0);assert(p.caster.cd==0);}
Probe expiry;expiry.Load();expiry.app.mode=2;expiry.caster.glyph=true;expiry.HandleRemove(nullptr,0);assert(expiry.caster.cd==60000);expiry.caster.effect.value=-1;expiry.HandleRemove(nullptr,0);assert(expiry.caster.cd==0);expiry.casterPresent=false;expiry.HandleRemove(nullptr,0);expiry.casterPresent=true;expiry.caster.player=false;expiry.HandleRemove(nullptr,0);
Probe nonglyph;nonglyph.app.mode=2;nonglyph.HandleRemove(nullptr,0);assert(nonglyph.caster.cd==0);
}
'''.replace('@METHODS@',methods)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS full native Guardian Load/CalcAmount/Absorb/GlyphRemoval: any lethal includes exactHP/largeoverkill, fullhit negation,25%max heal after own aura removal, nonlethal noabsorb, expiry-only glyph cooldown,caster/null/nonplayer/negativeglyph. Native aura dispatch prevents reusing removed aura; actual heal bonuses and cooldown storage separate.')
if __name__=='__main__':main()
