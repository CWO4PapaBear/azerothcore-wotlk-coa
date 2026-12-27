from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def extract(text,signature):
 a=text.index(signature);b=text.index('{',a)+1;depth=1
 while depth:depth+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
def run(code):
 with tempfile.TemporaryDirectory() as tmp:
  p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-I'+str(root/'src/server/coa'),str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text();effects=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text();auras=(root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text()
records=json.loads((scope/'dependency-records.json').read_text());chains=json.loads((scope/'ranks-effective-shadowseer.json').read_text());setup=[]
for first,id,rank in chains:
 if first!=172:continue
 r=records[str(id)]['fields'];setup.append('mgr.spells['+str(id)+']={'+str(id)+','+str(r[208])+',1,0,{'+','.join(map(str,r[209:212]))+'}};')
for id,helper,extra in [(47245,71162,0),(47246,71165,410605)]:
 r=records[str(id)]['fields'];assert r[35]==18 and r[95]==42 and r[116]==helper and r[118]==extra
for id in [71162,71165,410605]:assert records[str(id)]['fields'][86]==1
row=next(line.split('\t') for line in (scope/'sql/proc.tsv').read_text().splitlines() if line.startswith('-47245\t'))
assert list(map(int,row[:13]))==[-47245,0,5,2,0,0,262144,0,2,0,0,0,0]
base=(root/'apps/coa-tests/area52_steward_borrowed_proc/harness.cpp').read_text().split('@PROC@')[0]
header=(root/'src/server/game/Spells/SpellMgr.h').read_text()
enums='\n'.join(extract(header,'enum '+name)+';' for name in ['ProcFlags','ProcFlagsSpellType','ProcFlagsSpellPhase','ProcFlagsHit','ProcAttributes'])
base='\n'.join(line for line in base.splitlines() if not line.startswith('constexpr uint32 PROC_FLAG_DONE_MELEE_AUTO_ATTACK='))
base+='\n'+enums+'\nconstexpr uint32 BASE_ATTACK=0,SPELLFAMILY_PALADIN=10,SPELL_SCHOOL_MASK_MAGIC=126,SPELL_DIRECT_DAMAGE=1,DIRECT_DAMAGE=0;\n'
base=base.replace('struct SpellInfo{','struct SpellInfo{struct Effect{unsigned TriggerSpell=0;};').replace('bool IsAffected(uint32 fam','Effect Effects[3];unsigned GetCategory()const{return 0;}bool IsAffected(uint32 fam')
base=base.replace('struct Player{','struct Player{Player*castTarget=nullptr;std::vector<unsigned>casts;std::map<unsigned,int>known;auto const&GetSpellMap(){return known;}void RemoveSpellCooldown(unsigned,bool){}void RemoveCategoryCooldown(unsigned){}void CastSpell(Player*t,unsigned id,bool,void*,void const*){castTarget=t;casts.push_back(id);}void CastSpell(Player*t,SpellInfo const*s,bool b,void*p,void const*a){CastSpell(t,s->Id,b,p,a);}')
base=base.replace('Player* GetActionTarget(){return actor;}','Player* target=nullptr;Player* GetActionTarget(){return target?target:actor;}')
code=base+'\n#define LOG_DEBUG(...)\nconstexpr unsigned EFFECT_1=1;\nstruct AuraApplication{Player*owner;Player*GetTarget(){return owner;}};struct AuraEffect{SpellInfo*info;unsigned slot=0;unsigned GetId(){return info->Id;}unsigned GetEffIndex(){return slot;}SpellInfo const*GetSpellInfo(){return info;}void HandleProcTriggerSpellAuraProc(AuraApplication*,ProcEventInfo&);};\n'+extract(mgr,'bool SpellMgr::CanSpellTriggerProcOnEvent(')+extract(effects,'void AuraEffect::HandleProcTriggerSpellAuraProc(')
code+=Path(__file__).with_name('body.cpp').read_text().replace('@SETUP@','\n'.join(setup));run(code)
code=(root/'apps/coa-tests/area52_steward_mb_chance/harness.cpp').read_text().split('@FAMILY@')[0]
code=code.replace('@TIMING@','bool TimingApplies(Player*,unsigned){return false;}').replace('ApplyTargetedSpellModTrackingDamage(id,op,chance,nullptr,false,nullptr,nullptr);','(void)id;(void)op;(void)chance;')
code+=extract(auras,'float Aura::CalcProcChance(')+"\nint main(){Player player;SpellInfo corruption;corruption.Id=172;ProcEventInfo event;event.actor=&player;event.info=&corruption;SpellProcEntry proc;proc.Chance=18;Aura aura;aura.caster=&player;for(unsigned id:{47245u,47246u}){aura.id=id;assert(aura.CalcProcChance(proc,event)==18);player.area=false;assert(aura.CalcProcChance(proc,event)==18);player.area=true;}}\n";run(code)
print('PASS actual generic Molten Core parent admission for allCorruption ranks and normal/crit/absorbed periodic hits; direct/CAST/wrongfamily exclusions, actual generic effect42dispatch for rank1helper and rank2helper+retainedMindCore, self implicit-target data and missingchild control; whole native CalcProcChance18%bothranks. Native SQL hydration/charges and complete buff application are separate gates; spell cast transport adapted.')
