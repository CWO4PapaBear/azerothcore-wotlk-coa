from pathlib import Path
import ast,gzip,os,re,subprocess,time,uuid
p=Path(os.environ.get('HIGHRISK_STAGE',Path(__file__).resolve().parent))
root=Path('/home/dml/builds/area52-account-wallet-development-20261210') if 'HIGHRISK_STAGE' in os.environ else Path(__file__).resolve().parents[3]
schema=gzip.open('/home/dml/builds/area52-account-wallet-private-fixture-20261210/acore_characters-schema.sql.gz','rt').read()
source=((p/'source' if 'HIGHRISK_STAGE' in os.environ else root)/'src/server/coa/AscensionHighRisk.cpp').read_text()
name='area52-highrisk-wallet-'+uuid.uuid4().hex[:12]
def strings(value):return ''.join(ast.literal_eval(x)for x in re.findall(r'"(?:[^"\\]|\\.)*"',value))
wallet={n:strings(v)for n,v in re.findall(r'inline constexpr char (\w+)\[\] =\s*(.*?);',(root/'src/server/coa/Area52WalletStatements.h').read_text(),re.S)}
def statement(prefix):
    begin=source.index('"'+prefix);end=source.index(');',begin)
    return strings(source[begin:end])
begin=statement('DROP TEMPORARY TABLE IF EXISTS area52_wallet_highrisk_guard')+';'+statement('CREATE TEMPORARY TABLE area52_wallet_highrisk_guard')+';'
one=statement('INSERT INTO area52_wallet_highrisk_guard VALUES')+';'
claim=statement('UPDATE highrisk_chest SET gold=0')
drop=statement('INSERT INTO highrisk_chest (id,owner')
itemguard=statement('INSERT INTO area52_wallet_highrisk_guard SELECT IF(owner_guid')
inventoryguard=statement('INSERT INTO area52_wallet_highrisk_guard SELECT IF(guid=')
def prepared(sql,values):
    literal=lambda x:str(x)if isinstance(x,int)else "'"+x+"'"
    return "PREPARE w FROM '"+sql.replace("'","''")+"'; SET "+','.join('@p'+str(i)+'='+literal(v)for i,v in enumerate(values))+'; EXECUTE w USING '+','.join('@p'+str(i)for i in range(len(values)))+'; DEALLOCATE PREPARE w;'
def query(sql,success=True):
    result=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-N','-B','wallet'],input=sql,text=True,capture_output=True)
    assert (result.returncode==0)==success,result.stderr[:300]
    return result.stdout.strip()
def wallet_operation(op,debit,credit,revision):
    return prepared(wallet['RecordOperationSql'],[52,7,op,0,debit,credit,debit,credit,52,7,0,revision,debit,debit,credit,1])+prepared(wallet['ApplyOperationSql'],[52,7,0,op])
subprocess.run(['docker','run','-d','--name',name,'--network','none','--memory','1g','--tmpfs','/var/lib/mysql:rw,size=512m','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes','-e','MYSQL_DATABASE=wallet','mysql:8.4'],check=True,capture_output=True)
try:
    for attempt in range(75):
        ready=subprocess.run(['docker','exec',name,'mysql','-uroot','-N','-e','SELECT 1 FROM information_schema.schemata WHERE schema_name="wallet"'],capture_output=True)
        if ready.returncode==0 and ready.stdout.strip()==b'1':break
        time.sleep(1)
    else:raise AssertionError('Disposable SQL fixture unavailable')
    for table in ('highrisk_chest','highrisk_chest_item','item_instance','character_inventory'):
        match=re.search(r'CREATE TABLE `'+table+r'` \(.*?;',schema,re.S)
        assert match,'Missing retained table '+table
        query(match.group())
    query((root/'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text())
    query('CREATE TABLE delivery(id INT PRIMARY KEY) ENGINE=InnoDB;INSERT INTO area52_account_wallet_balance VALUES(52,7,0,5000000000,0);')
    query(drop.format(1,7,0,1,0,0,0,0,100,100)+';')
    def claim_tx(op,expected=100,owner=7,fail=False):
        return 'START TRANSACTION;'+begin+claim.format(7,1,owner,expected)+';'+one+wallet_operation(op,0,100,0)+('INSERT INTO delivery VALUES(NULL);'if fail else 'INSERT INTO delivery VALUES(1);')+'DROP TEMPORARY TABLE area52_wallet_highrisk_guard;COMMIT;'
    query(claim_tx('a'*32,fail=True),False)
    assert query('SELECT gold FROM highrisk_chest WHERE id=1')=='100'
    assert query('SELECT balance FROM area52_account_wallet_balance')=='5000000000'
    query(claim_tx('a'*32,expected=99),False);query(claim_tx('a'*32,owner=8),False)
    query(claim_tx('a'*32));assert query('SELECT gold,gold_claimant FROM highrisk_chest WHERE id=1')=='0\t7'
    assert query('SELECT balance FROM area52_account_wallet_balance')=='5000000100'
    query(claim_tx('b'*32),False);assert query('SELECT COUNT(*) FROM area52_account_wallet_operation')=='1'
    query("INSERT INTO item_instance(guid,itemEntry,owner_guid,count,enchantments)VALUES(101,2589,7,2,'');INSERT INTO character_inventory(guid,bag,slot,item)VALUES(7,0,23,101);")
    def drop_tx(op,owner=7,fail=False):
        return 'START TRANSACTION;'+begin+itemguard.format(owner,2,2589,101)+';'+one+inventoryguard.format(owner,101)+';'+one+drop.format(2,7,0,1,0,0,0,0,60,60)+';DELETE FROM character_inventory WHERE item=101;UPDATE item_instance SET owner_guid=0 WHERE guid=101;'+wallet_operation(op,60,0,1)+('INSERT INTO delivery VALUES(NULL);'if fail else '')+'DROP TEMPORARY TABLE area52_wallet_highrisk_guard;COMMIT;'
    query(drop_tx('c'*32,owner=8),False);query(drop_tx('c'*32,fail=True),False)
    assert query('SELECT owner_guid FROM item_instance WHERE guid=101')=='7'
    assert query('SELECT COUNT(*) FROM character_inventory WHERE item=101')=='1'
    assert query('SELECT balance FROM area52_account_wallet_balance')=='5000000100'
    query(drop_tx('c'*32));assert query('SELECT gold FROM highrisk_chest WHERE id=2')=='60'
    assert query('SELECT balance FROM area52_account_wallet_balance')=='5000000040'
    query(drop_tx('d'*32),False)
    print('PASS actual HighRisk source guards and wallet SQL: exact chest claim, duplicate/stale/owner rejection, joined rollback, drop ownership and 64-bit balance conservation')
finally:subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
