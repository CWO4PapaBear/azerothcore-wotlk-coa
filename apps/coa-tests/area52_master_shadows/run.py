from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(s,sig):
 a=s.index(sig);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def main():
 native=(ROOT/'src/server/coa/Area52MasterShadows.inc').read_text().split('bool HasArea52MasterShadowsHandlers(')[0]
 start=native.index('    void Register() override');end=native.index('\n    }',start)+6;native=native[:start]+native[end:]
 native=native.replace('#include "Area52MasterShadowsRules.h"','')
 code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
 realm=extract((ROOT/'src/server/coa/Area52MysticRealm.h').read_text(),'inline bool UsesFreePickEngine(')
 support='bool realm=true,catalogReady=false;std::string classModel="hero",realmType="live",challenge="";uint32 mode=0;struct Config{template<class T>T GetOption(char const* key,T fallback){std::string k=key;if constexpr(std::is_same_v<T,bool>)return realm;else if constexpr(std::is_same_v<T,std::string>){if(k=="CoA.ClassModel")return classModel;if(k=="CoA.RealmType")return realmType;return challenge;}else return mode;(void)fallback;}}config;Config*sConfigMgr=&config;namespace AscensionWildcard{bool PlaysWildcard(std::string const& s){return s=="wildcard";}}namespace AscensionFreePick{constexpr uint32 QualityMode=1024;}namespace Area52MysticRealm{'+realm+'}'
 code=code.replace('bool realm=true;namespace Area52MysticRealm{bool UsesFreePickEngine(){return realm;}}',support)
 spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();assert spell.index('m_powerCost = m_CastItem')<spell.index('m_casttime = HasTriggeredCastFlag')<spell.index('sScriptMgr->OnSpellPrepare')<spell.index('sScriptMgr->OnSpellBeforeEffects')<spell.index('PROC_SPELL_PHASE_CAST);')

 with tempfile.TemporaryDirectory() as tmp:
  cpp=Path(tmp)/'test.cpp';exe=Path(tmp)/'test';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(ROOT/'src/server/coa'),str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS extracted production Master Shadows/Pestilence/Shadow Strikes handlers: hit/critical/periodic/owner/realm/trigger gates, inherited identities, three-stack finisher, Nightfall snapshot/double critical, consumption one-shot, helper ownership cleanup, metadata unready/other-mode/repeat. Adapts combat, RNG, scheduler, spell/aura storage; native SQL admission and generic lifecycles qualified separately.')
if __name__=='__main__':main()
