from pathlib import Path
import subprocess,tempfile,json
r=Path(__file__).resolve().parents[3]
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
refresh=block((r/'src/server/game/Spells/SpellEffects.cpp').read_text(),'void Spell::EffectAscensionRefreshAura(')
named=block((r/'src/server/game/Spells/SpellInfo.cpp').read_text(),'if (AscensionFreePick::Enabled() && !mod->mask)')
rows=json.loads(Path(__file__).with_name('targets.json').read_text());setup=''.join(f'targets[{x[1]}].push_back({x[2]});' for x in rows)
code=r"""#include <algorithm>
#include <cassert>
#include <map>
#include <vector>
using int32=int;using int64=long long;using uint32=unsigned;using SpellEffIndex=unsigned;
constexpr unsigned SPELL_EFFECT_HANDLE_HIT_TARGET=1;
struct Aura{int duration=2,max=18,refresh=0;bool removed=false;void RefreshDuration(){duration=max;++refresh;}int GetDuration(){return duration;}int GetMaxDuration(){return max;}void SetDuration(int x){duration=x;}void SetMaxDuration(int x){max=x;}void Remove(){removed=true;}};
struct Unit{bool area=true;unsigned guid=1;Aura*own=nullptr,*foreign=nullptr;Unit*ToPlayer(){return this;}unsigned GetGUID(){return guid;}Aura*GetAuraOfRankedSpell(int,unsigned owner){return owner==guid?own:nullptr;}Aura*GetAura(int){return foreign;}};
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}bool Applies(Unit*p){return p&&p->area;}}
struct SpellEffectInfo{int MiscValue=172,MiscValueB=0;};struct Info{unsigned Id=47422;SpellEffectInfo Effects[3];};
struct Spell{unsigned effectHandleMode=1;Unit*unitTarget,*m_caster;Info*m_spellInfo;int damage=1;void EffectAscensionRefreshAura(unsigned);};
@REFRESH@
std::map<unsigned,std::vector<int>>targets;auto const&SpellAffectTargets(){return targets;}
struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id;}}manager;auto*sSpellMgr=&manager;
struct Mod{unsigned spellId,mask=0;};bool matches(unsigned Id,Mod*mod){@NAMED@ return false;}
int main(){Aura own,foreign;Unit caster,target;target.own=&own;target.foreign=&foreign;Info info;Spell spell{1,&target,&caster,&info,1};
for(unsigned slot=0;slot<3;++slot){own.duration=1;spell.EffectAscensionRefreshAura(slot);assert(own.duration==18&&foreign.refresh==0);}assert(own.refresh==3);
target.own=nullptr;spell.EffectAscensionRefreshAura(0);assert(foreign.refresh==0);target.own=&own;spell.effectHandleMode=0;spell.EffectAscensionRefreshAura(0);assert(own.refresh==3);spell.effectHandleMode=1;
caster.area=false;spell.EffectAscensionRefreshAura(0);assert(foreign.refresh==1&&own.refresh==3);caster.area=true;
info.Effects[0].MiscValueB=1;spell.damage=5;spell.EffectAscensionRefreshAura(0);assert(own.duration==23&&own.max==23);info.Effects[0].MiscValueB=0;spell.damage=-1;spell.EffectAscensionRefreshAura(0);assert(!own.removed&&own.refresh==4);
@SETUP@
for(unsigned rank:{18427u,18428u,18429u,61330u,61331u}){Mod mod{rank};for(unsigned buff=760082;buff<=760089;++buff)assert(matches(buff,&mod));assert(!matches(760080,&mod));assert(!matches(172,&mod));AscensionFreePick::enabled=false;assert(!matches(760082,&mod));AscensionFreePick::enabled=true;mod.mask=1;assert(!matches(760082,&mod));}}
""".replace('@REFRESH@',refresh).replace('@NAMED@',named).replace('@SETUP@',setup)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS native Everlasting refresh owned ranked aura, three slots, missing/foreign/nohit/mode and additive paths; native zero-mask SpellAffect routing all5 Aggression ranks x8 buffs with negatives. Aura storage/rank lookup adapted; actual DBC target rows retained. Values qualified separately.')
