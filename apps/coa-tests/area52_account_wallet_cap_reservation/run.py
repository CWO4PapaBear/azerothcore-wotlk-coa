from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
native = (root / 'src/server/coa/AscensionBazaarTokenCap.cpp').read_text()
begin = native.index('AscensionBazaarTokenCap::Reservation::~Reservation()')
end = native.index('uint32 AscensionBazaarTokenCap::GetCap()', begin)
implementation = native[begin:end]
header = (root / 'src/server/game/Entities/Item/AscensionBazaarTokenCap.h').read_text()
begin = header.index('struct Reservation')
end = header.index('uint32 GetCap();', begin)
declarations = header[begin:end]
prefix = r'''
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <memory>
#include <mutex>
#include <string>
#include <unordered_map>
#include <vector>
using uint32=std::uint32_t; using uint64=std::uint64_t;
struct Transaction {std::vector<std::string> sql;template<class... Args>
 void Append(std::string const& s, Args...){sql.push_back(s);}};
using CharacterDatabaseTransaction=std::shared_ptr<Transaction>;
struct Session {uint32 account=7;uint32 GetAccountId(){return account;}};
struct Player {Session session;Session* GetSession(){return &session;}};
struct ChatHandler {explicit ChatHandler(Session*){}template<class... Args>void PSendSysMessage(Args...){} };
struct Window {uint32 start=0,earned=0,lastNotice=0;};
std::mutex capLock;
std::unordered_map<uint32,Window> windows;
std::unordered_map<uint32,uint64> reservations;
uint64 nextReservation=0;
uint32 cap=10,now=100;
constexpr uint32 CAPPED_REMINDER_INTERVAL_SECONDS=60;
uint32 Now(){return now;}
bool Expired(Window const&w,uint32 current){return !w.start||current>=w.start+3600;}
uint32 MinutesLeft(Window const&,uint32){return 60;}
Window& WindowRef(uint32 account,std::unique_lock<std::mutex>&){return windows[account];}
namespace AscensionBazaarTokenCap {uint32 GetCap(){return cap;} void SendClientState(Player*){}
'''
tests = r'''
int main(){using namespace AscensionBazaarTokenCap;Player p;
 windows[7]={100,4,0};
 {
  Reservation r;assert(Reserve(&p,9,r)&&r.allowed==6);
  assert(windows[7].earned==4);
  Reservation denied;assert(!Reserve(&p,1,denied));
  auto t=std::make_shared<Transaction>();assert(AppendReservation(t,r)&&t->sql.size()==4);
  assert(t->sql[1].find("AND window_start={}")!=std::string::npos);
  assert(t->sql[2].find("ROW_COUNT()")!=std::string::npos);
 }
 assert(reservations.empty()&&windows[7].earned==4);
 {
  Reservation r;assert(Reserve(&p,3,r)&&r.allowed==3);
  assert(ConfirmReservation(&p,r));assert(!r.lease&&windows[7].earned==7);
  assert(ConfirmReservation(&p,r));assert(windows[7].earned==7);
 }
 {
  Reservation r;assert(Reserve(&p,5,r)&&r.allowed==3);
  Player other;other.session.account=8;Reservation otherReservation;
  assert(Reserve(&other,2,otherReservation)&&otherReservation.allowed==2);
  assert(ConfirmReservation(&p,r)&&windows[7].earned==10);
 }
 {
  Reservation r;assert(Reserve(&p,5,r)&&r.allowed==0);
  auto t=std::make_shared<Transaction>();assert(AppendReservation(t,r)&&t->sql.empty());
  assert(ConfirmReservation(&p,r)&&windows[7].earned==10);
 }
 now=4000;
 {
  Reservation r;assert(Reserve(&p,2,r)&&r.allowed==2&&r.beforeEarned==10&&r.afterStart==4000);
  assert(windows[7].earned==10);assert(ConfirmReservation(&p,r));assert(windows[7].earned==2);
 }
 cap=0;
 {Reservation r;assert(Reserve(&p,100,r)&&r.allowed==100&&!r.lease);}
 assert(reservations.empty());
}
'''
with tempfile.TemporaryDirectory() as directory:
    temp = Path(directory)
    (temp / 'test.cpp').write_text(prefix + declarations + '}\n' + implementation + tests)
    subprocess.run(['c++', '-std=c++20', '-Wall', '-Wextra', '-Werror', '-fsanitize=undefined',
                    str(temp / 'test.cpp'), '-o', str(temp / 'test')], check=True)
    subprocess.run([str(temp / 'test')], check=True)
print('PASS native extracted cap reservation: abandon, overlap, expiry, limits, independent accounts and confirmation')
