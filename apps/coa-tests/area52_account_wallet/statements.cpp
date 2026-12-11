#include "Area52WalletStatements.h"
#include <iostream>

int main()
{
    std::cout << Area52::Wallet::EnsureBalanceSql << '\n';
    std::cout << Area52::Wallet::RecordOperationSql << '\n';
    std::cout << Area52::Wallet::ApplyOperationSql << '\n';
}
