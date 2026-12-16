UPDATE `spell_proc` SET `SpellPhaseMask` = 0, `Cooldown` = 3000
WHERE `SpellId` IN (304007, 312980, 316980, 320980)
  AND `ProcFlags` = 40 AND `SpellTypeMask` = 1 AND `SpellPhaseMask` = 2
  AND ((`SpellId` = 304007 AND `Cooldown` = 0) OR (`SpellId` <> 304007 AND `Cooldown` = 3000));
