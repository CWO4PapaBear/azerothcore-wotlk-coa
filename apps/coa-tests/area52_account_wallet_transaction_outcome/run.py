from pathlib import Path
import subprocess,tempfile,os
root=Path(__file__).resolve().parents[3]
file=Path(os.environ.get('WALLET_TRANSACTION_SOURCE',root/'src/server/database/Database/Transaction.cpp'))
text=file.read_text()
start=text.index('bool TransactionTask::Execute()')
end=text.index('\nint TransactionTask::TryExecute()',start)
body=text[start:end]
source=r'''
#include <memory>
#include <mutex>
#include <sstream>
#include <thread>
#include <chrono>
#include <cassert>
using namespace std::chrono_literals;
using Milliseconds=std::chrono::milliseconds;
constexpr auto DEADLOCK_MAX_RETRY_TIME_MS=0ms;
constexpr int ER_LOCK_DEADLOCK=1213;
Milliseconds GetTimeMS(){return 0ms;}
Milliseconds GetMSTimeDiffToNow(Milliseconds){return 1ms;}
#define LOG_WARN(...) (void)0
#define LOG_ERROR(...) (void)0
struct T { int outcome=-1; void Complete(bool ok){outcome=ok?1:0;} };
struct TransactionTask {
 std::shared_ptr<T> m_trans=std::make_shared<T>();
 static std::mutex _deadlockLock;
 int result=0;
 bool Execute();
 int TryExecute(){return result;}
 void CleanupOnFailure(){}
};
std::mutex TransactionTask::_deadlockLock;
'''+body+r'''
int main(){
 TransactionTask ok; assert(ok.Execute()); assert(ok.m_trans->outcome==1);
 TransactionTask bad; bad.result=1062; assert(!bad.Execute()); assert(bad.m_trans->outcome==0);
 TransactionTask deadlock;deadlock.result=1213;assert(!deadlock.Execute());assert(deadlock.m_trans->outcome==0);
}
'''
with tempfile.TemporaryDirectory() as directory:
    p=Path(directory);(p/'test.cpp').write_text(source)
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror',str(p/'test.cpp'),'-o',str(p/'test')],check=True)
    subprocess.run([str(p/'test')],check=True)
print('PASS actual transaction task completion: ordinary success, rejection, exhausted deadlock')
