struct Stmt{uint32 saved=0;void SetData(int,uint32 v){saved=v;}};
struct Field{uint32 value=0;template<class T>T Get(){return T(value);}};
constexpr int CLASS_HERO=1;
struct Player:Unit{bool area52=true,modeAllowed=true;Stmt statement;using Unit::Unit;Player* ToPlayer()override{return this;}int getClass(){return area52?CLASS_HERO:2;}void Save(Aura*);void Load(Aura*,uint32);};
namespace AscensionFreePick{bool enabled=true;bool Enabled(){return enabled;}bool Applies(Player const* p){return p&&p->area52&&p->modeAllowed&&enabled;}}
namespace Area52Worldforged{bool OwnsBuff(uint32 source,uint32 spell){return source==900000&&spell==900001;}}
struct Manager{SpellInfo spellsteal,worldforged;bool available=true;Manager(){spellsteal.Id=30449;worldforged.Id=900000;}SpellInfo const* GetSpellInfo(uint32 id){if(id==30449)return available?&spellsteal:nullptr;if(id==900000)return &worldforged;return nullptr;}}manager;Manager* sSpellMgr=&manager;
@TESTS@
int main(){
 for(bool charge:{false,true}){
  SpellInfo info;info.Id=charge?974:26129;info.charge=charge;Unit original(7),victim(8);Player stealer(9);Aura source(&info,&original,7);source.charges=source.stacks=4;victim.m_ownedAuras.emplace(info.Id,&source);
  victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);Aura* a=stealer.GetAura(info.Id,9);assert(a&&(charge?a->charges:a->stacks)==2);assert((charge?source.charges:source.stacks)==2);
  stealer.Save(a);assert(stealer.statement.saved==30449);

  Aura restored(&info,&stealer,9);restored.charges=a->charges;restored.stacks=a->stacks;restored.duration=a->duration;restored.single=charge;if(charge)stealer.singleAuras.push_back(&restored);stealer.m_ownedAuras.clear();stealer.m_ownedAuras.emplace(info.Id,&restored);a=&restored;
  stealer.Load(a,stealer.statement.saved);assert(a->GetTriggeredByAuraSpellInfo()&&a->GetTriggeredByAuraSpellInfo()->Id==30449);assert(!a->single&&stealer.singleAuras.empty());
  victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);assert((charge?a->charges:a->stacks)==3);

  a->SetTriggeredByAuraSpellInfo(nullptr);int count=charge?a->charges:a->stacks;victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);assert((charge?a->charges:a->stacks)==count);stealer.Save(a);assert(stealer.statement.saved==0);
 }
 for(int duration:{250000,-1}){SpellInfo info;info.Id=974;info.charge=true;info.single=true;Unit original(7),victim(8);Player stealer(9);Aura source(&info,&original,7),independent(&info,&stealer,9);independent.duration=duration;original.singleAuras.push_back(&source);victim.m_ownedAuras.emplace(info.Id,&source);stealer.m_ownedAuras.emplace(info.Id,&independent);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&stealer);assert(independent.duration==duration&&independent.charges==3&&!independent.GetTriggeredByAuraSpellInfo());assert(source.single&&original.singleAuras.size()==1);}
 for(int invalid=0;invalid<9;++invalid){SpellInfo info;Player p(9);Aura a(&info,&p,9);uint32 source=30449;if(invalid==0)p.area52=false;if(invalid==1)AscensionFreePick::enabled=false;if(invalid==2)a.casterGuid=7;if(invalid==3)info.Dispel=2;if(invalid==4)info.passive=true;if(invalid==5)info.positive=false;if(invalid==6)info.blocked=true;if(invalid==7)source=123;if(invalid==8)p.modeAllowed=false;a.SetTriggeredByAuraSpellInfo(sSpellMgr->GetSpellInfo(30449));p.Save(&a);assert(p.statement.saved==(invalid==7?30449:0));a.SetTriggeredByAuraSpellInfo(nullptr);p.Load(&a,source);assert(!a.GetTriggeredByAuraSpellInfo());AscensionFreePick::enabled=true;}
 {SpellInfo info;Player p(9);Aura a(&info,&p,9);manager.available=false;p.Load(&a,30449);assert(!a.GetTriggeredByAuraSpellInfo());manager.available=true;}
 {SpellInfo info;info.Id=900001;Player p(9);Aura a(&info,&p,9);a.SetTriggeredByAuraSpellInfo(sSpellMgr->GetSpellInfo(900000));p.Save(&a);assert(p.statement.saved==900000);a.SetTriggeredByAuraSpellInfo(nullptr);p.Load(&a,900000);assert(a.GetTriggeredByAuraSpellInfo()->Id==900000);}
 for(bool enabled:{false,true}){SpellInfo info;info.charge=true;Unit original(7),victim(8);Player p(9);p.area52=false;AscensionFreePick::enabled=enabled;Aura a(&info,&original,7);victim.m_ownedAuras.emplace(info.Id,&a);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&p);victim.RemoveAurasDueToSpellBySteal(info.Id,7,&p);assert(p.GetAura(info.Id,9)->charges==1);}
}
