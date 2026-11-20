#include "library/geometry/real_circle.hpp"
#include <cassert>
#include <cmath>
#include <limits>

using namespace cpl::geometry;

void check_point_circle(RealLine line, RealPoint center, bool on_line) {
    const auto hit = intersections(line, RealCircle{center, 0});
    assert(hit.kind == IntersectionKind::Finite);
    assert(hit.points.size() == (on_line ? 1u : 0u));
    if (on_line) assert(hit.points.front() == center);
}

int main() {
    // 監査反例。正規化前は外積が厳密に0でも、正規化後は丸め残差が生じる。
    check_point_circle(RealLine{{0, 0}, {1, 5}}, {1, 5}, true);

    // 2の冪で座標・方向を独立に拡縮し、整数外積と同じ厳密な位置関係を作る。
    for (int coordinate_exponent : {-200, 0, 200}) {
        const auto scale = std::ldexp(1.0L, coordinate_exponent);
        for (int direction_exponent : {-100, 0, 100}) {
            const auto direction_scale = std::ldexp(1.0L, direction_exponent);
            for (int x = -6; x <= 6; ++x) {
                for (int y = -6; y <= 6; ++y) {
                    if (x == 0 && y == 0) continue;
                    const RealPoint origin{3 * scale, -2 * scale};
                    const RealPoint step{x * scale, y * scale};
                    const RealLine line{origin, step * direction_scale};
                    for (int multiple : {-3, 0, 1, 4}) {
                        const auto center = origin + step * multiple;
                        check_point_circle(line, center, true);
                        check_point_circle(line, center + perpendicular(step), false);
                    }
                }
            }
            // 通常の円の交点2個・接点1個・交点なし。
            const RealCircle circle{{0, 0}, 2 * scale};
            for (int height : {0, 2, 3}) {
                const RealLine line{{0, height * scale}, {direction_scale, 0}};
                const auto hit = intersections(line, circle);
                const std::size_t expected = height == 0 ? 2 : height == 2 ? 1 : 0;
                assert(hit.kind == IntersectionKind::Finite && hit.points.size() == expected);
                for (auto point : hit.points) {
                    assert(point.y == height * scale);
                    assert(std::abs(distance(point, circle.center) / circle.radius - 1) <=
                           64 * std::numeric_limits<long double>::epsilon());
                }
            }
        }
    }
    const auto eps = std::numeric_limits<long double>::epsilon();
    const RealLine line{{0, 0}, {1, 5}};
    const RealCircle near_line{{1, 5 + 16 * eps}, 0};
    assert(intersections(line, near_line).kind == IntersectionKind::Uncertain);
    const auto exact = intersections(line, near_line, RelativeTolerance{0});
    assert(exact.kind == IntersectionKind::Finite && exact.points.empty());
    assert(intersections(RealLine{}, RealCircle{{0, 0}, 0}).kind == IntersectionKind::Invalid);
    assert(intersections(line, RealCircle{{1, 5}, -1}).kind == IntersectionKind::Invalid);
}
