from pathlib import Path
import copy,json

def apply(records,draft,reverse=False):
 result=copy.deepcopy(records)
 before,after=('after','before') if reverse else ('before','after')
 for edit in draft['descriptions']:
  row=result[str(edit['id'])]
  if row['description']!=edit[before]:raise ValueError('description guard')
  row['description']=edit[after]
 for edit in draft['metadata']:
  row=result[str(edit['id'])]['record']
  for change in edit['changes']:
   if row[change['column']]!=change[before]:raise ValueError('metadata guard')
   row[change['column']]=change[after]
 return result

def reject(records,draft,reverse=False):
 try:apply(records,draft,reverse)
 except ValueError:return
 raise AssertionError('unexpected guard acceptance')

def main():
 fixture=json.loads(Path(__file__).with_name('fixture.json').read_text());records=fixture['records'];draft=fixture['draft']
 changed=apply(records,draft);assert apply(changed,draft,True)==records
 for edit in draft['metadata']:
  id=str(edit['id']);columns={x['column'] for x in edit['changes']}
  assert len(records[id]['record'])==234
  assert all(changed[id]['record'][i]==records[id]['record'][i] for i in range(234) if i not in columns)
  for change in edit['changes']:
   bad=copy.deepcopy(records);bad[id]['record'][change['column']]^=1;reject(bad,draft)
   bad=copy.deepcopy(changed);bad[id]['record'][change['column']]^=1;reject(bad,draft,True)
 assert changed['3034']==records['3034']
 child=changed['984674']['record'];original=records['3034']['record']
 for column in [1,*range(4,16),19,28,29,30,31,*range(41,48),68,69,70,204,205,206,213,214]:assert child[column]==original[column]
 assert child[21]==16 and child[37:40]==[0,20,20] and child[80]==7 and child[74]==1 and child[77]==1073741824
 for id in ['984672','984674']:
  text=changed[id]['description'];assert '0.4*$RAP+0.2*$SP' in text and '0.3*$RAP' not in text
 for id in ['984672','984673']:assert 'percentage points' in changed[id]['description']
 ammo=changed['984673']['record'];assert ammo[97]==107 and ammo[112]==3 and ammo[82]+1==20
 for edit in draft['descriptions']:
  bad=copy.deepcopy(records);bad[str(edit['id'])]['description']+=' altered';reject(bad,draft)
  bad=copy.deepcopy(changed);bad[str(edit['id'])]['description']+=' altered';reject(bad,draft,True)
 reject(changed,draft)
 print('PASS exact native234-field client draft apply/rollback, original Viper preservation, changed-cell guards, metadata/description tamper rejection, coefficient and20-point tooltip consistency. No binary DBC artifact emitted or installed.')

if __name__=='__main__':main()
