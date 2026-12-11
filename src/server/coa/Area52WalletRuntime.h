#ifndef AREA52_WALLET_RUNTIME_H
#define AREA52_WALLET_RUNTIME_H

namespace Area52::Wallet
{
bool RuntimeReady();
bool RuntimeEnabled();
void InitializeRuntime();
void ReloadRuntime();
}

#endif
