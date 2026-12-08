/* Copyright (C) 2016+ AzerothCore, GNU AGPL v3. */
#ifndef AREA52_DEAD_PET_H
#define AREA52_DEAD_PET_H
class Player;
namespace Area52DeadPet
{
void Queue(Player* player);
bool Process(Player* player);
}
#endif
