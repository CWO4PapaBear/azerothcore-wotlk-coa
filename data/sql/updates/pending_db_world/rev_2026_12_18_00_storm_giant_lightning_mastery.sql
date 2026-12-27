DELETE FROM `spell_script_names`
WHERE (`spell_id` = -16578 AND `ScriptName` = 'aura_area52_lightning_mastery_generation')
    OR (`spell_id` = 453313 AND `ScriptName` = 'aura_area52_raw_power');

INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(-16578, 'aura_area52_lightning_mastery_generation'),
(453313, 'aura_area52_raw_power');
