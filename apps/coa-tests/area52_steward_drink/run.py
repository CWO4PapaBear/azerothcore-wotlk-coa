from pathlib import Path
import json, subprocess, tempfile
root=Path(__file__).resolve().parents[3]
s=(root/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text()
a=s.index('void AuraEffect::UpdatePeriodic(Unit* caster)')
a=s.index('case 430:',a); b=s.index('case 58549:',a)
rows=json.loads(Path(__file__).with_name('item-use-records.json').read_text())
ids={430,431,432,1133,1135,1137,22734,34291,27089}
rows=[x for x in rows if x['spell'] in ids]
assert len(rows)==9
cases=[]
for x in rows:
 r=x['record']; assert r[95]==85 and r[96]==226 and r[99]==2200
 cases.append(f'Check({x["spell"]},{r[81]+1});')
code=r'''
#include <cassert>
#define LOG_ERROR(...) ((void)0)
constexpr int SPELL_AURA_MOD_POWER_REGEN=85;
struct Unit {bool player=true,arena=false;bool IsPlayer(){return player;}Unit* ToPlayer(){return this;}bool InArena(){return arena;}};
struct AuraEffect;
struct Aura {AuraEffect* effect=nullptr;AuraEffect* GetEffect(int){return effect;}};
struct AuraEffect {int id=0,type=85,amount=0,m_tickNumber=1;bool m_isPeriodic=true;Aura* base=nullptr;int GetId(){return id;}int GetAuraType(){return type;}int GetAmount(){return amount;}void ChangeAmount(int n){amount=n;}Aura* GetBase(){return base;}void UpdatePeriodic(Unit* caster){switch(GetId()){@BODY@ default:break;}}};
void Check(int id,int amount){
 Unit p;AuraEffect regen;Aura aura{&regen};AuraEffect periodic;periodic.id=id;periodic.amount=amount;periodic.base=&aura;
 periodic.UpdatePeriodic(nullptr);assert(periodic.m_isPeriodic&&regen.amount==0);
 p.player=false;periodic.UpdatePeriodic(&p);assert(periodic.m_isPeriodic&&regen.amount==0);p.player=true;
 periodic.UpdatePeriodic(&p);assert(!periodic.m_isPeriodic&&regen.amount==amount);
 p.arena=true;periodic.m_isPeriodic=true;
 for(int tick=1;tick<=4;++tick){periodic.m_tickNumber=tick;periodic.UpdatePeriodic(&p);int expected=tick==1?0:tick==2?amount*5/3:tick==3?amount*4/3:amount;assert(regen.amount==expected);assert(periodic.m_isPeriodic==(tick<4));}
 periodic.m_isPeriodic=true;regen.type=999;regen.amount=7;periodic.UpdatePeriodic(&p);assert(!periodic.m_isPeriodic&&regen.amount==7);
 aura.effect=nullptr;periodic.m_isPeriodic=true;periodic.UpdatePeriodic(&p);assert(periodic.m_isPeriodic);
}
int main(){@CASES@}
'''.replace('@BODY@',s[a:b]).replace('@CASES@',''.join(cases))
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True)
 subprocess.run([str(p/'check')],check=True)
print('PASS native drink UpdatePeriodic branch for all 9 conjured water ranks: exact regen amounts, ordinary activation, arena 0/166/133/100 percent ramp, null/nonplayer and malformed aura guards. Timer delivery and aggregate mana regeneration covered separately; aura object APIs are adapters.')
