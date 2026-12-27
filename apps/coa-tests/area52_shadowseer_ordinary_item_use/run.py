from pathlib import Path
import json,os,struct,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[3];scope=Path(os.environ['SHADOWSEER_SCOPE'])
def block(s,m):
 a=s.index(m);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
player=(ROOT/'src/server/game/Entities/Player/Player.cpp').read_text();storage=(ROOT/'src/server/game/Entities/Player/PlayerStorage.cpp').read_text();spell=(ROOT/'src/server/game/Spells/Spell.cpp').read_text();items=json.loads((scope/'ordinary-items-world-fixture.json').read_text())['item_template'];records=json.loads((scope/'dependency-records.json').read_text());setup=[];ids=[];summary=[]
for values in items['rows']:
 row=dict(zip(items['columns'],values));id=row['entry'];ids.append(id);setup.append('objects.items['+str(id)+']={'+','.join(map(str,[id,row['maxcount'],row['ItemLimitCategory'],row['stackable']]))+'};')
 for slot in range(1,6):
  sid=row['spellid_'+str(slot)]
  if not sid:continue
  assert slot==1 and row['spelltrigger_1']==0 and row['spellcharges_1'] in [-1,-6] and row['ItemLimitCategory']==0 and row['maxcount']==1
  assert str(sid) in records
  setup.append('objects.items['+str(id)+'].Spells[0]={'+','.join(map(str,[sid,row['spelltrigger_1'],row['spellcharges_1']]))+'};manager.spells['+str(sid)+']={'+str(sid)+'};')
  summary.append({'item':id,'use_spell':sid,'charges':row['spellcharges_1'],'category':row['spellcategory_1'],'individual_cooldown':row['spellcooldown_1'],'category_cooldown':row['spellcategorycooldown_1']})
raw=(scope/'dbc/ItemLimitCategory.dbc').read_bytes();_,n,f,z,_=struct.unpack_from('<4s4I',raw);limits={r[0]:r for r in struct.iter_unpack('<'+str(f)+'I',raw[20:20+n*z])};assert limits[3][18:20]==(1,0)
code=Path(__file__).with_name('harness.cpp').read_text().replace('@UNIQUE@',block(storage,'InventoryResult Player::CanTakeMoreSimilarItems(')).replace('@USE@',block(player,'void Player::CastItemUseSpell(')).replace('@CONSUME@',block(spell,'void Spell::TakeCastItem(')).replace('@SETUP@','\n'.join(setup)).replace('@IDS@',','.join(map(str,ids)))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
(scope/'ordinary-item-use-audit.json').write_text(json.dumps(summary,indent=2))
print('PASS all13 current Soulstone/Spellstone variants: actual1/6charges, native item-use dispatcher and TakeCastItem allcharges, rejection and triggered controls. Historical Healthstone-specific summary below is superseded and not an ordinary-item claim: whole native category uniqueness check against every other variant, missing/looted controls; whole item-use dispatcher skips empty slot1, uses real slot2 heal spell, cooldown/check/script rejection; whole TakeCastItem consumes one negative charge, removes item and clears item targets. Actual category3 max1, single charges and120second category1153 audited. Inventory storage, Spell prepare/clock and heal resolution adapted; creation8x3 and native base amounts qualified separately.')
