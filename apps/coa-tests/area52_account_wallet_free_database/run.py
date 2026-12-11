from pathlib import Path
import subprocess,tempfile,time,uuid
root=Path(__file__).resolve().parents[3]
name='area52-wallet-free-'+uuid.uuid4().hex[:12]
def query(sql,success=True):
    r=subprocess.run(['docker','exec','-i',name,'mysql','-uroot','-N','-B','wallet'],input=sql.encode(),capture_output=True)
    assert (r.returncode==0)==success,'Unexpected synthetic SQL result'
    return r.stdout.decode().strip()
subprocess.run(['docker','run','-d','--name',name,'--network','none','--label','area52.fixture=wallet-free-operation','--memory','1g','--tmpfs','/var/lib/mysql:rw,size=256m','-e','MYSQL_ALLOW_EMPTY_PASSWORD=yes','-e','MYSQL_DATABASE=wallet','mysql:8.4'],check=True,capture_output=True)
try:
    deadline=time.monotonic()+75
    while time.monotonic()<deadline:
        r=subprocess.run(['docker','exec',name,'mysql','-uroot','-N','-e','SELECT 1 FROM information_schema.schemata WHERE schema_name="wallet" AND @@skip_networking=0'],capture_output=True)
        if r.returncode==0 and r.stdout.strip()==b'1':break
        time.sleep(1)
    else:raise AssertionError('Synthetic SQL fixture not ready')
    query((root/'data/sql/updates/pending_db_characters/rev_20261210_00_area52_account_wallet.sql').read_text())
    with tempfile.TemporaryDirectory() as directory:
        binary=Path(directory)/'statements'
        subprocess.run(['c++','-std=c++20','-I',str(root/'src/server/coa'),str(root/'apps/coa-tests/area52_account_wallet/statements.cpp'),'-o',str(binary)],check=True)
        statements=subprocess.check_output([str(binary)],text=True).splitlines()
    def prepared(index,values):
        sql=statements[index].replace("'","''")
        assignments=','.join('@p'+str(i)+'='+str(v) for i,v in enumerate(values))
        params=','.join('@p'+str(i) for i in range(len(values)))
        return "PREPARE w FROM '"+sql+"'; SET "+assignments+'; EXECUTE w USING '+params+'; DEALLOCATE PREPARE w;'
    query('CREATE TABLE created_character(id INT PRIMARY KEY,owner INT NOT NULL) ENGINE=InnoDB;')
    query('INSERT INTO area52_account_wallet_balance VALUES(52,99,0,18446744073709551615,0);')
    def create(identity,revision,character,owner='99'):
        op="'"+identity*32+"'"
        return 'START TRANSACTION;'+prepared(0,[52,99,0])+prepared(1,[52,99,op,0,0,0,0,0,52,99,0,revision,0,0,0,1])+prepared(2,[52,99,0,op])+'INSERT INTO created_character VALUES('+str(character)+','+owner+'); COMMIT;'
    query(create('1',0,1,'NULL'),False)
    assert query('SELECT balance,revision FROM area52_account_wallet_balance')=='18446744073709551615\t0'
    assert query('SELECT COUNT(*) FROM area52_account_wallet_operation')=='0'
    query(create('1',0,1))
    assert query('SELECT balance,revision FROM area52_account_wallet_balance')=='18446744073709551615\t1'
    assert query('SELECT debit,credit,balance_after FROM area52_account_wallet_operation')=='0\t0\t18446744073709551615'
    query(create('1',1,2),False)
    query(create('2',0,2),False)
    assert query('SELECT COUNT(*) FROM created_character')=='1'
    assert query('SELECT COUNT(*) FROM area52_account_wallet_operation')=='1'
    print('PASS actual SQL free-operation receipt: maximum balance preserved, revision advanced, character delivery atomic, duplicate and stale writes rejected')
finally:
    label=subprocess.check_output(['docker','inspect','--format','{{index .Config.Labels "area52.fixture"}}',name],text=True).strip()
    assert label=='wallet-free-operation'
    subprocess.run(['docker','rm','-f',name],check=True,capture_output=True)
