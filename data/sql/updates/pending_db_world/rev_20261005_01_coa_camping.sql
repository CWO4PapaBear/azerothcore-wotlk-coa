INSERT INTO `gameobject_template`
(`entry`, `type`, `displayId`, `name`, `size`, `Data3`, `VerifiedBuild`) VALUES
(1999800, 10, 345, 'Campsite Supplies', 1, 0, 12340),
(1999801, 5, 100, 'Incense Candle', 1, 0, 12340)
ON DUPLICATE KEY UPDATE `entry` = `gameobject_template`.`entry`;
