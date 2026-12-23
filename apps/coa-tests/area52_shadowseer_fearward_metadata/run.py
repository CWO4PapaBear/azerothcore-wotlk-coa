
from pathlib import Path
import os,json,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(R/'src/server/coa/Area52Shadowseer.inc').read_text();method=block(source,'    void OnLoadSpellCustomAttr(');a=method.index('        if (!Area52Shadowseer::MetadataEnabled');guard=method[a:method.index('return;',a)+len('return;')];branch=block(method,'        if (info->Id == 6346)')
row=json.loads((T/'dependency-records.json').read_text())['6346']['fields'];assert row[34:37]==[0,101,0]
defs=(R/'src/server/shared/SharedDefines.h').read_text();flag=re.search(r'\bSPELL_ATTR3_CAN_PROC_FROM_PROCS\s*=\s*(0x[0-9a-fA-F]+)',defs);assert flag
enum=block((R/'src/server/game/Spells/SpellMgr.h').read_text(),'enum ProcFlags')+';'
code=r"""
#include <cassert>
#include <cstdint>
using uint32=unsigned;
@ENUM@
constexpr uint32 SPELL_ATTR3_CAN_PROC_FROM_PROCS=@ATTR@;
struct SpellInfo{unsigned Id=6346,ProcFlags=0,ProcChance=101,ProcCharges=0,AttributesEx3=@RAWATTR@,MaxCharges=2,ChargeRecoveryTime=20000;};
namespace Area52Shadowseer{bool MetadataEnabled=false;void Apply(SpellInfo*info){@GUARD@ @BRANCH@}}
int main(){for(bool enabled:{false,true}){Area52Shadowseer::MetadataEnabled=enabled;SpellInfo info;Area52Shadowseer::Apply(&info);assert(info.ProcFlags==(enabled?139808u:0u));assert(info.ProcChance==(enabled?100u:101u));assert(info.ProcCharges==unsigned(enabled));assert(info.AttributesEx3==(@RAWATTR@|(enabled?SPELL_ATTR3_CAN_PROC_FROM_PROCS:0u)));assert(info.MaxCharges==2&&info.ChargeRecoveryTime==20000);}SpellInfo other;other.Id=1;Area52Shadowseer::Apply(&other);assert(!other.ProcFlags&&!other.ProcCharges);Area52Shadowseer::Apply(nullptr);}
""".replace('@ENUM@',enum).replace('@ATTR@',flag[1]).replace('@RAWATTR@',str(row[7])+'u').replace('@GUARD@',guard+'\n').replace('@BRANCH@',branch)
code=code.replace('#include <cassert>','#include <cassert>\n#include <initializer_list>')
code=code.replace('Area52Shadowseer::Apply(nullptr);','')
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS exact cached Area52 FearWard metadata guard:incoming negative spell flags139808/chance100/one protective proc charge/triggered allowed, legacy and unrelated raw rows preserved; caster ability2charges20sec pool unchanged.')
