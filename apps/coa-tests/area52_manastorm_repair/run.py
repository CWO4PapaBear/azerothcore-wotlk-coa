from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[3]
source = (root / 'modules/mod-manastorm-endless/src/ManastormRun.h').read_text()
begin = source.index('    bool TryBeginStageCompletion()')
end = source.index('    bool MarkStageCooldownsReset(', begin)
method = source[begin:end]
program = r'''
#include <atomic>
#include <cassert>
#include <cstdint>
#include <thread>
#include <vector>
using uint32 = std::uint32_t;
struct Run
{
    uint32 _depth = 1;
    std::atomic<uint32> _completionDepth{0};
    @METHOD@
};
int main()
{
    Run run;
    assert(run.TryBeginStageCompletion());
    assert(!run.TryBeginStageCompletion());
    assert(!run.TryBeginStageCompletion());
    ++run._depth;
    assert(run.TryBeginStageCompletion());
    assert(!run.TryBeginStageCompletion());
    Run independent;
    assert(independent.TryBeginStageCompletion());
    Run concurrent;
    std::atomic<unsigned> submissions{0};
    std::vector<std::thread> callbacks;
    for (unsigned i = 0; i < 32; ++i)
        callbacks.emplace_back([&]
        {
            if (concurrent.TryBeginStageCompletion())
                ++submissions;
        });
    for (auto& callback : callbacks)
        callback.join();
    assert(submissions == 1);
    assert(!concurrent.TryBeginStageCompletion());
}
'''.replace('@METHOD@', method)
with tempfile.TemporaryDirectory() as directory:
    path = Path(directory)
    cpp = path / 'completion.cpp'
    cpp.write_text(program)
    executable = path / 'completion'
    subprocess.run(['c++', '-std=c++20', '-pthread', '-Wall', '-Wextra', '-Werror', str(cpp), '-o', str(executable)], check=True)
    subprocess.run([str(executable)], check=True)
print('PASS native stage claim: repeated, independent, next-depth and concurrent callbacks')
