from pathlib import Path
import ast,re,runpy
r=Path(__file__).resolve().parents[3]
ns=runpy.run_path(str(r/'apps/coa-tests/area52_steward_pet_persistence/run.py'),run_name='__main__')
sql,bind,values,queries=[ns[k] for k in ('sql','bind','values','queries')]
db=(r/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
def statement(name):
 m=re.search(r'PrepareStatement\('+name+r',\s*((?:"(?:[^"\\]|\\.)*"\s*)+),\s*(CONNECTION_\w+)\)',db)
 assert m and m[2] in ('CONNECTION_ASYNC','CONNECTION_BOTH'),name
 return ''.join(ast.literal_eval(x) for x in re.findall(r'"(?:[^"\\]|\\.)*"',m[1]))
sql("""CREATE TABLE IF NOT EXISTS character_pet_declinedname (
 id int unsigned NOT NULL DEFAULT 0, owner int unsigned NOT NULL DEFAULT 0,
 genitive varchar(12) NOT NULL DEFAULT '', dative varchar(12) NOT NULL DEFAULT '',
 accusative varchar(12) NOT NULL DEFAULT '', instrumental varchar(12) NOT NULL DEFAULT '',
 prepositional varchar(12) NOT NULL DEFAULT '', PRIMARY KEY(id), KEY owner_key(owner)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;""")
insert=statement('CHAR_INS_A52_DRAFT_PET');read=statement('CHAR_SEL_A52_DRAFT_PET')
erase=statement('CHAR_DEL_A52_BORROWED_PET');revoke=statement('CHAR_UPD_A52_REVOKED_PET')
clear=statement('CHAR_DEL_A52_DRAFT_PET')
number,owner=values[0],values[2]
values[1]='9906554';values[4]='883'
save=bind(queries['CHAR_DEL_CHAR_PET_BY_ID'],[number])+bind(queries['CHAR_REP_CHAR_PET'],values)
sql("CREATE TABLE IF NOT EXISTS character_settings(guid INT UNSIGNED NOT NULL,source VARCHAR(40) NOT NULL,data TEXT,PRIMARY KEY(guid,source)) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;")
sql('CREATE TABLE IF NOT EXISTS area52_draft_reward(guid INT UNSIGNED PRIMARY KEY,account INT UNSIGNED NOT NULL,build_id BIGINT UNSIGNED NOT NULL,revision INT UNSIGNED NOT NULL); DELETE FROM area52_draft_reward; DELETE FROM area52_draft_pet;'+bind(queries['CHAR_DEL_CHAR_PET_BY_ID'],[number]))
grant=bind(insert,[owner,number,0,25,2,owner,25,2])+save
sql('START TRANSACTION;'+grant+'COMMIT;')
row=sql(bind(read,[owner])).stdout.strip().split('\t')
assert row==[number,'0','25','2','0','1','0','9906554','0','0','0'],row
kept=sql('SELECT * FROM character_pet ORDER BY id;').stdout
failed=sql('START TRANSACTION;'+grant+'COMMIT;',False)
assert failed.returncode and '1062' in failed.stderr
assert sql('SELECT * FROM character_pet ORDER BY id;').stdout==kept
sql('START TRANSACTION;'+bind(erase,[owner,number])+bind(revoke,[owner,number])+'COMMIT;')
row=sql(bind(read,[owner])).stdout.strip().split('\t');assert row==['0','0','25','2','0','0','1','0','0','0','0'],row
sql(bind(clear,[owner,0]));assert sql(bind(read,[owner])).stdout.strip().split('\t')==['0']*11
failed=sql('START TRANSACTION;'+grant+'INSERT INTO pet_spell VALUES('+str(number)+',2649,193),('+str(number)+',2649,193);COMMIT;',False)
assert failed.returncode
assert sql(bind(read,[owner])).stdout.strip().split('\t')==['0']*11
assert sql(bind(queries['CHAR_SEL_CHAR_PETS'],[owner])).stdout==''
sql('START TRANSACTION;'+grant+'COMMIT;')
sql(bind(erase,[owner,number])+bind(revoke,[owner,number])+bind(clear,[owner,0]))
sql('INSERT INTO area52_draft_reward VALUES('+str(owner)+',2,25,2);')
sql('START TRANSACTION;'+grant+'COMMIT;')
assert sql(bind(read,[owner])).stdout.strip().split('\t')==[number,'0','25','2','1','1','0','9906554','25','2','0']
sql('START TRANSACTION;'+bind(erase,[owner,number])+bind(revoke,[owner,number])+'COMMIT;')
assert sql(bind(read,[owner])).stdout.strip().split('\t')==[number,'0','25','2','1','1','0','9906554','25','2','0']
reward=(r/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
a=reward.index('transaction->Append("INSERT IGNORE INTO character_settings(guid,source,data)')
b=reward.index('petEntry, guid.GetCounter(), account, build, revision)',a)
entitlement=''.join(ast.literal_eval(x) for x in re.findall(r'"(?:[^"\\]|\\.)*"',reward[a:b])).replace('{}','?')
assert entitlement
sql(bind(entitlement,[9906554,owner,999,25,2]));assert sql('SELECT * FROM character_settings;').stdout==''
sql(bind(entitlement,[9906554,owner,2,25,2]));sql(bind(entitlement,[9906554,owner,2,25,2]))
assert sql(bind(read,[owner])).stdout.strip().split('\t')[-3:]==['25','2','9906554']
assert sql('SELECT data FROM character_settings;').stdout=='9906554 \n'
sql('DELETE FROM area52_draft_pet;DELETE FROM character_pet;')
assert sql(bind(read,[owner])).stdout.strip().split('\t')==['0']*8+['25','2','9906554']
sql('START TRANSACTION;'+grant+'COMMIT;')
assert sql(bind(read,[owner])).stdout.strip().split('\t')==[number,'0','25','2','1','1','0','9906554','25','2','9906554']
print('PASS exact ASYNC Draft grant + native pet persistence SQL, acknowledgement readback, duplicate/partial-failure rollback, temporary revoke and permanent protection on isolated MySQL.')

import os,shlex,shutil,subprocess,tempfile
with tempfile.TemporaryDirectory() as temporary:
    folder=Path(temporary)
    raw=(r/'src/server/database/Database/Field.cpp').read_text()
    getter=re.search(r'result = (\*reinterpret_cast<T const\*>\(data.value\));',raw)
    assert getter
    native='return '+getter[1].replace('data.value','value')+';'
    (folder/'prepared.cpp').write_text((Path(__file__).parent/'prepared.cpp').read_text().replace('@RAW_GETTER@',native))
    (folder/'query.sql').write_text(read)
    config=shutil.which('mysql_config') or shutil.which('mariadb_config')
    assert config
    flags=shlex.split(subprocess.check_output([config,'--cflags','--libs'],text=True))
    subprocess.run(['c++','-std=c++20',str(folder/'prepared.cpp'),'-o',str(folder/'prepared')]+flags,check=True)
    for build in (0,25,3245807565688291771,18446744073709551615):
        sql('DELETE FROM area52_draft_pet;DELETE FROM area52_draft_reward;')
        if build:
            sql('INSERT INTO area52_draft_pet(guid,pet_number,previous_pet,build_id,revision,permanent) VALUES('+str(owner)+','+str(number)+',0,'+str(build)+',2,0);INSERT INTO area52_draft_reward VALUES('+str(owner)+',2,'+str(build)+',2);')
        prepared=subprocess.run([str(folder/'prepared'),os.environ['STEWARD_FIXTURE_SOCKET'],str(folder/'query.sql'),str(owner),str(build)],check=True,capture_output=True,text=True)
        print(prepared.stdout,end='')
        if build == 3245807565688291771:
            decoded=int(re.search(r'field=2 .* native=(\d+)',prepared.stdout)[1])
            lifecycle=(r/'apps/coa-tests/area52_featured_call_pet/lifecycle.cpp').read_text()
            lifecycle=lifecycle[:lifecycle.index('int main(){')]
            lifecycle=lifecycle.replace('@SOURCE@',(r/'src/server/coa/Area52DraftPet.inc').read_text())
            main=r"""
int main(){
 reset();Player p;p.context.Build=3245807565688291771ULL;tick(p);
 assert(PrepareArea52DraftPetCall(&p));
 assert(SummonArea52DraftPet(&p,883,1));p.session.complete();
 for(int i=0;i<20;++i)tick(p);
 assert(bool(p.pet)==@KEPT@);assert(p.creates==1);
 if(@KEPT@){assert(PrepareArea52DraftPetCall(&p));++p.context.Revision;for(int i=0;i<20;++i)tick(p);assert(!p.pet);}
 for(int i=0;i<20;++i)tick(p);assert(p.creates==1);
 std::cout << "PASS prepared-result decoded build through native Grant/Load/Update callbacks, kept=@KEPT@\n";
}
"""
            old=int.from_bytes(str(build).encode()[:8],'little')
            assert old != build
            for value,kept in ((old,False),(decoded,True)):
                code=lifecycle.replace('Field{l->build}','Field{'+str(value)+'ULL}')
                code+=main.replace('@KEPT@','true' if kept else 'false')
                (folder/'lifecycle.cpp').write_text(code)
                subprocess.run(['c++','-std=c++20','-I',str(r/'src/server/coa'),str(folder/'lifecycle.cpp'),'-o',str(folder/'lifecycle')],check=True)
                subprocess.run([str(folder/'lifecycle')],check=True)
print('PASS exact MySQL prepared-result types and native raw integer decoding: absent/zero, small, Locust and unsigned-maximum lease/reward build IDs.')
