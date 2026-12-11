CREATE TABLE IF NOT EXISTS `area52_account_wallet_balance` (
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `currency_id` INT UNSIGNED NOT NULL,
  `balance` BIGINT UNSIGNED NOT NULL DEFAULT 0,
  `revision` BIGINT UNSIGNED NOT NULL DEFAULT 0,
  PRIMARY KEY (`realm_id`, `account_id`, `currency_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_migration` (
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `migration_version` INT UNSIGNED NOT NULL,
  `completed_at` BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (`realm_id`, `account_id`, `migration_version`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_legacy_source` (
  `realm_id` INT UNSIGNED NOT NULL,
  `source_kind` TINYINT UNSIGNED NOT NULL,
  `source_id` BIGINT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `character_guid` INT UNSIGNED NOT NULL,
  `currency_id` INT UNSIGNED NOT NULL,
  `amount` BIGINT UNSIGNED NOT NULL,
  `migration_version` INT UNSIGNED NOT NULL,
  `source_state` LONGBLOB NOT NULL,
  PRIMARY KEY (`realm_id`, `source_kind`, `source_id`),
  KEY `idx_account_migration` (`realm_id`, `account_id`, `migration_version`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_operation` (
  `realm_id` INT UNSIGNED NOT NULL,
  `account_id` INT UNSIGNED NOT NULL,
  `operation_id` BINARY(16) NOT NULL,
  `currency_id` INT UNSIGNED NOT NULL,
  `debit` BIGINT UNSIGNED NOT NULL DEFAULT 0,
  `credit` BIGINT UNSIGNED NOT NULL DEFAULT 0,
  `balance_after` BIGINT UNSIGNED NOT NULL,
  `committed_at` BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (`realm_id`, `account_id`, `operation_id`, `currency_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
