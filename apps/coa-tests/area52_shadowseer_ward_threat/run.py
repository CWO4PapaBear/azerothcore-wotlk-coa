from pathlib import Path
import json,os,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
unit=(ROOT/'src/server/game/Entities/Unit/Unit.cpp').read_text();a=unit.index('    AuraEffectList vSchoolAbsorbCopy(');b=unit.index('    // absorb by mana cost',a);absorb=unit[a:b]
warlock=(ROOT/'src/server/scripts/Spells/spell_warlock.cpp').read_text();ward=block(block(warlock,'class spell_warl_shadow_ward :'),'void CalculateAmount(')
mgr=(ROOT/'src/server/game/Combat/ThreatManager.cpp').read_text();header=(ROOT/'src/server/game/Combat/ThreatManager.h').read_text();effect=(ROOT/'src/server/game/Spells/SpellEffects.cpp').read_text();functions='\n'.join(block(mgr,s) for s in ['void ThreatReference::ScaleThreat(', 'void ThreatManager::ScaleThreat('])+'\n'+block(effect,'void Spell::EffectModifyThreatPercent(')
records=json.loads((scope/'dependency-records.json').read_text());queue=json.loads((scope/'queue.json').read_text());wards=next(r for r in queue if r['kind']=='ability' and r['id']==2869)['all_ranks'];cases=[]
for id in wards:
 r=records[str(id)]['fields'];assert r[71]==6 and r[95]==69 and r[110]==32;cases.append('{'+f'Ward spell;spell.info.Id={id};for(float sp:{{0.f,100.f,1000.f}}){{Unit caster;caster.sp=sp;spell.caster=&caster;int32 amount={r[80]+1};bool recalc=true;spell.CalculateAmount(nullptr,amount,recalc);assert(amount=={r[80]+1}+int32(.8068f*sp)&&!recalc);RunAbsorb({id},amount);}}'+'}')
r=records['32835']['fields'];assert r[71]==125 and r[80]+1-4294967296==-50
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ABSORB@',absorb).replace('@WARD@',ward).replace('@THREAT@',functions).replace('@MODIFY@',block(header,'    void ModifyThreatByPercent(Unit* target, int32 percent)')).replace('@CASES@','\n'.join(cases))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual Ward CalculateAmount plus complete native school-absorb loop on all6 ranks: SP snapshot, Shadow/hybrid schools only, partial/exact/excess shield depletion, stale application exclusion and absorb log identity. Native Soulshatter -50% effect -> ModifyThreatByPercent -> ScaleThreat -> ThreatReference scaling, owner-only existing entries, repeat/zero/unrelated and invalid effect controls. Aura storage/script hooks/threat heap and log packet delivery are adapters; magnitude/selection/removal consumers execute native code.')
