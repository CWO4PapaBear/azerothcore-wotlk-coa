CREATE TABLE IF NOT EXISTS `area52_account_wallet_cap_guard` (
  `account` INT UNSIGNED NOT NULL,
  `matched_rows` INT UNSIGNED NOT NULL,
  PRIMARY KEY (`account`),
  CONSTRAINT `area52_wallet_cap_exact_match` CHECK (`matched_rows` = 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS `area52_account_wallet_source_guard` (
  `source_type` INT UNSIGNED NOT NULL,
  `source_id` BIGINT UNSIGNED NOT NULL,
  `matched_rows` INT UNSIGNED NOT NULL,
  PRIMARY KEY (`source_type`, `source_id`),
  CONSTRAINT `area52_wallet_source_exact_match` CHECK (`matched_rows` = 1)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
