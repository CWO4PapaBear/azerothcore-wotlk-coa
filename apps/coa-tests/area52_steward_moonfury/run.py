from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,signature):
 a=s.index(signature);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 source=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();aura=extract(source[source.index('class area52_steward_moonfury_aura'):],'void OnAuraRemove(').replace(' override','');part=source[source.index('class area52_steward_moonfury_cast'):];methods='\n'.join(extract(part,x).replace(' override','') for x in ('void OnSpellBeforeEffects(', 'void OnSpellCritChance(', 'void OnSpellHitResult('))
 assert 'new area52_steward_moonfury_aura();' in source and 'new area52_steward_moonfury_cast();' in source
 player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text();ownership=extract(player,'bool Player::HasSpell(uint32 spell) const').replace('Player::','Ownership::')
 spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text()

 cast_start=spell.index('SpellCastResult castResult = CheckCast(false);')
 before=spell.index('sScriptMgr->OnSpellBeforeEffects(this, m_caster, m_spellInfo);',cast_start)
 assert 'finish(false)' in spell[cast_start:before] and 'return;' in spell[cast_start:before]
 hit=extract(spell,'void Spell::DoAllEffectOnTarget(TargetInfo*')
 assert hit.index('target->processed = true')<hit.index('OnSpellHitResult(')
 code=r'''
#include <algorithm>
#include <cassert>
#include <map>
#include <set>
#include <vector>
using uint8=unsigned char;using uint32=unsigned;using AuraRemoveMode=unsigned;constexpr unsigned AURA_REMOVE_BY_ENEMY_SPELL=1,SPELL_MISS_NONE=0;
constexpr unsigned PLAYERSPELL_REMOVED=9;
struct PlayerSpell{unsigned State=0,spec=0;bool IsInSpec(unsigned active)const{return spec==active;}};
using PlayerSpellMap=std::map<unsigned,PlayerSpell*>;
struct Ownership{PlayerSpellMap m_spells;unsigned m_activeSpec=0;bool HasSpell(uint32)const;};
@OWNERSHIP@
struct SpellInfo{unsigned Id=8921;};
struct Player{bool area=true,replacement=false;std::set<unsigned>auras{16899},known;std::vector<unsigned>casts;Player*ToPlayer(){return this;}bool HasAura(unsigned id){return auras.contains(id);}bool HasSpell(unsigned id){return known.contains(id);}bool MatchesSpellInteraction(unsigned id,unsigned root){assert(root==8921);return id==root||(replacement&&id==900001);}unsigned GetGUID(){return 1;}void RemoveAurasDueToSpell(unsigned id,unsigned){auras.erase(id);}unsigned GetCastReplacement(unsigned id){return id;}void CastSpell(Player*target,unsigned id,bool b){assert(b);casts.push_back(id);if(target==this)auras.insert(id);}};
using Unit=Player;namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct Aura{Player*caster;unsigned id=8921;Player*GetCaster(){return caster;}unsigned GetId(){return id;}};
struct AuraApplication{Aura*base;Aura*GetBase(){return base;}};
struct Spell{Player*caster;bool m_area52MoonfuryUsed=false;Player*GetCaster(){return caster;}};
struct Manager{std::map<unsigned,unsigned>next{{5570,24974},{24974,24975}};unsigned GetNextSpellInChain(unsigned id){return next[id];}}manager;auto sSpellMgr=&manager;
struct AuraProbe{@AURA@};struct CastProbe{@METHODS@};
int main(){Ownership own;PlayerSpell active,other{0,1},removed{9,0};own.m_spells={{5570,&active},{24974,&other},{24975,&removed}};assert(own.HasSpell(5570)&&!own.HasSpell(24974)&&!own.HasSpell(24975)&&!own.HasSpell(999));own.m_activeSpec=1;assert(!own.HasSpell(5570)&&own.HasSpell(24974));Player p,target;Aura aura{&p};AuraApplication app{&aura};AuraProbe observe;observe.OnAuraRemove(&target,&app,0);assert(!p.HasAura(16900));observe.OnAuraRemove(&target,&app,1);assert(p.HasAura(16900)&&p.casts.size()==1);
 p.auras.erase(16900);aura.id=123;observe.OnAuraRemove(&target,&app,1);assert(!p.HasAura(16900));aura.id=900001;p.replacement=true;observe.OnAuraRemove(&target,&app,1);assert(p.HasAura(16900));p.auras.erase(16900);p.auras.erase(16899);observe.OnAuraRemove(&target,&app,1);assert(!p.HasAura(16900));p.auras={16899,16900};
 CastProbe cast;Spell s{&p};SpellInfo info{123};cast.OnSpellBeforeEffects(&s,&p,&info);assert(!s.m_area52MoonfuryUsed&&p.HasAura(16900));info.Id=900001;cast.OnSpellBeforeEffects(&s,&p,&info);assert(s.m_area52MoonfuryUsed&&!p.HasAura(16900));float chance=5;cast.OnSpellCritChance(&s,&target,chance);assert(chance==100);chance=120;cast.OnSpellCritChance(&s,&target,chance);assert(chance==120);
 auto count=p.casts.size();cast.OnSpellHitResult(&s,&target,0,1,0,true);assert(p.casts.size()==count);p.known={5570,24974};cast.OnSpellHitResult(&s,&target,1,0,0,false);assert(p.casts.size()==count);cast.OnSpellHitResult(&s,&target,0,1,0,true);assert(p.casts.back()==24974&&p.casts.size()==count+1);
 Spell next{&p};cast.OnSpellBeforeEffects(&next,&p,&info);assert(!next.m_area52MoonfuryUsed);chance=5;cast.OnSpellCritChance(&next,&target,chance);assert(chance==5);
 p.auras={16899,16900};p.area=false;cast.OnSpellBeforeEffects(&next,&p,&info);assert(!next.m_area52MoonfuryUsed&&p.HasAura(16900));p.area=true;
 cast.OnSpellBeforeEffects(nullptr,&p,&info);cast.OnSpellBeforeEffects(&next,nullptr,&info);cast.OnSpellBeforeEffects(&next,&p,nullptr);observe.OnAuraRemove(&target,nullptr,1);aura.caster=nullptr;observe.OnAuraRemove(&target,&app,1);
 manager.next[24975]=5570;p.known={5570};cast.OnSpellHitResult(&s,&target,0,1,0,true);assert(p.casts.back()==5570);
}
'''.replace('@AURA@',aura).replace('@METHODS@',methods).replace('@OWNERSHIP@',ownership)
 with tempfile.TemporaryDirectory() as temp:
  p=Path(temp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS production Moonfury callbacks: caster-owned enemy-removal only, rank/replacement/mode/null; consume nextvalidatedMoonfire, critfloor, no secondcastreuse, knownhighestSwarm/no unknown grant/miss/cyclicrank. Native immunity and realdispel callback mode wiring separate.')
if __name__=='__main__':main()
