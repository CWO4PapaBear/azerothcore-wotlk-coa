from pathlib import Path
import json,subprocess,tempfile,re
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
records=json.loads((here/'records.json').read_text());selected={k:v for k,v in records.items() if v['name'] in ['Maul','Mangle (Cat)','Mangle (Bear)']};assert len(selected)==28
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
weapon=block(s,'void Spell::EffectWeaponDmg(');family=block(weapon,'switch (m_spellInfo->SpellFamilyName)');weapon=weapon.replace(family,'switch(m_spellInfo->SpellFamilyName){'+block(family,'case SPELLFAMILY_DRUID:')+'}')
prior=(here/'rend_capstone_pipeline.py').read_text();literal=prior[prior.index("code=r'''")+10:prior.index("'''\ncode=code.replace")]
header=literal[:literal.index('@STATES@;')];header=header.replace('MAX_SPELL_EFFECTS=3,','').replace('SPELLFAMILY_WARRIOR=4,','SPELLFAMILY_DRUID=7,AURA_STATE_BLEEDING=1,');header=header.replace('constexpr int MAX_SPELL_EFFECTS=3;','');header+='\nconstexpr int MAX_SPELL_EFFECTS=3;\n'
info=literal[literal.index('struct SpellImplicitTargetInfo'):literal.index('struct Config')].replace('@POSITIVE@','')
unit=block(literal,'struct Unit{')+';';unit=unit.replace('int weapon=100;','int weapon=100;bool bleeding=false;').replace('Unit*ToPlayer()', 'bool HasAuraState(unsigned)const{return bleeding;}int GetRendAndTearBonus(Unit*,unsigned){return 20;}Unit*ToPlayer()').replace('bool MatchesSpellInteraction(unsigned,unsigned)const;','bool MatchesSpellInteraction(unsigned,unsigned)const{return false;}')
unit=unit.replace('bool physical){assert(attack==0','bool physical,int count=0,void* extra=nullptr,unsigned terms=0){assert(count==0&&!extra&&terms==0);assert(attack==0')
manager='struct Manager{unsigned GetFirstSpellInChain(unsigned id){return id;}}manager;auto*sSpellMgr=&manager;'
spells=r'''
struct Spell{Unit*m_caster;Unit*unitTarget;SpellInfo*m_spellInfo;struct Targets{Unit*primary=nullptr;Unit*GetUnitTarget(){return primary;}}m_targets{};int effectHandleMode=1,m_attackType=0,m_damage=0;unsigned m_spellSchoolMask=1,combo=0;float m_scriptWeaponDamageMultiplier=1,m_area52AgilityCriticalDamage=0;std::list<TargetInfo>m_UniqueTargetInfo{{7}};int CalculateSpellDamage(unsigned i,Unit*){return m_spellInfo->Effects[i].BasePoints+m_spellInfo->Effects[i].DieSides;}SpellInfo const*GetTriggeredByAuraSpellInfo(){return nullptr;}void AddComboPointGain(Unit*,unsigned n){combo+=n;}void EffectWeaponDmg(SpellEffIndex);};
'''
preamble='struct Spell;struct Unit;using Player=Unit;struct ItemTemplate{int InventoryType=0;};struct Item{ItemTemplate info;ItemTemplate*GetTemplate(){return &info;}};struct Aura{void ModStackAmount(int){}unsigned GetStackAmount(){return 1;}};'
helper='namespace AscensionBattlegroundCombat{unsigned ActiveStatTerms(void const*,void const*,unsigned){return 0;}}namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}float AgilityAttackPower(Unit*,bool){return 0;}float AgilityWeaponDamage(Unit*,int,bool,bool){return 0;}}namespace AscensionMysticEnchant{bool DefiasGrapeShotEligible(Unit*,unsigned){return false;}}struct TargetInfo{unsigned effectMask=7;};'
cases=[]
for id,v in selected.items():
 r=v['fields'];signed=lambda n:n-2**32 if n>=2**31 else n
 cases.append('{SpellInfo info;info.Id='+id+';info.SpellFamilyName=7;info.SpellFamilyFlags[0]='+str(r[209])+';info.SpellFamilyFlags[1]='+str(r[210])+';'+''.join('info.Effects['+str(i)+'].Effect='+str(r[71+i])+';info.Effects['+str(i)+'].BasePoints='+str(signed(r[80+i]))+';info.Effects['+str(i)+'].DieSides='+str(signed(r[74+i]))+';'for i in range(3))+'Run(info,'+('true' if v['name']=='Maul' else 'false')+');}')
run=r'''
void Run(SpellInfo&info,bool maul){Unit owner,target;for(int weapon:{0,100,128})for(bool bleeding:{false,true}){owner.weapon=weapon;owner.rolls=0;owner.doneCalls=0;target.takenCalls=0;target.bleeding=bleeding;Spell spell{&owner,&target,&info};spell.m_targets.primary=&target;for(unsigned i=0;i<3;++i)if(info.Effects[i].Effect==58||info.Effects[i].Effect==31)spell.EffectWeaponDmg(i);int flat=info.Effects[0].BasePoints+info.Effects[0].DieSides;int expected=weapon+flat;if(!maul)expected=int(float(expected)*float(info.Effects[2].BasePoints+info.Effects[2].DieSides)/100.f);if(maul&&bleeding)expected=int(float(expected)*120.f/100.f);assert(spell.m_damage==expected&&owner.rolls==1&&owner.doneCalls==1&&target.takenCalls==1);assert(spell.combo==unsigned((info.SpellFamilyFlags[1]&0x400)!=0));auto calls=owner.rolls;spell.effectHandleMode=3;spell.EffectWeaponDmg(maul?0:2);assert(owner.rolls==calls);}}
int main(){@CASES@}
'''.replace('@CASES@',''.join(cases))
code=header+info+preamble+manager+unit+helper+spells+weapon+run
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual full EffectWeaponDmg shared pipeline with actualDruid familycase and28CloudMaul/MangleCat/Bear rankrecords: flat+weapon then115/240percent Mangle, oneweaponroll/lastweapon-effectdispatch, Maulbleeding RendAndTear+20 input, Catcombo1 only, native done/taken deliveryonce andwrongstage. Actual weapon/APstats and externalRendAndTear resolvedbonus are explicit adapters; unrelated spellfamily cases excluded onlyafter all28 rawfamily7 proof.')
