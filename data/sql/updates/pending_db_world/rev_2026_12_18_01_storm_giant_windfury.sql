DELETE FROM `spell_script_names`
WHERE `spell_id` IN (25504, 33750) AND `ScriptName` = 'spell_area52_windfury_damage';

INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(25504, 'spell_area52_windfury_damage'),
(33750, 'spell_area52_windfury_damage');
