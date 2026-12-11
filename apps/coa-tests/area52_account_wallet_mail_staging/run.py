from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = (root / 'src/server/game/Mails/Mail.cpp').read_text()
start = source.index('Optional<StagedMail> MailDraft::StagePlayerMailTo(')
end = source.index('StagedMail MailDraft::AppendMailRows(', start)
body = source[start:end]
prefix = r'''
#include <cassert>
#include <optional>
using uint32=unsigned;
using CharacterDatabaseTransaction=int;
template<class T>using Optional=std::optional<T>;
struct MailReceiver {uint32 guid;uint32 GetPlayerGUIDLow()const{return guid;}};
struct MailSender {};
enum MailCheckMask {None};
struct StagedMail {uint32 receiver,delay,expiration;};
struct MailDraft {
 unsigned templateId=0,appends=0,publishes=0;
 unsigned GetMailTemplateId()const{return templateId;}
 Optional<StagedMail> StagePlayerMailTo(CharacterDatabaseTransaction,MailReceiver const&,MailSender const&,MailCheckMask,uint32);
 StagedMail AppendMailRows(int,uint32 guid,MailSender const&,MailCheckMask,uint32 delay,uint32 expiration){
 ++appends;return {guid,delay,expiration};}
};
struct Scripts {
 unsigned calls=0,delay=3600,expiration=3;bool cancel=false,remove=false;
 void OnBeforeMailDraftSendMailTo(MailDraft*,MailReceiver const& receiver,MailSender const&,MailCheckMask&,
 uint32& d,uint32& e,bool& deletion,bool& send){
 assert(receiver.guid==9);++calls;d=delay;e=expiration;deletion=remove;send=!cancel;}
} scripts;
auto* sScriptMgr=&scripts;
'''
suffix = r'''
int main(){MailDraft draft;MailReceiver receiver{9};MailSender sender;
 auto staged=draft.StagePlayerMailTo(1,receiver,sender,None,100);
 assert(staged&&staged->receiver==9&&staged->delay==3600&&staged->expiration==3);
 assert(scripts.calls==1&&draft.appends==1&&draft.publishes==0);
 scripts.cancel=true;assert(!draft.StagePlayerMailTo(1,receiver,sender,None,100));
 scripts.cancel=false;scripts.remove=true;assert(!draft.StagePlayerMailTo(1,receiver,sender,None,100));
 scripts.remove=false;draft.templateId=1;assert(!draft.StagePlayerMailTo(1,receiver,sender,None,100));
 assert(scripts.calls==4&&draft.appends==1&&draft.publishes==0);
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(prefix + body + suffix)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
print('PASS native staged player-mail method: preserved hook context/delay/expiry, hook veto, no precommit publication')
