from pathlib import Path
import re

root=Path(__file__).resolve().parents[3]
pet=(root/'src/server/game/Entities/Pet/Pet.cpp').read_text()
db=(root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
pool=(root/'src/server/database/Database/DatabaseWorkerPool.cpp').read_text()
def method(text, marker):
 a=text.index(marker);b=text.index('{',a)+1;n=1
 while n:n+=(text[b]=='{')-(text[b]=='}');b+=1
 return text[a:b]
names=['SavePetToDB','_SaveAuras','_SaveSpells','_SaveSpellCooldowns','DeleteFromDB']
bodies={name:method(pet,'void Pet::'+name+'(') for name in names}
for name in names[1:4]:assert name+'(trans)' in bodies['SavePetToDB']
assert 'CharacterDatabase.CommitTransaction(trans)' in bodies['SavePetToDB']
assert 'DirectCommitTransaction' not in ''.join(bodies.values())
commit=method(pool,'void DatabaseWorkerPool<T>::CommitTransaction(')
assert 'Enqueue(new TransactionTask(transaction))' in commit
ids=set(re.findall(r'GetPreparedStatement\((CHAR_\w+)\)', ''.join(bodies.values())))
assert len(ids)>=10,ids
registrations={}
for ident in sorted(ids):
 m=re.search(r'PrepareStatement\('+ident+r',\s*(?:"(?:[^"\\]|\\.)*"\s*)+,\s*(CONNECTION_\w+)\)',db)
 assert m,ident
 registrations[ident]=m[1]
 assert m[1] in ('CONNECTION_ASYNC','CONNECTION_BOTH'),(ident,m[1])
print('PASS structural native pet transaction registration: '+str(len(ids))+' direct/indirect save/delete statements all available to actual async CommitTransaction worker.')
print('LIMIT: source-derived registration audit, not native SQL execution or durable save acknowledgement. Native two-transaction save and precommit in-memory updates remain failure-recovery gaps.')
