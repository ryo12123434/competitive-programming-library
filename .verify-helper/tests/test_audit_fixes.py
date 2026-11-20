from pathlib import Path
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]


class AuditFixTest(unittest.TestCase):
    def command(self, args, **kwargs):
        result = subprocess.run(args, text=True, capture_output=True, **kwargs)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result

    def test_point_circle(self):
        for standard in ('c++20', 'gnu++23'):
            with self.subTest(standard=standard), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                fixture = ROOT / '.verify-helper/tests/fixtures/audit_point_circle.cpp'
                bundled = root / 'bundled.cpp'
                result = self.command([sys.executable, str(ROOT / 'bundle.py'), str(fixture), '--stdout'])
                bundled.write_text(result.stdout, encoding='utf-8')
                binary = root / 'geometry.exe'
                flags = []
                if os.name != 'nt':
                    flags = ['-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                             '-fno-omit-frame-pointer']
                if sys.platform.startswith('linux'):
                    flags.append('-no-pie')
                for source in (fixture, bundled):
                    with self.subTest(bundled=source == bundled):
                        includes = ['-I', str(ROOT)] if source == fixture else []
                        self.command(['g++', '-std=' + standard, '-O2', '-Wall', '-Wextra', '-Werror',
                                      *flags, *includes, str(source), '-o', str(binary)])
                        self.command([str(binary)], timeout=30)

    def test_timer_translation_units(self):
        first = r'''
#include "library/debug/timer.hpp"
#include <cassert>
#include <chrono>
#include <cstddef>
#include <sstream>
#include <thread>
using cpl::debug::Timer;
using cpl::debug::ScopeTimer;
Timer global_timer;
extern "C" bool other_local_enabled();
extern "C" std::size_t other_timer_size();
extern "C" std::size_t other_scope_size();
extern "C" void other_reset(Timer*);
extern "C" Timer* other_timer();
extern "C" ScopeTimer* other_scope();
extern "C" void other_delete(ScopeTimer*);
int main() {
    bool enabled = other_local_enabled();
#ifdef LOCAL
    enabled = true;
#endif
    assert(other_timer_size() == sizeof(Timer));
    assert(other_scope_size() == sizeof(ScopeTimer));
    Timer timer;
    other_reset(&timer);
    global_timer.reset();
    auto* transferred = other_timer();
    transferred->reset();
    std::this_thread::sleep_for(std::chrono::milliseconds(2));
    for (const auto* value : {&timer, &global_timer, transferred}) {
        if (enabled) assert(value->elapsed_ms() >= 1);
        else assert(value->elapsed_ms() == 0);
    }
    delete transferred;
    std::ostringstream output;
    auto* previous = std::cerr.rdbuf(output.rdbuf());
    other_delete(new ScopeTimer("local scope"));
    delete other_scope();
    int evaluations = 0;
    { CPL_SCOPED_TIMER((++evaluations, "macro scope")); }
    std::cerr.rdbuf(previous);
    assert((output.str().find("local scope:") != std::string::npos) == enabled);
    assert((output.str().find("other scope:") != std::string::npos) == enabled);
#ifdef LOCAL
    assert(evaluations == 1);
    assert(output.str().find("macro scope:") != std::string::npos);
#else
    assert(evaluations == 0);
    assert(output.str().find("macro scope:") == std::string::npos);
    CPL_SCOPED_TIMER(undefined_label());
#endif
}
'''
        second = r'''
#include "library/debug/timer.hpp"
#include <cstddef>
using cpl::debug::Timer;
using cpl::debug::ScopeTimer;
extern "C" bool other_local_enabled() {
#ifdef LOCAL
    return true;
#else
    return false;
#endif
}
extern "C" std::size_t other_timer_size() { return sizeof(Timer); }
extern "C" std::size_t other_scope_size() { return sizeof(ScopeTimer); }
extern "C" void other_reset(Timer* timer) { timer->reset(); }
extern "C" Timer* other_timer() { return new Timer; }
extern "C" ScopeTimer* other_scope() { return new ScopeTimer("other scope"); }
extern "C" void other_delete(ScopeTimer* timer) { delete timer; }
'''
        for standard in ('c++20', 'gnu++23'):
            for local_first, local_second in ((False, False), (True, True), (False, True), (True, False)):
                with self.subTest(standard=standard, local=(local_first, local_second)):
                    with tempfile.TemporaryDirectory() as directory:
                        root = Path(directory)
                        flags = ['-std=' + standard, '-O1', '-g', '-Wall', '-Wextra', '-Werror',
                                 '-I', str(ROOT)]
                        sanitizer = []
                        if os.name != 'nt':
                            sanitizer = ['-fsanitize=address,undefined', '-fno-sanitize-recover=all',
                                         '-fno-omit-frame-pointer']
                        flags += sanitizer
                        objects = []
                        for number, (source, local) in enumerate(((first, local_first), (second, local_second))):
                            path = root / f'part{number}.cpp'
                            path.write_text(source, encoding='utf-8')
                            obj = path.with_suffix('.o')
                            self.command(['g++', *flags, *(['-DLOCAL'] if local else []),
                                          '-c', str(path), '-o', str(obj)])
                            objects.append(str(obj))
                        # リンク順でinline定義の選択が変わっても安全に動作することを検査する。
                        for order in (objects, objects[::-1]):
                            binary = root / 'timer.exe'
                            self.command(['g++', *sanitizer,
                                          *(['-no-pie'] if sys.platform.startswith('linux') else []),
                                          *order, '-o', str(binary)])
                            self.command([str(binary)], timeout=30)


if __name__ == '__main__':
    unittest.main()
