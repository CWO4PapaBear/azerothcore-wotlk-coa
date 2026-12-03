from pathlib import Path
import os,json,subprocess,tempfile,struct,hashlib
R=Path(__file__).resolve().parents[3]
T=Path(os.environ['AREA52_COMBINED_FIXTURE']);O=T/'purchase-checks-native';O.mkdir(exist_ok=True)
W=T.parents[1]
template=(W/'character-creation-vanity-auras-20261201/verify_purchase_handler.py').read_text()
start=template.index("code=r'''")+len("code=r'''");end=template.index("'''.replace('METHODS'",start);code=template[start:end];code=code[:code.index('int main()')]
code=code.replace('bool succeeds=true;int calls=0;','bool succeeds=true;int calls=0;uint32 expectedCost=0;bool expectedConsumable=false;').replace('assert(cost==2000&&!consumable)','assert(cost==expectedCost&&consumable==expectedConsumable)')
code=code.replace('uint32 price=2000;','uint32 price=0;bool missing=false;').replace('return std::make_shared<Row>(Row{{price}});','return missing?nullptr:std::make_shared<Row>(Row{{price}});')
def method(s,sig):
 start=s.index(sig);end=s.index('{',start)+1;depth=1
 while depth:depth+=(s[end]=='{')-(s[end]=='}');end+=1
 return s[start:end]
s=(R/'src/server/coa/Area52VanityBazaar.inc').read_text();compat=(R/'src/server/coa/AscensionCompat.cpp').read_text()
methods='\n'.join(method(s,sig) for sig in ('static bool IsConsumableVanityItem(', 'static bool Area52VanityItemOffered(', 'void PurchaseVanityItemWithBazaarTokens('))
methods+='\n'+method(compat,'[[nodiscard]] static bool IsVanityItemOffered(')+'\n'+method(compat,'[[nodiscard]] static bool IsVanityItemForPlayer(')
code=code.replace('METHODS',methods)
b=(T/'data-candidate/server-VanityCollection.dbc').read_bytes();magic,n,f,size,strings=struct.unpack_from('<4s4I',b);assert magic==b'WDBC' and f in (76,77) and size==308 and len(b)==20+n*size+strings
records={r[1]:r for r in (struct.unpack_from('<77I',b,20+x*size) for x in range(n))}
canonical={r['source'] for r in json.loads((T/'wardrobe-inventory.json').read_text())['appearances']};assert len(canonical)==545
decisions=[r for r in json.loads((T/'acquisition/decisions.json').read_text())['decisions'] if r['item'] in canonical];assert len(decisions)==545;prices={r[0]:r[3] for r in (json.loads(x) for x in (T/'expected-after-rows.txt').read_text().splitlines())}
code+='\nstruct Case {uint32 id,price,record[77];bool blocked;};\nCase cases[]={\n'
for d in decisions:
 r=records[d['item']];assert prices[d['item']]==d['prices'][2]
 code+='{'+str(d['item'])+','+str(prices[d['item']])+',{'+','.join(map(str,r))+'},'+str(not d['purchasable']).lower()+'},\n'
code+='};\n'+r'''
int main(){
for(auto const& c:cases){Player p;Service service;auto id=c.id;objects.ids.insert(id);auto& info=service._vanityItems[id];std::copy(c.record,c.record+77,info.StoreRecord);info.Flags=c.record[12];info.CategoryMask=c.record[2];info.ClassMask=c.record[13];info.RaceMask=c.record[15];WorldDatabase.price=c.price;WorldDatabase.missing=false;
Area52Vanity::expectedCost=c.price;Area52Vanity::expectedConsumable=bool(info.CategoryMask&0x40000000u);Area52Vanity::succeeds=true;
auto before=Area52Vanity::calls;
if(c.blocked){for(uint32 forged:{0u,3500u,2500u}){service.PurchaseVanityItemWithBazaarTokens(&p,id,forged);assert(Area52Vanity::calls==before&&!service.state->OwnedVanityItems.contains(id));}continue;}
assert(c.price>0);service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before+1);assert(service.state->OwnedVanityItems.contains(id)==!Area52Vanity::expectedConsumable);
service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before+(Area52Vanity::expectedConsumable?2:1));service.state->OwnedVanityItems.erase(id);
before=Area52Vanity::calls;service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price+1);assert(Area52Vanity::calls==before);
Area52Vanity::succeeds=false;service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before+1&&!service.state->OwnedVanityItems.contains(id));Area52Vanity::succeeds=true;before=Area52Vanity::calls;
p.area=false;service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before);p.area=true;
WorldDatabase.missing=true;service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before);WorldDatabase.missing=false;
info.Flags|=8;service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before);info.Flags=c.record[12];
info.StoreRecord[7]=0;service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before);info.StoreRecord[7]=c.record[7];
objects.ids.erase(id);service.PurchaseVanityItemWithBazaarTokens(&p,id,c.price);assert(Area52Vanity::calls==before);objects.ids.insert(id);
}
}
'''
(O/'combined-purchase.cpp').write_text(code)
with tempfile.TemporaryDirectory() as d:
 p=Path(d);subprocess.run(['g++','-std=c++20',str(O/'combined-purchase.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
report={'items':len(decisions),'purchasable':sum(d['purchasable'] for d in decisions),'earned_only':sum(d['earned'] for d in decisions),'unavailable':sum(not d['purchasable'] and not d['earned'] for d in decisions),'consumables':sum(bool(records[d['item']][2]&0x40000000) for d in decisions),'status':'passed','checks':['actual candidate DBC field mapping','actual SQL after price for every item','purchase and collectible ownership','consumable duplicate behavior versus collectible duplicate denial','forged prices0/2500/3500 denied for all earned and unavailable entries','stale price, callback failure, other realm, missing SQL row, withheld flag, missing item template, disabled realm rejected'],'limits':['Handler executes extracted current native functions with Player/DB/payment callback stubs. Actual debit transaction separately checked.','No client rendering or live acquisition tested.'],'sha256':{str(p.relative_to(R)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [R/'src/server/coa/Area52VanityBazaar.inc',R/'src/server/coa/AscensionCompat.cpp',R/'src/server/coa/Area52VanityPurchase.h']},'candidate_dbc_sha256':hashlib.sha256(b).hexdigest()}
(O/'handler-report.json').write_text(json.dumps(report,indent=2));print('PASS native current purchase handler: '+str(report['items'])+' items; '+str(report['earned_only'])+' earned-only denied; '+str(report['purchasable'])+' purchases; '+str(report['consumables'])+' consumables')
