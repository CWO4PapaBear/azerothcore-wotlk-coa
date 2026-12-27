
int main()
{
    Player owner,victim;
    @SETUP@
    for (unsigned id : {71162u,71165u,410605u}) mgr.spells[id].Id=id;
    SpellProcEntry proc;proc.ProcFlags=262144;proc.SpellFamilyName=5;proc.SpellFamilyMask={2,0,0};proc.SpellTypeMask=0;proc.SpellPhaseMask=2;
    ProcEventInfo event{&owner,nullptr};event.target=&victim;event.type=262144;event.phase=2;
    for (auto const&[id,info]:mgr.spells)
    {
        if (id==71162||id==71165||id==410605)continue;
        event.spell=&mgr.spells[id];
        for(unsigned hit:{1u,2u,1024u}){event.hit=hit;assert(mgr.CanSpellTriggerProcOnEvent(proc,event));}
        event.phase=1;assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));event.phase=2;
        event.type=65536;assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));event.type=262144;
    }
    SpellInfo wrong{589,6,1,0,{32768,0,0}};event.spell=&wrong;assert(!mgr.CanSpellTriggerProcOnEvent(proc,event));
    event.spell=&mgr.spells[172];
    for(unsigned rank:{47245u,47246u})
    {
        SpellInfo parent;parent.Id=rank;parent.Effects[0].TriggerSpell=rank==47245?71162:71165;
        if (rank==47246)parent.Effects[2].TriggerSpell=410605;
        AuraApplication app{&owner};owner.casts.clear();
        for(unsigned slot:{0u,2u})if (parent.Effects[slot].TriggerSpell){AuraEffect effect{&parent,slot};effect.HandleProcTriggerSpellAuraProc(&app,event);}
        assert(owner.castTarget==&victim);
        assert(owner.casts==(rank==47245?std::vector<unsigned>{71162}:std::vector<unsigned>{71165,410605}));
    }
    mgr.spells.erase(71162);SpellInfo parent;parent.Id=47245;parent.Effects[0].TriggerSpell=71162;
    AuraEffect effect{&parent};AuraApplication app{&owner};owner.casts.clear();effect.HandleProcTriggerSpellAuraProc(&app,event);assert(owner.casts.empty());
}
