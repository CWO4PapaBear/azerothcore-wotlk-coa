from pathlib import Path
import ast
import re
import sqlite3
import subprocess
import tempfile

root=Path(__file__).resolve().parents[3]
coa=root/'src/server/coa'
source=(coa/'Area52DraftPet.inc').read_text()
def method(signature):
    start=source.index(signature)
    brace=source.index('{',start)
    depth=1
    end=brace+1
    while depth:
        depth+=(source[end]=='{')-(source[end]=='}')
        end+=1
    return source[start:end]
names=['bool SelectArea52DraftBeast(', 'uint32 RequestedDraftBeast(', 'std::uint32_t ActiveArea52DraftBeast(',
       'void SetArea52DraftPetClaimPending(', 'bool Area52DraftPetRewardReady(']
pet_methods='\n'.join(map(method,names))
source=(coa/'AscensionCompat.cpp').read_text()
ownership_method=method('    bool DraftOnlyVanityItem(')
ownership_stub="""
struct PlayerCollectionState { Area52Build::DraftVanityLease DraftVanity; std::set<uint32> OwnedVanityItems; };
struct OwnershipService { std::map<uint32,uint32> _itemAppearances; """+ownership_method+""" };
void verifyOwnership() {
 OwnershipService service; service._itemAppearances={{1,51},{2,52}};
 PlayerCollectionState state;state.DraftVanity.Entitlements={51,52};
 assert(service.DraftOnlyVanityItem(state,1) && service.DraftOnlyVanityItem(state,2));
 assert(!service.DraftOnlyVanityItem(state,3));
 state.OwnedVanityItems.insert(1);assert(!service.DraftOnlyVanityItem(state,1));
 state.DraftVanity.Entitlements.clear();assert(!service.DraftOnlyVanityItem(state,2));
}
"""
with tempfile.TemporaryDirectory() as temp:
    cpp=Path(temp)/'main.cpp'
    cpp.write_text('#include <string>\n'+Path(__file__).with_name('lifecycle.cpp').read_text().replace('PET_METHODS',pet_methods+'\n'+ownership_stub).replace('int main(){','int main(){verifyOwnership();'))
    subprocess.run(['g++','-std=c++20','-I',str(coa),str(cpp),'-o',temp+'/verify'],check=True)
    subprocess.run([temp+'/verify'],check=True)

database=(root/'src/server/database/Database/Implementation/CharacterDatabase.cpp').read_text()
def statement(name):
    start=database.index('PrepareStatement('+name+',')
    stop=database.index('CONNECTION_ASYNC',start)
    return ''.join(ast.literal_eval(token) for token in re.findall(r'"[^"]*"',database[start:stop])).replace('INSERT IGNORE','INSERT OR IGNORE')
slot=statement('CHAR_INS_A52_DRAFT_REWARD_GUARDED')
appearance=statement('CHAR_INS_A52_DRAFT_REWARD_APPEARANCE')
grant_source=(coa/'AscensionMysticEnchant.cpp').read_text()
a=grant_source.index('transaction->Append("INSERT IGNORE INTO account_vanity_collection(account_id,item_id)')
b=grant_source.index('account, item, guid.GetCounter()',a)
vanity=''.join(ast.literal_eval(token) for token in re.findall(r'"[^"]*"',grant_source[a:b])).replace('{}','?').replace('INSERT IGNORE','INSERT OR IGNORE')
db=sqlite3.connect(':memory:')
db.executescript("""
CREATE TABLE area52_draft_reward(guid PRIMARY KEY,account,build_id,revision);
CREATE TABLE area52_draft_pet(guid,pet_number,build_id,revision);
CREATE TABLE character_pet(id,owner,entry);
CREATE TABLE account_vanity_collection(account_id,item_id,PRIMARY KEY(account_id,item_id));
CREATE TABLE account_appearance_collection(account_id,appearance_id,source_item,PRIMARY KEY(account_id,appearance_id));
INSERT INTO account_vanity_collection VALUES(2,777);
INSERT INTO area52_draft_pet VALUES(1,55,3,4);
INSERT INTO character_pet VALUES(55,1,24747);
""")
def run(entry=24747, pet_number=55, revoke=False, revision=4):
    try:
        with db:
            db.execute(slot,(1,2,3,revision,pet_number,1,3,revision,pet_number,entry))
            for index in range(6):
                db.execute(appearance,(2,100+index,200+index,1,2,3,revision))
                db.execute(vanity,(2,200+index,1,2,3,revision))
                if revoke and index==3:raise ValueError('injected before commit')
    except ValueError:
        assert revoke
def counts():
    return [db.execute('SELECT count(*) FROM '+table).fetchone()[0] for table in ('area52_draft_reward','account_appearance_collection','account_vanity_collection')]
run(entry=35189);assert counts()==[0,0,1]
run(pet_number=54);assert counts()==[0,0,1]
run(revoke=True);assert counts()==[0,0,1]
run();assert counts()==[1,6,7]
run();run(revision=5);assert counts()==[1,6,7]
assert db.execute('SELECT count(*) FROM account_vanity_collection WHERE item_id=777').fetchone()[0]==1
print('PASS parser versions, six same-category leases, independent acquisition, login/clear, exact pet claim/transition, SQL atomic failure, duplicate and mismatched revision.')
