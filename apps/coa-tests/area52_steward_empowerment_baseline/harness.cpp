#include <cstdint>
#include <cassert>
using uint32=std::uint32_t;
struct flag96{uint32 a,b,c;explicit operator bool()const{return a||b||c;}flag96 operator&(flag96 x)const{return {a&x.a,b&x.b,c&x.c};}};
struct SpellInfo{uint32 SpellFamilyName;flag96 SpellFamilyFlags;bool IsAffected(uint32,flag96 const&)const;};
NATIVE
int main(){
 flag96 modifier{538968064,32768,0};
 SpellInfo missiles{3,{2097152,0,0}},blast{3,{536870912,0,0}},barrage{3,{0,32768,0}},starfire{7,{4,0,0}};
 assert(missiles.IsAffected(3,modifier));assert(blast.IsAffected(3,modifier));assert(barrage.IsAffected(3,modifier));
 assert(starfire.IsAffected(3,modifier) && "Arcane Empowerment tooltip requires Starfire eligibility");
}
