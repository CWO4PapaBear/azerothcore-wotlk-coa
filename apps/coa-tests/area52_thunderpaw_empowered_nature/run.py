from pathlib import Path
import os,subprocess,tempfile,sqlite3,json,re,struct
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['THUNDERPAW_SCOPE'])
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
source=(root/'src/server/coa/Area52Thunderpaw.inc').read_text()
name='aura_area52_thunderpaw_electrified'
native=block(source,'class '+name)+';'
assert 'RegisterSpellScript('+name+');' in (root/'src/server/coa/AscensionMysticEnchant.cpp').read_text()
rank=block(source,'uint32 EmpoweredRank(')
data=(scope/'staged/server/Spell.dbc').read_bytes();magic,count,fields,size,strings=struct.unpack_from('<4s4I',data);assert magic==b'WDBC'
rows={struct.unpack_from('<I',data,20+i*size)[0]:struct.unpack_from('<'+'I'*fields,data,20+i*size) for i in range(count)}
assert rows[965986][71:74]==(0,6,0) and rows[965986][95:98]==(107,42,107)
assert rows[965987][71]==2 and rows[965987][225]==8 and rows[965987][229]==0
assert rows[965987][8]&0x00800000
sql=(scope/'staged/server/empowered-nature.apply.sql').read_text();rollback=(scope/'staged/server/empowered-nature.rollback.sql').read_text()
db=sqlite3.connect(':memory:')
db.executescript('CREATE TABLE spell_script_names(spell_id INTEGER,ScriptName TEXT,PRIMARY KEY(spell_id,ScriptName)); CREATE TABLE spell_bonus_data(entry INTEGER PRIMARY KEY,direct_bonus REAL,dot_bonus REAL,ap_bonus REAL,ap_dot_bonus REAL,comments TEXT); CREATE TABLE spell_proc(SpellId INTEGER PRIMARY KEY,SchoolMask INTEGER,SpellFamilyName INTEGER,SpellFamilyMask0 INTEGER,SpellFamilyMask1 INTEGER,SpellFamilyMask2 INTEGER,ProcFlags INTEGER,SpellTypeMask INTEGER,SpellPhaseMask INTEGER,HitMask INTEGER,AttributesMask INTEGER,DisableEffectsMask INTEGER,ProcsPerMinute REAL,Chance REAL,Cooldown INTEGER,Charges INTEGER);')
db.executescript("INSERT INTO spell_script_names VALUES(965986,'unrelated'); INSERT INTO spell_bonus_data VALUES(1,0.5,0,0,0,'control'); INSERT INTO spell_proc VALUES(-30798,0,11,0,16777232,0,16,1,2,0,0,0,0,0,0,0);")
def snapshot():return [db.execute('SELECT * FROM '+name+' ORDER BY 1,2').fetchall() for name in ['spell_script_names','spell_bonus_data','spell_proc']]
before=snapshot();db.executescript(sql);after=snapshot();db.executescript(sql);assert snapshot()==after
assert db.execute('SELECT direct_bonus,dot_bonus,ap_bonus,ap_dot_bonus FROM spell_bonus_data WHERE entry=965987').fetchone()==(.04,0,.0125,0)
assert db.execute('SELECT ProcFlags,SpellTypeMask,SpellPhaseMask,HitMask,Chance,Cooldown,Charges FROM spell_proc WHERE SpellId=965986').fetchone()==(4,1,2,0,100,0,0)
db.executescript(rollback);assert snapshot()==before
defines=(root/'src/server/game/Spells/SpellMgr.h').read_text();assert re.search(r'PROC_FLAG_DONE_MELEE_AUTO_ATTACK\s*=\s*0x00000004',defines)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@NATIVE@',native).replace('@RANK@',rank)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'check.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],check=True)
print('PASS actual Nature AuraScript Validate/Check/Strike/Register and actual talent-rank admission; ordinary auto-only excludes spell-bearing Maul/queued attacks, periodic/spell hits, foreign owners, NPC/other realm, absent/inactive talent, self and zero damage; single native helper delivery uses aura context. SQL repeat/rollback preserves legacy proc and unrelated bindings. Native coefficient arithmetic and engine proc hydration are separate gates.')
