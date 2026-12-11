#ifndef AREA52_WALLET_CURRENCY_CATALOG_H
#define AREA52_WALLET_CURRENCY_CATALOG_H
#include <cstdint>
namespace Area52::Wallet
{
bool LoadCurrencyCatalog();
bool CurrencyCatalogReady();
bool IsSharedItemCurrency(std::uint32_t item);
}
#endif
