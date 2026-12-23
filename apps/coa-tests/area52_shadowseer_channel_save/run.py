
from pathlib import Path
import json,os,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(R/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text();native=block(source,'bool Aura::CanBeSaved(');defs=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/SpellInfo.h').read_text();constants=[]
for name in ['SPELL_ATTR0_CU_FORCE_AURA_SAVING','SPELL_ATTR0_CU_AURA_CANNOT_BE_SAVED','SPELL_ATTR0_DO_NOT_DISPLAY','SPELL_ATTR1_IS_CHANNELED','SPELL_ATTR1_IS_SELF_CHANNELED']:
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr std::uint64_t '+name+'='+m[1]+'ULL;')
records=json.loads((T/'dependency-records.json').read_text());q=json.loads((T/'queue.json').read_text());cases=[]
for row in q:
 if row['kind']!='ability':continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields']
  if r[5]&0x44:cases.append('Run('+str(id)+','+str(r[5])+'u);')
code=r"""
#include <cassert>
#include <cstdint>
@CONSTANTS@
constexpr int UNIT_AURA_TYPE=0;struct Unit{Unit*ToPlayer(){return this;}int GetGUID(){return 1;}};namespace AscensionFreePick{bool Applies(Unit*){return false;}}
struct Aura;namespace Area52KillCommandPair{bool Tagged(Aura const*){return false;}}namespace Area52WrathPetEffects{bool IsTransientGrant(Aura const*){return false;}}
struct Info{std::uint64_t attrs=0;unsigned chanAttrs=0,Id=0,Stances=0;bool HasAttribute(std::uint64_t flag)const{return attrs&flag;}bool IsChanneled()const{return chanAttrs&(SPELL_ATTR1_IS_CHANNELED|SPELL_ATTR1_IS_SELF_CHANNELED);}bool IsSingleTarget()const{return false;}};
using SpellInfo=Info;struct Aura{Info info;Unit owner;unsigned id=0,charges=1;unsigned GetId()const{return info.Id;}int GetType()const{return UNIT_AURA_TYPE;}Unit*GetUnitOwner()const{return const_cast<Unit*>(&owner);}Info const*GetSpellInfo()const{return &info;}bool IsPassive()const{return false;}int GetCasterGUID()const{return 1;}Unit*GetOwner()const{return const_cast<Unit*>(&owner);}bool IsSingleTarget()const{return false;}bool IsUsingCharges()const{return true;}unsigned GetCharges()const{return charges;}bool CanBeSaved()const;};
@NATIVE@
void Run(unsigned id,unsigned flags){Aura aura;aura.info.Id=id;aura.info.chanAttrs=flags;assert(aura.info.IsChanneled()&&!aura.CanBeSaved());aura.info.chanAttrs=0;assert(aura.CanBeSaved());aura.charges=0;assert(!aura.CanBeSaved());}
int main(){@CASES@}
""".replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS whole native AuraCanBeSaved rejects all'+str(len(cases))+'selected channel ranks; nonchannel/validcharge positive andzerocharge negative controls. Actual channel-attribute bits from frozenDBC; unrelated temporary-grant classification adapters false, SQL transport/save iteration separate evidence.')
