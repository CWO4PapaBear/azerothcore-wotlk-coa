from pathlib import Path
import subprocess,tempfile
root=Path(__file__).resolve().parents[3]
def block(s,key):
 a=s.index(key);b=s.index('{',a)+1;n=1
 while n:n+=(s[b]=='{')-(s[b]=='}');b+=1
 return s[a:b]
native=(root/'src/server/coa/AscensionMysticEnchant.cpp').read_text();catalog=(root/'src/server/coa/AscensionMysticEnchantCatalog.cpp').read_text();header=(root/'src/server/coa/AscensionMysticEnchantCatalog.h').read_text();sync=block(native,'void Synchronize(Player* player)');sync=sync[:sync.index('    Area52Steward::Synchronize(player);')]+'}\n'
code=Path(__file__).with_name('harness.cpp').read_text().replace('@TYPES@',block(header,'struct Entry')+';\n'+block(header,'struct Catalog')+';').replace('@CAPACITY@',block(catalog,'std::uint32_t SlotCapacity(')).replace('@ARRANGE@',block(catalog,'bool ArrangeSlots(')).replace('@VALIDATE@',block(catalog,'bool ValidateSlots(')).replace('@OWNED@',block(native,'bool ValidateOwnedSlots(')).replace('@SYNC@',sync)
with tempfile.TemporaryDirectory() as td:
 p=Path(td);(p/'test.cpp').write_text(code);subprocess.run(['c++','-std=c++20','-Wall','-Wextra','-Werror','-Wno-misleading-indentation',str(p/'test.cpp'),'-o',str(p/'test')],check=True);subprocess.run([str(p/'test')],check=True)
print('PASS actual native ArrangeSlots/ValidateSlots/ValidateOwnedSlots and complete aura synchronization prefix: Endless0..3copies and Forked effects suppressed only by active Lightning Strikes Twice, slots/collection/foreign-caster/unrelated aura preserved, immediate removal and restore on removal, repeated frames, invalid-copy/ownership/investment/dead/unloaded controls. Forked admitted as an explicit hypothetical supported fixture input; its missing damage handler is not qualified. Client modifier packets and post-prefix helper/grant cleanup are separate gates.')
