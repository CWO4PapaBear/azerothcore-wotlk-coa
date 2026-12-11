#ifndef AREA52_WALLET_MIGRATION_STATEMENTS_H
#define AREA52_WALLET_MIGRATION_STATEMENTS_H

namespace Area52::Wallet
{
inline constexpr char CHAR_SEL_A52_WALLET_MIGRATION_SQL[] =
    "SELECT CAST(EXISTS(SELECT 1 FROM area52_account_wallet_migration WHERE realm_id=? AND "
    "account_id=? AND migration_version=1) AS UNSIGNED)";

inline constexpr char CHAR_INS_A52_WALLET_MIGRATION_SQL[] =
    "INSERT INTO area52_account_wallet_migration VALUES (?,?,1,(SELECT "
    "IF(COALESCE(MAX(c.online),0)=0,UNIX_TIMESTAMP(),NULL) FROM characters c WHERE (c.account=?"
    " OR (c.account=0 AND c.deleteInfos_Account=?)) FOR UPDATE))";

inline constexpr char CHAR_INS_A52_WALLET_GOLD_SOURCE_SQL[] =
    "INSERT INTO area52_account_wallet_legacy_source VALUES (?,?,?,?,?,?,?,1,(SELECT ? FROM "
    "characters c WHERE c.guid=? AND c.money=? AND (c.account=? OR (c.account=0 AND "
    "c.deleteInfos_Account=?)) AND c.online=0 FOR UPDATE))";

inline constexpr char CHAR_CLR_A52_WALLET_GOLD_SOURCE_SQL[] =
    "UPDATE characters SET money=0 WHERE guid=?";

inline constexpr char CHAR_INS_A52_WALLET_HONOR_SOURCE_SQL[] =
    "INSERT INTO area52_account_wallet_legacy_source VALUES (?,?,?,?,?,?,?,1,(SELECT ? FROM "
    "characters c WHERE c.guid=? AND c.totalHonorPoints=? AND (c.account=? OR (c.account=0 AND "
    "c.deleteInfos_Account=?)) AND c.online=0 FOR UPDATE))";

inline constexpr char CHAR_CLR_A52_WALLET_HONOR_SOURCE_SQL[] =
    "UPDATE characters SET totalHonorPoints=0 WHERE guid=?";

inline constexpr char CHAR_INS_A52_WALLET_ARENA_SOURCE_SQL[] =
    "INSERT INTO area52_account_wallet_legacy_source VALUES (?,?,?,?,?,?,?,1,(SELECT ? FROM "
    "characters c WHERE c.guid=? AND c.arenaPoints=? AND (c.account=? OR (c.account=0 AND "
    "c.deleteInfos_Account=?)) AND c.online=0 FOR UPDATE))";

inline constexpr char CHAR_CLR_A52_WALLET_ARENA_SOURCE_SQL[] =
    "UPDATE characters SET arenaPoints=0 WHERE guid=?";

inline constexpr char CHAR_SEL_A52_WALLET_LEGACY_SQL[] =
    "SELECT CAST(1 AS UNSIGNED) AS header,CAST(0 AS UNSIGNED) AS kind,CAST(0 AS UNSIGNED) AS "
    "identity,CAST(0 AS UNSIGNED) AS character_guid,CAST(0 AS UNSIGNED) AS currency_id,CAST(0 "
    "AS UNSIGNED) AS amount,CAST('' AS CHAR) AS snapshot UNION ALL SELECT CAST(0 AS "
    "UNSIGNED),CAST(0 AS UNSIGNED),CAST(c.guid AS UNSIGNED),CAST(c.guid AS UNSIGNED),CAST(0 AS "
    "UNSIGNED),CAST(c.money AS UNSIGNED),CAST(c.money AS CHAR) FROM characters c WHERE "
    "(c.account=? OR (c.account=0 AND c.deleteInfos_Account=?)) AND c.money>0 UNION ALL SELECT "
    "CAST(0 AS UNSIGNED),CAST(5 AS UNSIGNED),CAST(c.guid AS UNSIGNED),CAST(c.guid AS "
    "UNSIGNED),CAST(43308 AS UNSIGNED),CAST(c.totalHonorPoints AS "
    "UNSIGNED),CAST(c.totalHonorPoints AS CHAR) FROM characters c WHERE (c.account=? OR "
    "(c.account=0 AND c.deleteInfos_Account=?)) AND c.totalHonorPoints>0 UNION ALL SELECT "
    "CAST(0 AS UNSIGNED),CAST(6 AS UNSIGNED),CAST(c.guid AS UNSIGNED),CAST(c.guid AS "
    "UNSIGNED),CAST(43307 AS UNSIGNED),CAST(c.arenaPoints AS UNSIGNED),CAST(c.arenaPoints AS "
    "CHAR) FROM characters c WHERE (c.account=? OR (c.account=0 AND c.deleteInfos_Account=?)) "
    "AND c.arenaPoints>0 UNION ALL SELECT CAST(0 AS UNSIGNED),CAST(1 AS UNSIGNED),CAST(i.guid "
    "AS UNSIGNED),CAST(c.guid AS UNSIGNED),CAST(i.itemEntry AS UNSIGNED),CAST(i.count AS UNSIGN"
    "ED),JSON_OBJECT('item',JSON_OBJECT('guid',i.`guid`,'itemEntry',i.`itemEntry`,'owner_guid',"
    "i.`owner_guid`,'creatorGuid',i.`creatorGuid`,'giftCreatorGuid',i.`giftCreatorGuid`,'count'"
    ",i.`count`,'duration',i.`duration`,'charges',i.`charges`,'flags',i.`flags`,'enchantments',"
    "i.`enchantments`,'randomPropertyId',i.`randomPropertyId`,'durability',i.`durability`,'play"
    "edTime',i.`playedTime`,'text',i.`text`),'inventory',JSON_OBJECT('guid',v.guid,'bag',v.bag,"
    "'slot',v.slot,'item',v.item)) FROM characters c JOIN character_inventory v ON "
    "v.guid=c.guid JOIN item_instance i ON i.guid=v.item AND i.owner_guid=c.guid WHERE "
    "(c.account=? OR (c.account=0 AND c.deleteInfos_Account=?)) AND i.count>0 AND NOT "
    "EXISTS(SELECT 1 FROM mail_items m WHERE m.item_guid=i.guid) AND NOT EXISTS(SELECT 1 FROM "
    "auctionhouse a WHERE a.itemguid=i.guid)";

inline constexpr char CHAR_INS_A52_WALLET_ITEM_SOURCE_SQL[] =
    "INSERT INTO area52_account_wallet_legacy_source VALUES (?,?,?,?,?,?,?,1,(SELECT ? FROM "
    "characters c JOIN character_inventory v ON v.guid=c.guid JOIN item_instance i ON "
    "i.guid=v.item AND i.owner_guid=c.guid WHERE i.guid=? AND i.count=? AND (c.account=? OR "
    "(c.account=0 AND c.deleteInfos_Account=?)) AND c.online=0 AND c.guid=? AND i.itemEntry=? "
    "AND HEX(JSON_OBJECT('item',JSON_OBJECT('guid',i.`guid`,'itemEntry',i.`itemEntry`,'owner_gu"
    "id',i.`owner_guid`,'creatorGuid',i.`creatorGuid`,'giftCreatorGuid',i.`giftCreatorGuid`,'co"
    "unt',i.`count`,'duration',i.`duration`,'charges',i.`charges`,'flags',i.`flags`,'enchantmen"
    "ts',i.`enchantments`,'randomPropertyId',i.`randomPropertyId`,'durability',i.`durability`,'"
    "playedTime',i.`playedTime`,'text',i.`text`),'inventory',JSON_OBJECT('guid',v.guid,'bag',v."
    "bag,'slot',v.slot,'item',v.item)))=HEX(?) AND NOT EXISTS(SELECT 1 FROM mail_items m WHERE "
    "m.item_guid=i.guid) AND NOT EXISTS(SELECT 1 FROM auctionhouse a WHERE a.itemguid=i.guid) "
    "FOR UPDATE))";

inline constexpr char CHAR_CLR_A52_WALLET_ITEM_SOURCE_SQL[] =
    "DELETE FROM character_inventory WHERE item=?";

}

#endif
