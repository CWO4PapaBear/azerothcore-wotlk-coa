from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3]
def extract(text,start):
 a=text.index(start);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def main():
 native=(ROOT/'src/server/coa/AscensionMysticEnchant.cpp').read_text();fp=(ROOT/'src/server/coa/AscensionFreePick.cpp').read_text();charges=(ROOT/'src/server/coa/AscensionClassMechanics.cpp').read_text();steward=(ROOT/'src/server/coa/Area52Steward.inc').read_text();proc=(ROOT/'src/server/game/Spells/SpellMgr.cpp').read_text()
 base=Path(__file__).parent.parent/'area52_steward_connected/harness.cpp'
 code=base.read_text().split('int main()')[0]
 code=code.replace('struct SpellInfo{','struct Duration{int Duration=8000;};struct SpellInfo{uint32 Id=0,ChargeRecoveryKey=0,ChargeCategoryId=0,SpellFamilyName=3;bool IsDeprecatedForPlayers=false;Duration const* DurationEntry=nullptr;')
 code=code.replace('uint32 Amplitude=1000;','uint32 Amplitude=1000,ApplyAuraName=0,TriggerSpell=0;bool IsEffect()const{return TriggerSpell!=0;}')
 code=code.replace('Effects[3];','Effects[3];auto const& GetEffects()const{return Effects;}')
 code=code.replace('bool hasBonus=true;','void RefreshArea52DanceOfDeathProc(){} uint32 GetFirstSpellInChain(uint32 id){return (id==6178||id==11578)?100:id;}uint32 GetNextSpellInChain(uint32){return 0;}bool hasBonus=true;')
 code=code.replace('@GATE@',extract(native,'        if (spell == 986162 || spell == 81389 || spell == 944401)')).replace('@PROC@',extract(proc,'    if ((spellId == 44404 || spellId == 54486 || spellId == 54488 || spellId == 81389 || spellId == 986164)'))
 addon=Path(__file__).with_name('harness.cpp').read_text()
 prefix=native[native.index('void LoadConnections()'):native.index('    std::map<std::uint32_t, SpellNode> graph;',native.index('void LoadConnections()'))]
 substitutions={'@INIT@':extract(fp,'void Initialize(bool enabled)'), '@CHARGES@':extract(charges,'void RefreshArea52SpellCharges('), '@ACCESS@':extract(native,'void Area52Worldforged::RefreshAccess('), '@START@':extract(native[native.index('class MysticWorld'):],'void OnStartup(').replace(' override',''), '@LOAD@':prefix+'    refresh();\n}\n', '@METADATA@':extract(steward[steward.index('class area52_steward_metadata'):],'void OnLoadSpellCustomAttr(').replace(' override','')}
 for token,value in substitutions.items():addon=addon.replace(token,value)
 code+='\nconstexpr int SPELL_AURA_DUMMY=4;\n'+addon
 with tempfile.TemporaryDirectory() as d:
  cpp=Path(d)/'startup.cpp';exe=Path(d)/'startup';cpp.write_text(code)
  subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(ROOT/'src/server/coa'),str(cpp),'-o',str(exe)],check=True)
  subprocess.run([str(exe)],check=True)
 print('PASS actual Initialize -> grant/dependency charge closure -> native RefreshArea52SpellCharges -> Worldforged RefreshAccess -> real LoadConnections guard/Steward gate and MysticWorld OnStartup; initial-unready, missing catalog/binding, repeated/disabled/reloaded. DBC/SQL adapters provide captured rows, no world boot.')
if __name__=='__main__':main()
