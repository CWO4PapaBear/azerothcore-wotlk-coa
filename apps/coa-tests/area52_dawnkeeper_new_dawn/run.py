from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
s=(root/'src/server/coa/Area52FollowupProcs.inc').read_text();cls=block(s,'class spell_area52_followup_proc :');methods='\n'.join(block(cls,k) for k in ['Area52FollowupProcs::Event Facts(','bool CheckProc(','void HandleProc('])
hook=block(s,'    void OnSpellCalculatedTarget(').replace(' override','');records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for first,id,rank in json.loads((scope/'ranks-effective-dawnkeeper.json').read_text()):
 r=records[str(id)]['fields'];setup.append('manager.rows['+str(id)+']={'+str(id)+','+str(first)+','+str(r[208])+',{'+','.join(str(x)+'u' for x in r[209:212])+'}};')
r=records['760192']['fields'];assert r[95]==271 and r[80]+r[74]==20
mask=','.join(str(x)+'u' for x in r[122:125]);family=records['760192']['fields'][208]
code=Path(__file__).with_name('harness.cpp').read_text().replace('@METHODS@',methods).replace('@HOOK@',hook).replace('@SETUP@','\n'.join(setup)).replace('@MASK@',mask).replace('@FAMILY@',str(family)).replace('@AFFECTED@',block((root/'src/server/game/Spells/SpellInfo.cpp').read_text(),'bool SpellInfo::IsAffected('))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I',str(root/'src/server/coa'),str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native followup Facts/CheckProc/HandleProc and calculated-target hook: every LightDawn rank grants owned760192 to healedtarget; periodic/foreign/nonheal/wrongspell controls; original-caster next HL/FoL/HolyShock20% exactlyonce with native IsAffected familymask, miss/nonheal/realm/foreigncaster/unrelated do not consume. World,aura/cast/healing event stores adapted; generic aura271 damage exclusion, per-rank stats and actual delivery separate.')
