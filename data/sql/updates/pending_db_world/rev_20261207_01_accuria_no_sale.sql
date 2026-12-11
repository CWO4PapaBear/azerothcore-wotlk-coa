UPDATE `item_template` SET `SellPrice` = 0
WHERE `entry` = 62036
  AND HEX(`name`) = HEX('Ornate Band of Accuria')
  AND `Quality` = 7
  AND `SellPrice` = 15974;
