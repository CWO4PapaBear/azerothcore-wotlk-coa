from pathlib import Path
import json,os,struct,subprocess,tempfile
R=Path(__file__).resolve().parents[3]
T=Path(os.environ['THUNDERPAW_SCOPE'])
def method(s,k):
 a=s.index(k);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
def dbc(p):
 b=p.read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',b);return {r[0]:r for r in struct.iter_unpack('<'+str(z//4)+'I',b[20:20+n*z])}
rows=dbc(T/'staged/server/Spell.dbc');forms=dbc(T/'dbc/SpellShapeshiftForm.dbc')
deps=json.loads(Path(__file__).with_name('dependency-ids.json').read_text())
code=r"""
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <map>
#include <set>
#include <string_view>
#include <vector>
#include <iostream>
using uint32=std::uint32_t;using uint64=std::uint64_t;using int32=std::int32_t;
enum SpellCastResult{SPELL_CAST_OK,SPELL_FAILED_NOT_SHAPESHIFT,SPELL_FAILED_ONLY_SHAPESHIFT};
enum ShapeshiftForm{FORM_NONE=0,FORM_CAT=1,FORM_TREE=2,FORM_TRAVEL=3,FORM_AQUA=4,FORM_BEAR=5,FORM_AMBIENT=6,FORM_GHOUL=7,FORM_DIREBEAR=8,FORM_CREATUREBEAR=14,FORM_CREATURECAT=15,FORM_GHOSTWOLF=16,FORM_BATTLESTANCE=17,FORM_DEFENSIVESTANCE=18,FORM_BERSERKERSTANCE=19,FORM_FLIGHT_EPIC=27,FORM_SHADOW=28,FORM_FLIGHT=29,FORM_STEALTH=30,FORM_MOONKIN=31,FORM_SPIRITOFREDEMPTION=32,FORM_METAMORPHOSIS=36};
enum{SPELL_EFFECT_HEAL=10,SPELL_EFFECT_HEAL_PCT=136,SPELL_EFFECT_HEAL_MAX_HEALTH=67,SPELL_AURA_PERIODIC_HEAL=8,SPELL_EFFECT_LEARN_SPELL=36,SPELL_AURA_MOD_SHAPESHIFT=36,LOCALE_enUS=0,SPELL_ATTR0_NOT_SHAPESHIFTED=0x10000,SPELL_ATTR2_ALLOW_WHILE_NOT_SHAPESHIFTED=0x80000,SHAPESHIFT_FLAG_STANCE=1,SHAPESHIFT_FLAG_CAN_ONLY_CAST_SHAPESHIFT_SPELLS=0x400,SPELL_ATTR0_PASSIVE=0x40,SPELL_ATTR0_DO_NOT_DISPLAY=0x80,PLAYERSPELL_REMOVED=2,MAX_GLYPH_SLOT_INDEX=0,SPELL_AURA_MOD_TOTAL_STAT_PERCENTAGE=137,SPELL_AURA_DUMMY=4,SPELL_AURA_MOD_SPELL_HEALING_OF_STAT_PERCENT=175,SPELLFAMILY_DRUID=7,SPELLFAMILY_GENERIC=0,STAT_INTELLECT=3,EFFECT_1=1,EFFECT_2=2,CURRENT_MELEE_SPELL=0,UNIT_STATE_ROOT=1,UNIT_FLAG_PACIFIED=2,TRIGGERED_FULL_MASK=255,TRIGGERED_IGNORE_SHAPESHIFT=1,TRIGGERED_IGNORE_CASTER_AURASTATE=2};
using SpellAttr0=uint32;using TriggerCastFlags=uint32;
#define LOG_ERROR(...) ((void)0)
struct Unit;struct SpellInfo{uint32 Id=0,Attributes=0,AttributesEx2=0,SpellFamilyName=0,SpellIconID=0;uint64 Stances=0,StancesNot=0;const char*SpellName[1]={"Spell"};struct Effect{uint32 Effect=0,Aura=0;int32 value=0;int32 CalcValue(Unit* = nullptr)const{return value;}}Effects[3];bool HasEffect(uint32 v)const{for(auto&e:Effects)if(e.Effect==v)return true;return false;}bool HasAura(uint32 v)const{for(auto&e:Effects)if(e.Aura==v)return true;return false;}bool IsPassive()const{return Attributes&64;}bool HasAttribute(uint32 v)const{return Attributes&v;}SpellCastResult CheckShapeshift(uint32)const;};
struct SpellShapeshiftFormEntry{uint32 flags1=0;};struct FormStore{std::map<uint32,SpellShapeshiftFormEntry>rows;auto LookupEntry(uint32 i)const{auto it=rows.find(i);return it==rows.end()?nullptr:&it->second;}}sSpellShapeshiftFormStore;
int GetTalentSpellCost(uint32){return 0;}
struct Unit;struct AuraEffect{uint32 id=0,form=0;int32 amount=0;SpellInfo const*info=nullptr;uint32 GetId()const{return id;}int32 GetMiscValue()const{return form;}int32 GetAmount()const{return amount;}SpellInfo const*GetSpellInfo()const{return info;}void HandleShapeshiftBoosts(Unit*,bool)const;};
struct State{uint32 State=0;bool IsInSpec(uint32)const{return true;}};
using PlayerSpellMap=std::map<uint32,State*>;using PlayerTalentMap=PlayerSpellMap;
struct Aura{SpellInfo const*info;bool IsRemovedOnShapeLost(Unit*)const{return true;}SpellInfo const*GetSpellInfo()const{return info;}bool IsPassive()const{return info->IsPassive();}};struct App{Aura*base;Aura*GetBase()const{return base;}};
struct Spell{SpellInfo const*info;bool cancelled=false;SpellInfo const*GetSpellInfo()const{return info;}void cancel(bool){cancelled=true;}};
struct Unit{using AuraEffectList=std::vector<AuraEffect*>;using AuraApplicationMap=std::map<uint32,App*>;bool area=true,player=true;PlayerSpellMap spells,talents;std::set<uint32>known,auras;std::vector<uint32>casts,removed;AuraEffectList effects;AuraApplicationMap applied;Spell*melee=nullptr;Unit*ToPlayer(){return player?this:nullptr;}uint32 GetGUID()const{return 1;}uint32 GetActiveSpec()const{return 0;}bool HasTalent(uint32 i,uint32)const{return known.contains(i);}bool HasTalentOrTwin(uint32 i,uint32)const{return known.contains(i);}bool HasSpell(uint32 i)const{return known.contains(i);}auto const&GetSpellMap()const{return spells;}auto const&GetTalentMap()const{return talents;}uint32 GetGlyph(uint32)const{return 0;}void RemoveSpellCooldown(uint32){}template<class...A>void CastSpell(Unit*,uint32 i,A...){casts.push_back(i);auras.insert(i);}template<class...A>void CastCustomSpell(Unit*,uint32 i,A...){casts.push_back(i);auras.insert(i);}void RemoveOwnedAura(uint32 i){auras.erase(i);removed.push_back(i);}void RemoveAurasDueToSpell(uint32 i){RemoveOwnedAura(i);}void SetControlled(bool,uint32){}void SetUnitFlag(uint32){}void RemoveUnitFlag(uint32){}void AttackStop(){}bool HasPacifyAura()const{return false;}bool HasPacifySilenceAura()const{return false;}auto const&GetAuraEffectsByType(uint32)const{return effects;}template<class...A>AuraEffect const*GetAuraEffect(A...)const{return nullptr;}template<class...A>AuraEffect const*GetDummyAuraEffect(A...)const{return nullptr;}auto&GetAppliedAuras(){return applied;}void RemoveAura(AuraApplicationMap::iterator&it){it=applied.erase(it);}Spell*GetCurrentSpell(uint32){return melee;}};
using Player=Unit;
namespace AscensionFreePick{bool Applies(Player*p){return p&&p->area;}}
struct GlyphPropertiesEntry{uint32 SpellId=0;};struct Glyphs{GlyphPropertiesEntry const*LookupEntry(uint32)const{return nullptr;}}sGlyphPropertiesStore;
struct Manager{std::map<uint32,SpellInfo>rows;SpellInfo const*GetSpellInfo(uint32 i)const{auto it=rows.find(i);return it==rows.end()?nullptr:&it->second;}uint32 GetSpellTwinFor(uint32 i,uint32)const{return i;}std::vector<uint32>GetSpellAndRelatives(uint32 i)const{return{i};}}manager;auto*sSpellMgr=&manager;
@CHECK@
@BOOST@
int main(){@FORMS@ @ROWS@
@CONTRACTS@
unsigned cases=0;
for(uint32 sid:{6807u,6808u,6809u,8972u,9745u,9880u,9881u,26996u,48479u,48480u,33745u,33878u}){auto const*s=manager.GetSpellInfo(sid);assert(s);assert(s->CheckShapeshift(FORM_BEAR)==SPELL_CAST_OK);assert(s->CheckShapeshift(FORM_DIREBEAR)==SPELL_CAST_OK);assert(s->CheckShapeshift(FORM_NONE)!=SPELL_CAST_OK);assert(s->CheckShapeshift(FORM_CAT)!=SPELL_CAST_OK);++cases;}
for(auto[form,first,second]:std::vector<std::tuple<uint32,uint32,uint32>>{{1,3025,0},{3,5419,0},{4,5421,0},{5,1178,21178},{8,9635,21178},{16,67116,0},{27,40122,40121},{29,33948,34764}}){for(bool area:{false,true}){Unit u;u.area=area;u.known.insert(17007);AuraEffect effect{5487,form,0,nullptr};for(unsigned n=0;n<3;++n){effect.HandleShapeshiftBoosts(&u,true);assert(u.auras.contains(first));if(second)assert(u.auras.contains(second));if(form==1||form==5||form==8)assert(u.auras.contains(24932));effect.HandleShapeshiftBoosts(&u,false);assert(!u.auras.contains(first));if(second)assert(!u.auras.contains(second));}++cases;}}
{Unit u;u.known.insert(17007);AuraEffect cat{768,1,0,nullptr};SpellInfo retained;retained.Id=1;retained.Stances=1;retained.Attributes=0;Aura aura{&retained};App app{&aura};u.applied[1]=&app;AuraEffect incoming{768,1,0,nullptr};u.effects.push_back(&incoming);cat.HandleShapeshiftBoosts(&u,false);assert(u.applied.size()==1);retained.Attributes=64;cat.HandleShapeshiftBoosts(&u,false);assert(u.applied.empty());u.effects.clear();SpellInfo maul=*manager.GetSpellInfo(6807);Spell pending{&maul,false};u.melee=&pending;cat.HandleShapeshiftBoosts(&u,false);assert(pending.cancelled);}
std::cout<<"PASS native form eligibility and full boost apply/remove cases="<<cases<<"\n";
}
"""
init=[]
for sid in deps:
 if sid not in rows:continue
 r=rows[sid];parts=[f'SpellInfo s;s.Id={sid};s.Attributes={r[4]}u;s.AttributesEx2={r[6]}u;s.Stances={r[12]|r[13]<<32}ULL;s.StancesNot={r[14]|r[15]<<32}ULL;s.SpellFamilyName={r[208]};s.SpellIconID={r[133]};']
 for i in range(3):parts.append(f's.Effects[{i}].Effect={r[71+i]};s.Effects[{i}].Aura={r[95+i]};')
 parts.append(f'manager.rows[{sid}]=s;');init.append('{'+''.join(parts)+'}')
for sid in [3025,5419,5421,1178,21178,9635,67116,40122,40121,33948,34764,24932]:
 assert sid in rows
rankRows=dbc(T/'dbc/SpellRank.dbc');groups={root:{root}for root in [6807,33745,33876,33878,5211,5229,760100,16979,49376,50334]}
for row in rankRows.values():
 if row[1]in groups:groups[row[1]].add(row[2])
for line in(T/'spell-ranks.tsv').read_text().splitlines():
 root,sid,rank=map(int,line.split())
 if root in groups:groups[root].add(sid)
contracts=[];contractRows=[]
for root,ids in groups.items():
 for sid in sorted(ids):
  row=rows[sid];allowed=row[12]|row[13]<<32;denied=row[14]|row[15]<<32;assert not allowed&denied
  if root==33876:assert allowed==1,(root,sid,allowed)
  if root==33878:assert allowed==(128 if sid in [33986,33987,48563,48564,302033,302034] else 144),(root,sid,allowed)
  contractRows.append({'root':root,'spell':sid,'allowed':allowed,'denied':denied})
  if allowed:
   contracts.append('{auto const*s=manager.GetSpellInfo('+str(sid)+');assert(s&&s->Stances=='+str(allowed)+'ULL);for(unsigned form:{0u,1u,3u,4u,5u,8u,16u,27u,29u}){bool positive=form&&(('+str(allowed)+'ULL>>(form-1))&1ULL);if(!form&&(s->AttributesEx2&SPELL_ATTR2_ALLOW_WHILE_NOT_SHAPESHIFTED))positive=true;assert((s->CheckShapeshift(form)==SPELL_CAST_OK)==positive);}}')
  else:contracts.append('assert(manager.GetSpellInfo('+str(sid)+')->CheckShapeshift(FORM_NONE)==SPELL_CAST_OK);')
contracts.append('assert(manager.GetSpellInfo(2645)->CheckShapeshift(FORM_NONE)==SPELL_CAST_OK);')
(Path('/out/thunderpaw-form-rank-contracts.json')).write_text(json.dumps({'source':'Exact native ClientSpellRank+SQLrank union, rawSpell masks and complete CheckShapeshift; explicitCat1 andhigherBearDire128 boundaries','ranks':contractRows,'shape_flags':{str(k):r[19]for k,r in forms.items()if k in [1,3,4,5,8,16,27,29]}},indent=2))
code=code.replace('@CONTRACTS@','\n'.join(contracts)).replace('@ROWS@','\n'.join(init)).replace('@FORMS@','\n'.join(f'sSpellShapeshiftFormStore.rows[{sid}]={{{r[19]}}};' for sid,r in forms.items()))
code=code.replace('@CHECK@',method((R/'src/server/game/Spells/SpellInfo.cpp').read_text(),'SpellCastResult SpellInfo::CheckShapeshift(')).replace('@BOOST@',method((R/'src/server/game/Spells/Auras/SpellAuraEffects.cpp').read_text(),'void AuraEffect::HandleShapeshiftBoosts('))
with tempfile.TemporaryDirectory()as d:
 p=Path(d);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('Actual complete CheckShapeshift and HandleShapeshiftBoosts execute with captured candidate records. Aura and spellbook storage, twins, triggered casts/cooldown removal, glyph store, unrelated talent effects and actual final stat recalculation are explicit adapters; amount consumers covered separately. No gameplay or baseline binary execution.')
