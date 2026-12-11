
int main()
{
    using namespace Area52::Wallet;
    HouseEntry entry;
    auto auction=[&]{AuctionEntry value;value.auctionHouseEntry=&entry;return value;};
    auto reset=[]{
        committed=false;published=actions=commits=notices=mailStages=0;stageValid=appendValid=applies=true;
        CharacterDatabase={};manager={};scripts={};Quarantined.clear();ObjectAccessor::connected=nullptr;
        prepareResult=CheckoutResult::Ready;commitResult=SettlementResult::Committed;
    };
    for(auto outcome:{SettlementResult::Rejected,SettlementResult::Unresolved,SettlementResult::Committed})
    {
        for(int route=0;route<4;++route)
        {
            reset();commitResult=outcome;Player actor;AuctionHouseObject house;auto value=auction();
            if (route==2)actor.guid=value.owner;
            bool handled=route<2?HandleWalletAuctionBid(actor,house,value,route?500:110):
                route==2?HandleWalletAuctionCancel(actor,house,value):HandleWalletAuctionExpiry(house,value);
            assert(handled&&commits==1);
            if (outcome==SettlementResult::Committed)
            {
                assert(published&&actions&&!AuctionQuarantined(value.Id));
                assert(route==0?manager.searcher.updates==1:house.removed==1);
                assert(route==3?actor.session.success==0:actor.session.success==1);
            }
            else
            {
                assert(!published&&!actions&&!house.removed&&!manager.removed&&!manager.searcher.updates);
                assert(value.bid==100&&value.bidder==ObjectGuid{8}&&!actor.session.success&&!actor.achievements);
                assert(AuctionQuarantined(value.Id)==(outcome==SettlementResult::Unresolved));
                if (route!=3)assert(actor.recovery==(outcome==SettlementResult::Unresolved));
                if (outcome==SettlementResult::Unresolved)
                {
                    Player next;auto before=commits;HandleWalletAuctionBid(next,house,value,120);
                    HandleWalletAuctionExpiry(house,value);assert(commits==before);
                    auto reloaded=auction();assert(AuctionQuarantined(reloaded.Id));
                }
            }
        }
    }
    reset();Player actor;AuctionHouseObject house;auto value=auction();value.bidder=actor.guid;
    assert(HandleWalletAuctionBid(actor,house,value,110)&&lastDebit==10&&published==0);
    reset();value=auction();stageValid=false;
    assert(HandleWalletAuctionBid(actor,house,value,500)&&commits==0&&!published&&!actions&&value.bid==100);
    reset();value=auction();appendValid=false;
    assert(HandleWalletAuctionBid(actor,house,value,110)&&commits==0&&!published&&!actions);
    reset();value=auction();CharacterDatabase.account=actor.session.account;
    assert(HandleWalletAuctionBid(actor,house,value,110)&&commits==0);
    reset();value=auction();CharacterDatabase.available=false;
    assert(HandleWalletAuctionBid(actor,house,value,110)&&commits==0);
    value.bidder=ObjectGuid::Empty;
    assert(HandleWalletAuctionExpiry(house,value)&&commits==0&&AuctionQuarantined(value.Id));
    reset();value=auction();CharacterDatabase.account=0;
    assert(HandleWalletAuctionExpiry(house,value)&&commits==0&&AuctionQuarantined(value.Id));
    reset();value=auction();prepareResult=CheckoutResult::Legacy;
    assert(!HandleWalletAuctionExpiry(house,value)&&commits==0&&!AuctionQuarantined(value.Id));
    reset();value=auction();prepareResult=CheckoutResult::Unavailable;
    assert(HandleWalletAuctionExpiry(house,value)&&commits==0&&!published);
    reset();ObjectAccessor::connected=&actor;CharacterDatabase.available=false;
    assert(AuctionOwnerAccount(actor.guid)==7&&CharacterDatabase.queries==0);
    ObjectAccessor::connected=nullptr;CharacterDatabase.available=true;CharacterDatabase.account=42;
    assert(AuctionOwnerAccount(ObjectGuid{99})==42&&CharacterDatabase.queries==1);
    reset();AuctionDelivery delivery;auto tx=CharacterDatabase.BeginTransaction();
    SendAuctionDraft(tx,MailDraft{},MailReceiver(nullptr,99),MailSender(nullptr),MAIL_CHECK_MASK_COPIED,3600,&delivery);
    AuctionAfterCommit(&delivery,[]{assert(committed);++actions;});
    assert(mailStages==1&&!published&&!actions);committed=true;delivery.Publish();
    assert(published==1&&actions==1);delivery.Publish();assert(published==1&&actions==1);
}
