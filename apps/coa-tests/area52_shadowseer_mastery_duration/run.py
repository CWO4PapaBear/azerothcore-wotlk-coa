from pathlib import Path
import json,os,struct,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
records=json.loads((scope/'dependency-records.json').read_text())
for id,amount in [(31584,2000),(31585,4000),(31586,6000)]:
 r=records[str(id)]['fields'];assert r[72]==6 and r[96]==107 and r[111]==1 and r[81]+r[75]==amount
raw=(scope/'dbc/SpellDuration.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);durations={r[0]:r[1] for r in struct.iter_unpack('<Iiii',raw[20:20+n*z])}
for id in [91234,1191234]:assert durations[records[str(id)]['fields'][40]]==15000
player=(root/'src/server/game/Entities/Player/Player.cpp').read_text();player=player[player.index('void Player::ApplyTargetedSpellModTrackingDamage('):];a=player.index('    if (shadowReach > similarRange)');end=player[a:player.index('\n}',a)]
base=(root/'apps/coa-tests/area52_shadowseer_talent_modifiers/harness.cpp').read_text();base=base[:base.index('int main()')]
base=base.replace('struct Aura{','struct OwnerAura{').replace('Aura*ownerAura','OwnerAura*ownerAura').replace('AuraAlsoModifiesCastingTime(Aura*)','AuraAlsoModifiesCastingTime(OwnerAura*)')
base=base.replace('struct Unit{','struct Player;struct SpellInfo;\nstruct Unit{Player*modOwner=nullptr;Player*GetSpellModOwner(){return modOwner;}int CalcSpellDuration(SpellInfo const*);')
base=base.replace('struct SpellInfo{','struct SpellInfo{unsigned Id=91234;int duration=15000;void*DurationEntry=this;int GetDuration()const{return duration;}')
base=base.replace('struct Player{','struct Player{unsigned rank=0,dispatches=0;void ApplySpellMod(unsigned id,unsigned op,int&value){assert(op==1);++dispatches;if((id==91234||id==1191234)&&rank)value=int(calc(op,float(value),{{107,int(rank*2000),int(31583+rank),1}}));}')
base=base.replace('@LAMBDA@',block(player,'auto calculateSpellMod =')+';').replace('@END@',end)
duration=block((root/'src/server/game/Spells/Auras/SpellAuras.cpp').read_text(),'int32 Aura::CalcMaxDuration(')
base=base.replace('; return basevalue;', ';\nreturn basevalue;')
code=base+r'''
int Unit::CalcSpellDuration(SpellInfo const*info){return info->GetDuration();}
struct Aura{SpellInfo const*m_spellInfo;bool passive=false;bool IsPassive()const{return passive;}unsigned GetId()const{return m_spellInfo->Id;}int32 CalcMaxDuration(Unit*)const;};
struct Scripts{void OnCalcMaxDuration(Aura const*,int&)const{}}scripts,*sScriptMgr=&scripts;
@DURATION@
int main(){Unit caster;Player p;caster.modOwner=&p;SpellInfo info;Aura aura{&info};for(unsigned rank=0;rank<=3;++rank){p.rank=rank;for(unsigned id:{91234u,1191234u}){info.Id=id;assert(aura.CalcMaxDuration(&caster)==15000+int(rank*2000));assert(aura.CalcMaxDuration(nullptr)==15000);}info.Id=686;assert(aura.CalcMaxDuration(&caster)==15000);}info.Id=91234;info.duration=-1;unsigned calls=p.dispatches;assert(aura.CalcMaxDuration(&caster)==-1&&p.dispatches==calls);info.duration=15000;info.DurationEntry=nullptr;aura.passive=true;assert(aura.CalcMaxDuration(&caster)==-1&&p.dispatches==calls);aura.passive=false;caster.modOwner=nullptr;assert(aura.CalcMaxDuration(&caster)==15000);}
''';code=code.replace('@DURATION@',duration)
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS whole native AuraCalcMaxDuration->modowner operation1->native Player modifier lambda/finalizer for all3MindMastery ranks and bothactual BrillianceAura variants15+2/4/6s; no source/no owner/no caster, permanent/passive/no unrelated duration controls. Native target eligibility separately tested. Unit base-duration and spellmod enumeration adapters; no live aura insertion.')
