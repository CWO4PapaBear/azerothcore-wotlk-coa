from pathlib import Path
import hashlib,json,os,subprocess,tempfile
p=Path(os.environ.get('AUCTION_RECOVERY_STAGE',Path(__file__).resolve().parent))
root=Path('/home/dml/builds/area52-account-wallet-development-20261210') if 'AUCTION_RECOVERY_STAGE' in os.environ else Path(__file__).resolve().parents[3]
file=Path(os.environ.get('AUCTION_FIX_SOURCE',root/'src/server/coa/Area52WalletAuction.cpp'))
source=file.read_text()
def function(name):
    start=source.index(name+'(')
    start=source.rfind('\n',0,start)+1
    opening=source.index('\n{',start)+1;depth=1;end=opening+1
    while depth:
        depth+=(source[end]=='{')-(source[end]=='}');end+=1
    return source[start:end]+'\n'
names=['Applies','SafeAuctionAmounts','Reject','PrepareDebit','BeginGuard','OneRow','GuardAuction','Commit',
    'AuctionDelivery::Stage','AuctionDelivery::Publish','SendAuctionDraft','AuctionAfterCommit','AuctionOwnerAccount',
    'AuctionQuarantined','HandleWalletAuctionBid','HandleWalletAuctionCancel','HandleWalletAuctionExpiry']
body='namespace Area52::Wallet {\nstd::set<std::uint32_t> Quarantined;\n'+''.join(function(n) for n in names)+'}\n'
with tempfile.TemporaryDirectory(prefix='area52-auction-callers-') as directory:
    temp=Path(directory);test=temp/'test.cpp'
    test.write_text((p/'adapter.h').read_text()+body+(p/'tests.cpp').read_text())
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-fsanitize=undefined','-fno-sanitize-recover=all',str(test),'-o',str(temp/'test')],check=True)
    subprocess.run([str(temp/'test')],check=True)
print('PASS actual auction helper callers: bid/rebid/buyout/cancel/expiry, failed/unresolved commit isolation, quarantine, deferred publication and owner identity; mail/DB implementation boundaries are adapters.')
print('Native source SHA256',hashlib.sha256(file.read_bytes()).hexdigest())

