DELETE FROM `spell_script_names` WHERE `spell_id` = -760106 AND `ScriptName` = 'spell_area52_light_of_dawn';

INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`)
SELECT -760106, 'spell_area52_light_of_dawn'
WHERE NOT EXISTS (SELECT 1 FROM `spell_script_names` WHERE `spell_id` = -760106 AND `ScriptName` = 'spell_area52_light_of_dawn');
