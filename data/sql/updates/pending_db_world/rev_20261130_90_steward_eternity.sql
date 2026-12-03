DELETE FROM `spell_script_names` WHERE `spell_id` IN (986163, 986164, 986165) AND `ScriptName` = 'spell_area52_steward_parent';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(986163, 'spell_area52_steward_parent'),
(986164, 'spell_area52_steward_parent'),
(986165, 'spell_area52_steward_parent');
DELETE FROM `spell_script_names` WHERE
(`spell_id` = 986169 AND `ScriptName` = 'spell_area52_steward_energy') OR
(`spell_id` = 986164 AND `ScriptName` = 'aura_area52_steward_timebind') OR
(`spell_id` = 986161 AND `ScriptName` = 'aura_area52_steward_timebound') OR
(`spell_id` = 986168 AND `ScriptName` = 'spell_area52_steward_synchronize') OR
(`spell_id` = 944401 AND `ScriptName` = 'aura_area52_impeccable_timing') OR
(`spell_id` = 81389 AND `ScriptName` = 'aura_area52_arcane_motes');
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(986169, 'spell_area52_steward_energy'),
(986164, 'aura_area52_steward_timebind'),
(986161, 'aura_area52_steward_timebound'),
(986168, 'spell_area52_steward_synchronize'),
(944401, 'aura_area52_impeccable_timing'),
(81389, 'aura_area52_arcane_motes');
DELETE FROM `spell_bonus_data` WHERE `entry` = 986163;
INSERT INTO `spell_bonus_data` (`entry`, `direct_bonus`, `dot_bonus`, `ap_bonus`, `ap_dot_bonus`, `comments`) VALUES
(986163, 0.1072, 0, 0.048, 0, 'Area 52 Steward Align: owner-approved healing power and attack power scaling');

DELETE FROM `spell_script_names` WHERE `spell_id` = 986163 AND `ScriptName` = 'spell_area52_steward_align_marker';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES (986163, 'spell_area52_steward_align_marker');
