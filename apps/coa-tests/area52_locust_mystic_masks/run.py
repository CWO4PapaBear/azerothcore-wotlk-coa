from pathlib import Path
import json,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 rows=json.loads(Path(__file__).with_name('records.json').read_text());tests=[]
 cases=[(914113,0,[2818,202823]),(914113,1,[8680,208679]),(934455,1,[56641,34120,49051,49052]),(934455,2,[3044]),(953221,0,[53221,53222,53224]),(953221,1,[53220]),(975907,0,[1784,1785,1786,1787])]
 for source,index,targets in cases:
  a=rows[str(source)]['record'];mask=a[122+3*index:125+3*index]
  for target in targets:
   b=rows[str(target)]['record'];tests.append('assert((SpellInfo{%d,{%du,%du,%du}}.IsAffected(%d,{%du,%du,%du})));'%((b[208],)+tuple(b[209:212])+(a[208],)+tuple(mask)))
  tests.append('assert(!(SpellInfo{3,{1,0,8}}.IsAffected(%d,{%du,%du,%du})));'%((a[208],)+tuple(mask)))
 source=(ROOT/'src/server/game/Spells/SpellInfo.cpp').read_text();native=extract(source,'bool SpellInfo::IsAffected(')
 aura=(ROOT/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();stealth=extract(aura,'void AuraEffect::HandleModStealthLevel(')
 code='''#include <array>
#include <cassert>
using uint32=unsigned;using uint8=unsigned char;using StealthType=int;
struct flag96{std::array<unsigned,3>v{};flag96(unsigned a,unsigned b,unsigned c):v{a,b,c}{}operator bool()const{return v[0]||v[1]||v[2];}friend bool operator&(flag96 const&a,flag96 const&b){return(a.v[0]&b.v[0])||(a.v[1]&b.v[1])||(a.v[2]&b.v[2]);}};
struct SpellInfo{unsigned SpellFamilyName;flag96 SpellFamilyFlags;bool IsAffected(unsigned,flag96 const&)const;};
@MASK@
constexpr int AURA_EFFECT_HANDLE_CHANGE_AMOUNT_MASK=1;
struct Guid{bool IsPlayer(){return true;}};struct Value{int amount=0;void AddValue(int type,int n){assert(type==0);amount+=n;}};struct Unit{Value m_stealth;unsigned refresh=0;bool IsPlayer(){return true;}Guid GetOwnerGUID(){return {};}void UpdateObjectVisibility(bool){++refresh;}};
struct AuraApplication{Unit*owner;Unit*GetTarget()const{return owner;}};
struct AuraEffect{int amount=5;int GetAmount()const{return amount;}int GetMiscValue()const{return 0;}void HandleModStealthLevel(AuraApplication const*,uint8,bool)const;};
@STEALTH@
int main(){@TESTS@ for(int copies=1;copies<=3;++copies){Unit p;AuraApplication app{&p};AuraEffect a;a.amount=5*copies;a.HandleModStealthLevel(&app,0,true);assert(p.m_stealth.amount==0);a.HandleModStealthLevel(&app,1,true);assert(p.m_stealth.amount==5*copies&&p.refresh==1);a.HandleModStealthLevel(&app,1,false);assert(p.m_stealth.amount==0&&p.refresh==2);}}
'''.replace('@MASK@',native).replace('@STEALTH@',stealth).replace('@TESTS@',''.join(tests))
 with tempfile.TemporaryDirectory() as d:
  p=Path(d);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
 print('PASS exact native IsAffected positive target ranks and unrelated-family negatives for four modifier enchants; Master of Deception native stealth-level apply/remove all1-3copies plus nonapplication mode. Camouflage Prowl corrected routing separately covered by talent suite; engine visibility distance and poison proc consumer remain shared native gates.')
if __name__=='__main__':main()
