#ifndef AREA52_WALLET_BOUND_RESERVE_STATEMENTS_H
#define AREA52_WALLET_BOUND_RESERVE_STATEMENTS_H

namespace Area52::Wallet
{
inline constexpr char ReadGuildBankCountSql[] =
    "SELECT COUNT(*) FROM guild_bank_item WHERE guildid=?";
inline constexpr char ReadGuildBankStateSql[] =
    "SELECT BankMoney,(SELECT COUNT(*) FROM guild_bank_tab WHERE guildid=g.guildid),"
    "(SELECT COUNT(*) FROM guild_rank WHERE guildid=g.guildid),"
    "(SELECT COUNT(*) FROM guild_bank_right WHERE guildid=g.guildid),"
    "(SELECT COUNT(*) FROM guild_member WHERE guildid=g.guildid),"
    "(SELECT COUNT(*) FROM guild_bank_eventlog WHERE guildid=g.guildid),EmblemStyle,EmblemColor,"
    "BorderStyle,BorderColor,BackgroundColor FROM guild g WHERE guildid=?";
inline constexpr char ReadGuildBankTabsSql[] =
    "SELECT guildid,TabId,TabName,TabIcon,TabText FROM guild_bank_tab WHERE guildid=? ORDER BY TabId";
inline constexpr char ReadGuildRanksSql[] =
    "SELECT guildid,rid,rname,rights,BankMoneyPerDay FROM guild_rank WHERE guildid=? ORDER BY rid";
inline constexpr char ReadGuildBankRightsSql[] =
    "SELECT guildid,TabId,rid,gbright,SlotPerDay FROM guild_bank_right WHERE guildid=?";
inline constexpr char ReadGuildWithdrawSql[] =
    "SELECT gm.guid,COALESCE(w.tab0,0),COALESCE(w.tab1,0),COALESCE(w.tab2,0),COALESCE(w.tab3,0),"
    "COALESCE(w.tab4,0),COALESCE(w.tab5,0),COALESCE(w.money,0) FROM guild_member gm "
    "LEFT JOIN guild_member_withdraw w ON w.guid=gm.guid WHERE gm.guildid=?";
inline constexpr char ReadGuildBankEventsSql[] =
    "SELECT guildid,TabId,LogGuid,EventType,PlayerGuid,ItemOrMoney,ItemStackCount,DestTabId,TimeStamp "
    "FROM guild_bank_eventlog WHERE guildid=? ORDER BY TimeStamp DESC,LogGuid DESC";
inline constexpr char ReadGuildBankItemsSql[] =
    "SELECT creatorGuid,giftCreatorGuid,count,duration,charges,flags,enchantments,randomPropertyId,"
    "durability,playedTime,text,guildid,TabId,SlotId,item_guid,itemEntry "
    "FROM guild_bank_item gbi INNER JOIN item_instance ii ON gbi.item_guid=ii.guid WHERE guildid=?";

inline constexpr char ReadDeletedCharacterTokensSql[] =
    "SELECT CAST((SELECT COALESCE(SUM(ii.count),0) FROM character_inventory ci "
    "JOIN item_instance ii ON ii.guid=ci.item WHERE ci.guid=? AND ii.itemEntry=975001)+"
    "(SELECT COALESCE(SUM(ii.count),0) FROM mail m JOIN mail_items mi ON mi.mail_id=m.id "
    "JOIN item_instance ii ON ii.guid=mi.item_guid WHERE m.receiver=? AND ii.itemEntry=975001 "
    "AND NOT (m.messageType=0 AND m.cod>0 AND m.sender<>m.receiver AND EXISTS "
    "(SELECT 1 FROM characters sender WHERE sender.guid=m.sender AND sender.account=?))) AS CHAR),CAST("
    "(SELECT COALESCE(SUM(ii.count),0) FROM mail m JOIN mail_items mi ON mi.mail_id=m.id "
    "JOIN item_instance ii ON ii.guid=mi.item_guid JOIN characters sender ON sender.guid=m.sender "
    "WHERE m.receiver=? AND ii.itemEntry=975001 AND m.messageType=0 AND m.cod>0 "
    "AND m.sender<>m.receiver AND sender.account<>0 AND sender.account<>?) AS CHAR)";

inline constexpr char GuardPhysicalAfterSql[] =
    "INSERT INTO area52_account_wallet_physical_guard (realm_id,account_id,operation_id,physical_after) "
    "VALUES (?,?,UNHEX(?),(SELECT ? FROM area52_account_wallet_reserve r WHERE r.realm_id=? AND r.account_id=? AND ?="
    "(SELECT COALESCE(SUM(ii.count),0) FROM character_inventory ci JOIN item_instance ii ON ii.guid=ci.item "
    "JOIN characters c ON c.guid=ci.guid WHERE ii.itemEntry=975001 AND "
    "(c.account=r.account_id OR (c.account=0 AND c.deleteInfos_Account=r.account_id)))+"
    "(SELECT COALESCE(SUM(ii.count),0) FROM mail m JOIN mail_items mi ON mi.mail_id=m.id "
    "JOIN item_instance ii ON ii.guid=mi.item_guid JOIN characters c ON c.guid=m.receiver "
    "WHERE ii.itemEntry=975001 AND (c.account=r.account_id OR "
    "(c.account=0 AND c.deleteInfos_Account=r.account_id))) FOR UPDATE))";
inline constexpr char ReadBoundReserveSql[] =
    "SELECT r.reserved,r.revision,CAST("
    "(SELECT COALESCE(SUM(ii.count),0) FROM character_inventory ci "
    "JOIN item_instance ii ON ii.guid=ci.item JOIN characters c ON c.guid=ci.guid "
    "WHERE ii.itemEntry=975001 AND (c.account=r.account_id OR "
    "(c.account=0 AND c.deleteInfos_Account=r.account_id)))+"
    "(SELECT COALESCE(SUM(ii.count),0) FROM mail m JOIN mail_items mi ON mi.mail_id=m.id "
    "JOIN item_instance ii ON ii.guid=mi.item_guid JOIN characters c ON c.guid=m.receiver "
    "WHERE ii.itemEntry=975001 AND (c.account=r.account_id OR "
    "(c.account=0 AND c.deleteInfos_Account=r.account_id))) "
    "AS CHAR) FROM area52_account_wallet_reserve r WHERE r.realm_id=? AND r.account_id=?";

inline constexpr char RecordBoundReserveSql[] =
    "INSERT INTO area52_account_wallet_reserve_operation "
    "(realm_id,account_id,operation_id,reserve_before,revision_before,reserve_after,"
    "bound_debit,bound_credit,intent,enforced,physical_debit,physical_credit) VALUES (?,?,UNHEX(?),?,?,"
    "(SELECT ? FROM area52_account_wallet_reserve r WHERE r.realm_id=? AND r.account_id=? "
    "AND r.reserved=? AND r.revision=? AND r.revision<18446744073709551615 FOR UPDATE),?,?,?,?,?,?)";

inline constexpr char ApplyBoundReserveSql[] =
    "UPDATE area52_account_wallet_reserve r JOIN area52_account_wallet_reserve_operation o "
    "ON o.realm_id=r.realm_id AND o.account_id=r.account_id "
    "SET r.reserved=o.reserve_after,r.revision=r.revision+1 "
    "WHERE r.realm_id=? AND r.account_id=? AND o.operation_id=UNHEX(?) "
    "AND r.revision=o.revision_before AND r.reserved=o.reserve_before";

inline constexpr char ReadBoundReserveReceiptSql[] =
    "SELECT reserve_before,revision_before,reserve_after,bound_debit,bound_credit,intent,enforced,"
    "physical_debit,physical_credit "
    "FROM area52_account_wallet_reserve_operation "
    "WHERE realm_id=? AND account_id=? AND operation_id=UNHEX(?)";

inline constexpr char ImportBoundReserveSql[] =
    "INSERT INTO area52_account_wallet_reserve (realm_id,account_id,reserved,revision) "
    "SELECT ?,?,COALESCE((SELECT reserve FROM account_bazaar_token_reserve WHERE account=? FOR UPDATE),0),0";

inline constexpr char ReadBoundRefundSql[] =
    "SELECT bound_amount FROM area52_account_wallet_bound_refund "
    "WHERE item_guid=? AND realm_id=? AND account_id=?";

inline constexpr char InsertBoundRefundSql[] =
    "INSERT INTO area52_account_wallet_bound_refund "
    "(item_guid,realm_id,account_id,operation_id,bound_amount) VALUES (?,?,?,UNHEX(?),?)";

inline constexpr char DeleteBoundRefundSql[] =
    "DELETE FROM area52_account_wallet_bound_refund WHERE item_guid=? AND realm_id=? AND account_id=? "
    "AND bound_amount=?";

inline constexpr char RedeemBoundRefundSql[] =
    "INSERT INTO area52_account_wallet_bound_refund_redemption "
    "(item_guid,realm_id,account_id,operation_id,bound_amount) VALUES (?,?,?,UNHEX(?),"
    "(SELECT bound_amount FROM area52_account_wallet_bound_refund "
    "WHERE item_guid=? AND realm_id=? AND account_id=? AND bound_amount=? FOR UPDATE))";
}

#endif
