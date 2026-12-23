class area52_unrelenting_combined_metadata : public GlobalScript
{
public:
    area52_unrelenting_combined_metadata() : GlobalScript("area52_unrelenting_combined_metadata") { }

    void OnLoadSpellCustomAttr(SpellInfo* info) override
    {
        if (!info || !Area52MysticRealm::UsesFreePickEngine())
            return;
        Area52UnrelentingWrath::Configure(info);
        Area52BeastCleave::Configure(info);
        if (info->Id == 965288)
        {
            for (uint8 slot : {uint8(EFFECT_0), uint8(EFFECT_1)})
            {
                info->Effects[slot].ApplyAuraName = SPELL_AURA_DUMMY;
                info->Effects[slot].TriggerSpell = 0;
            }
            info->ProcFlags = 0;
        }
        if (info->Id == 983872)
        {
            info->ProcFlags = 0;
            info->Effects[EFFECT_1].ApplyAuraName = SPELL_AURA_DUMMY;
            info->Effects[EFFECT_1].TriggerSpell = 0;
        }
        if (info->Id == 965289)
        {
            info->CasterAuraSpell = 0;
            info->DurationEntry = sSpellDurationStore.LookupEntry(29);
        }
    }
};

bool HasArea52UnrelentingWrathHandlers()
{
    if (!Area52UnrelentingWrath::Ready() || !Area52BeastCleave::Ready())
        return false;
    for (uint32 spell : {19574u, 34692u, 834692u, 34471u, 984416u, 983874u, 984818u, 983871u})
        if (!sSpellMgr->GetSpellInfo(spell))
            return false;
    SpellInfo const* lesser = sSpellMgr->GetSpellInfo(984416);
    return !lesser->Effects[EFFECT_2].Effect;
}
