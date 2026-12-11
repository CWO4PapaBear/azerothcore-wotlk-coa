ALTER TABLE `account_bazaar_token_reserve` MODIFY `reserve` BIGINT UNSIGNED NOT NULL DEFAULT 0;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_reserve` (
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `reserved` BIGINT UNSIGNED NOT NULL,
  `revision` BIGINT UNSIGNED NOT NULL DEFAULT 0,
  PRIMARY KEY (`realm_id`, `account_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_reserve_operation` (
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `operation_id` BINARY(16) NOT NULL,
  `reserve_before` BIGINT UNSIGNED NOT NULL,
  `revision_before` BIGINT UNSIGNED NOT NULL,
  `reserve_after` BIGINT UNSIGNED NOT NULL,
  `bound_debit` BIGINT UNSIGNED NOT NULL,
  `bound_credit` BIGINT UNSIGNED NOT NULL,
  `intent` TINYINT UNSIGNED NOT NULL,
  `enforced` TINYINT UNSIGNED NOT NULL,
  `physical_debit` BIGINT UNSIGNED NOT NULL,
  `physical_credit` BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (`realm_id`, `account_id`, `operation_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_bound_refund` (
  `item_guid` INT UNSIGNED NOT NULL,
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `operation_id` BINARY(16) NOT NULL,
  `bound_amount` BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (`item_guid`),
  KEY `purchase` (`realm_id`, `account_id`, `operation_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_bound_refund_redemption` (
  `item_guid` INT UNSIGNED NOT NULL,
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `operation_id` BINARY(16) NOT NULL,
  `bound_amount` BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (`item_guid`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_physical_guard` (
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `operation_id` BINARY(16) NOT NULL,
  `physical_after` BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (`realm_id`, `account_id`, `operation_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
