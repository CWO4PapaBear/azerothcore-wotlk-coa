class spell_area52_fury_void : public SpellScript
{
    PrepareSpellScript(spell_area52_fury_void);

    bool _landed = false;
    std::set<ObjectGuid> _dispelled;

    bool Validate(SpellInfo const*) override
    {
        return ValidateSpellInfo({370});
    }

    void Before(SpellMissInfo miss)
    {
        _landed = miss == SPELL_MISS_NONE;
    }

    void After()
    {
        Player* player = GetCaster()->ToPlayer();
        Unit* target = GetHitUnit();
        if (!_landed || !AscensionFreePick::Applies(player) || !target || !target->IsAlive() ||
            !player->HasActiveSpell(32521) || !player->HasAura(32521, player->GetGUID()) ||
            !AscensionFreePick::CanLearnSpell(player, 32521, false, true) ||
            !player->IsValidAttackTarget(target) || !_dispelled.insert(target->GetGUID()).second)
            return;
        player->CastSpell(target, 370, true);
    }

    void Register() override
    {
        BeforeHit += BeforeSpellHitFn(spell_area52_fury_void::Before);
        AfterHit += SpellHitFn(spell_area52_fury_void::After);
    }
};

class aura_area52_backdraft : public AuraScript
{
    PrepareAuraScript(aura_area52_backdraft);

    bool CheckProc(ProcEventInfo& eventInfo)
    {
        Unit* owner = GetTarget();
        Player* player = owner ? owner->ToPlayer() : nullptr;
        if (!AscensionFreePick::Applies(player))
            return true;
        Spell const* cast = eventInfo.GetProcSpell();
        SpellInfo const* info = eventInfo.GetSpellInfo();
        if (eventInfo.GetActor() != owner || !cast || cast->IsTriggered() || !info)
            return false;
        for (uint32 root : {17962u, 8092u, 30283u, 17877u})
            if (player->MatchesSpellInteraction(info->Id, root))
                return true;
        return false;
    }

    void Register() override
    {
        DoCheckProc += AuraCheckProcFn(aura_area52_backdraft::CheckProc);
    }
};
