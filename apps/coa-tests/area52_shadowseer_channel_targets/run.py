
from pathlib import Path
import ast,json,os,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
native=(R/'src/server/game/Spells/Spell.cpp').read_text();taming=(R/'src/server/coa/AscensionTaming.cpp').read_text();base=(R/'apps/coa-tests/area52_dominate_undead/target.py').read_text();code=next(n.value for n in ast.walk(ast.parse(base)) if isinstance(n,ast.Constant) and isinstance(n.value,str) and 'struct AuraApplication' in n.value);code=code[:code.index('int main()')]
code=code.replace('SPELLMOD_RANGE=1','SPELLMOD_RANGE=5').replace('bool IsWithinDistInMap(Unit*,float){return inRange;}','float queriedRange=0;bool IsWithinDistInMap(Unit*,float value){queriedRange=value;return inRange;}')
code=code.replace('float GetMaxRange(bool){return 30;}','float range=30;float GetMaxRange(bool){return range;}')
code=code.replace('bool UpdateChanneledTargetList();','bool UpdateChanneledTargetList();void Init();')
a=native.index('            uint8 mask = (1 << i);');loop=block(native[a:],'            for (auto ihit =')
code+='void Spell::Init(){m_channelTargetEffectMask=0;for(uint8 i=0;i<3;++i){uint8 mask=1<<i;'+loop+'}}\n'
records=json.loads((T/'dependency-records.json').read_text());queue=json.loads((T/'queue.json').read_text());b=(T/'dbc/SpellRange.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);ranges={r[0]:struct.unpack('<f',struct.pack('<I',r[3]))[0] for r in struct.iter_unpack('<'+str(z//4)+'I',b[20:20+n*z])}
cases=[]
for row in queue:
 if row['key'] not in ['ability:3203','ability:354','ability:2715','ability:2752','ability:2726']:continue
 for id in row['all_ranks']:
  r=records[str(id)]['fields'];mask=sum(1<<i for i in range(3) if r[71+i]==6);assert mask
  cases.append('Run('+','.join(map(str,[id,mask,*r[71:74]]))+','+str(ranges[r[46]])+'f);')
code+=r"""
void Run(unsigned id,uint8 mask,int a,int b,int c,float range){for(int mode=0;mode<6;++mode){Player p;Unit target;target.guid=2;target.app.mask=mask;enemy=&target;Info info;info.Id=id;info.range=range;info.Effects[0].Effect=a;info.Effects[1].Effect=b;info.Effects[2].Effect=c;Spell spell;spell.m_spellInfo=&info;spell.m_caster=&p;spell.m_UniqueTargetInfo={{0,mask,2}};spell.Init();assert(spell.m_channelTargetEffectMask==mask);
if(mode==1)target.alive=false;if(mode==2)p.inRange=false;if(mode==3)target.present=false;if(mode==4)enemy=nullptr;if(mode==5)spell.m_UniqueTargetInfo.front().missCondition=1;
assert(spell.UpdateChanneledTargetList()==(mode==0));if(mode==0)assert(p.queriedRange==range+std::min(3.f,range*.1f));}
if(a==6&&c==6&&b==0){Player p;Unit target;target.guid=2;target.app.mask=4;enemy=&target;Info info;info.Id=id;info.range=range;info.Effects[1].Effect=0;Spell spell;spell.m_spellInfo=&info;spell.m_caster=&p;spell.m_UniqueTargetInfo={{0,4,2}};spell.Init();assert(spell.m_channelTargetEffectMask==4&&spell.UpdateChanneledTargetList());}
}
int main(){@CASES@ Player p;Info info;Spell noTarget;noTarget.m_spellInfo=&info;noTarget.m_caster=&p;noTarget.m_channelTargetEffectMask=0;enemy=nullptr;assert(noTarget.UpdateChanneledTargetList());}
""".replace('@CASES@',''.join(cases))
code=code.replace('@IS@',block(taming,'bool IsArea52Domination(')).replace('@ATTENTION@',block(taming,'bool HasDominationAttention(')).replace('@UPDATE@',block(native,'bool Spell::UpdateChanneledTargetList('))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS exact native surviving-target mask initialization and whole UpdateChanneledTargetList for'+str(len(cases))+'channel ranks:alive/range with10percent<=3yard tolerance, removedaura/missingtarget/miss reject, no-target fastpath, MindFlay snare-immune E0 removed butE2continues. Object/aura/geometry/spellmod and channel cancel transport adapted.')
