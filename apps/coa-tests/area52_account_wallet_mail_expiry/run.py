from pathlib import Path
import hashlib,os,subprocess,tempfile
p=Path(os.environ.get('MAIL_EXPIRY_TEST_STAGE',Path(__file__).resolve().parent))
source_path=p.parent/'reserve-expiry-candidate/MailMgr.cpp' if 'MAIL_EXPIRY_TEST_STAGE' in os.environ else Path(__file__).resolve().parents[3]/'src/server/game/Mails/MailMgr.cpp'
source=Path(os.environ.get('MAIL_EXPIRY_SOURCE',source_path)).read_text()
start=source.index('namespace\n{\nArea52::Wallet::CheckoutResult PrepareExpiredCollateral')
body=source[start:]
with tempfile.TemporaryDirectory(prefix='area52-mail-expiry-adapter-')as directory:
    temp=Path(directory);(temp/'test.cpp').write_text((p/'adapter.h').read_text()+body+(p/'tests.cpp').read_text())
    subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-fsanitize=undefined','-fno-sanitize-recover=all',str(temp/'test.cpp'),'-o',str(temp/'test')],check=True)
    subprocess.run([str(temp/'test')],check=True)
print('PASS actual staged expired-mail helper and caller; SQL/outcome/player boundaries adapted. Source SHA256:',hashlib.sha256(source.encode()).hexdigest())
