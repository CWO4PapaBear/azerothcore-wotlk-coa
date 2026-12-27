
int main()
{
    sharedCases();
    for (uint32 mainType : {6u, 10u, 20u})
        for (uint32 offType : {1u, 5u, 8u, 6u, 10u, 20u})
            for (uint32 offSlot : {13u, 17u})
            {
                Player player;
                player.realm=true;player.cls=CLASS_HERO;player.known={46917};player.m_canTitanGrip=true;
                player.fixtureMain.info={2,mainType,17};player.fixtureOff.info={2,offType,offSlot};
                bool mainAllowed=mainType!=20;
                bool offAllowed=offType!=6&&offType!=20&&(offSlot!=17||offType!=10);
                bool allowed=mainAllowed&&offAllowed;
                assert((player.CheckEquip(&player.fixtureOff.info,16)==EQUIP_ERR_OK)==allowed);
                assert((player.CheckEquip(&player.fixtureMain.info,15,true,false)==EQUIP_ERR_OK)==allowed);
                player.AutoUnequipOffhandIfNeed();assert(player.removed!=allowed);
                if (mainType==6||mainType==10)
                {
                    assert(player.CanUseTwoHandWithShield(&player.fixtureMain.info,&player.fixtureOff.info)==offAllowed);
                    player.dual=false;assert(!player.CanUseTwoHandWithShield(&player.fixtureMain.info,&player.fixtureOff.info));
                    player.dual=true;player.known.clear();assert(!player.CanUseTwoHandWithShield(&player.fixtureMain.info,&player.fixtureOff.info));
                    player.known={46917};player.realm=false;
                    bool legacy=mainType==10&&offSlot!=17&&offType!=6&&offType!=20;
                    assert(player.CanUseTwoHandWithShield(&player.fixtureMain.info,&player.fixtureOff.info)==legacy);
                }
            }
    for (uint32 mainType : {6u,10u})
    {
        Player p;p.realm=true;p.cls=CLASS_HERO;p.m_canTitanGrip=true;p.known={46917};
        p.fixtureMain.info={2,mainType,17};p.fixtureOff.info={4,6,14};
        assert(!p.CanUseTwoHandWithShield(&p.fixtureMain.info,&p.fixtureOff.info));
        assert(!p.CanUseTwoHandWithShield(nullptr,&p.fixtureOff.info));
        assert(!p.CanUseTwoHandWithShield(&p.fixtureMain.info,nullptr));
        p.fixtureOff.info={2,7,21};assert(!p.CanUseTwoHandWithShield(&p.fixtureMain.info,&p.fixtureOff.info));
    }
    for(bool realm:{false,true})
        for(bool owned:{false,true})
        {
            Player p;p.realm=realm;p.cls=CLASS_WARRIOR;p.known.clear();if(owned)p.known.insert(46917);
            p.m_canTitanGrip=true;p.UpdateTitansGrip();assert(p.penalty==!(realm&&owned));
            p.penalty=false;p.UpdateTitansGrip();assert(!p.penalty);
        }
    for(bool realm:{false,true})
        for(uint32 id:{46917u,50483u})
            for(bool penalty:{false,true})
            {
                Player p;p.realm=realm;p.penalty=penalty;p.known={46917};SpellInfo info;info.Id=id;
                Spell spell;spell.m_caster=&p;spell.unitTarget=&p;spell.m_spellInfo=&info;
                spell.effectHandleMode=0;spell.EffectTitanGrip(0);assert(!p.m_canTitanGrip&&p.penalty==penalty);
                spell.effectHandleMode=1;spell.EffectTitanGrip(0);assert(p.m_canTitanGrip&&p.penalty==!realm);
                spell.EffectTitanGrip(1);assert(p.m_canTitanGrip&&p.penalty==!realm);
            }
}
