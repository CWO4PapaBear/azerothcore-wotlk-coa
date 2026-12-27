from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();metadata=(root/'src/server/coa/Area52Shadowseer.inc').read_text();method=block(metadata,'    void OnLoadSpellCustomAttr(');a=method.index('        if (!Area52Shadowseer::MetadataEnabled)');guard=method[a:method.index('        using namespace Area52Shadowseer;',a)];marker='        if (info->Id == 60069';branch=block(method,marker) if marker in method and '{' in method[method.index(marker):method.index('\n\n',method.index(marker))] else ''
if marker in method and not branch:branch=method[method.index(marker):method.index(';',method.index(marker))+1]
records=json.loads((scope/'dependency-records.json').read_text());r=records['60069']['fields'];assert r[71]==6 and r[95]==21 and r[98]==1000 and r[110]==127 and r[80]+r[74]==4
native=block(effects,'void AuraEffect::HandleObsModPowerAuraTick(');powers=block((root/'src/server/shared/SharedDefines.h').read_text(),'enum Powers')+';'
code=Path(__file__).with_name('harness.cpp').read_text().replace('@POWERS@',powers).replace('@NATIVE@',native).replace('@GUARD@',guard).replace('@METADATA@',branch)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS exactnative cachedArea52metadata guard/60069branch ->whole HandleObsModPowerAuraTick. Mana restored4%maximum per1sec independentcurrentMana/Rage/Energy, allotherpools unchanged; rawotherrealm POWER_ALL legacy preserved.0/1/499/500/1000/10000mana caps/truncation,5ticks20%, dead/0max/immunity/regenerationveto/permanentfull/noCaster/threatfree/negative/partialovercap controls. Actual5sec/tick schedule/linkedparent lifecycle separatelyqualified; powerfield/packet/threat/script services adapted.')
