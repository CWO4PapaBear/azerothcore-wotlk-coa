namespace
{
void ConfigureArea52WindTalents(SpellInfo* info)
{
    if (Area52WindMetadataEnabled && (info->Id == 30672 || info->Id == 30673))
    {
        info->Effects[EFFECT_1].Effect = 0;
        info->Effects[EFFECT_1].ApplyAuraName = {};
        info->Effects[EFFECT_1].BasePoints = -1;
    }
    if (Area52WindMetadataEnabled && (info->Id == 12163 || info->Id == 12711 || info->Id == 12712))
    {
        constexpr uint32 staffSubclassMask = 0x400;
        info->EquippedItemSubClassMask |= staffSubclassMask;
    }
    if (Area52WindMetadataEnabled && info->Id == 86358)
    {
        info->Speed = 21.0f;
    }
    if (Area52WindMetadataEnabled && info->Id == 954831)
        info->Effects[EFFECT_1].BasePoints = 24;
    if (Area52WindMetadataEnabled && info->Id == 965660)
        info->SpellFamilyName = 0;
    if (Area52WindMetadataEnabled && info->Id == 812288)
        info->DurationEntry = sSpellDurationStore.LookupEntry(27);
    if (Area52WindMetadataEnabled && info->Id == 812285)
    {
        auto& range = info->Effects[EFFECT_1];
        range = info->Effects[EFFECT_0];
        range.EffectIndex = EFFECT_1;
        range.MiscValue = SPELLMOD_RANGE;
        range.BasePoints = 4;
        range.SpellClassMask = flag96(1, 0, 0);
    }
    if (Area52WindMetadataEnabled && info->Id == 930675)
    {
        info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_ADD_FLAT_MODIFIER;
        info->Effects[EFFECT_0].BasePoints = 2;
    }
    if (Area52WindMetadataEnabled &&
        (info->Id == 53817 || info->Id == 853817 || info->Id == 853818))
        info->Effects[EFFECT_1].BasePoints = -3;
    if (Area52WindMetadataEnabled && info->Id == 453313)
        info->Effects[EFFECT_0].ApplyAuraName = SPELL_AURA_DUMMY;
    if (Area52WindMetadataEnabled && info->Id == 57842)
    {
        info->AttributesEx3 |= SPELL_ATTR3_SUPPRESS_CASTER_PROCS;
        info->AttributesEx4 |= SPELL_ATTR4_SUPPRESS_WEAPON_PROCS;
    }
}
}
