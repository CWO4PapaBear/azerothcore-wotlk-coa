
from pathlib import Path
import os
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
def extract(path, signature):
    text = (root/path).read_text()
    start = text.index(signature)
    end = text.index('{', start) + 1
    depth = 1
    while depth:
        depth += (text[end] == '{') - (text[end] == '}')
        end += 1
    return text[start:end]
player_path = 'src/server/game/Entities/Player/Player.cpp'
player = '\n'.join(extract(player_path, signature) for signature in [
    'static bool IsKeptInClientSpellbookWhenSuperseded(', 'static void ReplaceSpellOnActionButtons(',
    'uint32 Player::GetClientShownSupersededSpell(',
    'bool Player::addSpell(', 'void Player::SendLearnPacket(', 'void Player::SetTemporarySpellReplacement(',
    'uint32 Player::GetRegisteredTemporarySpellReplacement(', 'uint32 Player::GetTemporarySpellReplacement('])
carnage_path = 'src/server/coa/Area52Carnage.inc'
carnage = '\n'.join(extract(carnage_path, signature) for signature in [
    'bool Relevant(', 'bool Equipped(', 'void Clear(', 'void Synchronize('])
grant = extract('src/server/coa/AscensionMysticEnchant.cpp','void SetGrantedSpell(')
native = (root/player_path).read_text()
start = native.index('    if (!onlyTemporary && removeSpecMask == SPEC_MASK_ALL && IsInWorld() && !HasSpell(spell_id))')
end = native.index('\n}\n',start)
cleanup = native[start:end]
fixture = Path(__file__).with_name('fixture.cpp').read_text()
program = fixture.replace('@PLAYER@',player).replace('@CARNAGE@',carnage).replace('@GRANT@',grant).replace('@CLEANUP@',cleanup)
with tempfile.TemporaryDirectory() as folder:
    out = Path(folder)
    (out/'test.cpp').write_text(program)
    compiler = shutil.which(os.environ.get('CXX','c++'))
    assert compiler
    subprocess.run([compiler,'-std=c++20','-I'+str(root/'src/server/coa'),str(out/'test.cpp'),'-o',str(out/'test')],check=True)
    subprocess.run([str(out/'test')],check=True)

import struct
data=Path(os.environ['CARNAGE_REND_DBC']).read_bytes()
n,f,z,_=struct.unpack_from('<4I',data,4)
rows={struct.unpack_from('<I',data,o)[0]:o for o in range(20,20+n*z,z)}
for i,base in enumerate([772,6546,6547,6548,11572,11573,11574,25208,46845,47465]):
    normal=struct.unpack_from('<16I',data,rows[base])
    special=struct.unpack_from('<16I',data,rows[986011+i])
    assert normal[4]&0x10000 and not normal[12] and not normal[13],(base,normal)
    assert special[12:16]==(144,0,0,0) and not special[6]&0x80000,(i,special)
    for row in [normal,special]:
        assert not row[4]&0x80 and not row[8]&0x8000
print('Both families visible by spell flags, normal forbids shapeshift, special requires Bear/Dire Bear')
code=r"""
#include <map>
#include <array>
#include <cassert>
#include <vector>
using uint32=unsigned;
using SkillLineAbilityPatchRow=std::array<unsigned,14>;
struct Player{bool area;};
namespace AscensionFreePick{bool Applies(Player*p){return p->area;}}
struct Entry{unsigned ID,SkillLine,Spell,RaceMask,ClassMask,MinSkillLineRank,AcquireMethod,TrivialSkillLineRankHigh,TrivialSkillLineRankLow;};
struct Manager{std::multimap<unsigned,Entry*> m; auto GetSkillLineAbilityMapBounds(unsigned i){return m.equal_range(i);}} mgr,*sSpellMgr=&mgr;
std::vector<SkillLineAbilityPatchRow> rows;
unsigned SendSkillLineAbilityRow(Player*,SkillLineAbilityPatchRow r){rows.push_back(r);return 1;}
"""+extract('src/server/coa/AscensionCompat.cpp','static std::size_t SendCarnageSkillRows(')+r"""
int main(){
 Player p{false};Entry entries[10];
 for(unsigned i=0;i<10;i++){entries[i]={i+100,42,986011+i,1,2,3,4,5,6};mgr.m.emplace(986011+i,&entries[i]);}
 assert(!SendCarnageSkillRows(&p,0));p.area=true;assert(!SendCarnageSkillRows(&p,772));assert(rows.empty());
 assert(SendCarnageSkillRows(&p,0)==10);
 for(unsigned i=0;i<10;i++)assert((rows[i]==SkillLineAbilityPatchRow{i+100,42,986011+i,1,2,0,0,3,i==9?0:986012+i,4,5,6,0,0}));
 assert(SendCarnageSkillRows(&p,986015)==1 && rows.back()==rows[4]);
}
"""
with tempfile.TemporaryDirectory() as folder:
    dest=Path(folder)/'rows'
    subprocess.run([compiler,'-std=c++20','-x','c++','-','-o',str(dest)],input=code,text=True,check=True)
    subprocess.run([str(dest)],check=True)
print('Skill row full, incremental and realm isolation passed')
