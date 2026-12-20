class area52_air_ascendance : public AllSpellScript
{
public:
    area52_air_ascendance() : AllSpellScript("area52_air_ascendance", {ALLSPELLHOOK_ON_BEFORE_EFFECTS}) { }

    void OnSpellBeforeEffects(Spell* spell, Unit* caster, SpellInfo const* info) override
    {
        Player* player = caster ? caster->ToPlayer() : nullptr;
        if (!spell || !info || !AscensionFreePick::Applies(player) || !player->IsInWorld() ||
            spell->IsTriggered() || !player->HasAura(954831, player->GetGUID()) || spell->GetScriptValue(954831))
            return;
        constexpr std::array<uint32, 5> spells = {8042, 8050, 8056, 403, 421};
        if (std::none_of(spells.begin(), spells.end(), [player, info](uint32 root)
            { return player->MatchesSpellInteraction(info->Id, root); }))
            return;
        spell->SetScriptValue(954831, 1);
        std::vector<uint32> cooldowns;
        for (auto const& entry : player->GetSpellCooldownMap())
            if (player->HasSpellCooldown(entry.first) && player->MatchesSpellInteraction(entry.first, 17364))
                cooldowns.push_back(entry.first);
        for (uint32 id : cooldowns)
            player->RemoveSpellCooldown(id, true);
    }
};
