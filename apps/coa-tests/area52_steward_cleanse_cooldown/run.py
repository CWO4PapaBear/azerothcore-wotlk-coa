from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 source=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text();a=source.index('    bool clearSpiritCooldown = false;');b=source.index('    // overwrite time for selected category',a);branch=source[a:b]
 a=source.index('        if (rec == 0 && catrec == 0)',b);b=source.index('        if (area52SharedDefensive)',a);finish=source[a:b]
 code=r'''
#include <algorithm>
#include <cassert>
using uint32=unsigned;using int32=int;
struct SpellInfo{unsigned Id=51886;SpellInfo const*GetFirstRankSpell()const{return this;}};struct Spell{};struct Player;namespace AscensionFreePick{bool Applies(Player*);}
struct Player{bool area=true,spirit=true,replacement=false;int rec=8000,catrec=8000;bool needsCooldownPacket=false;unsigned cleared=0,added=0;bool HasSpell(unsigned id){assert(id==84867);return spirit;}bool MatchesSpellInteraction(unsigned id,unsigned root){return id==root||(replacement&&id==900001&&root==51886);}void SendClearCooldown(unsigned id,Player*p){assert(p==this);cleared=id;}void Run(SpellInfo const*spellInfo,unsigned itemId,Spell*spell,bool infinityCooldown){@BRANCH@ @FINISH@ ++added;}};
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
int main(){Spell spell;SpellInfo info;Player p;p.Run(&info,0,&spell,false);assert(p.rec==0&&p.catrec==0&&p.needsCooldownPacket&&p.cleared==51886&&p.added==0);
Player replacement;replacement.replacement=true;info.Id=900001;replacement.Run(&info,0,&spell,false);assert(replacement.rec==0&&replacement.catrec==0&&replacement.cleared==900001&&replacement.added==0);
for(unsigned guard=0;guard<5;++guard){Player other;info.Id=51886;if(guard==0)other.area=false;if(guard==1)other.spirit=false;other.Run(&info,guard==2?1:0,guard==3?nullptr:&spell,guard==4);assert(other.rec==8000&&other.catrec==8000&&!other.cleared&&other.added==1);}
Player unrelated;info.Id=900001;unrelated.Run(&info,0,&spell,false);assert(unrelated.rec==8000&&unrelated.added==1);
}
'''.replace('@BRANCH@',branch).replace('@FINISH@',finish)
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
 print('PASS native Spirit cooldown branch and zero-recovery finish: Cleanse original/replacement spell+category zero, actualclear-ID/noadd path, othermode/noSpirit/item/noSpell/infinite guards. Replacement authorization resolver and network packet transport separate.')
if __name__=='__main__':main()
