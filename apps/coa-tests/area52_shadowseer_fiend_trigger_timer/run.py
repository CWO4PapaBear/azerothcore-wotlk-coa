from pathlib import Path
import os,json,re,struct,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();header=(R/'src/server/game/Spells/SpellInfo.h').read_text();shared=(R/'src/server/shared/SharedDefines.h').read_text();effects=(R/'src/server/game/Spells/SpellEffects.cpp').read_text();tmp=(R/'src/server/game/Entities/Creature/TemporarySummon.cpp').read_text()
enums='\n'.join(block(header,'enum '+n)+';' for n in ['SpellCastTargetFlags','SpellTargetSelectionCategories','SpellTargetReferenceTypes','SpellTargetObjectTypes','SpellTargetCheckTypes','SpellTargetDirectionTypes'])+'\n'+block(shared,'enum Targets')+';'
rows={i:next(x.split('//')[0].strip().rstrip(',') for x in info.splitlines() if '// '+str(i)+' ' in x and '{TARGET_OBJECT_TYPE_' in x) for i in [1,6,65]}
native='\n'.join(block(info,k) for k in ['uint32 SpellImplicitTargetInfo::GetExplicitTargetMask(', 'bool SpellInfo::NeedsExplicitUnitTarget(', 'bool SpellInfo::NeedsToBeTriggeredByCaster('])
normal=block(effects,'void Spell::EffectTriggerSpell(');normal=normal[normal.index('    // normal case'):];native+='\nvoid Spell::TriggerNormal(SpellEffIndex effIndex){uint32 triggered_spell_id=m_spellInfo->Effects[effIndex].TriggerSpell;'+normal
native+='\n'+block(tmp,'void TempSummon::Update(');init=block(tmp,'void TempSummon::InitStats(');native+='\n'+init[:init.index('    if (!m_Properties)')]+'}\n'
data=json.loads((T/'dependency-records.json').read_text());root=data['63619']['fields'];warp=data['35779']['fields'];fiend=data['34433']['fields'];assert root[71]==64 and root[116]==35779 and root[86]==6 and root[72]==6 and root[87]==1 and root[96]==79 and root[81]+1==35 and root[111]==127
assert warp[71]==5 and warp[86]==1 and warp[89]==65
b=(T/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);dur={r[0]:r[1] for r in struct.iter_unpack('<Iiii',b[20:20+n*z])};assert dur[fiend[40]]==15000;assert dur[root[40]]==5000
code=Path(__file__).with_name('harness.cpp').read_text().replace('@ENUMS@',enums).replace('@ROWS@','\n'.join('t['+str(i)+']='+row+';' for i,row in rows.items())).replace('@TEMPENUM@',block((R/'src/server/game/Entities/Object/Object.h').read_text(),'enum TempSummonType')+';').replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'h.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'h.cpp'),'-o',str(p/'h')],check=True);subprocess.run([str(p/'h')],check=True)
print('PASS Shadowcrawl actual63619->35779 native explicit-target mask, NeedsCaster and normal trigger tail: correct caster/enemy once at target launch, no duplicate launch; native TempSummon init timer prefix and whole expiry update, actual34433 15s and63619 5s. Collision/teleport tested separately; summon properties, casts and hook transport adapters.')
