INSERT INTO `creature_template` (`entry`, `difficulty_entry_1`, `difficulty_entry_2`, `difficulty_entry_3`, `KillCredit1`, `KillCredit2`, `name`, `subname`, `IconName`, `gossip_menu_id`, `minlevel`, `maxlevel`, `exp`, `faction`, `npcflag`, `speed_walk`, `speed_run`, `speed_swim`, `speed_flight`, `detection_range`, `rank`, `dmgschool`, `DamageModifier`, `BaseAttackTime`, `RangeAttackTime`, `BaseVariance`, `RangeVariance`, `unit_class`, `unit_flags`, `unit_flags2`, `dynamicflags`, `family`, `type`, `type_flags`, `lootid`, `pickpocketloot`, `skinloot`, `PetSpellDataId`, `VehicleId`, `mingold`, `maxgold`, `AIName`, `MovementType`, `HoverHeight`, `HealthModifier`, `ManaModifier`, `ArmorModifier`, `ExperienceModifier`, `RacialLeader`, `movementId`, `RegenHealth`, `CreatureImmunitiesId`, `flags_extra`, `ScriptName`, `VerifiedBuild`)
SELECT 80624, 0, 0, 0, 0, 0, 'Void Zone', '', NULL, 0, 80, 80, 0, 370, 0, 2.4000000953674316, 1.428570032119751, 1.0, 1.0, 18.0, 0, 0, 1.0, 1000, 2000, 1.0, 1.0, 1, 33554432, 2048, 0, 0, 10, 1024, 1978660000, 0, 0, 0, 0, 0, 0, '', 1, 1.0, 200.0, 1.0, 1.0, 1.0, 0, 152, 1, 0, 2, 'npc_ascension_summoned_effect', 12340
WHERE NOT EXISTS (SELECT 1 FROM `creature_template` WHERE `entry` = 80624)
ON DUPLICATE KEY UPDATE `entry` = `creature_template`.`entry`;

DELETE FROM `creature_template_model` WHERE `CreatureID` <=> 80624 AND `Idx` <=> 0 AND `CreatureDisplayID` <=> 15882 AND `DisplayScale` <=> 1.0 AND `Probability` <=> 1.0 AND `VerifiedBuild` <=> 12340;
INSERT INTO `creature_template_model` (`CreatureID`, `Idx`, `CreatureDisplayID`, `DisplayScale`, `Probability`, `VerifiedBuild`)
SELECT 80624, 0, 15882, 1.0, 1.0, 12340
WHERE NOT EXISTS (SELECT 1 FROM `creature_template_model` WHERE `CreatureID` = 80624);
