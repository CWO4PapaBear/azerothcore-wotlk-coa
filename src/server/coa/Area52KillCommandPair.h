#ifndef AREA52_KILL_COMMAND_PAIR_H
#define AREA52_KILL_COMMAND_PAIR_H

#include "Player.h"
#include "Pet.h"
#include "SpellAuras.h"
#include "AscensionFreePick.h"

namespace Area52KillCommandPair
{
constexpr uint32 PeerKey = 0xA520E211;
inline thread_local unsigned Internal = 0;
inline thread_local Aura* ConsumingOwner = nullptr;
inline thread_local Aura* ConsumingPet = nullptr;

inline bool Tagged(Aura const* aura)
{
    return aura && (aura->GetId() == 34027 || aura->GetId() == 58914) && aura->GetScriptValue(PeerKey);
}

inline bool Applies(Unit* owner)
{
    return owner && owner->ToPlayer() && AscensionFreePick::Applies(owner->ToPlayer());
}

inline void Duration(Aura* aura)
{
    if (!Internal && Tagged(aura))
        aura->SetScriptValue(PeerKey, 0);
}

inline void Removed(Unit* , Aura* aura)
{

    if (!Tagged(aura) || aura == ConsumingOwner || aura == ConsumingPet)
        return;
    Unit* owner = aura->GetCaster();
    if (!Applies(owner))
        return;
    Unit* other = aura->GetId() == 58914 ? owner : owner->GetGuardianPet();
    uint32 id = aura->GetId() == 58914 ? 34027 : 58914;
    uint64 peer = aura->GetScriptValue(PeerKey);
    aura->SetScriptValue(PeerKey, 0);
    if (!other)
        return;
    Aura* counterpart = other->GetAura(id, owner->GetGUID());
    if (counterpart && counterpart->GetApplySequence() == peer &&
        counterpart->GetScriptValue(PeerKey) == aura->GetApplySequence())
    {
        counterpart->SetScriptValue(PeerKey, 0);
        counterpart->Remove();
    }
}

class ProcScope
{
public:
    explicit ProcScope(Unit* actor) : PreviousOwner(ConsumingOwner), PreviousPet(ConsumingPet)
    {
        Unit* owner = actor ? actor->GetOwner() : nullptr;
        if (!Applies(owner) || owner->GetGuardianPet() != actor)
            return;
        Aura* ownerAura = owner->GetAura(34027, owner->GetGUID());
        Aura* petAura = actor->GetAura(58914, owner->GetGUID());
        if (Tagged(ownerAura) && Tagged(petAura) &&
            ownerAura->GetScriptValue(PeerKey) == petAura->GetApplySequence() &&
            petAura->GetScriptValue(PeerKey) == ownerAura->GetApplySequence())
        {
            ConsumingOwner = ownerAura;
            ConsumingPet = petAura;
        }
    }

    ~ProcScope()
    {
        ConsumingOwner = PreviousOwner;
        ConsumingPet = PreviousPet;
    }

private:
    Aura* PreviousOwner;
    Aura* PreviousPet;
};

inline void BeforePetRemoval(Unit* pet)
{
    Unit* owner = pet ? pet->GetOwner() : nullptr;
    if (!Applies(owner))
        return;
    if (Aura* aura = pet->GetAura(58914, owner->GetGUID()); Tagged(aura))
    {
        Removed(pet, aura);
        aura->Remove();
    }
}

class CastScope
{
public:
    CastScope(Unit* owner, Unit* pet) : Owner(owner), PetTarget(pet)
    {
        if (pet && Applies(owner) && owner->GetGuardianPet() == pet)
        {
            Aura* ownerAura = owner->GetAura(34027, owner->GetGUID());
            Aura* petAura = pet->GetAura(58914, owner->GetGUID());
            Eligible = (!ownerAura || Tagged(ownerAura)) && (!petAura || Tagged(petAura));
        }
        ++Internal;
    }

    ~CastScope() { --Internal; }

    void Finish()
    {
        if (!Eligible)
            return;
        Aura* ownerAura = Owner->GetAura(34027, Owner->GetGUID());
        Aura* petAura = PetTarget->GetAura(58914, Owner->GetGUID());
        if (ownerAura && petAura)
        {
            ownerAura->SetScriptValue(PeerKey, petAura->GetApplySequence());
            petAura->SetScriptValue(PeerKey, ownerAura->GetApplySequence());
        }
        else
        {
            for (Aura* aura : {ownerAura, petAura})
                if (aura)
                {
                    aura->SetScriptValue(PeerKey, 0);
                    aura->Remove();
                }
        }
    }

private:
    Unit* Owner;
    Unit* PetTarget;
    bool Eligible = false;
};
}
#endif
