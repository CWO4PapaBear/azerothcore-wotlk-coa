from pathlib import Path
import ast,gzip,os,re,subprocess,time,uuid
p=Path(os.environ.get('MAIL_EXPIRY_TEST_STAGE',Path(__file__).resolve().parent))
root=Path('/home/dml/builds/area52-account-wallet-development-20261210') if 'MAIL_EXPIRY_TEST_STAGE' in os.environ else Path(__file__).resolve().parents[3]
source=(p.parent/'reserve-expiry-candidate/MailMgr.cpp' if 'MAIL_EXPIRY_TEST_STAGE' in os.environ else root/'src/server/game/Mails/MailMgr.cpp').read_text()
schema=gzip.open('/home/dml/builds/area52-account-wallet-private-fixture-20261210/acore_characters-schema.sql.gz','rt').read()
def strings(value):return ''.join(ast.literal_eval(x)for x in re.findall(r'"(?:[^"\\]|\\.)*"',value))
block=source[source.index('Area52::Wallet::CheckoutResult PrepareExpiredCollateral'):source.index('void MailMgr::ReturnOrDeleteOldMails')]
lookup=strings(block[block.index('CharacterDatabase.Query('):block.index(');',block.index('CharacterDatabase.Query('))])
dbsource=(root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
def native(name):
    begin=dbsource.index('PrepareStatement('+name+',');end=dbsource.index('CONNECTION_',begin)
    return strings(dbsource[begin:end])
reserve={n:strings(v)for n,v in re.findall(r'inline constexpr char (\w+)\[\] =\s*(.*?);',(root/'src/server/database/Database/Implementation/Area52WalletBoundReserveStatements.h').read_text(),re.S)}
name='area52-expiry-sql-'+uuid.uuid4().hex[:12]
def prepared(sql,values):
    literal=lambda x:str(x)if isinstance(x,int)else "'"+x+"'"
    return "PREPARE w FROM '"+sql.replace("'","''")+"'; SET "+','.join('@p'+str(i)+'='+literal(v)for i,v in enumerate(values))+'; EXECUTE w USING '+','.join('@p'+str(i)for i in range(len(values)))+'; DEALLOCATE PREPARE w;'
def query(sql,success=True):
    result=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-N','-B','wallet'],input=sql,text=True,capture_output=True)
    assert(result.returncode==0)==success,result.stderr[:350]
    return result.stdout.strip()
subprocess.run(['docker','run','-d','--name',name,'--network','none','--memory','1g','--tmpfs','/var/lib/mysql:rw,size=512m','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes','-e','MYSQL_DATABASE=wallet','mysql:8.4'],check=True,capture_output=True)
try:
    for attempt in range(75):
        ready=subprocess.run(['docker','exec',name,'mysql','-uroot','-N','-e','SELECT 1 FROM information_schema.schemata WHERE schema_name="wallet"'],capture_output=True)
        if ready.returncode==0 and ready.stdout.strip()==b'1':break
        time.sleep(1)
    else:raise AssertionError('Disposable SQL fixture unavailable')
    for table in ('characters','item_instance','character_inventory','mail','mail_items','account_bazaar_token_reserve'):
        match=re.search(r'CREATE TABLE `'+table+r'` \(.*?;',schema,re.S);assert match,table;query(match.group())
    query((root/'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text())
    query((root/'data/sql/updates/pending_db_characters/rev_20261210_01_area52_wallet_bound_reserve.sql').read_text())
    required=query("SELECT COLUMN_NAME,DATA_TYPE FROM information_schema.columns WHERE table_schema='wallet' AND table_name='characters' AND IS_NULLABLE='NO' AND COLUMN_DEFAULT IS NULL AND EXTRA NOT LIKE '%auto_increment%'")
    for guid,account,inactive,label in ((9,0,7,'Inactive'),(8,8,0,'Sender')):
        values={column:('0' if kind in ('int','tinyint','smallint','mediumint','bigint','float','double','decimal','bit') else "''") for column,kind in (line.split('\t') for line in required.splitlines())}
        values.update(guid=str(guid),account=str(account),deleteInfos_Account=str(inactive),name="'"+label+"'")
        query('INSERT INTO characters SET '+','.join('`'+column+'`='+value for column,value in values.items()))
    query("INSERT INTO item_instance(guid,itemEntry,owner_guid,count,enchantments)VALUES(101,975001,9,25,'');INSERT INTO mail(id,messageType,sender,receiver,has_items,expire_time,deliver_time,subject,body)VALUES(1,0,8,9,1,1,0,'Synthetic','');INSERT INTO mail_items(mail_id,item_guid,receiver)VALUES(1,101,9);INSERT INTO area52_account_wallet_reserve VALUES(52,7,50,0);CREATE TABLE delivery(id INT PRIMARY KEY)ENGINE=InnoDB;")
    assert query(lookup.format(9,8,1,1,1))=='7\t8\t25\t1\t101:975001'
    query('UPDATE item_instance SET itemEntry=2447 WHERE guid=101;')
    assert query(lookup.format(9,8,1,1,1))=='7\t8\t0\t1\t101:2447'
    query('UPDATE item_instance SET itemEntry=975001 WHERE guid=101;')
    def operation(returning,fail=False):
        after=50 if returning else 25;consumed=0 if returning else 25;intent=1 if returning else 3
        sql='START TRANSACTION;'+prepared(reserve['RecordBoundReserveSql'],[52,7,'a'*32,50,0,after,52,7,50,0,consumed,0,intent,1,25,0])+prepared(reserve['ApplyBoundReserveSql'],[52,7,'a'*32])
        if returning:
            sql+=prepared(native('CHAR_UPD_MAIL_RETURNED'),[9,8,2593000,1000,2,1])+prepared(native('CHAR_UPD_MAIL_ITEM_RECEIVER'),[8,101])+prepared(native('CHAR_UPD_ITEM_OWNER'),[8,101])
        else:
            sql+=prepared(native('CHAR_DEL_ITEM_INSTANCE'),[101])+prepared(native('CHAR_DEL_MAIL_ITEM_BY_ID'),[1])+prepared(native('CHAR_DEL_MAIL_BY_ID'),[1])
        sql+=prepared(reserve['GuardPhysicalAfterSql'],[52,7,'a'*32,0,52,7,0])
        return sql+('INSERT INTO delivery VALUES(NULL);'if fail else '')+'COMMIT;'
    for returning in (True,False):
        query(operation(returning,True),False)
        assert query('SELECT receiver FROM mail WHERE id=1')=='9'
        assert query('SELECT owner_guid FROM item_instance WHERE guid=101')=='9'
        assert query('SELECT reserved,revision FROM area52_account_wallet_reserve')=='50\t0'
    query(operation(True));assert query('SELECT receiver FROM mail WHERE id=1')=='8'
    assert query('SELECT receiver FROM mail_items WHERE item_guid=101')=='8'
    assert query('SELECT owner_guid FROM item_instance WHERE guid=101')=='8'
    assert query('SELECT reserved FROM area52_account_wallet_reserve')=='50'
    query(operation(True),False)
    query("DELETE FROM area52_account_wallet_reserve_operation;DELETE FROM area52_account_wallet_physical_guard;UPDATE area52_account_wallet_reserve SET reserved=50,revision=0;UPDATE mail SET receiver=9,sender=8;UPDATE mail_items SET receiver=9;UPDATE item_instance SET owner_guid=9;")
    query(operation(False));assert query('SELECT COUNT(*) FROM item_instance WHERE guid=101')=='0'
    assert query('SELECT COUNT(*) FROM mail WHERE id=1')=='0'
    assert query('SELECT reserved FROM area52_account_wallet_reserve')=='25'
    print('PASS actual expiry owner/cache query and prepared return/delete+reserve SQL: inactive identity, exact item identity, atomic rollback, transferred ownership, deletion consumption, duplicate rejection')
finally:subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
