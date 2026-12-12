#pragma once
#include <cmath>
#include <stdexcept>

namespace robotics {
struct Vec2 {
    double x{}, y{};
    Vec2 operator+(Vec2 b) const { return {x + b.x, y + b.y}; }
    Vec2 operator-(Vec2 b) const { return {x - b.x, y - b.y}; }
    Vec2 operator*(double k) const { return {k * x, k * y}; }
    double dot(Vec2 b) const { return x * b.x + y * b.y; }
    double norm() const { return std::hypot(x, y); }
    Vec2 rotated(double radians) const {
        const double c = std::cos(radians), s = std::sin(radians);
        return {c * x - s * y, s * x + c * y};
    }
};

struct Pose {
    Vec2 position{};
    double yaw{};  // radians, counterclockwise from +x, unwrapped
    Vec2 world(Vec2 local_point) const { return position + local_point.rotated(yaw); }
    Vec2 local(Vec2 world_point) const { return (world_point - position).rotated(-yaw); }
};

// Constant wheel rim speeds (m/s) over a time interval (s), with track in metres.
inline Pose advance(Pose p, double left, double right, double track, double dt) {
    if (!(track > 0 && dt > 0 && std::isfinite(track) && std::isfinite(dt)
          && std::isfinite(left) && std::isfinite(right) && std::isfinite(p.yaw)
          && std::isfinite(p.position.x) && std::isfinite(p.position.y)))
        throw std::invalid_argument("expected finite inputs and positive track and time");
    const double half_turn = (right - left) * dt / (2 * track);
    // Chord length is arc length times sinc(half_turn). Avoid division by zero.
    const double sinc = std::abs(half_turn) < 1e-5
        ? 1 - half_turn * half_turn / 6 : std::sin(half_turn) / half_turn;
    const double chord = (left + right) * dt * 0.5 * sinc;
    return {p.position + Vec2{chord, 0}.rotated(p.yaw + half_turn), p.yaw + 2 * half_turn};
}
}  // namespace robotics
