DELETE FROM `spell_script_names` WHERE `spell_id` = 979202 AND `ScriptName` = 'aura_area52_glimmer_of_light';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES (979202, 'aura_area52_glimmer_of_light');

DELETE FROM `spell_script_names` WHERE `spell_id` = 53563 AND `ScriptName` = 'spell_pal_beacon_of_light';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES (53563, 'spell_pal_beacon_of_light');

DELETE FROM `spell_proc` WHERE `SpellId` = 979202;
INSERT INTO `spell_proc` (`SpellId`, `ProcFlags`, `SpellTypeMask`, `SpellPhaseMask`, `Chance`) VALUES
(979202, 17408, 2, 2, 100);

DELETE FROM `spell_script_names` WHERE `spell_id` = 20216 AND `ScriptName` = 'spell_dummysystem_healing_divine_favor_spent';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES (20216, 'spell_dummysystem_healing_divine_favor_spent');
