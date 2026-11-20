#pragma once

#include <atomic>
#include <chrono>
#include <iostream>
#include <string>
#include <string_view>

namespace cpl::debug {
namespace detail {
inline std::atomic<bool> timer_enabled{false};

struct EnableLocalTimers {
    EnableLocalTimers() { timer_enabled.store(true, std::memory_order_relaxed); }
};
} // namespace detail

#ifdef LOCAL
namespace {
[[maybe_unused]] const detail::EnableLocalTimers enable_local_timers;
}
#endif

/**
 * @brief steady_clock によるストップウォッチ。全TUでLOCALが未定義なら時計を読まず0を返す。
 * @note クラス定義はLOCALによらず共通。LOCALを定義したTUは静的初期化で共通の計測設定を有効にする。
 * 各個体は構築/reset時の設定を保持する。混在時は登録後に構築/resetした個体が計測する。
 * 静的初期化順の影響を避けたいグローバル変数は、main内でresetしてから使う。
 * @code
 * #include "library/debug/timer.hpp"
 * int main() {
 *     cpl::debug::Timer timer;
 *     timer.reset();
 *     [[maybe_unused]] double ms = timer.elapsed_ms();
 *     CPL_SCOPED_TIMER("solve");
 * }
 * @endcode
 */
class Timer {
    friend class ScopeTimer;
    std::chrono::steady_clock::time_point start_{};
    bool enabled_ = false;
public:
    /// @brief 計測を開始する。O(1)。
    Timer() { reset(); }
    /// @brief 計測の開始時刻を現在に更新する。O(1)。
    void reset() {
        enabled_ = detail::timer_enabled.load(std::memory_order_relaxed);
        if (enabled_) start_ = std::chrono::steady_clock::now();
    }
    /// @brief 経過時間をミリ秒で返す。構築/reset時に計測が無効なら0。O(1)。
    double elapsed_ms() const {
        if (!enabled_) return 0.0;
        return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now() - start_).count();
    }
};

/**
 * @brief 破棄時にスコープの経過時間を cerr に出す。通常は CPL_SCOPED_TIMER を使う。
 * @note 計測設定はTimerと共通。有効時だけラベルをコピーして保持する。コピー・ムーブは不可。
 * CPL_SCOPED_TIMERは呼び出し元のLOCALが未定義なら引数も評価しない。
 * @code
 * #include "library/debug/timer.hpp"
 * int main() {
 *     cpl::debug::ScopeTimer timer("initialization");
 * }
 * @endcode
 */
class ScopeTimer {
    Timer timer_;
    std::string label_;
    const char* file_;
    int line_;
public:
    /// @brief スコープの計測を開始する。label は表示名、file / line は表示元情報。
    explicit ScopeTimer(std::string_view label, const char* file = "", int line = 0)
        : label_(timer_.enabled_ ? label : std::string_view{}), file_(file), line_(line)
    {}
    /// @brief 構築時に計測が有効なら計測結果を出力する。
    ~ScopeTimer() {
        if (!timer_.enabled_) return;
        if (file_ && *file_) std::cerr << file_ << ':' << line_ << " | ";
        std::cerr << label_ << ": " << timer_.elapsed_ms() << " ms\n";
    }
    ScopeTimer(const ScopeTimer&) = delete;
    ScopeTimer& operator=(const ScopeTimer&) = delete;
};
} // namespace cpl::debug

#define CPL_DEBUG_DETAIL_JOIN_INNER(a, b) a##b
#define CPL_DEBUG_DETAIL_JOIN(a, b) CPL_DEBUG_DETAIL_JOIN_INNER(a, b)
#ifdef LOCAL
#define CPL_SCOPED_TIMER(label) ::cpl::debug::ScopeTimer CPL_DEBUG_DETAIL_JOIN(cpl_scope_timer_, __COUNTER__)((label), __FILE__, __LINE__)
#else
#define CPL_SCOPED_TIMER(...) ((void)0)
#endif
