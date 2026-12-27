DELETE FROM `spell_script_names` WHERE `spell_id` = -47258 AND `ScriptName` = 'aura_area52_backdraft';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`)
SELECT -47258, 'aura_area52_backdraft'
WHERE NOT EXISTS (SELECT 1 FROM `spell_script_names` WHERE `spell_id` = -47258
    AND `ScriptName` = 'aura_area52_backdraft');
