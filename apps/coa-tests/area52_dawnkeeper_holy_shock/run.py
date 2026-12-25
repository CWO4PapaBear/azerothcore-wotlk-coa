from pathlib import Path
import json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['DAWNKEEPER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text());setup=[]
for line in (scope/'spell-ranks.tsv').read_text().splitlines():
 first,id,rank=map(int,line.split())
 if first not in [20473,25914,25912]:continue
 r=records[str(id)]['fields'];setup.append('{auto&s=manager.rows['+str(id)+'];s.Id='+str(id)+';s.rank='+str(rank)+';s.first='+str(first)+';}')
 if first==25914:assert r[71]==10
 if first==25912:assert r[71]==2
 if first==20473:assert r[71]==3
pal=block((root/'src/server/scripts/Spells/spell_paladin.cpp').read_text(),'class spell_pal_holy_shock :');mgr=(root/'src/server/game/Spells/SpellMgr.cpp').read_text()
methods='\n'.join(block(pal,k) for k in ['bool Validate(','void HandleDummy(','SpellCastResult CheckCast(']).replace(' override','')
mapping='\n'.join(block(mgr,k) for k in ['uint32 SpellMgr::GetSpellWithRankFor(','uint32 SpellMgr::GetSpellWithRank('])
base=(root/'apps/coa-tests/area52_dawnkeeper_illumination/harness.cpp').read_text();base=base[:base.index('struct AuraEffect')]
base=base.replace('@MAPPING@',mapping).replace('SPELL_PALADIN_ILLUMINATION_ENERGIZE=18350','SPELL_PALADIN_ILLUMINATION_ENERGIZE=18350,SPELL_PALADIN_HOLY_SHOCK_R1_DAMAGE=25912,SPELL_PALADIN_HOLY_SHOCK_R1_HEALING=25914')
base=base.replace('unsigned GetRank()const{return rank;}','unsigned GetRank()const{return rank;}bool IsRankOf(SpellInfo const* other)const{return first==other->first;}')
base=base.replace('unsigned GetSpellTwinFor(unsigned id,unsigned)const{return id;}','unsigned GetSpellTwinFor(unsigned id,unsigned)const{return id;}unsigned GetSpellTwinSource(unsigned id)const{return id;}')
base+=r'''
using SpellEffIndex=unsigned;using SpellCastResult=unsigned;
constexpr unsigned SPELL_FAILED_BAD_TARGETS=1,SPELL_FAILED_UNIT_NOT_INFRONT=2,SPELL_CAST_OK=0;
struct Unit{bool friendly=true,valid=true,front=true;unsigned calls=0,child=0;Unit*recipient=nullptr;bool IsFriendlyTo(Unit*u)const{return u->friendly;}bool IsValidAttackTarget(Unit*u)const{return u->valid;}bool isInFront(Unit*u)const{return u->front;}void CastSpell(Unit*target,unsigned id,bool triggered){assert(triggered);++calls;child=id;recipient=target;}};
struct Script{Unit*caster;Unit*target;SpellInfo const*info;Unit*GetCaster()const{return caster;}Unit*GetHitUnit()const{return target;}Unit*GetExplTargetUnit()const{return target;}SpellInfo const*GetSpellInfo()const{return info;}@METHODS@};
int main(){@SETUP@manager.chains();Unit caster,target;unsigned ranks=0;
for(auto const&[id,info]:manager.rows)if(info.first==20473){Script s{&caster,&target,&info};assert(s.Validate(&info));for(bool friendly:{false,true}){target.friendly=friendly;target.front=true;target.valid=true;caster.calls=0;assert(s.CheckCast()==SPELL_CAST_OK);s.HandleDummy(0);assert(caster.calls==1&&caster.recipient==&target);auto const*child=manager.GetSpellInfo(caster.child);assert(child&&child->rank==info.rank&&child->first==(friendly?25914u:25912u));target.front=false;assert(s.CheckCast()==(friendly?SPELL_CAST_OK:SPELL_FAILED_UNIT_NOT_INFRONT));target.valid=false;assert(s.CheckCast()==(friendly?SPELL_CAST_OK:SPELL_FAILED_BAD_TARGETS));}s.target=nullptr;assert(s.CheckCast()==SPELL_FAILED_BAD_TARGETS);caster.calls=0;s.HandleDummy(0);assert(caster.calls==0);++ranks;}
assert(ranks==7);SpellInfo unrelated;unrelated.first=635;Script wrong{&caster,&target,&unrelated};assert(!wrong.Validate(&unrelated));manager.rows.erase(25914);assert(!wrong.Validate(&unrelated));
}
'''
code=base.replace('@METHODS@',methods).replace('@SETUP@','\n'.join(setup))
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'t.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'t.cpp'),'-o',str(p/'t')],check=True);subprocess.run([str(p/'t')],check=True)
print('PASS whole native HolyShock Validate/CheckCast/HandleDummy and actual rank mapper for7ranks: friendly heal/hostile damage correct matchingchildrank, friendly behind/nonattackable allowed, hostile front/valid and null controls; missingdependency/unrelated validation. Target/cast stores adapted; full cost/cooldown/heal/damage delivery separate.')
