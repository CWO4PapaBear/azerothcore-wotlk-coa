
#include "Area52FeaturedAssignments.h"
#include <iostream>
int main() {
 std::string s;
 if (!Area52Build::AppendFeaturedAssignment(s,1,true,"Overview") || s.rfind("1,0,",0)!=0) {
  std::cerr<<"FAIL assigned build without explicit READY must retain row with ready=0\n";return 1;
 }
 std::cout<<"PASS absence defaults false and retains assignment row\n";
#ifdef AREA52_FEATURED_READY_H
 bool ready=true;
 for (auto bad : {"###AREA52_FEATURED_READY", "###AREA52_FEATURED_READY_BAD\n1:1", "x###AREA52_FEATURED_READY\n1:1", "###AREA52_FEATURED_READY\n1:2", "###AREA52_FEATURED_READY\n2:1", "###AREA52_FEATURED_READY\n1:1x", "###AREA52_FEATURED_READY\n1:1\n###AREA52_FEATURED_READY\n1:0"})
  if (Area52Build::ReadFeaturedReady(bad,ready)) return 2;
 for (bool assigned : {false,true}) for (bool explicitReady : {false,true}) {
  auto d=std::string("Overview\n\n###AREA52_FEATURED_READY\n1:")+(explicitReady?"1":"0");
  if (!Area52Build::ReadFeaturedReady(d,ready) || ready!=explicitReady) return 3;
  if (!Area52Build::ValidFeaturedReady(d,true) || Area52Build::ValidFeaturedReady(d,false)) return 4;
  s.clear();if(!Area52Build::AppendFeaturedAssignment(s,7,assigned,d)) return 5;
  if(s.rfind(std::string("7,")+(assigned&&explicitReady?"1,":"0,"),0)!=0)return 6;
 }
 s.clear();for(unsigned i=1;i<=3;++i)if(!Area52Build::AppendFeaturedAssignment(s,i,true,""))return 7;
 unsigned rows=0;for(char c:s)if(c==';')++rows;if(rows!=3)return 8;
 if(!Area52Build::ValidFeaturedReady("Overview",false))return 9;
 std::cout<<"PASS strict native metadata, Featured category restriction, assigned/explicit matrix, all assignment rows retained\n";
#endif
}
