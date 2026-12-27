from pathlib import Path
import json,subprocess,tempfile,re
root=Path(__file__).resolve().parents[3];here=Path(__file__).resolve().parent
records=json.loads((here/'records.json').read_text());ids=[20243, 302035, 302036, 302037, 302038, 30016, 30022, 47497, 47498, 997476, 997477, 997478, 997479, 997480];selected={k:v for k,v in records.items() if int(k) in ids};assert len(selected)==len(ids)
s=(root/'src/server/game/Spells/SpellEffects.cpp').read_text()
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
weapon=block(s,'void Spell::EffectWeaponDmg(');family=block(weapon,'switch (m_spellInfo->SpellFamilyName)');weapon=weapon.replace(family,'switch(m_spellInfo->SpellFamilyName){'+block(family,'case SPELLFAMILY_WARRIOR:')+'}')
prior=(here/'rend_capstone_pipeline.py').read_text();literal=prior[prior.index("code=r'''")+10:prior.index("'''\ncode=code.replace")]
header=literal[:literal.index('@STATES@;')];header=header.replace('MAX_SPELL_EFFECTS=3,','').replace('SPELLFAMILY_WARRIOR=4,','SPELLFAMILY_WARRIOR=4,AURA_STATE_BLEEDING=1,');header=header.replace('constexpr int MAX_SPELL_EFFECTS=3;','');header+='\nconstexpr int MAX_SPELL_EFFECTS=3;\n'
info=literal[literal.index('struct SpellImplicitTargetInfo'):literal.index('struct Config')].replace('@POSITIVE@','')
unit=block(literal,'struct Unit{')+';';unit=unit.replace('int weapon=100;','int weapon=100;bool bleeding=false;').replace('Unit*ToPlayer()', 'bool HasAuraState(unsigned)const{return bleeding;}int GetRendAndTearBonus(Unit*,unsigned){return 20;}Unit*ToPlayer()').replace('bool MatchesSpellInteraction(unsigned,unsigned)const;','bool MatchesSpellInteraction(unsigned,unsigned)const{return false;}')
unit=unit.replace('bool physical){assert(attack==0','bool physical,int count=0,void* extra=nullptr,unsigned terms=0){assert(count==0&&!extra&&terms==0);assert(attack==0')

unit=unit.replace('int weapon=100;','int weapon=100;bool glyph=false,hasSunder=false;Aura sunder;')
unit=unit.replace('bool HasAuraOrTwin(unsigned)const{return false;}','bool HasAuraOrTwin(unsigned id)const{return id==58388&&glyph;}')
unit=unit.replace('Aura*GetAura(unsigned){return nullptr;}','Aura*GetAura(unsigned id){return id==58567&&hasSunder?&sunder:nullptr;}')
unit=unit.replace('void CastSpell(Unit*,unsigned,bool){assert(false);}','void CastSpell(Unit*t,unsigned id,bool triggered){assert(t&&id==58567&&triggered);t->hasSunder=true;t->sunder.ModStackAmount(1);}')
unit=unit.replace('assert(attack==0&&!normalized&&physical)','assert(attack==0&&normalized&&physical)')

manager='struct Manager{unsigned GetSpellTwinFor(unsigned id,unsigned){return id;}unsigned GetFirstSpellInChain(unsigned id){return id;}}manager;auto*sSpellMgr=&manager;'
spells=r'''
struct Spell{Unit*m_caster;Unit*unitTarget;SpellInfo*m_spellInfo;struct Targets{Unit*primary=nullptr;Unit*GetUnitTarget(){return primary;}}m_targets{};int effectHandleMode=1,m_attackType=0,m_damage=0;unsigned m_spellSchoolMask=1,combo=0;float m_scriptWeaponDamageMultiplier=1,m_area52AgilityCriticalDamage=0;std::list<TargetInfo>m_UniqueTargetInfo{{7}};int CalculateSpellDamage(unsigned i,Unit*){return m_spellInfo->Effects[i].BasePoints+m_spellInfo->Effects[i].DieSides;}SpellInfo const*GetTriggeredByAuraSpellInfo(){return nullptr;}void AddComboPointGain(Unit*,unsigned n){combo+=n;}void EffectWeaponDmg(SpellEffIndex);};
'''
preamble='struct Spell;struct Unit;using Player=Unit;struct ItemTemplate{int InventoryType=0;};struct Item{ItemTemplate info;ItemTemplate*GetTemplate(){return &info;}};struct Aura{unsigned stacks=0;void ModStackAmount(int n){stacks=std::min(5u,stacks+unsigned(n));}unsigned GetStackAmount(){return stacks;}};'
helper='namespace AscensionBattlegroundCombat{unsigned ActiveStatTerms(void const*,void const*,unsigned){return 0;}}namespace AscensionFreePick{bool Applies(Unit const*p){return p&&p->area;}float AgilityAttackPower(Unit*,bool){return 0;}float AgilityWeaponDamage(Unit*,int,bool,bool){return 0;}}namespace AscensionMysticEnchant{bool DefiasGrapeShotEligible(Unit*,unsigned){return false;}}struct TargetInfo{unsigned effectMask=7;};'

cases=[]
for id,v in selected.items():
 r=v['fields'];signed=lambda n:n-2**32 if n>=2**31 else n
 assert r[208]==4 and r[210]&64 and r[72]==31 and r[73]==121
 cases.append('{SpellInfo info;info.Id='+id+';info.SpellFamilyName=4;info.SpellFamilyFlags[0]='+str(r[209])+';info.SpellFamilyFlags[1]='+str(r[210])+';'+''.join('info.Effects['+str(i)+'].Effect='+str(r[71+i])+';info.Effects['+str(i)+'].BasePoints='+str(signed(r[80+i]))+';info.Effects['+str(i)+'].DieSides='+str(signed(r[74+i]))+';'for i in range(3))+'Run(info);}')
run=r"""
void Run(SpellInfo&info){for(int weapon:{0,100,128})for(unsigned stacks=0;stacks<=5;++stacks)for(bool glyph:{false,true}){Unit owner,target;owner.weapon=weapon;owner.glyph=glyph;target.hasSunder=stacks>0;target.sunder.stacks=stacks;Spell spell{&owner,&target,&info};spell.m_targets.primary=&target;for(unsigned i=0;i<3;++i)if(info.Effects[i].Effect==31||info.Effects[i].Effect==121)spell.EffectWeaponDmg(i);unsigned finalStacks=std::min(5u,stacks+(glyph?2u:1u));assert(target.hasSunder&&target.sunder.stacks==finalStacks);int pct=info.Effects[1].BasePoints+info.Effects[1].DieSides;int flat=info.Effects[2].BasePoints+info.Effects[2].DieSides;int expected=int(float(weapon)*pct/100.f)+int(finalStacks)*flat;assert(spell.m_damage==expected&&owner.rolls==1&&owner.doneCalls==1&&target.takenCalls==1);auto calls=owner.rolls;spell.effectHandleMode=3;spell.EffectWeaponDmg(2);assert(owner.rolls==calls);}}
int main(){@CASES@}
""".replace('@CASES@',''.join(cases))

code=header+info+preamble+manager+unit+helper+spells+weapon+run
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS full native EffectWeaponDmg Warrior/Devastate case with9normal+5Pound ranks: normalized weaponpercent then flatperSunder, immediateSunder cast, stack0..5, glyphextra stack/cap, zero/positiveweapon, single roll/bonus delivery and wrongstage. Weaponstats, glyph ownership and Sunder aura application are explicit service adapters; Pound ownLacerate damage callback separately tested.')
