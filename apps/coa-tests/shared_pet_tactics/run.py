from pathlib import Path
import tempfile,subprocess
src=Path('src/server/game/AI/CoreAI/PetAI.cpp').read_text()
start=src.index('namespace PetTactics')
code=src[start:src.index('\n}',start)+2]
code+="""
#include <cassert>
#include <boost/property_tree/json_parser.hpp>
#include "Area52MysticTestAccess.h"
using namespace PetTactics;
int main(){
 Situation s;
 assert(Rule(false,230020,987503)==Role::Legacy);
 assert(Rule(true,13130038,987503)==Role::Legacy);
 assert(Rule(true,230020,987504)==Role::Legacy);
 assert(Rule(true,230020,987501)==Role::Opener);
 assert(Rule(true,230020,987502)==Role::MaintainArea);
 assert(Rule(true,230020,987503)==Role::HealOwner);
 assert(Rule(true,230020,987505)==Role::Stop);
 for(int h=1;h<=100;++h)for(int bits=0;bits<128;++bits){
  s.ownerHealth=h;s.opening=bits&1;s.safeArea=bits&2;s.missing=bits&4;
  s.playerControlled=bits&8;s.casting=bits&16;s.fleeing=bits&32;s.immune=bits&64;
  int heal=Score(Role::HealOwner,s), stop=Score(Role::Stop,s);
  int bolt=Score(Role::Opener,s),burst=Score(Role::MaintainArea,s);
  assert((heal>0)==(h<80));assert((burst>0)==(s.safeArea&&s.missing));
  assert((stop>0)==(!s.immune&&!s.playerControlled&&(s.casting||s.fleeing)));
  if(h<50)assert(heal>stop);
  if(stop&&h>=50)assert(stop>heal&&stop>bolt);
  if(burst)assert((bolt>burst)==s.opening);
  if(heal)assert(heal>bolt&&heal>burst);
 }
 assert(StopCast(1000,950,false)&&StopCast(0,2000,true));
 assert(!StopCast(2000,1200,false)&&StopCast(2000,1000,false));
 assert(!StopCast(2000,0,false)&&!StopCast(0,0,true));
 boost::property_tree::ptree tree;
 boost::property_tree::read_json("/status.json",tree);
 std::set<unsigned> ids{81520,986084,979164,979202,920237,920359,916266,947509,965385};
 auto result=AscensionMysticEnchant::VerifiedTestAccess(tree,[&](unsigned id){return ids.contains(id);});
 assert(result==ids);
}
"""
with tempfile.TemporaryDirectory() as d:
 f=Path(d)/'test.cpp';f.write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Isrc/server/coa',str(f),'-o',d+'/test'],check=True)
 subprocess.run([d+'/test'],check=True)
print('PASS 12800 policy combinations, timing, profile isolation and nine IDs through native status reader with scoped supported set')
import runpy;runpy.run_path(str(Path(__file__).with_name("status-startup.py")))

runpy.run_path(str(Path(__file__).with_name('integration.py')))
