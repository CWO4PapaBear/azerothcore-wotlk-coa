class area52_unrelenting_damage : public AllSpellScript
{
public:
    area52_unrelenting_damage() : AllSpellScript("area52_unrelenting_damage",
        {ALLSPELLHOOK_ON_CALCULATED_TARGET}) { }

    void OnSpellCalculatedTarget(Spell* spell, Unit* target, TargetInfo& hit) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!target || hit.damage <= 0 || !Area52UnrelentingWrath::Active(player) ||
            target->IsCharmedOwnedByPlayerOrPlayer() ||
            !player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 954587))
            return;
        hit.damage *= 2;
        hit.damageBeforeTakenMods *= 2;
        hit.area52AgilityCriticalDamage *= 2;
    }
};
