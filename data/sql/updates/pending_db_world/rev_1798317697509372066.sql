DELETE FROM `spell_bonus_data` WHERE `entry` IN (846968, 846969);
INSERT INTO `spell_bonus_data` (`entry`, `direct_bonus`, `dot_bonus`, `ap_bonus`, `ap_dot_bonus`, `comments`) VALUES
(846968, 0, 0, 0.48, 0, 'Area52 Shockwave - 48% attack power'),
(846969, 0, 0, 0.48, 0, 'Area52 Seismic Shockwave - 48% attack power');
