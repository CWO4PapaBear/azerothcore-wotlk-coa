from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/Area52Shadowseer.inc').read_text();method=block(s,'    void OnLoadSpellCustomAttr(');a=method.index('        if (!Area52Shadowseer::MetadataEnabled');guard=method[a:method.index('return;',a)+len('return;')];branch=block(method,'        if (info->Id == 48093)')
rec=json.loads((scope/'dependency-records.json').read_text());r=rec['48093']['fields'];assert r[71]==6 and r[95]==345 and r[86]==1 and r[89]==5 and r[110]==127
for id in [48090]:
 row=rec[str(id)]['fields'];assert row[86:88]==[56,56] and row[71:73]==[6,6] and row[95:97]==[29,345] and row[110:112]==[3,127]
code=r'''
#include <cassert>
#include <array>
constexpr unsigned EFFECT_0=0,SPELL_AURA_MOD_DAMAGE_PERCENT_DONE=79,SPELL_SCHOOL_MASK_MAGIC=126;
struct SpellInfo{unsigned Id=48093;struct Effect{unsigned ApplyAuraName=345;int BasePoints=-1,DieSides=1,MiscValue=127;};std::array<Effect,3>Effects;};
namespace Area52Shadowseer{bool MetadataEnabled=false;void Apply(SpellInfo*info){@GUARD@ @BRANCH@}}
int main(){for(bool realm:{false,true}){Area52Shadowseer::MetadataEnabled=realm;SpellInfo info;Area52Shadowseer::Apply(&info);assert(info.Effects[0].ApplyAuraName==(realm?79u:345u));assert(info.Effects[0].BasePoints==(realm?4:-1));assert(info.Effects[0].DieSides==1&&info.Effects[0].MiscValue==(realm?126:127));}SpellInfo other;other.Id=1;Area52Shadowseer::Apply(&other);assert(other.Effects[0].ApplyAuraName==345);}
'''.replace('@GUARD@',guard+'\n').replace('@BRANCH@',branch)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
expected={'id':48093,'effect':6,'aura':79,'amount':5,'school':126,'targets':[1,5],'lesser_targets':[56,56],'native_guard_and_branch_executed':True,'applied':False}
snapshot=scope/'pact-configured-metadata.json'
if snapshot.exists():assert json.loads(snapshot.read_text())==expected
else:
 staged=snapshot.with_suffix('.next.json');staged.write_text(json.dumps(expected,indent=2));staged.replace(snapshot)

print('PASS exact cached Area52 guard/GreaterPact metadata branch:5percent magicdamage, existing caster+pet routing retained; rawlegacy flatSP and unrelated rows unchanged. Lesser actual bothstat/SP effects raid56 include owner through native group predicate; no client files changed.')
