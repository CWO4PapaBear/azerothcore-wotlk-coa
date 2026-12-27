DELETE FROM `spell_script_names` WHERE `spell_id` <=> 92560 AND `ScriptName` <=> 'spell_ascension_summoned_effect_summon';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`)
SELECT 92560, 'spell_ascension_summoned_effect_summon'
WHERE NOT EXISTS (SELECT 1 FROM `spell_script_names` WHERE `spell_id` = 92560
    AND `ScriptName` = 'spell_ascension_summoned_effect_summon');
