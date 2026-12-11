from pathlib import Path
import json,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=(R/'src/server/game/Entities/Player/Player.cpp').read_text();m=(R/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
assert '{954044, 984674, 3034}' in (R/'src/server/coa/AscensionMysticSpellGrants.h').read_text()
func=block(m,'std::uint32_t LocustViperCast(')
methods='\n'.join(block(p,k) for k in ['uint32 Player::GetCastReplacement(', 'uint32 Player::GetTemporarySpellReplacement(', 'std::vector<uint32> Player::GetSpellInteractionOrigins('])
code=r'''#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <vector>
#include <algorithm>
#include "AscensionMysticSpellGrants.h"
using uint32=unsigned;
struct Player;
namespace AscensionMysticEnchant{std::uint32_t LocustViperCast(Player const*,std::uint32_t);}
struct Player{bool area=true,owned=true;std::set<uint32>known,auras;std::map<uint32,uint32>m_temporarySpellReplacements,m_temporarySpellReplacementKeepsCast;bool HasSpell(uint32 id)const{return known.contains(id);}bool HasActiveSpell(uint32 id)const{return known.contains(id);}bool HasAura(uint32 id)const{return auras.contains(id);}uint32 GetCastReplacement(uint32)const;uint32 GetTemporarySpellReplacement(uint32)const;std::vector<uint32>GetSpellInteractionOrigins(uint32)const;};
namespace AscensionFreePick{bool Applies(Player const*p){return p&&p->area;}}
namespace AscensionMysticEnchant{bool GrantsActive(Player const*p,uint32 id){return p->area&&p->owned&&id==954044;}@FUNC@}
struct M{uint32 GetFirstSpellInChain(uint32 id){return id;}uint32 GetNextSpellInChain(uint32){return 0;}}manager;auto*sSpellMgr=&manager;
@METHODS@
int main(){Player p;p.known={3034,984674};p.auras={954044};for(unsigned repeat=0;repeat<4;++repeat){assert(p.GetTemporarySpellReplacement(3034)==3034);assert(p.GetCastReplacement(3034)==3034);assert(p.GetSpellInteractionOrigins(984674)==std::vector<uint32>{3034});}
p.known.erase(3034);assert(p.GetCastReplacement(3034)==3034&&p.GetSpellInteractionOrigins(984674).empty());p.known.insert(3034);p.known.erase(984674);assert(p.GetCastReplacement(3034)==3034);p.known.insert(984674);p.owned=false;assert(p.GetCastReplacement(3034)==3034);p.owned=true;p.auras.clear();assert(p.GetCastReplacement(3034)==3034);p.auras={954044};p.area=false;assert(p.GetCastReplacement(3034)==3034);p.area=true;assert(p.GetCastReplacement(75)==75);p.known.insert(123);p.known.insert(456);p.m_temporarySpellReplacements[123]=456;assert(p.GetCastReplacement(123)==456);p.m_temporarySpellReplacementKeepsCast[123]=1;assert(p.GetCastReplacement(123)==123);assert(AscensionMysticEnchant::LocustViperCast(nullptr,3034)==0);}
'''.replace('@FUNC@',func).replace('@METHODS@',methods)
with tempfile.TemporaryDirectory() as t:
 d=Path(t);(d/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-I'+str(R/'src/server/coa'),str(d/'t.cpp'),'-o',str(d/'t')],check=True);subprocess.run([str(d/'t')],check=True)
for realm in ('cloud','development'):
 d=json.loads((Path(__file__).parent/(realm+'-effective-dbc.json')).read_text());a=d['Spell.dbc']['984673'];duration=d['SpellDuration.dbc'][str(a[40])]
 assert duration[1]==duration[3]==30000
 assert not a[4]&0x40 and not a[4]&0x4000000 and not a[5]&0x10000000 and not a[9]&0x400
 assert a[86:89]==[1,1,1] and a[71:74]==[6,6,6]
print('PASS exact native cast routing and interaction inheritance: Viper remains its own visible ID; normal Viper remains the cast spell even with authorized Locust; unlearn/unequip/otherrealm/missing-helper gates and unrelated replacements preserved. Both realms Toxic Ammo is a nonpassive 30-second self aura with icon/duration enabled. Full client rendering remains tester-owned.')

s=(R/'src/server/game/Spells/Spell.cpp').read_text()
native=block(s,'SpellCastResult Spell::CheckRange(')
gate=block(native,'    if (m_spellInfo->RangeEntry)')
minimum=block(native,'        if (range_type == SPELL_RANGE_RANGED &&')
assert 'castResult = CheckRange(strict);' in s
code=r'''#include <cassert>
using uint32=unsigned;
constexpr int SPELL_CAST_OK=0,SPELL_FAILED_TOO_CLOSE=1,SPELL_RANGE_RANGED=2;
struct Range{unsigned ID,Flags;};struct Info{Range*RangeEntry;};
struct Unit{bool IgnoresSpellMinRange(Info*){return false;}float GetMeleeRange(Unit*){return 5;}bool IsWithinRange(Unit*,float r){return 0<r;}};
int check(Info*m_spellInfo){Unit caster;Unit*m_caster=&caster,*target=&caster;float min_range=0;uint32 range_type=0;@GATE@ @MIN@ return SPELL_CAST_OK;}
int main(){Range ranged{114,2},self{1,0};Info old{&ranged},fixed{&self};assert(check(&old)==SPELL_FAILED_TOO_CLOSE);assert(check(&fixed)==SPELL_CAST_OK);}
'''.replace('@GATE@',gate).replace('@MIN@',minimum)
for realm in ('cloud','development'):
 d=json.loads((Path(__file__).parent/(realm+'-effective-dbc.json')).read_text())
 assert d['Spell.dbc']['984673'][46]==114 and d['SpellRange.dbc']['114'][5]==2
 assert d['SpellRange.dbc']['114'][1:3]==[0,0]
with tempfile.TemporaryDirectory() as t:
 d=Path(t);(d/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(d/'t.cpp'),'-o',str(d/'t')],check=True);subprocess.run([str(d/'t')],check=True)
print('PASS native range-entry and minimum-range branches: recorded ranged self-cast rejected; self-range accepted. Adapter fixes distance at zero and ordinary melee reach at five; other range branches are not exercised here.')

packet=block((R/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text(),'void AuraApplication::BuildUpdatePacket(')
code=r'''#include <cassert>
#include <algorithm>
#include <cstdint>
#include <vector>
#define ASSERT assert
using uint8=uint8_t;using uint32=uint32_t;
constexpr unsigned SPELL_ATTR5_DO_NOT_DISPLAY_DURATION=0x400,AFLAG_DURATION=0x20,AFLAG_POSITIVE=0x10,AFLAG_CASTER=8,SPELL_SPECIFIC_AURA=1;
struct ByteBuffer{std::vector<unsigned>v;template<class T>ByteBuffer&operator<<(T n){v.push_back(unsigned(n));return *this;}};
struct Unit{bool visible=true;bool GetVisibleAura(unsigned){return visible;}void*ToPlayer()const{return nullptr;}};
namespace AscensionFreePick{bool Applies(void*){return false;}}
struct Info{unsigned StackAmount=0;bool HasAttribute(unsigned)const{return false;}unsigned GetSpellSpecific()const{return 0;}};
struct Guid{unsigned WriteAsPacked()const{return 1;}};
struct Aura{Info info;int duration=30000;unsigned GetId()const{return 984673;}int GetMaxDuration()const{return 30000;}int GetDuration()const{return duration;}Info const*GetSpellInfo()const{return &info;}unsigned GetCasterLevel()const{return 80;}unsigned GetStackAmount()const{return 1;}unsigned GetCharges()const{return 1;}Unit const*GetCaster()const{return nullptr;}Guid GetCasterGUID()const{return {};}};
struct AuraApplication{unsigned _slot=0,_flags=AFLAG_CASTER|AFLAG_POSITIVE;Unit target;Unit*_target=&target;Aura aura;Aura const*GetBase()const{return &aura;}bool IsSelfcasted()const{return true;}void BuildUpdatePacket(ByteBuffer&,bool)const;};
@PACKET@
int main(){AuraApplication app;ByteBuffer p;app.BuildUpdatePacket(p,false);assert(p.v==std::vector<unsigned>({0,984673,56,80,1,30000,30000}));app.aura.duration=12000;p.v.clear();app.BuildUpdatePacket(p,false);assert(p.v.back()==12000);app.aura.duration=30000;p.v.clear();app.BuildUpdatePacket(p,false);assert(p.v.back()==30000);app.target.visible=false;p.v.clear();app.BuildUpdatePacket(p,true);assert(p.v==std::vector<unsigned>({0,0}));}
'''.replace('@PACKET@',packet)
with tempfile.TemporaryDirectory() as t:
 d=Path(t);(d/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(d/'t.cpp'),'-o',str(d/'t')],check=True);subprocess.run([str(d/'t')],check=True)
print('PASS actual AuraApplication update packet: Toxic Ammo ID, positive self-buff and duration flags, 30000ms maximum/current duration, remaining time, refresh and removal encoding. Aura admission is covered separately; client visual rendering is not executed.')
