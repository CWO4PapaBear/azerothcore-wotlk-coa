
from pathlib import Path
import json,os,re,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(R/'src/server/coa/Area52Shadowseer.inc').read_text();method=block(s,'    void OnLoadSpellCustomAttr(');a=method.index('        if (!Area52Shadowseer::MetadataEnabled');guard=method[a:method.index('return;',a)+len('return;')];branch=method[method.index('        if (info->Id == 603'):method.index('        if (info->Id == 6346)')] if '        if (info->Id == 603' in method else ''
s=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();a=s.index('    // corpseOwner and unit specific target checks');b=s.index('    if (!IsAllowingDeadTarget()',a);native=s[a:b]
defs=(R/'src/server/shared/SharedDefines.h').read_text();constants={name:re.search(name+r'\s*=\s*(0x[0-9a-fA-F]+)',defs)[1] for name in ['SPELL_ATTR5_NOT_ON_PLAYER','SPELL_ATTR5_NOT_ON_PLAYER_CONTROLLED_NPC','SPELL_ATTR3_ONLY_ON_PLAYER']}
records=json.loads((T/'dependency-records.json').read_text());cases=''.join('Run('+str(id)+','+str(records[str(id)]['fields'][9])+','+str(records[str(id)]['fields'][7])+');' for id in [603,30910,47867])
code=r"""
#include <cassert>
#include <initializer_list>
enum Attr5{SPELL_ATTR5_NOT_ON_PLAYER=@A5@,SPELL_ATTR5_NOT_ON_PLAYER_CONTROLLED_NPC=@C5@};enum Attr3{SPELL_ATTR3_ONLY_ON_PLAYER=@A3@};constexpr int SPELL_FAILED_TARGET_IS_PLAYER=1,SPELL_FAILED_TARGET_NOT_PLAYER=2,SPELL_FAILED_TARGET_IS_PLAYER_CONTROLLED=3,SPELL_CAST_OK=0;
struct Unit{bool player=false,controlled=false;bool IsPlayer(){return player;}bool IsControlledByPlayer(){return controlled;}};
struct SpellInfo{unsigned Id,AttributesEx5,AttributesEx3;bool HasAttribute(Attr5 a)const{return AttributesEx5&a;}bool HasAttribute(Attr3 a)const{return AttributesEx3&a;}int Target(Unit*unitTarget)const{@NATIVE@ return SPELL_CAST_OK;}};
namespace Area52Shadowseer{bool MetadataEnabled=true;void Apply(SpellInfo*info){(void)info;@GUARD@
@BRANCH@}}
void Run(unsigned id,unsigned raw5,unsigned raw3){Unit player;player.player=true;Unit npc,pet;pet.controlled=true;for(bool area:{false,true}){Area52Shadowseer::MetadataEnabled=area;SpellInfo info{id,raw5,raw3};Area52Shadowseer::Apply(&info);assert(info.Target(&player)==(area?SPELL_FAILED_TARGET_IS_PLAYER:SPELL_CAST_OK));assert(info.Target(&npc)==SPELL_CAST_OK&&info.Target(&pet)==SPELL_CAST_OK);if(!area)assert(info.AttributesEx5==raw5);}Area52Shadowseer::MetadataEnabled=true;SpellInfo other{686,0,0};Area52Shadowseer::Apply(&other);assert(other.Target(&player)==SPELL_CAST_OK);Area52Shadowseer::MetadataEnabled=false;Area52Shadowseer::Apply(nullptr);}
int main(){@CASES@}
""".replace('@A5@',constants['SPELL_ATTR5_NOT_ON_PLAYER']).replace('@C5@',constants['SPELL_ATTR5_NOT_ON_PLAYER_CONTROLLED_NPC']).replace('@A3@',constants['SPELL_ATTR3_ONLY_ON_PLAYER']).replace('@NATIVE@',native).replace('@GUARD@',guard).replace('@BRANCH@',branch).replace('@CASES@',cases)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS CurseDoom all3 ranks cachedmetadata and native CheckTarget player restriction branch: enemy players rejected, creatures/player-owned creatures allowed; legacy raw, unrelated and disabled-metadata null controls preserved. Earlier hostility/range/death checks source-traced and neutral here.')
