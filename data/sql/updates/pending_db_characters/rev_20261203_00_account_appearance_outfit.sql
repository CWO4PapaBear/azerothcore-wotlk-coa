CREATE TABLE IF NOT EXISTS `account_appearance_outfit` (
  `account_id` INT UNSIGNED NOT NULL,
  `name` VARCHAR(64) CHARACTER SET utf8mb4 COLLATE `utf8mb4_bin` NOT NULL,
  `appearances` TEXT NOT NULL,
  PRIMARY KEY (`account_id`, `name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_bin;
