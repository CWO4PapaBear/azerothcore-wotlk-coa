auto rows(std::initializer_list<std::vector<Field>> values){return std::make_shared<Rows>(Rows{values,0});}
int main(){using namespace Area52::Wallet;MailMgr manager;
 auto reset=[]{committed=false;commits=legacy=returned=deleted=0;append=guard=true;prepared=CheckoutResult::Ready;outcome=SettlementResult::Committed;ObjectAccessor::online=nullptr;
 CharacterDatabase.mails=rows({{{1},{0},{8},{9},{1},{1},{0},{0},{0}}});CharacterDatabase.items=rows({{{101},{975001},{1}}});CharacterDatabase.ownership=rows({{{7},{8},{25},{1},{"101:975001"}}});};
 for(bool destroy:{false,true})for(auto result:{SettlementResult::Committed,SettlementResult::Rejected,SettlementResult::Unresolved}){
 reset();outcome=result;if(destroy)CharacterDatabase.mails->rows[0][7].value=2;manager.ReturnOrDeleteOldMails(true);
 assert(account==7&&last.PhysicalDebit==25&&last.Intent==(destroy?ReserveIntent::Deletion:ReserveIntent::Transfer));
 assert(commits==1&&!legacy);assert(returned==(result==SettlementResult::Committed&&!destroy));assert(deleted==(result==SettlementResult::Committed&&destroy));
 auto&sql=CharacterDatabase.last->sql;assert(sql.size()==3);assert(sql[0]->id==(destroy?CHAR_DEL_ITEM_INSTANCE:CHAR_UPD_MAIL_RETURNED));}
 reset();CharacterDatabase.ownership->rows[0][1].value=7;manager.ReturnOrDeleteOldMails(true);assert(last.PhysicalDebit==0&&last.Intent==ReserveIntent::Spend&&returned==1);
 reset();CharacterDatabase.ownership.reset();manager.ReturnOrDeleteOldMails(true);assert(!commits&&!legacy&&!returned&&!deleted&&!CharacterDatabase.last->valid);
 reset();append=false;manager.ReturnOrDeleteOldMails(true);assert(!commits&&!legacy&&!returned&&!CharacterDatabase.last->valid);
 reset();guard=false;manager.ReturnOrDeleteOldMails(true);assert(!commits&&!returned&&!CharacterDatabase.last->valid);
 reset();Player online;ObjectAccessor::online=&online;manager.ReturnOrDeleteOldMails(true);assert(!commits&&!legacy);
 reset();CharacterDatabase.ownership->rows[0][2].value=0;manager.ReturnOrDeleteOldMails(true);assert(legacy==1&&!commits&&returned==1);
 reset();CharacterDatabase.items.reset();manager.ReturnOrDeleteOldMails(true);
 assert(!commits&&!returned&&!legacy&&!CharacterDatabase.last->valid);
 reset();CharacterDatabase.items->rows[0][1].value=2447;manager.ReturnOrDeleteOldMails(true);assert(!commits&&!returned&&!legacy);
 reset();CharacterDatabase.ownership->rows[0][3].value=2;manager.ReturnOrDeleteOldMails(true);assert(!commits&&!returned&&!legacy);
 reset();CharacterDatabase.ownership->rows[0][4].text="";manager.ReturnOrDeleteOldMails(true);assert(!commits&&!returned&&!legacy);
 reset();CharacterDatabase.mails->rows[0][4].value=0;CharacterDatabase.items.reset();CharacterDatabase.ownership=rows({{{7},{8},{0},{0},{""}}});manager.ReturnOrDeleteOldMails(true);assert(legacy==1&&deleted==1&&!commits);
}
