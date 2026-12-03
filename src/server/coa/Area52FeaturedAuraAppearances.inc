    void LoadFeaturedAuraAppearances()
    {
        if (!Area52MysticRealm::UsesFreePickEngine())
            return;
        for (auto const& aura : Area52Build::FeaturedAuras)
        {
            if (_itemAppearances.contains(aura.Item))
                continue;
            auto const* item = sObjectMgr->GetItemTemplate(aura.Item);
            if (!item || item->InventoryType != 0 || item->Spells[0].SpellId != 55884
                || item->Spells[1].SpellId != aura.Effect
                || ResolveCosmeticSpell(aura.Appearance, aura.Effect, aura.Effect) != aura.Effect)
                continue;
            auto const existing = _appearances.find(aura.Appearance);
            if (existing != _appearances.end())
            {
                auto const& appearance = existing->second;
                if (appearance.PrimaryCategory != 56 || appearance.SecondaryCategory != 57
                    || appearance.TertiaryCategory != 58 || appearance.CosmeticSpell != aura.Effect)
                    continue;
            }
            else
            {
                _appearances.emplace(aura.Appearance, AppearanceInfo{aura.Effect, 56, 57, 58,
                    aura.Effect, aura.Effect});
                _allAppearanceIds.push_back(aura.Appearance);
            }
            _itemAppearances.emplace(aura.Item, aura.Appearance);
        }
    }

    void SynchronizeOwnedFeaturedAuraAppearances(Player* player, PlayerCollectionState& state)
    {
        if (!AscensionFreePick::Applies(player))
            return;
        for (auto const& aura : Area52Build::FeaturedAuras)
        {
            if (!state.OwnedVanityItems.contains(aura.Item))
                continue;
            auto const mapping = _itemAppearances.find(aura.Item);
            if (mapping == _itemAppearances.end() || mapping->second != aura.Appearance)
                continue;
            auto const appearance = _appearances.find(aura.Appearance);
            if (appearance == _appearances.end() || appearance->second.PrimaryCategory != 56
                || appearance->second.SecondaryCategory != 57 || appearance->second.TertiaryCategory != 58
                || appearance->second.CosmeticSpell != aura.Effect)
                continue;
            CollectItemAppearance(player, state, aura.Item, false);
        }
    }
