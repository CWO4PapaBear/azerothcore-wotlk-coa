from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def main():
 s=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();a=s.index('        case TARGET_DEST_CASTER_FRONT_LEAP:');b=s.index('\n        default:',a)
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@LEAP@',s[a:b])
 source=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text();a=source.index('void SpellInfo::ApplyAllSpellImmunitiesTo(');b=source.index('\nbool SpellInfo::CanSpellProvideImmunityAgainstAura',a)
 immunity=(ROOT/'apps/coa-tests/area52_veiled_immunity/harness.cpp.in').read_text().split('int main()')[0].replace('@NATIVE@',source[a:b])
 immunity=immunity.replace('bool HasAttribute(int)const{return false;}','bool HasAttribute(int flag)const{return flag==SPELL_ATTR1_IMMUNITY_PURGES_EFFECT;}')
 immunity=immunity.replace('void RemoveAurasWithMechanic(uint64,int,unsigned){}','uint64 removedMask=0;void RemoveAurasWithMechanic(uint64 mask,int,unsigned){removedMask|=mask;}')
 immunity+='''int main(){SpellInfo blink;blink.Id=1953;blink._immunityInfo[1].MechanicImmuneMask=1ULL<<12;blink._immunityInfo[2].MechanicImmuneMask=1ULL<<7;Unit player;SpellEffectInfo stun{1},root{2};player.ApplySpellImmune(999,IMMUNITY_MECHANIC,7,true);blink.ApplyAllSpellImmunitiesTo(&player,&stun,true);blink.ApplyAllSpellImmunitiesTo(&player,&root,true);assert(player.removedMask==((1ULL<<12)|(1ULL<<7)));assert(player.mechanics.contains({1953,12})&&player.mechanics.contains({1953,7}));player.removedMask=0;blink.ApplyAllSpellImmunitiesTo(&player,&stun,false);blink.ApplyAllSpellImmunitiesTo(&player,&root,false);assert(!player.removedMask&&player.mechanics.size()==1&&player.mechanics.contains({999,7}));}'''
 for name,content in [('destination',code),('immunity',immunity)]:
  with tempfile.TemporaryDirectory() as d:
   cpp=Path(d)/(name+'.cpp');exe=Path(d)/name;cpp.write_text(content)
   subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(cpp),'-o',str(exe)],check=True)
   subprocess.run([str(exe)],check=True)
 print('PASS full native Blink destination branch:20yard forward, static/dynamic collision, immediate wall no-backtracking and high falling; native immunity dispatch purges stun/root and preserves independent immunity on removal. Collision map/API is deterministic geometry adapter; native EffectLeap separately passed.')
if __name__=='__main__':main()
