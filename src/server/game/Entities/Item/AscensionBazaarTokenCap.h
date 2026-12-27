/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#ifndef ASCENSION_BAZAAR_TOKEN_CAP_H
#define ASCENSION_BAZAAR_TOKEN_CAP_H

#include "Define.h"
#include "DatabaseEnvFwd.h"
#include <string>

class Player;

namespace AscensionBazaarTokenCap
{
constexpr uint32 TOKEN_ITEM = 975001;

struct Reservation
{
    uint32 account = 0;
    uint64 lease = 0;
    uint32 beforeStart = 0;
    uint32 beforeEarned = 0;
    uint32 afterStart = 0;
    uint32 afterEarned = 0;
    uint32 allowed = 0;
    Reservation() = default;
    Reservation(Reservation const&) = delete;
    Reservation& operator=(Reservation const&) = delete;
    ~Reservation();
};

bool Reserve(Player* player, uint32 count, Reservation& reservation);
bool AppendReservation(CharacterDatabaseTransaction transaction, Reservation const& reservation);
bool ConfirmReservation(Player* player, Reservation& reservation);

struct Allowance
{
    uint32 cap = 0;
    uint32 earned = 0;
    uint32 start = 0;
    uint32 end = 0;
};

uint32 GetCap();
void WarmAccount(Player* player);

uint32 Claim(Player* player, uint32 count);

uint32 ClaimForAccount(uint32 accountId, Player* player, uint32 count);

void Refund(uint32 accountId, uint32 count);

Allowance GetAllowance(uint32 accountId);

uint32 LimitReward(Player* player, uint32 itemId, uint32 count);

uint32 Give(Player* player, uint32 count);

std::string Describe(uint32 accountId);

void Set(uint32 accountId, uint32 earned, uint32 secondsAgo);

bool GetOpenWindow(uint32 accountId, uint32& remaining, uint32& secondsLeft);

void SendClientState(Player* player);
}

#endif
