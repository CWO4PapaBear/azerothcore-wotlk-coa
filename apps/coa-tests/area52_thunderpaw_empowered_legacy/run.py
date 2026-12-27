from pathlib import Path
import os,subprocess,tempfile,sqlite3,json
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
name='aura_area52_thunderpaw_empowered_talent';native=block((root/'src/server/coa/Area52Thunderpaw.inc').read_text(),'class '+name)+';'
assert 'RegisterSpellScript('+name+');' in (root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
live=json.loads((scope/'empowered-stormstrike.cloud-before.json').read_text());assert live['scripts']==[] and any(line.startswith('-30798'+chr(9)) for line in live['procs'])
sql=(scope/'staged/server/empowered-legacy.apply.sql').read_text();rollback=(scope/'staged/server/empowered-legacy.rollback.sql').read_text()
db=sqlite3.connect(':memory:');db.execute('CREATE TABLE spell_script_names(spell_id INTEGER,ScriptName TEXT,PRIMARY KEY(spell_id,ScriptName))');db.executemany('INSERT INTO spell_script_names VALUES(?,?)',[(-30798,'other_script'),(965986,'unrelated')]);before=db.execute('SELECT * FROM spell_script_names ORDER BY spell_id,ScriptName').fetchall();db.executescript(sql);after=db.execute('SELECT * FROM spell_script_names ORDER BY spell_id,ScriptName').fetchall();assert len(after)==3 and (-30798,name) in after
db.executescript(sql);assert db.execute('SELECT * FROM spell_script_names ORDER BY spell_id,ScriptName').fetchall()==after
db.executescript(rollback);assert db.execute('SELECT * FROM spell_script_names ORDER BY spell_id,ScriptName').fetchall()==before
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual legacy-talent AuraScript Check/Register blocks existing hit-proc path on Area52, preserves original eligibility for other realms/NPCs; SQL all-rank negative binding repeat/rollback preserves unrelated rows and original proc row. Engine script-loader/rank expansion source-traced; independent new after-cast chance tested separately. Nature auto branch remains pending owner decision.')
