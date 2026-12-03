constexpr int SPELLMOD_CHARGES=4;
struct Aura{SpellInfo const* m_spellInfo;uint32 id;Unit* resolved=nullptr;uint32 GetId()const{return id;}Unit* GetCaster()const{return resolved;}uint8 CalcMaxCharges(Unit* caster=nullptr)const;};
@CHARGES@
int main(){setup();enabled=true;for(uint32 id:{44404u,54486u,54488u}){manager.infos[id]={};SpellProcEntry original;original.Chance=20;original.ProcFlags=16;original.DisableEffectsMask=6;manager.mSpellProcMap[id]=original;}Player hero,other;other.area=false;
 for(uint32 id:{44404u,54486u,54488u}){auto original=&manager.mSpellProcMap.at(id);assert(manager.GetSpellProcEntryForActor(id,&other)==original&&"same realm non-FreePick actor must retain exact stored proc entry");assert(manager.GetSpellProcEntryForActor(id,nullptr)==original);assert(manager.GetSpellProcEntryForActor(id,&hero)!=original);assert(manager.GetSpellProcEntryForActor(id,&hero)->Chance==100);}
 for(uint32 id:{81389u,986164u}){assert(!manager.GetSpellProcEntryForActor(id,&other));assert(!manager.GetSpellProcEntryForActor(id,nullptr));assert(manager.GetSpellProcEntryForActor(id,&hero));}
 for(uint32 id:{44404u,81389u,986164u}){Aura aura{manager.GetSpellInfo(id),id,nullptr};assert(aura.CalcMaxCharges(&hero)==0&&manager.lastScope);assert(aura.CalcMaxCharges(&other)==0&&!manager.lastScope);assert(aura.CalcMaxCharges()==0&&!manager.lastScope);aura.resolved=&hero;assert(aura.CalcMaxCharges()==0&&manager.lastScope);}
 enabled=false;assert(manager.GetSpellProcEntryForActor(54488,&hero)==&manager.mSpellProcMap.at(54488));assert(!manager.GetSpellProcEntryForActor(986164,&hero));
}
