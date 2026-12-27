DELETE FROM `spell_proc` WHERE `SpellId` <=> 965738 AND `SchoolMask` <=> 0 AND `SpellFamilyName` <=> 6 AND `SpellFamilyMask0` <=> 8192 AND `SpellFamilyMask1` <=> 0 AND `SpellFamilyMask2` <=> 0 AND `ProcFlags` <=> 65536 AND `SpellTypeMask` <=> 1 AND `SpellPhaseMask` <=> 1 AND `HitMask` <=> 0 AND `AttributesMask` <=> 0 AND `DisableEffectsMask` <=> 3 AND `ProcsPerMinute` <=> 0 AND `Chance` <=> 100 AND `Cooldown` <=> 0 AND `Charges` <=> 1;
INSERT INTO `spell_proc` (`SpellId`, `SchoolMask`, `SpellFamilyName`, `SpellFamilyMask0`,
    `SpellFamilyMask1`, `SpellFamilyMask2`, `ProcFlags`, `SpellTypeMask`, `SpellPhaseMask`,
    `HitMask`, `AttributesMask`, `DisableEffectsMask`, `ProcsPerMinute`, `Chance`, `Cooldown`, `Charges`)
SELECT 965738, 0, 6, 8192, 0, 0, 65536, 1, 1, 0, 0, 3, 0, 100, 0, 1
WHERE NOT EXISTS (SELECT 1 FROM `spell_proc` WHERE `SpellId` = 965738);

DELETE FROM `spell_proc` WHERE `SpellId` <=> -15259 AND `SchoolMask` <=> 0 AND `SpellFamilyName` <=> 6 AND `SpellFamilyMask0` <=> 8421376 AND `SpellFamilyMask1` <=> 524288 AND `SpellFamilyMask2` <=> 64 AND `ProcFlags` <=> 327680 AND `SpellTypeMask` <=> 1 AND `SpellPhaseMask` <=> 2 AND `HitMask` <=> 0 AND `AttributesMask` <=> 2 AND `DisableEffectsMask` <=> 5 AND `ProcsPerMinute` <=> 0 AND `Chance` <=> 0 AND `Cooldown` <=> 0 AND `Charges` <=> 0;
INSERT INTO `spell_proc` (`SpellId`, `SchoolMask`, `SpellFamilyName`, `SpellFamilyMask0`,
    `SpellFamilyMask1`, `SpellFamilyMask2`, `ProcFlags`, `SpellTypeMask`, `SpellPhaseMask`,
    `HitMask`, `AttributesMask`, `DisableEffectsMask`, `ProcsPerMinute`, `Chance`, `Cooldown`, `Charges`)
SELECT -15259, 0, 6, 8421376, 524288, 64, 327680, 1, 2, 0, 2, 5, 0, 0, 0, 0
WHERE NOT EXISTS (SELECT 1 FROM `spell_proc` WHERE `SpellId` = -15259);

DELETE FROM `spell_script_names` WHERE `spell_id` <=> -15259 AND `ScriptName` <=> 'aura_area52_darkness';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`)
SELECT -15259, 'aura_area52_darkness'
WHERE NOT EXISTS (SELECT 1 FROM `spell_script_names` WHERE `spell_id` = -15259
    AND `ScriptName` = 'aura_area52_darkness');
