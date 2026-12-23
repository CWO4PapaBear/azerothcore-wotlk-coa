
from pathlib import Path
import copy,json,os,subprocess,tempfile
root=Path(__file__).resolve().parents[3];scope=Path(os.environ['STORM_SCOPE']);realm=os.environ['STORM_REALM'];queue=json.loads((scope/'queue.json').read_text());ids={row['id'] for row in queue if row['kind']=='mystic'};assert len(ids)==9
before=json.loads((scope/('status.'+realm+'.before.json')).read_text());after=copy.deepcopy(before);selected=[row for row in after['entries'] if row['kind']=='mystic' and row['id'] in ids];assert len(selected)==9
for row in selected:
 if row['status']!='CERTIFIED':row['status']='VERIFIED'
for old,new in zip(before['entries'],after['entries']):
 if old.get('kind')=='mystic' and old.get('id') in ids:assert old.get('status')!='CERTIFIED' or new==old
 else:assert old==new
policy=json.loads((scope/'access-policy-before.json').read_text());cloud_id=policy['cloud']['excluded_account_id'];assert cloud_id>0
code=r"""
#include "Area52MysticTestAccess.h"
#include <boost/property_tree/json_parser.hpp>
#include <cassert>
int main(){
 namespace Access=AscensionMysticEnchant;std::set<unsigned>selected{@IDS@};boost::property_tree::ptree baseline,prospective;boost::property_tree::read_json("before.json",baseline);boost::property_tree::read_json("prospective.json",prospective);
 auto old=Access::VerifiedTestAccess(baseline,[&](unsigned id){return selected.contains(id);});auto next=Access::VerifiedTestAccess(prospective,[&](unsigned id){return selected.contains(id);});assert(next==selected);
 auto unsupported=Access::VerifiedTestAccess(prospective,[](unsigned){return false;});assert(unsupported.empty());
 for(unsigned id:selected){auto changed=prospective;for(auto&child:changed.get_child("entries"))if(child.second.get<std::string>("kind")=="mystic"&&child.second.get<unsigned>("id")==id)child.second.put("status","Verified");auto wrong=Access::VerifiedTestAccess(changed,[&](unsigned value){return selected.contains(value);});assert(wrong.size()==8&&!wrong.contains(id));}
 auto excluded=Access::ParseTestAccessExcludedAccounts("@EXCLUDED@");assert(excluded==std::set<unsigned>{@EXCLUDED@});assert(Access::ParseTestAccessExcludedAccounts("").empty());
 for(unsigned account:{1u,42u,@EXCLUDED@u}){
  std::set<unsigned>dev{17};Access::AddVerifiedTestAccess(dev,next,{},account);assert(dev.contains(17));for(auto id:selected)assert(dev.contains(id));
  std::set<unsigned>cloud{17};Access::AddVerifiedTestAccess(cloud,next,excluded,account);assert(cloud.contains(17));for(auto id:selected)assert(cloud.contains(id)==(account!=@EXCLUDED@));
 }
 std::set<unsigned>permanent=selected;Access::AddVerifiedTestAccess(permanent,{},excluded,@EXCLUDED@);assert(permanent==selected);
 auto duplicate=prospective;for(auto const&child:prospective.get_child("entries"))if(child.second.get<std::string>("kind")=="mystic"){duplicate.get_child("entries").push_back({"",child.second});break;}bool rejected=false;try{auto result=Access::VerifiedTestAccess(duplicate,[](unsigned){return true;});(void)result;}catch(std::exception const&){rejected=true;}assert(rejected);
 (void)old;
}
""".replace('@IDS@',','.join(map(str,sorted(ids)))).replace('@EXCLUDED@',str(cloud_id))
with tempfile.TemporaryDirectory() as tmp:
 p=Path(tmp);(p/'before.json').write_text(json.dumps(before));(p/'prospective.json').write_text(json.dumps(after));(p/'check.cpp').write_text(code)
 subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-I'+str(root/'src/server/coa'),str(p/'check.cpp'),'-o',str(p/'check')],check=True);subprocess.run([str(p/'check')],cwd=p,check=True)
print('PASS actual native VerifiedTestAccess/AddVerifiedTestAccess/ParseTestAccessExcludedAccounts header: prospective all9 uppercase statuses accepted/supportedset, titlecase each rejected, unsupported excluded; CERTIFIED and unrelated rows preserved. Development allaccountIDs/noexclusions; Cloud only resolvedaccount40 excluded; permanent ownership retained. PROSPECTIVE fixture only, no staged engineering promotion; actual Data.BySpell+Connected predicate remains separately qualified by native catalog/startup suites.')
