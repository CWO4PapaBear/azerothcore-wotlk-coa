#ifndef AREA52_WALLET_STATEMENTS_H
#define AREA52_WALLET_STATEMENTS_H

namespace Area52::Wallet
{
inline constexpr char EnsureBalanceSql[] =
    "INSERT IGNORE INTO area52_account_wallet_balance (realm_id,account_id,currency_id,balance,revision) "
    "VALUES (?,?,?,0,0)";

inline constexpr char RecordOperationSql[] =
    "INSERT INTO area52_account_wallet_operation "
    "(realm_id,account_id,operation_id,currency_id,debit,credit,balance_after,committed_at) "
    "VALUES (?,?,UNHEX(?),?,?,?,"
    "(SELECT balance-?+? FROM area52_account_wallet_balance "
    "WHERE realm_id=? AND account_id=? AND currency_id=? AND revision=? "
    "AND balance>=? AND balance-?<=18446744073709551615-? "
    "AND revision<18446744073709551615 FOR UPDATE),?)";

inline constexpr char ApplyOperationSql[] =
    "UPDATE area52_account_wallet_balance AS b "
    "JOIN area52_account_wallet_operation AS o ON o.realm_id=b.realm_id "
    "AND o.account_id=b.account_id AND o.currency_id=b.currency_id "
    "SET b.balance=o.balance_after,b.revision=b.revision+1 "
    "WHERE b.realm_id=? AND b.account_id=? AND b.currency_id=? AND o.operation_id=UNHEX(?)";
}

#endif
