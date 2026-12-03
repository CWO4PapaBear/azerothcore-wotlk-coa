DELETE FROM `spell_script_names` WHERE `spell_id` IN (954553,954555,954556,954557,954558,954559,954560) AND `ScriptName` = 'spell_area52_dispatch';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(954553, 'spell_area52_dispatch'),
(954555, 'spell_area52_dispatch'),
(954556, 'spell_area52_dispatch'),
(954557, 'spell_area52_dispatch'),
(954558, 'spell_area52_dispatch'),
(954559, 'spell_area52_dispatch'),
(954560, 'spell_area52_dispatch');

DELETE FROM `spell_script_names` WHERE `spell_id` IN (760050,760412,760413,760414,760415,760416) AND `ScriptName` = 'spell_area52_gloomblade';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(760050, 'spell_area52_gloomblade'),
(760412, 'spell_area52_gloomblade'),
(760413, 'spell_area52_gloomblade'),
(760414, 'spell_area52_gloomblade'),
(760415, 'spell_area52_gloomblade'),
(760416, 'spell_area52_gloomblade');
DELETE FROM `spell_script_names` WHERE `spell_id` = 760187 AND `ScriptName` = 'aura_area52_gloomblade';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES (760187, 'aura_area52_gloomblade');
DELETE FROM `spell_bonus_data` WHERE `entry` IN (760193,760425,760426,760427,760428,760429);
INSERT INTO `spell_bonus_data` (`entry`, `direct_bonus`, `dot_bonus`, `ap_bonus`, `ap_dot_bonus`, `comments`) VALUES
(760193, 0.0779, 0, 0.0779, 0, 'Area52 Gloomblade'),
(760425, 0.0779, 0, 0.0779, 0, 'Area52 Gloomblade'),
(760426, 0.0779, 0, 0.0779, 0, 'Area52 Gloomblade'),
(760427, 0.0779, 0, 0.0779, 0, 'Area52 Gloomblade'),
(760428, 0.0779, 0, 0.0779, 0, 'Area52 Gloomblade'),
(760429, 0.0779, 0, 0.0779, 0, 'Area52 Gloomblade');

DELETE FROM `spell_script_names` WHERE `spell_id` = 954501 AND `ScriptName` = 'spell_area52_smoke_bomb_defense';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES (954501, 'spell_area52_smoke_bomb_defense');
