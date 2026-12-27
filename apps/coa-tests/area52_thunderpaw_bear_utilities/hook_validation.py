from pathlib import Path
import re,subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/game/Spells/SpellScript.cpp').read_text();validation=block(s,'bool AuraScript::_Validate(');pairs=re.findall(r'for \(std::list<(\w+)>::iterator itr = (\w+)\.begin',validation);aliases=sorted(set(x for x,y in pairs));members=sorted(set(y for x,y in pairs));assert len(pairs)>20
code=r'''
#include <cassert>
#include <list>
#include <string>
unsigned logged=0;
#define LOG_ERROR(...) do { ++logged; (void)entry; } while(0)
constexpr unsigned SPELL_EFFECT_PERSISTENT_AREA_AURA=27,SPELL_EFFECT_APPLY_AURA=6,SPELL_SCRIPT_STATE_LOADING=1;using AuraScriptHookType=int;
struct SpellInfo{unsigned Id=22842;bool HasAreaAuraEffect()const{return false;}bool HasEffect(unsigned type)const{return type==6;}};
struct _SpellScript{bool valid=true;virtual bool Validate(SpellInfo const*){return valid;}bool _Validate(SpellInfo const*);bool Load(){return true;}};
@BASE@
struct Aura{};struct AuraApplication{};
struct AuraScript:_SpellScript{struct Handler{unsigned mask=0;unsigned GetAffectedEffectsMask(SpellInfo const*)const{return mask;}char const*ToString()const{return "testmask";}};@ALIASES@ @MEMBERS@ Aura*m_aura=nullptr;AuraApplication const*attached=reinterpret_cast<AuraApplication const*>(1);unsigned prepared=0,finished=0;void _PrepareScriptCall(AuraScriptHookType,AuraApplication const*app){attached=app;++prepared;}void _FinishScriptCall(){++finished;}bool _Validate(SpellInfo const*);bool _Load(Aura*);};
@VALIDATE@
@LOAD@
int main(){SpellInfo info;AuraScript script;script.OnEffectPeriodic.push_back({0});script.AfterEffectRemove.push_back({2});assert(script._Validate(&info));assert(logged==1);script.valid=false;assert(!script._Validate(&info));assert(logged==3);script.valid=true;Aura aura;assert(script._Load(&aura)&&script.m_aura==&aura&&script.attached==nullptr&&script.prepared==1&&script.finished==1);}
'''.replace('@BASE@',block(s,'bool _SpellScript::_Validate(')).replace('@ALIASES@',''.join('using '+x+'=Handler;'for x in aliases)).replace('@MEMBERS@',''.join('std::list<Handler>'+x+';'for x in members)).replace('@VALIDATE@',validation).replace('@LOAD@',block(s,'bool AuraScript::_Load('))
with tempfile.TemporaryDirectory() as t:
 p=Path(t);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual AuraScript::_Validate+baseValidate: mismatchedperiodichooklogsbutdoesnotrejectvalidAfterRemoveclass; actualbasevalidationfailurestillrejects. Actual_Load setsm_aura andpreparesnullptrapplication beforedefaultLoad. Perhookmaskobjects/logging/defaultLoad are adapters; runtimeeffectmaskmatching/registryfactory/actual22845metadata separate.')
