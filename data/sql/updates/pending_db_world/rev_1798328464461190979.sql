DELETE FROM `spell_script_names` WHERE `spell_id` = 965986
AND `ScriptName` = 'aura_area52_thunderpaw_electrified';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(965986, 'aura_area52_thunderpaw_electrified');
DELETE FROM `spell_bonus_data` WHERE `entry` = 965987;
INSERT INTO `spell_bonus_data` (`entry`, `direct_bonus`, `dot_bonus`, `ap_bonus`, `ap_dot_bonus`, `comments`) VALUES
(965987, 0.04, 0, 0.0125, 0, 'Empowered Stormstrike - Nature auto-attack bonus');
DELETE FROM `spell_proc` WHERE `SpellId` = 965986;
INSERT INTO `spell_proc` (`SpellId`, `SchoolMask`, `SpellFamilyName`, `SpellFamilyMask0`, `SpellFamilyMask1`,
`SpellFamilyMask2`, `ProcFlags`, `SpellTypeMask`, `SpellPhaseMask`, `HitMask`, `AttributesMask`,
`DisableEffectsMask`, `ProcsPerMinute`, `Chance`, `Cooldown`, `Charges`) VALUES
(965986, 0, 0, 0, 0, 0, 4, 1, 2, 0, 0, 0, 0, 100, 0, 0);
