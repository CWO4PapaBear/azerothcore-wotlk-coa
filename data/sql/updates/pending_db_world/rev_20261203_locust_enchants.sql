DELETE FROM `spell_script_names` WHERE `spell_id` IN (979114,979115,965958) AND `ScriptName` IN ('spell_area52_poison_bomb','aura_area52_poison_bomb','aura_area52_cobra_venom');
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES
(979114,'spell_area52_poison_bomb'),
(979114,'aura_area52_poison_bomb'),
(979115,'spell_area52_poison_bomb'),
(965958,'aura_area52_cobra_venom');

DELETE FROM `spell_ranks` WHERE `first_spell_id` = 954052;
INSERT INTO `spell_ranks` (`first_spell_id`,`spell_id`,`rank`) VALUES
(954052,954052,1),
(954052,954475,2),
(954052,954476,3),
(954052,954477,4),
(954052,954478,5),
(954052,954479,6),
(954052,954480,7),
(954052,954481,8);

DELETE FROM `spell_script_names` WHERE `spell_id` = 853254 AND `ScriptName` = 'spell_area52_locust_swarm';
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES (853254,'spell_area52_locust_swarm');
DELETE FROM `spell_script_names` WHERE `spell_id` = 984674 AND `ScriptName` = 'spell_area52_toxic_surge';
INSERT INTO `spell_script_names` (`spell_id`,`ScriptName`) VALUES (984674,'spell_area52_toxic_surge');
