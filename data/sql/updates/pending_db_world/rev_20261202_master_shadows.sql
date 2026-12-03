DELETE FROM `spell_script_names` WHERE `spell_id` IN (81182, 979750, 980046) AND `ScriptName` = 'aura_area52_master_shadows';
INSERT INTO `spell_script_names` (`spell_id`, `ScriptName`) VALUES
(81182, 'aura_area52_master_shadows'),
(979750, 'aura_area52_master_shadows'),
(980046, 'aura_area52_master_shadows');

DELETE FROM `spell_proc` WHERE `SpellId` IN (81182, 979750, 980046);
INSERT INTO `spell_proc` (`SpellId`, `SchoolMask`, `SpellFamilyName`, `SpellFamilyMask0`, `SpellFamilyMask1`, `SpellFamilyMask2`, `ProcFlags`, `SpellTypeMask`, `SpellPhaseMask`, `HitMask`, `AttributesMask`, `DisableEffectsMask`, `ProcsPerMinute`, `Chance`, `Cooldown`, `Charges`) VALUES
(81182, 0, 0, 0, 0, 0, 16, 1, 2, 0, 0, 0, 0, 100, 0, 0),
(979750, 0, 0, 0, 0, 0, 16, 1, 2, 0, 0, 0, 0, 50, 5000, 0),
(980046, 0, 0, 0, 0, 0, 327696, 1, 2, 0, 0, 2, 0, 100, 0, 0);

DELETE FROM `spell_bonus_data` WHERE `entry` = 980050;
INSERT INTO `spell_bonus_data` (`entry`, `direct_bonus`, `dot_bonus`, `ap_bonus`, `ap_dot_bonus`, `comments`) VALUES
(980050, 0.115, 0, 0.115, 0, 'Master of Shadows - Dark Intent');
