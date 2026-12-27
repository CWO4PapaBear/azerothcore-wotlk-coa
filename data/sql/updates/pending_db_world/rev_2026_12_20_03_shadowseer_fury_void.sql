DELETE FROM `spell_script_names` WHERE `spell_id` <=> -30283 AND `ScriptName` <=> 'spell_area52_fury_void';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`)
SELECT -30283, 'spell_area52_fury_void'
WHERE NOT EXISTS (SELECT 1 FROM `spell_script_names` WHERE `spell_id` = -30283
    AND `ScriptName` = 'spell_area52_fury_void');
