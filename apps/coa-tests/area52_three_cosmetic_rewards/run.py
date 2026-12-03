from pathlib import Path
import ast
import struct
import subprocess
import sys
import tempfile

root = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(root / 'tools/featured_catalog'))
from catalog_worker import records, render, dbc
from catalog_rewards import render as rewards
from catalog_auras import AURAS

def packed(rows, width, size=None):
    size = size or width * 4
    return struct.pack('<4s4I', b'WDBC', len(rows), width, size, 1) + b''.join(
        struct.pack('<' + 'I' * width, *row) + bytes(size - width * 4) for row in rows) + b'\0'

legacy = next(iter(AURAS))
base_description = '###AREA52_ARCHETYPE_ID\n86\n###AREA52_FEATURED_AURA\n1:' + str(legacy)
def record(extra):
    return records('86\t1\t00', lambda _: {'Category': 8, 'Description': base_description + extra})
assigned = record('\n###AREA52_FEATURED_COSMETICS\n1:100,200,300')
assert assigned[86]['cosmetics'] == [100, 200, 300]
for invalid in ('1:1,1,0', '1:1,2', '1:1,2,3,4', '1:4294967296,0,0', '2:0,0,0', '1:-1,0,0'):
    try:
        record('\n###AREA52_FEATURED_COSMETICS\n' + invalid)
    except ValueError:
        pass
    else:
        raise AssertionError(invalid)
sets = [0] * 53
sets[0] = 90086
bundle = [0] * 76
bundle[1] = 9901086
bundle[18:20] = [legacy, 999]
args = (packed([sets], 53), packed([bundle], 76, 308), packed([], 17))
out = rewards(*args, assigned, {}, {})[1]
assert list(struct.unpack_from('<24I', out, 20 + 18 * 4))[:4] == [999, 100, 200, 300]
cleared = record('\n###AREA52_FEATURED_COSMETICS\n1:0,0,0')
category_rows = []
for item, category in zip((100, 200, 300, 400, 500), (8388609, 8388612, 4194305, 4194306, 8388616)):
    row = [0] * 76
    row[1], row[2] = item, category | 0x80000000
    category_rows.append(row)
current = packed([bundle] + category_rows, 76, 308)
for selections in ('100,200,300', '400,500,0', '0,0,0'):
    selected_record = record('\n###AREA52_FEATURED_COSMETICS\n1:' + selections)
    current = rewards(args[0], current, args[2], selected_record, {}, {})[1]
    actual = [item for item in struct.unpack_from('<24I', current, 20 + 18 * 4) if item]
    assert actual == [999] + [int(item) for item in selections.split(',') if int(item)]
    assert rewards(args[0], current, args[2], selected_record, {}, {})[1] == current

assert list(struct.unpack_from('<24I', rewards(*args, cleared, {}, {})[1], 20 + 18 * 4))[:2] == [999, 0]
scene = [0] * 28
scene[1] = 86
scene_args = (packed([scene], 28), [], packed([], 8))
old_scene = render(scene_args[0], record(''), scene_args[1], scene_args[2])
assert render(scene_args[0], assigned, scene_args[1], scene_args[2]) == old_scene
assert render(scene_args[0], cleared, scene_args[1], scene_args[2]) == old_scene

tree = ast.parse((root / 'apps/coa-tests/area52_creation_aura_startup/run.py').read_text())
node = next(n.value for n in tree.body if isinstance(n, ast.Assign)
    and any(isinstance(t, ast.Name) and t.id == 'source' for t in n.targets))
while isinstance(node, ast.Call):
    node = node.func.value
source = ast.literal_eval(node)
source = source[:source.index('struct AppearanceInfo')]
source = source.replace('bool Area52FeaturedCosmeticRewardSupported(uint32) { return false; }',
    'bool Area52FeaturedCosmeticRewardSupported(uint32 id) { return id >= 100 && id <= 300; }')
text = (root / 'src/server/coa/Area52FeaturedRewardValidation.h').read_text()
validator = text[text.index('inline bool ValidateFeaturedRewards('):text.rindex('\n}\n#endif')]
source = source.replace('VALIDATOR', validator)
source += r'''
int main()
{
    using namespace Area52Build;
    FeaturedRewardItems items{};
    assert(items.size() == 20 && FeaturedRewardLevels.size() == 14);
    auto valid = "###AREA52_FEATURED_COSMETICS\n1:100,200,300";
    objectMgr.items[100].InventoryType = 4;
    objectMgr.items[200].InventoryType = 0;
    objectMgr.items[300].InventoryType = 0;
    assert(ValidateFeaturedRewards(valid, items));
    assert(items[14] == 100 && items[15] == 200 && items[16] == 300);
    objectMgr.items[200].InventoryType = 1;
    assert(!ValidateFeaturedRewards(valid, items));
    objectMgr.items[200].InventoryType = 0;
    assert(!ValidateFeaturedRewards("###AREA52_FEATURED_COSMETICS\n1:100,200,301", items));
    assert(ReadFeaturedRewards("###AREA52_FEATURED_COSMETICS\n1:0,0,0", items));
    auto legacy = std::string("###AREA52_FEATURED_AURA\n1:") + std::to_string(FeaturedAuras[0].Item);
    assert(ReadFeaturedRewards(legacy, items) && items[14] == FeaturedAuras[0].Item && !items[15]);
    assert(ReadFeaturedRewards(legacy + "\n" + valid, items) && items[14] == 100);
    for (auto bad : {"1:100,100,0", "1:1,2", "1:1,2,3,4", "1:4294967296,0,0", "2:0,0,0",
        "1:-1,0,0", "1:1, 2,3", "1:1,2,3x"})
        assert(!ReadFeaturedRewards(std::string("###AREA52_FEATURED_COSMETICS\n") + bad, items));
    assert(!ReadFeaturedRewards(std::string(valid) + "\n" + valid, items));
    assert(!ReadFeaturedRewards(std::string("x") + valid, items));
}
'''
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'test.cpp').write_text(source)
    subprocess.run(['g++', '-std=c++20', '-I', str(root / 'src/server/coa'), str(path / 'test.cpp'),
        '-o', str(path / 'test')], check=True)
    subprocess.run([str(path / 'test')], check=True)
print('PASS strict cosmetic parsing, native validator eligibility, legacy fallback, reward bundle and scene isolation')

with tempfile.TemporaryDirectory() as directory:
    executable = str(Path(directory) / 'delivery')
    subprocess.run(['g++', '-std=c++20', '-I', str(root / 'src/server/coa'),
        str(Path(__file__).with_name('delivery.cpp')), '-o', executable], check=True)
    subprocess.run([executable], check=True)
print('PASS actual asynchronous mail delivery, four level-10 items, failure retry, durable claim restoration')

service = (root / 'src/server/coa/Area52BuildService.cpp').read_text()
start = service.index('void SendFeaturedOwnershipCapability(')
end = service.index('\n}\n', start) + 2
capability = service[start:end]
source = r'''
#include <cassert>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
using uint32 = std::uint32_t;
struct WorldPacket
{
    uint32 opcode;
    std::vector<unsigned char> bytes;
    WorldPacket(uint32 op, int) : opcode(op) {}
    WorldPacket& operator<<(uint32 value)
    {
        for (int index = 0; index < 4; ++index)
            bytes.push_back((value >> (index * 8)) & 255);
        return *this;
    }
    WorldPacket& operator<<(char const* value)
    {
        bytes.insert(bytes.end(), value, value + std::strlen(value) + 1);
        return *this;
    }
};
struct WorldSession
{
    std::vector<WorldPacket> packets;
    void SendPacket(WorldPacket* value) { packets.push_back(*value); }
};
''' + capability + r'''
int main()
{
    WorldSession session;
    SendFeaturedOwnershipCapability(&session);
    assert(session.packets.size() == 2);
    auto const& old = session.packets[0];
    auto const& added = session.packets[1];
    assert(old.opcode == 0x676 && added.opcode == 0x676);
    assert(std::string(reinterpret_cast<char const*>(old.bytes.data() + 16)) == "AREA52_FEATURED_SERVER_OWNED");
    auto const* data = reinterpret_cast<char const*>(added.bytes.data() + 16);
    assert(std::string(data) == "AREA52_FEATURED_COSMETIC_REWARDS");
    assert(std::string(data + std::strlen(data) + 1) == "6");
}
'''
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    (path / 'capability.cpp').write_text(source)
    subprocess.run(['g++', '-std=c++20', str(path / 'capability.cpp'), '-o', str(path / 'capability')], check=True)
    subprocess.run([str(path / 'capability')], check=True)
print('PASS actual native capability serialization preserves old flag and advertises six cosmetic rewards')
