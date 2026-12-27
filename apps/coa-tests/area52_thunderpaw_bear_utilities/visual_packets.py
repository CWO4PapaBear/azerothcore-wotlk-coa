from pathlib import Path
import json,subprocess,tempfile
root=Path(__file__).resolve().parents[3];s=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();a=s.index('void AuraApplication::BuildUpdatePacket(');b=s.index('{',a)+1;n=1
while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
cases=''
for r in json.loads(Path(__file__).with_name('visual-records.json').read_text()):cases+='Run('+','.join(str(int(r[k])) for k in ['id','duration','hide_duration','stack'])+');'
code=r"""
#include <cassert>
#include <algorithm>
#include <cstdint>
#include <vector>
#define ASSERT assert
using uint8=uint8_t;using uint32=uint32_t;
constexpr unsigned SPELL_ATTR5_DO_NOT_DISPLAY_DURATION=0x400,AFLAG_DURATION=0x20,AFLAG_POSITIVE=0x10,AFLAG_CASTER=8,SPELL_SPECIFIC_AURA=1;
struct ByteBuffer{std::vector<unsigned>v;template<class T>ByteBuffer&operator<<(T n){v.push_back(unsigned(n));return *this;}};
struct Unit{bool visible=true;bool GetVisibleAura(unsigned){return visible;}void*ToPlayer()const{return nullptr;}};
namespace AscensionFreePick{bool Applies(void*){return false;}}
struct Info{unsigned StackAmount=0,specific=0;bool hide=false;bool HasAttribute(unsigned)const{return hide;}unsigned GetSpellSpecific()const{return specific;}};
struct Guid{unsigned WriteAsPacked()const{return 7;}};
struct Aura{Info info;unsigned id=0,stacks=1,charges=1;int duration=0,maximum=0;unsigned GetId()const{return id;}int GetMaxDuration()const{return maximum;}int GetDuration()const{return duration;}Info const*GetSpellInfo()const{return &info;}unsigned GetCasterLevel()const{return 80;}unsigned GetStackAmount()const{return stacks;}unsigned GetCharges()const{return charges;}Unit const*GetCaster()const{return nullptr;}Guid GetCasterGUID()const{return {};}};
struct AuraApplication{unsigned _slot=0,_flags=AFLAG_CASTER|AFLAG_POSITIVE;bool self=true;Unit target;Unit*_target=&target;Aura aura;Aura const*GetBase()const{return &aura;}bool IsSelfcasted()const{return self;}void BuildUpdatePacket(ByteBuffer&,bool)const;};
@PACKET@
void Run(unsigned id,int duration,bool hide,unsigned stack){AuraApplication app;app.aura.id=id;app.aura.info.StackAmount=stack;app.aura.maximum=app.aura.duration=duration;app.aura.info.hide=hide;for(bool self:{false,true})for(unsigned specific:{0u,1u}){app.self=self;app._flags=self?24:16;app.aura.info.specific=specific;ByteBuffer p;app.BuildUpdatePacket(p,false);bool timed=duration>0&&!hide;unsigned flags=(self?24:16)|(timed?32:0);if(!self&&specific)flags&=~16u;assert(p.v[0]==0&&p.v[1]==id&&p.v[2]==flags&&p.v[3]==80&&p.v[4]==1);if(!self)assert(p.v[5]==7);if(timed){assert(p.v[p.v.size()-2]==unsigned(duration)&&p.v.back()==unsigned(duration));app.aura.duration=duration/2;p.v.clear();app.BuildUpdatePacket(p,false);assert(p.v.back()==unsigned(duration/2));app.aura.duration=duration;}app.aura.stacks=3;app.aura.charges=2;p.v.clear();app.BuildUpdatePacket(p,false);assert(p.v[4]==(stack?3u:2u));app.aura.stacks=app.aura.charges=1;}app.target.visible=false;ByteBuffer removed;app.BuildUpdatePacket(removed,true);assert(removed.v==std::vector<unsigned>({0,0}));}
int main(){@CASES@}
""".replace('@PACKET@',s[a:b]).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual AuraApplication::BuildUpdatePacket with all captured aura-capable record IDs/mountedDBC input durations/hide-duration and stack metadata: self/other-caster GUID, paladin positive flag rule, remaining/refresh duration, stack-vs-charge priority, removal packet. Effective source corrections must be supplied by their own startup fixtures; aura visibility/admission, icon/SpellVisual assets/client rendering are explicitly not simulated; native camera/control checks separate.')
