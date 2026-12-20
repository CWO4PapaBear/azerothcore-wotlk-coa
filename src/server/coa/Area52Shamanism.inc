class area52_shamanism_cooldowns final : public AllSpellScript
{
public:
    area52_shamanism_cooldowns() :
        AllSpellScript("area52_shamanism_cooldowns", {ALLSPELLHOOK_ON_HIT_RESULT}) { }

    void OnSpellHitResult(Spell* spell, Unit* target, uint8 miss, uint32 damage, uint32, bool) override
    {
        Player* player = spell && spell->GetCaster() ? spell->GetCaster()->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player) || !target || miss != SPELL_MISS_NONE || !damage ||
            (!player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 403) &&
                !player->MatchesSpellInteraction(spell->GetSpellInfo()->Id, 421)))
            return;
        uint32 chance = 0;
        for (uint32 rank = 3; rank; --rank)
            if (player->HasAura(62096 + rank, player->GetGUID()))
            {
                chance = rank == 3 ? 100 : 33 * rank;
                break;
            }
        if (!chance || !roll_chance_i(chance))
            return;
        auto const& cooldowns = player->GetSpellCooldownMap();
        for (auto itr = cooldowns.begin(); itr != cooldowns.end();)
        {
            uint32 const spellId = itr->first;
            ++itr;
            uint32 const root = sSpellMgr->GetFirstSpellInChain(spellId);
            if (root == 16166 || root == 51490)
                player->ModifySpellCooldown(spellId, -1000);
        }
    }
};
