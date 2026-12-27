
from pathlib import Path
import json,os,subprocess,tempfile
R=Path(__file__).resolve().parents[3];T=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
metadata=(R/'src/server/coa/Area52Shadowseer.inc').read_text();priest=(R/'src/server/coa/AscensionDummyFixPriest.cpp').read_text();cast=(R/'src/server/game/Spells/Spell.cpp').read_text();mgr=(R/'src/server/game/Spells/SpellMgr.cpp').read_text();player=(R/'src/server/game/Entities/Player/Player.cpp').read_text();info=(R/'src/server/game/Spells/SpellInfo.cpp').read_text()
focus=block(metadata,'bool InnerFocusBlocks(')
a=metadata.index('        if (info->Id == 14751)');b=metadata.index('        if (info->Id == Pure',a);metadata=metadata[a:b]
a=priest.index('        if (source == 14751');b=priest.index(';',priest.index('unit->CastSpell',a))+1;apply=priest[a:b]
a=priest.index('        if (source == 14751',b);b=priest.index(';',priest.index('unit->RemoveAurasDueToSpell',a))+1;remove=priest[a:b]
a=cast.index('    if (Player* player = m_caster->ToPlayer(); AscensionFreePick::Applies(player) &&\n        !IsTriggered() && player->HasAura(14751');b=cast.index(';',cast.index('SetScriptValue(14751',a))+1;snapshot=cast[a:b]
hit=block((R/'src/server/coa/Area52Shadowseer.inc').read_text(),'        if (player && target && AscensionFreePick::Applies(player) &&')
a=mgr.index('    if (Player* player = eventInfo.GetActor() ? eventInfo.GetActor()->ToPlayer() : nullptr;\n        Area52Shadowseer::InnerFocusBlocks');b=mgr.index('return false;',a)+len('return false;');gate=mgr[a:b]
a=player.index('        uint32 const modifierSource = sSpellMgr->GetSpellTwinSource(mod->spellId);');b=player.index('        if (mod->spellId == 17322',a);modifier=player[a:b]
records=json.loads((T/'dependency-records.json').read_text());controls=json.loads((T/'inner-focus-and-harvest-control-records.json').read_text())['controls'];records={**controls,**records}
setup=[]
for sid in [14751,814751,814752,8092,2060,17,6788,635,19750,32546,139,2061,585]:
 r=records[str(sid)]['fields'];setup.append('{auto&i=manager.spells['+str(sid)+'];i.Id='+str(sid)+';i.SpellFamilyName='+str(r[208])+';i.SpellFamilyFlags={'+','.join(map(str,r[209:212]))+'};i.ProcFlags='+str(r[34])+';i.ProcCharges='+str(r[36])+';')
 for slot in range(3):setup.append('i.Effects['+str(slot)+']={'+','.join(map(str,[r[71+slot],r[95+slot],r[116+slot]]))+'};')
 setup.append('}')
assert records['14751']['fields'][122:131]==[12289,0,0,4096,0,0,536870912,0,0]
assert records['814751']['fields'][125:128]==[12288,0,0]
assert records['14751']['fields'][80:83]==[4294967195,24,4294957295]
assert records['814751']['fields'][81]==4294967245 and records['814752']['fields'][80]==4294967225
code=r"""
#include <array>
#include <cassert>
#include <map>
#include <set>
#include <vector>
using uint32=unsigned;constexpr unsigned EFFECT_0=0,SPELL_AURA_NONE=0,SPELL_MISS_NONE=0;
struct flag96:std::array<unsigned,3>
{
    flag96(unsigned a=0,unsigned b=0,unsigned c=0):std::array<unsigned,3>{a,b,c}{} explicit operator bool()const{return (*this)[0]||(*this)[1]||(*this)[2];}
};
flag96 operator&(flag96 const&a,flag96 const&b){flag96 r{};for(int i=0;i<3;++i)r[i]=a[i]&b[i];return r;}
struct SpellInfo
{
    unsigned Id=0,SpellFamilyName=0,ProcFlags=0,ProcCharges=0;flag96 SpellFamilyFlags{};
    struct Effect{unsigned Effect,ApplyAuraName,TriggerSpell;}Effects[3]{};
    bool IsAffected(uint32,flag96 const&)const;
};
@AFFECTED@
struct Unit;using Player=Unit;struct Spell;namespace Area52Shadowseer{bool Matches(Player*,SpellInfo const*,unsigned);}
namespace AscensionFreePick{bool enabled=true;bool Applies(Player const*p);}
struct Unit
{
    bool player=true,focus=false,alive=true,hostile=true,helper=false;unsigned guid=1;std::vector<unsigned>casts;
    Unit*ToPlayer(){return player?this:nullptr;}unsigned GetGUID(){return guid;}
    bool HasAura(unsigned id,unsigned caster){return id==14751&&focus&&caster==guid;}
    bool IsAlive(){return alive;}bool IsValidAttackTarget(Unit*u){return u&&u->hostile;}
    void CastSpell(Unit*target,unsigned id,bool trigger){assert(target&&trigger);casts.push_back(id);if(id==814751)helper=true;}
    void RemoveAurasDueToSpell(unsigned id,unsigned caster){assert(id==814751&&caster==guid);helper=false;}
    bool MatchesSpellInteraction(unsigned id,unsigned root)const{return id==root;}bool Allows(SpellInfo const*,unsigned,Spell*)const;
};
namespace AscensionFreePick{bool Applies(Player const*p){return enabled&&p;}}
struct Spell
{
    Unit*m_caster;SpellInfo const*info;bool triggered=false;std::map<unsigned,unsigned>values;
    bool IsTriggered(){return triggered;}unsigned GetScriptValue(unsigned id)const{auto i=values.find(id);return i==values.end()?0:i->second;}
    void SetScriptValue(unsigned id,unsigned value){values[id]=value;}SpellInfo const*GetSpellInfo(){return info;}
    void Snapshot(){@SNAPSHOT@}
    void Impact(Unit*target,unsigned miss){using namespace Area52Shadowseer;Spell*spell=this;Player*player=m_caster->ToPlayer();@HIT@}
};
namespace Area52Shadowseer
{
    bool Matches(Player*,SpellInfo const*info,unsigned root){return info&&info->Id==root;}
    @FOCUS@
    void Metadata(SpellInfo*info){@METADATA@}
}
struct Aura{unsigned caster=1;unsigned GetCasterGUID(){return caster;}};
void Apply(Unit*unit,Aura*aura){unsigned source=14751;@APPLY@}
void Remove(Unit*unit,Aura*aura){unsigned source=14751;@REMOVE@}
struct Event
{
    Unit*actor;SpellInfo const*info;Spell*cast;
    Unit*GetActor(){return actor;}SpellInfo const*GetSpellInfo(){return info;}Spell*GetProcSpell(){return cast;}
};
struct Manager
{
    std::map<unsigned,SpellInfo>spells;std::map<unsigned,int>proc;
    int const*GetSpellProcEntry(unsigned id){return &proc[id];}
    unsigned GetSpellTwinSource(unsigned id){return id;}
    bool Gate(int const&procEntry,Event&eventInfo){@GATE@
    return true;
}
}manager;auto*sSpellMgr=&manager;
bool Unit::Allows(SpellInfo const*spellInfo,unsigned id,Spell*spell)const
{
    struct Mod{unsigned spellId;}value{id};auto*mod=&value;
    if(AscensionFreePick::enabled){@MODIFIER@}return true;
}
int main()
{
    @SETUP@
    auto&parent=manager.spells[14751];auto&helper=manager.spells[814751];
    Area52Shadowseer::Metadata(&parent);Area52Shadowseer::Metadata(&helper);
    assert(parent.ProcFlags==0&&parent.ProcCharges==1);
    assert(helper.ProcFlags==0&&helper.ProcCharges==0&&helper.Effects[0].Effect==0&&helper.Effects[0].TriggerSpell==0);
    auto mask=[](unsigned n){flag96 f{};f[0]=n;return f;};
    for(unsigned id:{17u,2060u,8092u})assert(manager.spells[id].IsAffected(6,mask(12289)));
    assert(manager.spells[2060].IsAffected(6,mask(4096))&&!manager.spells[8092].IsAffected(6,mask(4096)));
    assert(manager.spells[6788].IsAffected(6,mask(536870912))&&!manager.spells[17].IsAffected(6,mask(536870912)));
    assert(manager.spells[2060].IsAffected(6,mask(12288))&&manager.spells[8092].IsAffected(6,mask(12288))&&!manager.spells[17].IsAffected(6,mask(12288)));
    for(bool realm:{false,true})for(bool isPlayer:{false,true})for(bool own:{false,true})
    {
        AscensionFreePick::enabled=realm;Unit player;player.player=isPlayer;Aura aura;aura.caster=own?1:2;
        Apply(&player,&aura);assert(player.helper==(realm&&isPlayer&&own));Remove(&player,&aura);assert(!player.helper);
    }
    AscensionFreePick::enabled=true;Unit player,target;player.focus=true;Aura aura;Apply(&player,&aura);
    Spell bolt{&player,&manager.spells[8092],false,{}};bolt.Snapshot();assert(bolt.GetScriptValue(14751));
    player.focus=false;Remove(&player,&aura);assert(!player.helper);
    bolt.Impact(&target,0);assert(player.casts.back()==814752);auto n=player.casts.size();bolt.Impact(&target,0);assert(player.casts.size()==n);
    for(unsigned id:{635u,19750u,32546u,139u,2060u,2061u,585u})
    {
        auto*info=&manager.spells[id];player.focus=true;Spell cast{&player,info,false,{}};cast.Snapshot();
        assert(Area52Shadowseer::InnerFocusBlocks(&player,info,&cast));player.focus=false;
        assert(Area52Shadowseer::InnerFocusBlocks(&player,info,&cast));
        for(unsigned buff:{63731u,63734u,63735u})assert(!player.Allows(info,buff,&cast));
        assert(player.Allows(info,999999,&cast));
        Event event{&player,info,&cast};
        for(unsigned proc:{63730u,63733u,63737u,63731u,63734u,63735u})assert(!manager.Gate(*manager.GetSpellProcEntry(proc),event));
        assert(manager.Gate(*manager.GetSpellProcEntry(999999),event));
        cast.values.clear();assert(!Area52Shadowseer::InnerFocusBlocks(&player,info,&cast));
        for(unsigned buff:{63731u,63734u,63735u})assert(player.Allows(info,buff,&cast));
    }
    for(unsigned miss:{0u,1u})for(bool active:{false,true})for(bool triggered:{false,true})for(bool alive:{false,true})for(bool hostile:{false,true})
    {
        player.focus=active;target.alive=alive;target.hostile=hostile;Spell cast{&player,&manager.spells[8092],triggered,{}};
        cast.Snapshot();player.focus=false;n=player.casts.size();cast.Impact(&target,miss);
        assert((player.casts.size()==n+1)==(active&&!triggered&&!miss&&alive&&hostile));
    }
    player.focus=true;SpellInfo other;other.Id=999;Spell wrong{&player,&other,false,{}};wrong.Snapshot();n=player.casts.size();wrong.Impact(&target,0);assert(player.casts.size()==n);
    assert(!Area52Shadowseer::InnerFocusBlocks(nullptr,&manager.spells[2060],nullptr));
}
"""
replacements={'AFFECTED':block(info,'bool SpellInfo::IsAffected('),'FOCUS':focus,'METADATA':metadata,'APPLY':apply,'REMOVE':remove,'SNAPSHOT':snapshot,'HIT':hit,'GATE':gate,'MODIFIER':modifier,'SETUP':''.join(setup)}
for key,value in replacements.items():code=code.replace('@'+key+'@',value)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS exact native InnerFocus metadata, aura-route statements, prelaunch snapshot, onhit slow, full InnerFocusBlocks, actual proc and modifier guard branches plus SpellInfoIsAffected with frozen masks. Parent/helper lifecycle, cancel/expire removal, delayed impact after parent consumption, misses/dead/friendly/triggered/foreign/realm negatives, all7blocked roots and6Serendipity sources. Whole charge/modifier arithmetic/transport are separate gates; controls are unselected and not granted/promoted.')
