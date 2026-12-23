from pathlib import Path
import os,json,re,struct,tempfile,subprocess
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
p=(R/'src/server/game/Entities/Player/Player.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text();holy=(R/'src/server/coa/Area52HolyContracts.h').read_text()
elig=block(p,'        if (mod->spellId == 17322 ||');native='\n'.join(block(info,k) for k in ['bool SpellEffectInfo::IsAreaAuraEffect(', 'bool SpellEffectInfo::IsUnitOwnedAuraEffect(', 'bool SpellEffectInfo::IsAura() const','bool SpellEffectInfo::IsAura(AuraType aura)', 'bool SpellInfo::HasEffect(', 'bool SpellInfo::HasAura(', 'bool SpellInfo::IsChanneled(', 'uint32 SpellInfo::CalcCastTime('])+'\nnamespace Area52Holy{'+block(holy,'inline bool DamagingSpell(')+'}\n'
native+='bool Player::Eligible(SpellInfo const*spellInfo,Mod const*mod){if(AscensionFreePick::Applies(this)){'+elig+'}return false;}'
defs=(R/'src/server/shared/SharedDefines.h').read_text()+(R/'src/server/game/Spells/SpellDefines.h').read_text()+(R/'src/server/game/Spells/Auras/SpellAuraDefines.h').read_text();defs+=(R/'src/server/game/Entities/Player/Player.h').read_text();defs+=(R/'src/server/game/Entities/Player/Player.h').read_text();names=set(re.findall(r'\b(?:SPELL_EFFECT|SPELL_AURA|SPELL_ATTR[0-9]+|SPELLMOD|CLASS)_[A-Z0-9_]+\b',native));constants=[]
for name in sorted(names | {'SPELLMOD_PCT'}):
 m=re.search(r'\b'+name+r'\s*=\s*(0x[0-9a-fA-F]+|\d+)',defs);assert m,name;constants.append('constexpr unsigned '+name+'='+m[1]+';')
def rows(name,fmt):
 b=(T/'dbc'/(name+'.dbc')).read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);return list(struct.iter_unpack(fmt,b[20:20+n*z]))
ranges={r[0]:r for r in rows('SpellRange','<'+str((len((T/'dbc/SpellRange.dbc').read_bytes()) and struct.unpack_from('<I',(T/'dbc/SpellRange.dbc').read_bytes(),12)[0])//4)+'I')}
times={r[0]:r[1] for r in rows('SpellCastTimes','<Iiii')};records=json.loads((T/'dependency-records.json').read_text());setup=[]
for id,v in records.items():
 f=v['fields'];cast=times.get(f[28],0);maximum=struct.unpack('<f',struct.pack('<I',ranges[f[46]][3]))[0] if f[46] in ranges else 0
 setup.append('{auto&i=manager.spells['+id+'];i.Id='+id+';i.AttributesEx='+str(f[5])+'u;i.SpellFamilyName='+str(f[208])+';i.SpellFamilyFlags={'+','.join(map(str,f[209:212]))+'};manager.times['+id+']={'+str(cast)+'};i.CastTimeEntry=&manager.times['+id+'];manager.ranges['+id+']={{'+str(float(maximum))+'f}};i.RangeEntry=&manager.ranges['+id+'];')
 for slot in range(3):setup.append('i.Effects['+str(slot)+']={'+','.join(map(str,[f[71+slot],f[95+slot],f[116+slot]]))+'};')
 setup.append('}')
own=[]
for id in [17322,17323,817323]:
 f=records[str(id)]['fields'];amount=f[80]+f[74];assert f[95]==107 and f[110]==3;own.append((id,amount))
assert [a for id,a in own]==[2,4,6]
queue=json.loads((T/'queue.json').read_text());mindsear=next(q['all_ranks'] for q in queue if q['root']==48045)
code=Path(__file__).with_name('eligibility.cpp').read_text().replace('@CONSTANTS@','\n'.join(constants)).replace('@NATIVE@',native).replace('@SETUP@',''.join(setup)).replace('@SEAR@',','.join(map(str,mindsear)))
func=p[p.index('void Player::ApplyTargetedSpellModTrackingDamage('):];start=func.index('    if (shadowReach > similarRange)');end=func.index('\n}',start);final=func[start:end];lam=block(func,'auto calculateSpellMod =')+';'
math=(R/'apps/coa-tests/area52_shadowseer_talent_modifiers/harness.cpp').read_text();math=math[:math.index('int main()')];math=math.replace('bool Applies(void*){return true;}','bool enabled=true;bool Applies(void*){return enabled;}').replace('@LAMBDA@',lam).replace('@END@',final+'\n')
tests=[]
for id,amount in own:
 tests.append('for(int a:{0,1,3,4,8})for(int b:{0,1,2,5}){AscensionFreePick::enabled=true;auto actual=player.calc(SPELLMOD_RANGE,30,{{107,'+str(amount)+','+str(id)+',SPELLMOD_RANGE},{107,a,11100,SPELLMOD_RANGE},{107,b,829003,SPELLMOD_RANGE},{107,2,999999,SPELLMOD_RANGE},{107,-3,16757,SPELLMOD_RANGE}});assert(close(actual,29+std::max('+str(amount)+',a+b)));AscensionFreePick::enabled=false;assert(close(player.calc(SPELLMOD_RANGE,30,{{107,'+str(amount)+','+str(id)+',SPELLMOD_RANGE},{107,a,11100,SPELLMOD_RANGE},{107,b,829003,SPELLMOD_RANGE}}),30+'+str(amount)+'+a+b));}')
math+='int main(){Player player;'+''.join(tests)+'}'
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 for name,body in [('eligibility',code),('arithmetic',math)]:
  (d/(name+'.cpp')).write_text(body);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(d/(name+'.cpp')),'-o',str(d/name)],check=True);subprocess.run([str(d/name)],check=True)
print('PASS nativeShadowReach2/4/6yard modifiers: actual798records throughnativeIsAura/HasEffect/HasAura/IsChanneled/CalcCastTime/DamagingSpell + exactPlayereligibilitybranch; allMindSear227triggerchannels nowadmitted, ordinarycasts/channels/heals/buffs/instant/missingchild/zeroRange/mode controls. Whole nativePlayer modifierlambda/finalarithmetic nonstackagainstpositiveaggregateofmultipleknownsimilarfamilies, unrelatedrangeandnegativepenalties preserved,legacyunchanged. Dusk-added positiveflatcasttime qualifies onlymatchedinstantdamagingspells; noDusk/zero/negative/percent/unrelated/heal andHolyReachcontrols retained. World/owner/castmod/metadata stores adapters; opcode layout/rank/lifecycle separatelyqualified.')
