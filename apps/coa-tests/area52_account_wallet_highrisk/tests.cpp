int main(){using namespace HighRisk;using namespace Area52::Wallet;
 auto reset=[]{walletGold=5000000000;flushed=appendOK=snapshotOK=sourceOK=physicalOK=prepareOK=true;committed=false;commits=legacyCommits=notices=spawns=reports=0;outcome=SettlementResult::Committed;active={};chests.clear();scripts={};world={};};
 reset();Player player;GameObject object;ClaimGold(&player,&object);
 assert(walletGold==5000000100&&active.gold==0&&player.success==1&&!legacyCommits&&commits==1&&notices==1);
 for(auto result:{SettlementResult::Rejected,SettlementResult::Unresolved}){reset();Player p;GameObject o;outcome=result;ClaimGold(&p,&o);
 assert(walletGold==5000000000&&active.gold==100&&p.recovery&&p.session.kicks==1&&!p.success&&!legacyCommits&&!o.loot.notifications);
 assert(active.goldQuarantined==(result==SettlementResult::Unresolved));}
 reset();Player trial;trial.session.trial=true;walletGold=95;world.cap=100;GameObject cap;ClaimGold(&trial,&cap);assert(!commits&&active.gold==100);
 reset();Player stale;GameObject o;sourceOK=false;ClaimGold(&stale,&o);assert(!committed&&stale.recovery&&active.gold==100);
 reset();Player overflow;walletGold=UINT64_MAX;ClaimGold(&overflow,&o);assert(!commits&&overflow.recovery);
 reset();Player hooked;scripts.adjustment=5;ClaimGold(&hooked,&o);assert(walletGold==5000000105&&active.gold==0);
 reset();Player legacy;legacy.wallet=false;legacy.projection=MAX_MONEY_AMOUNT;ClaimGold(&legacy,&o);assert(!legacyCommits&&active.gold==100);
 reset();Player drop;DropPrepared(&drop,{},50,10,true);assert(walletGold==4999999940&&chests.size()==1&&chests.begin()->second.gold==60&&spawns==1&&reports==1&&!legacyCommits);
 for(int failure=0;failure<4;++failure){reset();Player p;if(failure==0)appendOK=false;if(failure==1)outcome=SettlementResult::Rejected;if(failure==2)outcome=SettlementResult::Unresolved;if(failure==3)snapshotOK=false;
 DropPrepared(&p,{new Item},50,10,true);assert(p.recovery&&!spawns&&!reports&&chests.empty()&&!legacyCommits&&walletGold==5000000000);}
 reset();Player transfer;auto* token=new Item;token->entry=BazaarToken;DropPrepared(&transfer,{token},0,0,true);assert(commits==1&&spawns==1&&walletGold==5000000000);
 reset();Player broken;physicalOK=false;auto* coin=new Item;coin->entry=BazaarToken;DropPrepared(&broken,{coin},0,0,true);assert(broken.recovery&&!commits&&!spawns);
}
